"""CPU inference API for the team's fine-tuned GGUF model."""
from contextlib import asynccontextmanager
import logging
import secrets
from threading import Lock
from time import perf_counter

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from app import config

logger = logging.getLogger(__name__)


def training_template(template: str) -> str:
    """Make the GGUF chat template render prompts the way training did.

    llama-cpp-python would otherwise fill in today's date, and the Unsloth
    export may drop the BOS line that the training prompts started with.
    """
    prefix = '{%- set date_string = "' + config.PROMPT_DATE + '" -%}\n'
    if "bos_token" not in template:
        prefix += "{{- bos_token }}\n"
    return prefix + template


def load_model():
    from huggingface_hub import hf_hub_download
    from llama_cpp import Llama
    from llama_cpp.llama_chat_format import Jinja2ChatFormatter

    path = hf_hub_download(repo_id=config.HF_REPO_ID,
                           filename=config.GGUF_FILENAME, token=False)
    model = Llama(model_path=path, n_ctx=config.N_CTX,
                  n_gpu_layers=0, n_threads=config.N_THREADS,
                  n_batch=256, verbose=False)
    if int(model.metadata.get("general.file_type", -1)) != 15:
        model.close()
        raise RuntimeError("Expected a Q4_K_M GGUF model.")
    if not model.metadata.get("tokenizer.chat_template"):
        model.close()
        raise RuntimeError("The GGUF is missing its chat template.")
    eos, bos = model.token_eos(), model.token_bos()
    model.chat_handler = Jinja2ChatFormatter(
        template=training_template(model.metadata["tokenizer.chat_template"]),
        eos_token=model.detokenize([eos], special=True).decode("utf-8"),
        bos_token=model.detokenize([bos], special=True).decode("utf-8"),
        stop_token_ids=[eos],
    ).to_chat_handler()
    return model


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Download/cache and load exactly once per server process.
    app.state.model = load_model()
    app.state.inference_lock = Lock()
    try:
        yield
    finally:
        app.state.model.close()


app = FastAPI(title="Talk Like Elon", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["GET", "POST"], allow_headers=["*"],
                   allow_credentials=False)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000, strict=True)
    max_new_tokens: int = Field(default=256, ge=1, le=512, strict=True)
    temperature: float = Field(default=0.7, ge=0.0, le=1.5, strict=True)
    seed: int | None = Field(default=None, strict=True)

    @field_validator("question")
    @classmethod
    def check_question(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question must not be blank.")
        return value.strip()


class ChatResponse(BaseModel):
    answer: str
    latency_ms: int


@app.get("/health")
def health():
    return {"status": "ok", "model": config.HF_REPO_ID,
            "base_model": config.BASE_MODEL, "quantization": config.QUANTIZATION}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    messages = [{"role": "system", "content": config.SYSTEM_PROMPT},
                {"role": "user", "content": request.question}]
    seed = request.seed if request.seed is not None else secrets.randbits(32)
    # llama.cpp has mutable inference state; serialize concurrent requests.
    start = perf_counter()
    try:
        with app.state.inference_lock:
            model = app.state.model
            model.reset()
            result = model.create_chat_completion(
                messages=messages, max_tokens=request.max_new_tokens,
                temperature=request.temperature, top_p=0.9,
                seed=seed % (2**32 - 1), stream=False,
            )
            answer = (result["choices"][0]["message"]["content"] or "").strip()
            if not answer:
                raise RuntimeError("Model returned an empty answer.")
    except Exception as exc:
        logger.exception("Model inference failed")
        raise HTTPException(status_code=500, detail="Model inference failed.") from exc
    return ChatResponse(answer=answer, latency_ms=round((perf_counter() - start) * 1000))
