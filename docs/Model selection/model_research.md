# Base-model research: 1B-4B instruct model for Unsloth LoRA (T4) -> GGUF Q4_K_M -> llama.cpp CPU

Data pulled 2026-12-02 from the HF API (`https://huggingface.co/api/models/<id>` -> `sha`, `gated`, `safetensors.total`, `cardData`), `config.json`, `tokenizer_config.json`, and Unsloth docs. Anything marked **unverified** was not confirmed from a primary page.

## Comparison table

| Candidate (repo ID, exists?) | Params | Instruct | License / gated | Context (config.json) | main SHA | Unsloth LoRA / 4-bit | GGUF / llama.cpp | Q4_K_M size | Chat template |
|---|---|---|---|---|---|---|---|---|---|
| `unsloth/Llama-3.2-3B-Instruct` (exists) | 3.21B | yes | `llama3.2` community license; **not gated** (Unsloth mirror) | 131072 | `006f5dcd1393c3add266de40994ba96225e9689d` | Yes: `unsloth/Llama-3.2-3B-Instruct-bnb-4bit` listed in catalog | Yes: `unsloth/Llama-3.2-3B-Instruct-GGUF` | 2,019 MB (2.02 GB) | Llama-3 (`<|start_header_id|>`, eos `<|eot_id|>`) |
| `unsloth/Llama-3.2-1B-Instruct` (exists) | 1.24B | yes | `llama3.2`; not gated | 131072 | `5a8abab4a5d6f164389b1079fb721cfab8d7126c` | Yes: `...-1B-Instruct-bnb-4bit` listed | Yes: `unsloth/Llama-3.2-1B-Instruct-GGUF` | 808 MB | Llama-3 |
| `unsloth/Qwen2.5-3B-Instruct` (exists) | 3.09B | yes | `other` = qwen-research license (non-commercial-style research license, read it); not gated | 32768 | `7548fff1f997f57b2e9e8ab1ec7be96949b00ed0` | Yes: `...Qwen2.5-3B-Instruct-bnb-4bit` listed (no Unsloth GGUF) | Official `Qwen/Qwen2.5-3B-Instruct-GGUF` (sha `7dabda4d...`) ; `unsloth/...-GGUF` does not exist | 2,105 MB | ChatML (`<|im_start|>`, eos `<|im_end|>`) |
| `unsloth/gemma-2-2b-it` (exists) | 2.61B | yes | `gemma` terms; not gated (Unsloth mirror; `google/gemma-2-2b-it-GGUF` is manually gated) | 8192 (sliding window 4096) | `457f2e15bf550c227ce6ad86e2ec108d3e42c106` | Yes: `unsloth/gemma-2-2b-it-bnb-4bit` listed | `unsloth/gemma-2-it-GGUF` (contains `gemma-2-2b-it.q4_k_m.gguf`, sha `d7427e60...`); `bartowski/gemma-2-2b-it-GGUF` | 1,709 MB | Gemma (`<start_of_turn>`), **no system role** (template raises exception) |
| `unsloth/gemma-3-1b-it` (exists) | 1.00B | yes | `gemma`; not gated | 32768 | `5b11413a10db4e486ef16a20101fd028f8f2499c` | Yes: `gemma-3-1b-it-unsloth-bnb-4bit` listed | Yes: `unsloth/gemma-3-1b-it-GGUF` | 806 MB | Gemma-3 (system text is folded into first user turn; eos `<end_of_turn>`) |
| `unsloth/gemma-3-4b-it` (exists) | 4.30B (multimodal, incl. vision tower) | yes | `gemma`; not gated | 131072 | `bf46152c47f5dd20b896357cb51abc4c03b8ee8c` | Yes: `gemma-3-4b-it-unsloth-bnb-4bit` listed | Yes: `unsloth/gemma-3-4b-it-GGUF` | 2,490 MB (text only; vision needs separate mmproj) | Gemma-3 |
| `unsloth/Phi-3.5-mini-instruct` (exists) | 3.82B | yes | MIT; not gated | 131072 (orig. 4096, LongRoPE) | `e2a5ff0249e5054a2a67ab3b6a4f30abb737c7c4` (2026-08-11) | Yes: `Phi-3.5-mini-instruct-bnb-4bit` listed; Unsloth Colab T4 notebook linked on the repo card | No Unsloth GGUF; community `bartowski/Phi-3.5-mini-instruct-GGUF` (sha `6d70da17...`) | 2,393 MB | Phi-3 (`<|user|>`/`<|assistant|>`/`<|end|>`) |
| (optional) `unsloth/Qwen3-4B-Instruct-2507` (exists) | 4.02B | yes (non-thinking instruct) | Apache-2.0; not gated | 262144 | `992063681dc2f7de4ee976110199552935cad284` | **Not in the Unsloth model catalog page** (only 30B-A3B / 235B listed for 2507); Unsloth does host the repo and `Qwen3-4B` variants. Treat Unsloth LoRA support as likely but **unverified** from docs | Yes: `unsloth/Qwen3-4B-Instruct-2507-GGUF` | 2,497 MB | ChatML |

Notes: the 4B-class models (Gemma 3 4B, Qwen3-4B) are at the edge of T4 QLoRA comfort and are slowest on 2-4 CPU cores. Rough RAM for Q4_K_M plus KV cache at 2k ctx: 1B ~1.2 GB, 3B ~2.5-3 GB, 4B ~3.5 GB (estimate, unverified; well within 8 GB).

## Known issues / observations
- Unsloth GGUF export: `model.save_pretrained_gguf("dir", tokenizer, quantization_method="q4_k_m")`. Docs say most "gibberish / endless text" outside Unsloth is a chat-template or EOS/BOS mismatch; use the same template at inference. Lower `maximum_memory_usage` (e.g. 0.5) if the GGUF save OOMs. (Unsloth saving-to-GGUF doc)
- Phi-3.5: the Unsloth repo's latest commit ("Remove the incorrect LongRoPE attention_factor") fixed a config bug that scaled attention ~27x too high. Confirm the pinned revision includes it (`e2a5ff02...` does; `config.json` has no `attention_factor`). Older cached copies may be bad. Also Phi's 3.8B size gives the slowest CPU decode of the 3B group and community GGUF only.
- Gemma 2: template rejects a `system` role, so Musk-persona system prompts must go in the first user turn. 8k ctx only. Unsloth GGUF repo is named `gemma-2-it-GGUF` (no "2b").
- Gemma 3 4B is multimodal (`Gemma3ForConditionalGeneration`); text-only fine-tune works but export/serving adds complexity (mmproj). Gemma 3 1B is text-only.
- Qwen2.5-3B: license is qwen-research, not Apache; no Unsloth GGUF (but the `unsloth/` repo itself is not gated, and Qwen provides an official GGUF).
- Llama 3.2: Meta's own `meta-llama/*` repos are gated; the `unsloth/*` mirrors are not gated (verified `gated: False`). License still requires acceptance of Llama 3.2 terms in principle.
- Specific known llama.cpp bugs for these exact models: none found; **unverified** (no GitHub issue search done).

## Ranking (evidence-based, for 200 Q&A style fine-tune, T4, CPU serve)
1. `unsloth/Llama-3.2-3B-Instruct`: ungated, full Unsloth 4-bit + GGUF repos, 2.0 GB Q4_K_M, 128k ctx, well-trodden Unsloth Colab path, supports a system prompt.
2. `unsloth/Llama-3.2-1B-Instruct` as fast CPU fallback (0.8 GB); or `unsloth/gemma-3-1b-it` / Qwen2.5-3B if license/quality matter. Phi-3.5 (MIT) is the license-friendliest but heavier and had the RoPE config bug.

## Sources
- https://huggingface.co/api/models/unsloth/Llama-3.2-3B-Instruct
- https://huggingface.co/api/models/unsloth/Llama-3.2-1B-Instruct
- https://huggingface.co/api/models/unsloth/Qwen2.5-3B-Instruct
- https://huggingface.co/api/models/unsloth/gemma-2-2b-it
- https://huggingface.co/api/models/unsloth/gemma-3-1b-it
- https://huggingface.co/api/models/unsloth/gemma-3-4b-it
- https://huggingface.co/api/models/unsloth/Phi-3.5-mini-instruct
- https://huggingface.co/api/models/unsloth/Qwen3-4B-Instruct-2507
- https://huggingface.co/api/models/unsloth/Llama-3.2-3B-Instruct-GGUF
- https://huggingface.co/api/models/unsloth/Llama-3.2-1B-Instruct-GGUF
- https://huggingface.co/api/models/Qwen/Qwen2.5-3B-Instruct-GGUF
- https://huggingface.co/api/models/unsloth/gemma-2-it-GGUF
- https://huggingface.co/api/models/bartowski/gemma-2-2b-it-GGUF
- https://huggingface.co/api/models/unsloth/gemma-3-1b-it-GGUF
- https://huggingface.co/api/models/unsloth/gemma-3-4b-it-GGUF
- https://huggingface.co/api/models/bartowski/Phi-3.5-mini-instruct-GGUF
- https://huggingface.co/api/models/unsloth/Qwen3-4B-Instruct-2507-GGUF
- https://huggingface.co/unsloth/<id>/raw/main/config.json and tokenizer_config.json (context length, templates), same IDs as above
- https://huggingface.co/unsloth/Phi-3.5-mini-instruct and https://huggingface.co/api/models/unsloth/Phi-3.5-mini-instruct/commits/main (RoPE fix commit)
- https://unsloth.ai/docs/get-started/unsloth-model-catalog
- https://unsloth.ai/docs/basics/inference-and-deployment/saving-to-gguf
