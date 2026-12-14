# Talk Like Elon

Fine-tuned Llama 3.2 3B Instruct (Unsloth + LoRA), quantized to GGUF Q4_K_M and
served on CPU with FastAPI. AI Platforms course project, Fall 2026.

> This is an AI style simulation, **not** Elon Musk. It can invent things he never
> said. Its answers are not quotations or endorsements.

Model: [salehhamdy/Llama-Talk-Like-Elon-GGUF](https://huggingface.co/salehhamdy/Llama-Talk-Like-Elon-GGUF)

## Run in GitHub Codespaces

1. **Code → Codespaces → Create codespace.** The dev container installs `requirements.txt`.
2. In the terminal, from the repository root:

   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

   The first start downloads the 2 GB model from Hugging Face.
3. In the **Ports** tab, set port 8000 to **Public** and copy its URL.
4. Interactive docs: `<URL>/docs`.

## API

```bash
curl <URL>/health

curl -X POST <URL>/chat -H "Content-Type: application/json" \
  -d '{"question": "What do you think about Mars?", "max_new_tokens": 128, "temperature": 0.0, "seed": 42}'
```

| Field | Required | Rule |
|---|---|---|
| `question` | yes | text, not empty, up to 2000 characters |
| `max_new_tokens` | no | integer 1 to 512, default 256 |
| `temperature` | no | number 0 to 1.5, default 0.7 |
| `seed` | no | integer |

Invalid requests return 422. `/chat` returns `{"answer": "...", "latency_ms": 1234}`.

If the server dies at startup with an "illegal instruction" error, the prebuilt
`llama-cpp-python` wheel needs CPU features the machine lacks (seen on a laptop CPU
with the pinned 0.3.38). Install an older build, then start again:
`pip install --force-reinstall llama-cpp-python==0.3.21`.

## Web interface

Put the API URL in `ui/config.js`, then:

```bash
python -m http.server 5500 --directory ui
```

Open <http://localhost:5500>. Details: [ui/README.md](ui/README.md).

## Tests

```bash
python -m unittest tests.test_api
```

They use a stand-in model, so nothing is downloaded.

## Repository

| Path | Contents |
|---|---|
| `app/` | FastAPI service and settings |
| `ui/` | Web interface |
| `data/` | Dataset, split, raw source package ([DATASET.md](data/DATASET.md)) |
| `notebook.ipynb` | Training and GGUF export, with outputs |
| `evaluation_notebook.ipynb`, `Model Evaluation/` | Evaluation and results |
| `docs/` | Model selection, training records, report draft |
| `elon_lora_adapter/` | Adapter config and tokenizer (weights are not in git) |
| `archive/` | Working scripts and intermediate files |
