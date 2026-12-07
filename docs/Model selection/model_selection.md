# Base model selection (Student 3) — report section "Base model"

## Decision
**`unsloth/Llama-3.2-3B-Instruct`**, revision `006f5dcd1393c3add266de40994ba96225e9689d`
(HF `main` SHA read on 2026-12-02; pin this revision in the training notebook).
Fallback if Colab memory/runtime fails or CPU latency is too high: **`unsloth/Llama-3.2-1B-Instruct`**
(`5a8abab4a5d6f164389b1079fb721cfab8d7126c`).

`/health` must report `base_model: "unsloth/Llama-3.2-3B-Instruct"` (matches the brief's example).

## Evidence (Hugging Face API, config.json, tokenizer_config.json, Unsloth docs; pulled 2026-12-02)
| Model | Params | License / gated | Context | Unsloth 4-bit | GGUF source | Q4_K_M size | System role |
|---|---|---|---|---|---|---|---|
| **Llama-3.2-3B-Instruct** | 3.21B | llama3.2 / not gated (Unsloth mirror) | 131072 | yes | unsloth GGUF repo | 2.02 GB | yes |
| Llama-3.2-1B-Instruct | 1.24B | llama3.2 / not gated | 131072 | yes | unsloth GGUF repo | 0.81 GB | yes |
| Qwen2.5-3B-Instruct | 3.09B | qwen-research / not gated | 32768 | yes | official Qwen GGUF only | 2.11 GB | yes |
| gemma-2-2b-it | 2.61B | gemma / not gated (mirror) | 8192 | yes | unsloth `gemma-2-it-GGUF` | 1.71 GB | **no** |
| gemma-3-1b-it | 1.00B | gemma / not gated | 32768 | yes | unsloth GGUF repo | 0.81 GB | folded into user turn |
| gemma-3-4b-it | 4.30B (multimodal) | gemma / not gated | 131072 | yes | unsloth GGUF (+mmproj for vision) | 2.49 GB | folded |
| Phi-3.5-mini-instruct | 3.82B | MIT / not gated | 131072 | yes | community GGUF only | 2.39 GB | yes |
| Qwen3-4B-Instruct-2507 | 4.02B | Apache-2.0 / not gated | 262144 | **not in Unsloth catalog (unverified)** | unsloth GGUF repo | 2.50 GB | yes |

## Why Llama-3.2-3B
- Within 1B–4B and instruction-tuned; every needed artifact (Unsloth 4-bit repo, Unsloth GGUF repo) exists.
- Fits a free T4 for QLoRA; Q4_K_M ≈ 2 GB runs on CPU in a Codespace (RAM ≈ 2.5–3 GB incl. KV cache — **estimate, not measured**).
- Supports a system prompt (needed for `SYSTEM_PROMPT` in `app/config.py`); Gemma 2 does not.
- Well-trodden Unsloth Colab → `save_pretrained_gguf(..., "q4_k_m")` path; least export risk.
- Matches the example in the brief, so no ambiguity at grading.

## Why not the others
Phi-3.5: heavier (3.8B), community GGUF only, recent LongRoPE config fix means revision pinning matters.
Qwen2.5-3B: research license, no Unsloth GGUF. Gemma 2: no system role, 8k ctx. Gemma 3 4B / Qwen3-4B: at the edge of T4/CPU comfort, multimodal or unverified Unsloth support. 1B models: fastest but weaker style/quality headroom (kept as fallback).

## Limits / not verified
- No local GPU: **no side-by-side prompt probe was run**; selection is document-based. A probe cell can be run on Colab by Student 4/5 if the team wants empirical comparison.
- Llama 3.2 license acceptance terms still apply; Meta's own repos are gated, the Unsloth mirror is not.
- No llama.cpp GitHub issue search was done; RAM figures are estimates.
- Selection is a trade-off, not "best overall".

## Handoff
- **S4/S5:** model `unsloth/Llama-3.2-3B-Instruct` @ `006f5dcd…`, chat template = Llama-3 (`<|start_header_id|>`, eos `<|eot_id|>`), train on `data/train/elon_qa_train.json` only.
- **S6:** baseline = same ID/revision, un-fine-tuned.
- **S7:** export with `save_pretrained_gguf(dir, tokenizer, quantization_method="q4_k_m")`; if OOM lower `maximum_memory_usage`.
