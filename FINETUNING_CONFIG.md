# Fine-tuning configuration & methodology (Student 4) — report section "Fine-tuning"

Status: **planned configuration, since run unchanged on a Tesla T4** (see `docs/talk_like_elon_artifacts/run_metadata.json`).
Student 5 confirms the values actually used (see `DEVIATIONS` in the notebook and `run_metadata.json`).
Nothing in this file is a measured training result.

## 1. Inputs (frozen)
| Item | Value | Source |
|---|---|---|
| Base model | `unsloth/Llama-3.2-3B-Instruct` @ `006f5dcd1393c3add266de40994ba96225e9689d` (3.21 B params, instruct) | Student 3 |
| Training file | `data/train/elon_qa_train.json`, 193 pairs, 11 interviews, SHA-256 `66bdcab9…cc60ce` | Student 2 |
| Forbidden in training | `data/evaluation/*`, `data/elon_qa.json`; eval interviews `TED_2022_04_06`, `SAM_ALTMAN_HOW_TO_BUILD_FUTURE_2016`, `ECONOMIST_2026_07_29` | Student 2 |
| Environment | Google Colab, free T4 (16 GB), `pip install unsloth` (versions logged at run time) | — |

The notebook stops with an error if the training file's hash differs or if any evaluation interview appears in it.

## 2. Method: QLoRA with Unsloth
- Base weights loaded in **4-bit** (bitsandbytes NF4) and **frozen**; small **LoRA** matrices trained in 16-bit.
- Why: full fine-tuning of 3.2 B params does not fit a free T4; LoRA trains about 0.75 % of the weights
  (24.3 M of 3.2 B for r = 16, all 7 projections — the notebook prints the exact count), and with 193 examples
  a small adapter is also less likely to memorise.
- `use_exact_model_name=True` makes Unsloth load the pinned repository and quantize it on load, instead of
  swapping in a pre-quantized mirror, so the trained base is exactly the model Student 3 recorded.

## 3. Data → chat format
Each pair = one conversation: **system** (fixed `SYSTEM_PROMPT`) → **user** (question) → **assistant** (answer).
Rendered with the model's own Llama-3.2 template:

```
<|begin_of_text|><|start_header_id|>system<|end_header_id|>

Cutting Knowledge Date: December 2023
Today Date: 26 Jul 2024

{SYSTEM_PROMPT}<|eot_id|><|start_header_id|>user<|end_header_id|>

{question}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

{answer}<|eot_id|>
```
- `date_string` is pinned to `26 Jul 2024`; otherwise the template writes the training day's date, and
  every run would see slightly different text.
- The model's own template (not a substitute) is kept because the GGUF export copies it, so the API
  formats prompts the same way the model was trained.
- **Loss on answers only** (`train_on_responses_only`): system and question tokens get label −100, so the
  model learns *how to answer*, not to reproduce questions. The notebook checks this on one example.
- Example length: about 240 tokens median, about 330 max (estimate from word counts; the notebook measures it
  with the real tokenizer and stops if anything would be cut).

**SYSTEM_PROMPT** (must be identical in `app/config.py`):
> You are an AI model fine-tuned to answer questions in the interview style of Elon Musk. Answer in the first person, directly and conversationally, the way he speaks in interviews. Stay on the question, explain your reasoning from first principles, and keep answers to a short paragraph. You are not Elon Musk: do not invent specific facts, numbers, quotes or events.

## 4. Validation without touching the evaluation set
One whole training interview (`LEX_FRIDMAN_AI_PODCAST_001_2019`, 18 pairs; `GroupShuffleSplit`, seed 42)
is held out as a **dev set** → 175 fit / 18 dev. The dev loss is logged every 11 steps and the checkpoint
with the lowest dev loss is kept (`load_best_model_at_end`). Grouping by interview avoids near-duplicate
answers from one talk being on both sides.

## 5. LoRA settings
| Setting | Value | Reason |
|---|---|---|
| rank `r` | 16 | Enough capacity for a style; small dataset → higher rank would mainly memorise |
| `lora_alpha` | 16 | alpha = r → scale 1.0, the standard Unsloth starting point; LR controls the update size |
| `lora_dropout` | 0 | Unsloth's fast path; overfitting is handled by few epochs + dev-loss checkpoint |
| target modules | q, k, v, o, gate, up, down | Attention **and** MLP: style and wording live in both |
| bias | none | Optimised path, no extra parameters |
| gradient checkpointing | `"unsloth"` | Lower VRAM on a T4 |
| rsLoRA / LoftQ | off | Not needed at r = 16 |

## 6. Training hyperparameters
| Setting | Value | Reason |
|---|---|---|
| batch × grad. accumulation | 4 × 2 = **8** | Stable gradient on a T4; short sequences fit easily |
| epochs | **3** | 175 / 8 → 22 steps/epoch → **66 steps**; enough to learn the style, best checkpoint chosen by dev loss |
| learning rate | 2e-4, linear decay | Standard for LoRA; short schedule |
| warm-up | 5 steps (~8 %) | Avoids a large first update on a tiny dataset |
| optimizer | `adamw_8bit`, weight decay 0.01, grad-clip 1.0 | Memory-saving; mild regularisation |
| max sequence length | 1024 | Above the longest example; padding is per batch so no cost |
| precision | fp16 on T4 (bf16 where supported) | T4 has no bf16 |
| packing | off | One conversation per sequence; keeps masking simple |
| seed | 3407 (training/LoRA init), 42 (dev split) | Reproducibility |

Planned smoke-test generation: temperature 0.7, top-p 0.9, max 256 new tokens (matches the API defaults).

## 7. Reproducibility & monitoring (recorded by the notebook)
`run_metadata.json`: full config, deviations, loaded model name, GPU name and memory, peak GPU memory,
training minutes, steps, epochs, final train loss, best dev loss and checkpoint, package versions, CUDA, time.
Also `train_loss.csv`, `dev_loss.csv`, `loss_curve.png`. Outputs must stay in the submitted `notebook.ipynb`.

## 8. Fallbacks (apply in order, write each in `DEVIATIONS`)
1. Out of memory → batch 2 × accum 4 (same effective batch). 2. Batch 1 × accum 8.
3. `max_seq_length` 512. 4. Base model → `unsloth/Llama-3.2-1B-Instruct` @ `5a8abab4…` (tell Students 3, 6, 7).
- Dev loss rising after epoch 1 → keep the best checkpoint (automatic); for a re-run try 2 epochs or LR 1e-4.
- `use_exact_model_name` not accepted by the installed Unsloth → notebook falls back and logs it.

## 9. Hand-off
- **Student 5:** run all cells on a T4, keep outputs, fill `DEVIATIONS`, save `elon_lora_adapter/` + evidence files.
- **Student 6:** base = same ID/revision, un-fine-tuned; use the same `SYSTEM_PROMPT` and `date_string` for both models.
- **Student 7:** export the same checkpoint: `model.save_pretrained_gguf(dir, tokenizer, quantization_method="q4_k_m")`.
- **Deployment:** `SYSTEM_PROMPT` above, character for character.

## 10. Limitations
- Not executed here (no GPU in the authoring environment): CPU-side cells (data loading, hash, leak check,
  dev split, message building) were run on the real file; GPU cells were checked for syntax only.
- Library APIs change between versions (e.g. `max_seq_length` → `max_length` in TRL); the notebook picks the
  right name and logs it, but Student 5 may still meet version-specific errors.
- 193 pairs of paraphrased, first-person-rewritten answers: the model learns a style, not Elon's real words.
