# Talk Like Elon: project report (DRAFT)

AI Platforms, Fall 2026, Alexandria University. Team ID: [TEAM: team id]

> Draft. Fill every `[TEAM: …]` marker, then export to `report.pdf` in the repository root.

## 1. Dataset

**Collection.** 14 interviews and talks, 255 question-answer pairs
(`data/sources/source_inventory.csv`). The source package gives detailed
paraphrases of the transcripts, not verbatim quotations. The brief names
elon-musk-interviews.com; the transcript links point to other sites
(ycombinator.com, lexfridman.com, ted.com, rev.com and others).

**Cleaning.** All 255 answers were rewritten from third person ("Musk explains
that…") to first person with an AI assistant under fixed rules: no new facts,
numbers or names, length within 25%. 56 questions that named Musk in third person
were rewritten to second person. An automated validator reports 0 failures; an
AI review of 28 pairs found no content errors. [TEAM: a human check of a second sample]

**Split.** Grouped by interview, so no interview is in both sets: 193 training
pairs (11 interviews), 62 evaluation pairs (3 interviews).

**Example.** [TEAM: paste two or three pairs from `data/elon_qa.json`]

## 2. Base model

`unsloth/Llama-3.2-3B-Instruct`, revision `006f5dcd1393c3add266de40994ba96225e9689d`
(3.21 billion parameters). Chosen because it is instruction-tuned and inside the
1B to 4B limit, supports a system prompt, fits a free T4 for QLoRA, and has a
well-used GGUF export path. The comparison with seven other candidates is in
`docs/Model selection/model_selection.md`. The comparison is based on model
documentation; no side-by-side prompt test was run.

## 3. Fine tuning

| Setting | Value |
|---|---|
| Method | Unsloth QLoRA, base in 4-bit NF4 |
| LoRA | r=16, alpha=16, dropout 0, all attention and MLP projections |
| Chat template | Llama 3.2, date line fixed to 26 Jul 2024, loss on answers only |
| Batch | 4 × 2 accumulation |
| Learning rate | 2e-4, linear decay, 5 warm-up steps, adamw_8bit |
| Epochs / steps | 3 / 66 |
| Data | 175 fit, 18 dev (one whole interview) |
| GPU | Tesla T4 |
| Training time | 3.44 minutes |
| Loss | final train 1.818; best dev 2.307 at step 33 (that checkpoint was kept) |

![Loss curve](talk_like_elon_artifacts/loss_curve.png)

Dev loss rose after step 33, a sign of overfitting on this small dataset.

## 4. Evaluation

**Method.** ROUGE-1/2/L against the held-out reference answers (cheap, repeatable,
covers every question) plus a 1 to 5 human rating on 6 questions for what word
overlap cannot see. Base and fine-tuned models used the same questions, system
prompt and greedy decoding.

| Model (62 questions) | ROUGE-1 | ROUGE-2 | ROUGE-L |
|---|---:|---:|---:|
| Base | 25.41% | 3.56% | 13.83% |
| Fine-tuned | 32.23% | 6.20% | 18.37% |

| Human rating (6 questions) | Base | Fine-tuned |
|---|---:|---:|
| Relevance | 4.83 | 3.50 |
| Accuracy | 2.50 | 2.00 |
| Style | 2.00 | 3.00 |
| Conciseness | 2.00 | 3.33 |
| Hallucination severity (lower is better) | 2.67 | 3.33 |
| Preferred answer | 4 | 2 |

Fine-tuning improved style and conciseness, but raters preferred the base model
more often. [TEAM: who rated, and how disagreements were handled]

**Side-by-side answers and failures.** See `Model Evaluation/evaluation_report.md`,
sections 5 and 6: a repetition loop (TED_001), generic content (TED_031) and
invented Starship details (TED_021). [TEAM: copy the three examples here]

## 5. Quantization

| | F16 | Q4_K_M |
|---|---:|---:|
| File size | 6.43 GB (5.99 GiB) | 2.02 GB (1.88 GiB) |
| ROUGE-1 (61 q) | 32.72% | 31.95% |
| ROUGE-2 (61 q) | 6.59% | 5.92% |
| ROUGE-L (61 q) | 18.87% | 19.14% |
| Speed, evaluation run | 4.99 tok/s | 15.06 tok/s |
| Speed, Colab CPU, 2 threads | 1.15 tok/s | 1.05 tok/s |

The two speed measurements disagree. The evaluation run did not record its
hardware, while the Colab figures come from two short prompts. Do not claim a
general speed-up from Q4_K_M without measuring again on one machine.
[TEAM: hardware used for the evaluation run]

The published file was regenerated from the same adapter and is not byte-identical
to the evaluated one (SHA-256 `a5f3e9fd…` published, `95a840ad…` evaluated).

## 6. Deployment

- Model: <https://huggingface.co/salehhamdy/Llama-Talk-Like-Elon-GGUF>
- Codespaces: `.devcontainer/devcontainer.json` (Python 3.12) installs
  `requirements.txt`; start with `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
- The service pins the training date line in the chat template, because
  llama-cpp-python would otherwise insert the current date.

**Two example requests and responses.** [TEAM: run these in Codespaces and paste the real responses]

```bash
curl -X POST <URL>/chat -H "Content-Type: application/json" \
  -d '{"question": "What do you think about Mars?", "max_new_tokens": 128, "temperature": 0.0, "seed": 42}'
```

```bash
curl -X POST <URL>/chat -H "Content-Type: application/json" \
  -d '{"question": "How should a student pick what to work on?", "max_new_tokens": 128, "temperature": 0.7}'
```

**Latency measured in Codespaces.** [TEAM: latency_ms values and machine size]

## 7. User interface

Plain HTML, CSS and JavaScript in `ui/`. The user sets `max_new_tokens` and
`temperature`; each answer shows `latency_ms`; errors and an unreachable API show
a message. The API URL is the one setting in `ui/config.js`.

[TEAM: screenshots of a full question and answer against the Codespaces API]

## 8. Team work

| Student | Responsibility | Name |
|---|---|---|
| 1 | Interview collection | [TEAM] |
| 2 | Dataset preparation | [TEAM] |
| 3 | Base model selection | [TEAM] |
| 4 | Fine-tuning configuration | [TEAM] |
| 5 | Training run | [TEAM] |
| 6 | Evaluation | [TEAM] |
| 7 | Quantization | [TEAM] |
| All | Deployment, UI, report | [TEAM] |

[TEAM: state how AI assistants were used, following the course rules]

## 9. Limitations and ethics

- The model speaks as a real person and can invent things he never said. The
  human rating found its hallucinations more severe than the base model's.
- Training answers are rewrites of paraphrases, so the model does not reproduce
  his real wording.
- The data is small (193 training pairs) and the evaluation covers 3 interviews.
  The 2026 Economist interview in the evaluation set still needs its source confirmed.
- Mitigations: the system prompt says the model is not Elon Musk; the interface
  and model card say the same. Further steps would be refusing factual claims
  about real people and labelling every copied answer as AI generated.
