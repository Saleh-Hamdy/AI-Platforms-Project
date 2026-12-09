# Audit notes: extra tasks (Hugging Face model and back-end)

Checked against the course brief and the team guide. Real-model checks ran on
a Windows laptop CPU with llama-cpp-python 0.3.21, not in Codespaces.

## Fixed in this branch

| Finding | Evidence | Fix |
|---|---|---|
| Served prompt differed from training: today's date instead of `26 Jul 2024`, and no start-of-text token | Token comparison on the real GGUF: 113 tokens served vs 114 trained, BOS count 0; now identical | `training_template()` in `app/main.py` |
| `seed: null` returned 422 although `seed` is optional | Test failed, then passed | `seed: int \| None` |
| `ui/` folder missing (required) | Not in the repo | Added; tested in a browser against the real API |
| Evaluation report linked 4 missing images | No `figures/` folder | Regenerated from `evaluation_notebook.ipynb`; numbers match the report |
| Notes pointed at `data/raw/…zip` and `data/DATASET.md`, which sat in `archive/` | Zip checksum matches the recorded one; `build_inventory.py` runs again | Moved; stray `desktop.ini` removed |
| `FINETUNING_CONFIG.md` said "not yet run on a GPU" | `run_metadata.json` shows a T4 run | Status line corrected |
| README was one line | | Rewritten |

## Verified on the real model

`/health` matches the brief; `/docs` returns 200; `/chat` returns an answer and
`latency_ms`; a seeded request at temperature 0 gives the same answer twice;
invalid requests return 422. Local CPU latency: 12 to 22 s for 64 tokens, 17 s for
128 tokens. These are not Codespaces numbers.

## Still open (needs your team)

1. **`report.pdf` is missing.** `docs/report_draft.md` is a draft with `[TEAM: …]`
   markers (names, ratings, screenshots, Codespaces latency, example responses).
2. **Codespaces is untested.** The pinned `llama-cpp-python==0.3.38` wheel crashes
   with an illegal-instruction error on this laptop CPU; 0.3.21 works. The Linux
   wheel was not tested, so run the app once in a fresh Codespace. Docker Desktop
   would not start here, so the devcontainer was not reproduced.
3. **Port 8000 must be set to Public** in Codespaces by hand; the devcontainer cannot do it.
4. **Published GGUF is not the evaluated file** (`a5f3e9fd…` vs `95a840ad…`).
   The model card and report say so; the evaluation was not re-run on the new file.
5. **Quantization speed claims conflict:** 3x faster in the evaluation run, about
   equal in the Colab record. The hardware of the evaluation run is not recorded.
6. **The scripts that generated the base, fine-tuned and GGUF answers are not in the repo.**
7. **Adapter weights are not published.** `adapter_model.safetensors` exists only on
   one machine (`Ai Platform Project/Talk-Like-Elon/elon_lora_adapter/`). Upload it to
   Hugging Face so the work can be reproduced.
8. **Upload `docs/hf_model_card.md`** as the README of the Hugging Face repo (needs the
   owner's login).
9. **Source gaps** from the collection note: the 2026 Economist interview is in the
   evaluation set but its source still needs confirming; transcripts are
   paraphrases, not verbatim.
10. **Repository tidy-up before the deadline:** `archive/` holds working files that the
    brief does not ask for. Decide whether to keep them.
