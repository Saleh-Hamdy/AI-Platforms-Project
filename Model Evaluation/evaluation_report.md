# Talk Like Elon — Evaluation Report

**Student 6 – Evaluation** · AI Platforms, Fall 2026 · Alexandria University · December 2026

## 1. Summary

This report evaluates whether the fine-tuned Llama-3.2-3B-Instruct model answers more like Elon Musk than the base model, and what Q4_K_M quantization costs. All results come from the *saved* model outputs (no inference was re-run); every number below is produced by `evaluation_notebook.ipynb`.

| Question | Result |
|---|---|
| Base vs Fine-tuned (ROUGE) | The fine-tuned model scores higher on ROUGE-1, ROUGE-2 and ROUGE-L (ROUGE-L 13.83% to 18.37% on 62 questions). |
| Humans (6 questions) | Mixed. Fine-tuned is rated better on style and conciseness, worse on relevance, accuracy and hallucination severity. Base was preferred on 4 of 6. |
| F16 vs Q4_K_M (61 questions) | ROUGE differs by less than 1 point (ROUGE-L is slightly higher for Q4_K_M). |
| Cost of Q4_K_M | 1.88 GB vs 5.99 GB (3.19x smaller), 15.06 vs 4.99 tokens/s (3.02x faster). |
| Main failure | A repetition loop on one question in the fine-tuned and F16 outputs; invented technical details in some answers. |

**Scope note.** The recorded Base/Fine-tuned ROUGE figures are stated for all 62 held-out questions. The saved per-question file `rouge_detailed_results.csv` covers 61 questions (TED_2022_04_06:TED_001 is excluded by the team scripts), so both scopes are reported and labelled. The 62-question figures are the team's recorded values; the 61-question figures were re-derived from the saved per-question scores.

## 2. Evaluation design

**Held-out set.** 62 question–answer pairs from three interviews (34 from "A Future Worth Getting Excited About", 15 from "Elon Musk on How to Build the Future", 13 from "The Full-Length Interview with Elon Musk"). The reference answers are first-person *paraphrases* of the interviews, not verbatim quotes.

**Systems compared.** Base model and fine-tuned model (both generated with 4-bit NF4 loading, greedy decoding, up to 512 new tokens, same system prompt), plus the F16 and Q4_K_M GGUF exports of the fine-tuned model.

**Methods and why.**

| Method | What it measures | Why chosen | Limit |
|---|---|---|---|
| ROUGE-1/2/L (F-measure, stemmed) | Word overlap with the reference | Cheap, deterministic, covers every question and every system | Rewards overlap, not truth or style; references are paraphrases, so all scores are low |
| Human rating (1-5) on 6 questions | Relevance, accuracy, style, conciseness, hallucination severity, overall preference | Checks what ROUGE cannot see | Only 6 questions: indicative, not statistically meaningful |
| Automatic failure flags | Repetition loops; answers more than 2x the reference length | Finds degenerate or bloated output | Finds symptoms, not factual errors |
| Size, time, tokens/s | Cost of quantization | Directly relevant to CPU deployment | Hardware used for timing is not recorded in the input files |

Hallucination severity is scored so that **lower is better**; all other human dimensions are higher-is-better.

## 3. Base vs Fine-tuned: ROUGE

| Model | ROUGE-1 | ROUGE-2 | ROUGE-L | Questions |
|---|---:|---:|---:|---:|
| Base (recorded) | 25.41% | 3.56% | 13.83% | 62 |
| Fine-tuned (recorded) | 32.23% | 6.20% | 18.37% | 62 |
| Base (saved CSV) | 25.52% | 3.57% | 13.89% | 61 |
| Fine-tuned (saved CSV) | 32.50% | 6.28% | 18.49% | 61 |

On the 61 questions with saved per-question scores, the mean gain from fine-tuning is +6.98 points (ROUGE-1), +2.71 (ROUGE-2) and +4.60 (ROUGE-L). A paired bootstrap (10,000 resamples) gives 95% intervals that exclude zero: [+5.24, +8.61], [+1.96, +3.49] and [+3.80, +5.44]. The fine-tuned model has the higher ROUGE-L on 57 of 61 questions.

![ROUGE, Base vs Fine-tuned](figures/rouge_base_vs_ft.png)

**Answer length.** Mean answer length is 71.7 words for the references, 175.6 for the base model and 84.3 for the fine-tuned model. The base model is more than twice the reference length on 44 of 62 questions even though the system prompt asks for a short paragraph. Part of the ROUGE gain may therefore reflect length and phrasing moving closer to the references rather than better content; this was not separated out here.

## 4. Human evaluation (6 questions)

| Dimension | Base | Fine-tuned | Better |
|---|---:|---:|---|
| Relevance | 4.83 | 3.50 | Base |
| Accuracy | 2.50 | 2.00 | Base |
| Style | 2.00 | 3.00 | Fine-tuned |
| Conciseness | 2.00 | 3.33 | Fine-tuned |
| Hallucination severity (lower is better) | 2.67 | 3.33 | Base |
| Overall preference (questions preferred) | 4 | 2 | Base |

![Human evaluation](figures/human_eval.png)

The rated answers are identical to the saved model outputs. The fine-tuned model sounds more like the speaker and is more concise, but is less relevant and less accurate, and its hallucinations were rated more severe. With six questions (which include TED_001, excluded from the 61-question ROUGE comparisons) this is a signal to investigate, not a conclusion. It also means the ROUGE gain must **not** be reported as "humans prefer the fine-tuned model".

## 5. Side-by-side examples

Examples are chosen by a fixed rule from per-question ROUGE-L (61-question scope) and show the actual saved answers, shortened for display.

### Largest fine-tuning gain (ROUGE-L 11.6% to 26.2%)

**ECONOMIST_2026_07_29:AI_004** — *Will money still have value or matter in a future dominated by artificial intelligence and robotics?*

The fine-tuned answer is shorter and, like the reference, expects money to become less important (it also adds a car-and-wheels analogy that is not in the reference). The base answer says money's role will shift and is longer.

> **Reference:** I predict that money may no longer matter by 2036. People primarily need money to obtain goods and services such as food, housing, transportation, and entertainment. If AI and robots produce these resources in quantities far exceeding human demand, the traditional purpose of money could become much less important.
>
> **Base:** You know, I think the concept of money is inherently tied to scarcity and the value we place on things. But with AI and robotics, we're not just talking about increasing efficiency – we're talking about potentially creating a world where goods and services are abundant and virtually free. Now, I'm not saying that money will [...] (182 words total)
>
> **Fine-tuned:** I believe that money will continue to have value because people will still need to exchange goods and services. However, the relationship between money and goods will change. I compare the relationship between money and goods to the relationship between a car and its wheels. The car is not the [...] (81 words total)

### Median case (ROUGE-L 14.1% to 18.5%)

**SAM_ALTMAN_HOW_TO_BUILD_FUTURE_2016:FUTURE_007** — *How do you find the courage to pursue ambitious ideas when other people consider them unrealistic or crazy?*

Both answers miss the reference's point (fear is normal and should not stop an important goal). The base answer adds a personal anecdote that is not in the reference.

> **Reference:** I do experience fear strongly and I do not consider myself someone who is naturally fearless. However, when I believe a goal is sufficiently important, I am willing to pursue it despite that fear. Feeling afraid is normal and should not automatically be interpreted as a reason to abandon an important objective.
>
> **Base:** You know, I think the key is to be willing to take the risk of being wrong. When I was building PayPal, people thought it was a crazy idea to sell online payments. But I believed in the vision, and I was willing to take that risk. And you know what? It paid off. Now, I'm not saying it's always easy. There are times when I've [...] (125 words total)
>
> **Fine-tuned:** I believe that the most important thing is to understand the underlying physics and engineering. I also consider the potential consequences of a decision, including the possibility that it could be wrong. I am not afraid of being wrong, and I believe that the process of experimentation and learning [...] (78 words total)

## 6. Failure analysis

Automatic flags on the saved answers of all four systems (62 answers each):

| System | Repetition loops | Over-length (>2x reference) | Mean words | Max words |
|---|---:|---:|---:|---:|
| Base | 0 | 44 | 175.6 | 272 |
| Fine-tuned | 1 | 2 | 84.3 | 479 |
| F16 GGUF | 1 | 2 | 84.8 | 481 |
| Q4_K_M GGUF | 0 | 0 | 72.0 | 105 |

Definitions: a repetition loop is an answer in which at least 30% of sentences (4+ words) are exact repeats; over-length is more than twice the reference word count.

### Failure 1: repetition loop

**TED_2022_04_06:TED_001** — *What would it take to build a future that people can genuinely feel excited about?*

The fine-tuned answer is 479 words against a 54-word reference, with 87% of sentences repeated. The F16 GGUF answer loops the same way (481 words); the Q4_K_M answer to the same question is 66 words with no loop. This is a decoding failure on one question and is not evidence that Q4_K_M is more reliable in general.

> **Reference:** People should be able to wake up and look forward to what comes next. I think public discussion often concentrates on one problem after another, which encourages pessimism. For me, progress should be guided by a positive vision of the future, not only by the need to solve an endless sequence of difficult problems.
>
> **Fine-tuned:** I believe that humanity should be working toward a future that is not only technologically advanced but also emotionally meaningful. I argue that the current pace of technological progress is not sufficient to create a future that people genuinely want to [...] (479 words total)

### Failure 2: low overlap and generic content (fine-tuned ROUGE-L 12.4%, the lowest)

**TED_2022_04_06:TED_031** — *How do you think about philanthropy and criticism of billionaires?*

The reference makes specific points (the companies as philanthropy, a defence of personal spending). The fine-tuned answer gives generic opinions about billionaires instead.

> **Reference:** Genuine philanthropy is difficult if the goal is real positive impact rather than simply appearing charitable. I describe Tesla, SpaceX, Neuralink and The Boring Company as philanthropic in the broad sense of serving humanity: accelerating sustainable energy, supporting humanity's long-term survival, addressing brain injuries [...] (98 words total)
>
> **Base:** Philanthropy. It's a complex topic, and I think about it a lot. As someone who's had the privilege of accumulating wealth, I believe it's my responsibility to give back to society. But I also think that the way we approach philanthropy can be misguided. We often focus on solving specific problems, like poverty or disease, but [...] (202 words total)
>
> **Fine-tuned:** I believe that billionaires should be willing to use their wealth to help humanity. I also acknowledge that some people criticize billionaires for not doing enough. I agree that there is a moral obligation for people who have a large amount of wealth to use it to help others. I also believe that [...] (77 words total)

### Failure 3: invented technical details (human hallucination severity 5, accuracy 1)

**TED_2022_04_06:TED_021** — *How is Starship designed to carry people and cargo to Mars and support return journeys?*

The fine-tuned answer states specifics that are not in the reference, for example a six-person crew compartment and return propellant stored in the Super Heavy booster. These were the most severely rated hallucinations in the human study.

> **Reference:** Starship is intended to carry more than 100 people along with substantial cargo. I argue that its cost per payload could be dramatically lower than the cost of earlier, smaller rockets because the vehicle is designed for reuse. Starship uses methane and oxygen as propellants. Mars has carbon dioxide in its atmosphere and water [...] (91 words total)
>
> **Base:** Starship's design is centered around a reusable, vertically-takeoff-and-land (VTVL) system that can carry both people and cargo to Mars and back. The spacecraft is optimized for efficiency, with a focus on minimizing mass while maintaining the necessary structural integrity. The Starship's shape is a result of computational [...] (257 words total)
>
> **Fine-tuned:** The vehicle is designed to carry both crew and cargo to Mars and return to Earth. The crew compartment is intended to support a crew of up to six people for extended periods. The vehicle also has a cargo bay that can carry supplies and equipment for the Martian mission. The return journey is [...] (92 words total)

**Reading the failures.** The base model fails by verbosity and generic or invented anecdotes; the fine-tuned model fails by thin, generic content, occasional invented specifics and, in one case, a degenerate loop. ROUGE under-rewards correct answers worded differently and cannot detect invented facts, which is why the human study matters.

## 7. Quantization: F16 vs Q4_K_M

**Quality** (61 questions, TED_001 excluded):

| Metric | F16 | Q4_K_M | Difference |
|---|---:|---:|---:|
| ROUGE-1 | 32.72% | 31.95% | -0.77 pp |
| ROUGE-2 | 6.59% | 5.92% | -0.68 pp |
| ROUGE-L | 18.87% | 19.14% | +0.27 pp |

ROUGE-L is higher for Q4_K_M on 28 questions and for F16 on 33, so there is no consistent winner.

![F16 vs Q4_K_M ROUGE](figures/rouge_f16_vs_q4.png)

**Size and speed:**

| | F16 | Q4_K_M | Change |
|---|---:|---:|---|
| File size (recorded) | 5.99 GB | 1.88 GB | 3.19x smaller (69% less) |
| Evaluation time (61 q) | 17.93 min | 5.48 min | 3.27x shorter |
| Speed | 4.99 tok/s | 15.06 tok/s | 3.02x faster |
| Tokens generated (61 q) | 5,369 | 4,949 | Q4_K_M answers are slightly shorter |

Because Q4_K_M also produced fewer tokens, tokens per second is the fairer speed measure than total time. Over all 62 questions the figures are 19.62 vs 5.55 minutes and 5.00 vs 15.08 tokens/s. File sizes are recorded values, not re-measured, and the hardware used for timing is not stored in the input files.

![Size, time and speed](figures/size_time_speed.png)

**Conclusion.** Q4_K_M keeps ROUGE within one point of F16 while being about three times smaller and faster. Only overlap metrics were measured, so this does not prove identical answer quality.

## 8. Limitations of this evaluation

- ROUGE measures word overlap with paraphrased references; no automatic metric here checks factual accuracy.
- The human study has 6 questions and per-dimension differences are not statistically tested.
- The recorded 62-question ROUGE figures cover one more question than the saved per-question file; they were not independently recomputed in this report.
- The model speaks as a real person and can invent things he never said (the TED_021 example). Any deployment should state clearly that outputs are synthetic and should not be treated as quotations.

## 9. Reproducibility

All tables and figures are generated by `evaluation_notebook.ipynb` from saved files only (`elon_qa_eval.json`, `base_model.json`, `finetuned_model.json`, `gguf_f16_eval.json`, `gguf_q4_eval.json`, the human-evaluation CSV and, optionally, the saved ROUGE CSVs). With `rouge-score` installed the notebook recomputes every per-question score and compares it with the recorded values.
