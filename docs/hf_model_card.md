---
license: llama3.2
base_model: unsloth/Llama-3.2-3B-Instruct
base_model_relation: quantized
quantized_by: salehhamdy
language:
- en
pipeline_tag: text-generation
tags:
- gguf
- text-generation
- lora
- unsloth
---

# Llama Talk Like Elon GGUF

Built with Llama.

Educational AI Platforms course project (Alexandria University, Fall 2026):
Llama 3.2 3B Instruct fine-tuned with LoRA (Unsloth) to answer questions in an
interview style, exported as Q4_K_M GGUF.

**This is an AI style simulation, not Elon Musk.** Outputs can be inaccurate or
invented. Do not present them as quotations or endorsements. No affiliation is implied.

## File

| File | Bytes | SHA-256 |
|---|---|---|
| `elon-llama32-3b-lora-r16-v1.Q4_K_M.gguf` | 2019377472 | `a5f3e9fdfde57969f4c405a096edb11d0249f0be62b735688f65e50d0cef5e99` |

This file was regenerated from the same adapter and base revision as the original
export, but is not byte-identical to it (see `regeneration_record.json`). The
evaluation below was run on the original export.

## Prompt format

Llama 3.2 chat template with a fixed system prompt and the date line used in
training. Runtimes that insert today's date must be overridden.

- Date line: `Today Date: 26 Jul 2024`
- System prompt: "You are an AI model fine-tuned to answer questions in the interview style of Elon Musk. Answer in the first person, directly and conversationally, the way he speaks in interviews. Stay on the question, explain your reasoning from first principles, and keep answers to a short paragraph. You are not Elon Musk: do not invent specific facts, numbers, quotes or events."

A complete working loader is in the project's `app/main.py`:
<https://github.com/Saleh-Hamdy/AI-Platforms-Project>

## Training

- Base: `unsloth/Llama-3.2-3B-Instruct` @ `006f5dcd1393c3add266de40994ba96225e9689d`
- LoRA r=16, alpha=16; 3 epochs, 66 steps, Tesla T4, 3.4 minutes
- 193 training pairs from 11 interviews (175 fit, 18 dev). The answers are
  first-person rewrites of paraphrased transcripts, not Musk's own words.

## Evaluation (original export, 61 held-out questions)

| | ROUGE-1 | ROUGE-2 | ROUGE-L |
|---|---:|---:|---:|
| F16 GGUF | 32.72% | 6.59% | 18.87% |
| Q4_K_M GGUF | 31.95% | 5.92% | 19.14% |

In a 6-question human rating of the fine-tuned model against the base model, it
scored better on style and conciseness and worse on relevance, accuracy and
hallucination.

## License

Use is subject to the Llama 3.2 Community License and Acceptable Use Policy
(`LICENSE`, `USE_POLICY.md`, `NOTICE.txt` in this repository).
