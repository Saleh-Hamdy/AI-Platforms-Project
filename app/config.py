"""Model and inference settings for Talk Like Elon."""
import os

HF_REPO_ID = "salehhamdy/Llama-Talk-Like-Elon-GGUF"
GGUF_FILENAME = "elon-llama32-3b-lora-r16-v1.Q4_K_M.gguf"
BASE_MODEL = "unsloth/Llama-3.2-3B-Instruct"
QUANTIZATION = "Q4_K_M"
SYSTEM_PROMPT = (
    "You are an AI model fine-tuned to answer questions in the interview style of Elon Musk. "
    "Answer in the first person, directly and conversationally, the way he speaks in interviews. "
    "Stay on the question, explain your reasoning from first principles, and keep answers to a short paragraph. "
    "You are not Elon Musk: do not invent specific facts, numbers, quotes or events."
)
# The "Today Date" line used in training (notebook.ipynb, CONFIG["date_string"]).
PROMPT_DATE = "26 Jul 2024"
# Allow room for long Unicode questions and up to 512 generated tokens.
N_CTX = 10240
N_THREADS = min(os.cpu_count() or 2, 4)
