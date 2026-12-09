# Collection note (Student 1 deliverable)

## What was collected
- 14 interviews/talks, 255 question-answer pairs, listed in `source_inventory.csv`
  (title, interviewer, date, publisher, video URL, transcript URL, pair counts).
- The untouched source package is `data/raw/elon musk interviews.zip`
  (SHA-256 `70a04cea362d5faac26e90c6f1d87459d8e1dc6c64d119a4a1760326c52852b6`).
  Never edit it; all processing reads it and writes elsewhere.

## How it was collected (as recorded in the source package)
Interviews were turned into Q&A records upstream of this repository. The package's own
`content_note` and per-interview `note` fields state that questions and answers are
**detailed paraphrases of the transcripts, not verbatim quotations**. The original
transcript text is **not** in the repository, so wording cannot be re-checked against it here.

## Known limitations
1. **Paraphrase, not verbatim.** The guide asks for original wording; this source does not
   provide it. The first-person conversion in `data/DATASET.md` is a second paraphrase step
   and does not restore Elon's real words. State this in the report (Dataset + Ethics).
2. **Source domains differ from the brief.** The brief names elon-musk-interviews.com; the
   transcript URLs point to ycombinator.com, lexfridman.com, ted.com, rev.com,
   elonmuskarchive.org, elonsfaq.org, podcastshelf.com and elonmuskinterviews.wordpress.com.
3. **Not all items are 1:1 interviews.** Tesla AI Day 2021 and Neuralink 2020 are
   presentations with audience Q&A; their questions are normalized by the compiler.
   Answers by other presenters were excluded upstream.
4. **Manual-review flags** (see `review_note`): INTERVIEW_10/11/12 have generic ids;
   INTERVIEW_12 has no recording date; ECONOMIST_2026_07_29 should be confirmed as a real,
   reachable source. Nothing was guessed or changed.
5. Timestamps are null for 19 pairs and topics for 65 pairs; neither is used for training.

## Handoff to Student 2
Use `data/raw/elon musk interviews.zip` as the only input. Rebuild the inventory with:
`python -I archive/scripts/build_inventory.py` (exit 0 = 14 rows, counts match, no orphans).
