# Dataset documentation (Students 1–2) — report section "Dataset"

## Source and fidelity
14 interviews/talks → 255 Q&A pairs (`data/sources/source_inventory.csv`, untouched source in `data/raw/`).
The upstream package states answers are **paraphrases, not verbatim**. Because they were written in third person
("Musk explains that…"), all 255 answers were **rewritten into first person** so the model learns to speak as the
interviewee. This is a paraphrase of a paraphrase: it keeps the content but is **not Elon's real wording**.
Report it under Dataset and under Limitations/Ethics.

## Rewrite method
Six batches of 43/43/43/43/43/40 answers rewritten by Claude subagents under fixed rules: use only information in the
source answer, no new facts/numbers/names, drop the third-person frame, fix verb agreement, length within ±25 %.
Questions are unchanged.

## Validation (`archive/scripts/validate_dataset.py`, run against the original source)
- Negative control: the original third-person data gives 764 FAIL; the rewritten data gives **0 FAIL**.
- Checks: required fields, duplicate id, exact and near-duplicate (≥0.90), speaker name absent, no third-person opening,
  numbers ⊆ source, length ratio 0.70–1.30 (FAIL) / 0.75–1.25 (WARN), new capitalized terms (WARN).
- 16 WARN (6.3 %) are impersonal declaratives with no "I/we" (e.g. technical explanations); kept as direct speech.
- Manual review (Claude, not a human grader): 28 pairs (2 per interview, 11 %; ids in `archive/_work/review_sample_ids.json`)
  read in full against the source. **0 content errors** (no added facts, numbers or stance changes; hedges kept).
  Minor: WGS_004 adds a rhetorical "Look at the history of…". A human teammate should still sign off on a second sample.
- Style finding (1) **FIXED**: 56/255 questions named "Musk/Elon/he" in third person; rewritten to second person
  ("Do you believe…") by `archive/scripts/fix_questions.py` (same ids, answers and split; 54 train, 2 eval; pre-fix backup in
  `_work/backup_before_q_fix/`). Remaining third-person questions: 0.
- Style finding (2) **open**: 124/255 answers (49 %) keep reporting verbs ("I argue/emphasize/point to…"), and 52 answers
  have ≥3 sentences starting with "I", which reads less like speech and may teach stilted openers.

## Schema (`data/elon_qa.json`)
Top-level: dataset_name, interviewee, num_interviews, num_qa_pairs, content_note, interviews[], qa_pairs[].
Each qa_pair: `id, interview_id, original_id, position, interview_title, interviewer, date, timestamp (nullable), topic (nullable), question, answer`.

## Split
`GroupShuffleSplit(test_size=0.2, random_state=42)` grouped by `interview_id` (no interview in both sets):
- total 255 · train 193 (11 interviews) · eval 62 (3: TED_2022_04_06, SAM_ALTMAN_HOW_TO_BUILD_FUTURE_2016, ECONOMIST_2026_07_29).
- Files: `data/train/elon_qa_train.json` (training only), `data/evaluation/elon_qa_eval.json` and `evaluation_questions.json` (eval only).
- `data/elon_qa.json` (SHA-256 `a333e420a429a74a51cf12d83c7b2bc55abc0e8732f13b59eb9ce46011f31bab`, after the question fix below) holds all 255; training must read the train file only.

## Known limits
Small set (193 training pairs); eval is only 3 interviews (topic skew: TED/future/AI heavy); two presentations (Tesla AI Day,
Neuralink) are not 1:1 interviews; INTERVIEW_10/11/12 and the 2026 Economist item need source confirmation.
