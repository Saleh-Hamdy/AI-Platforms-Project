"""Build the Student-1 source inventory from the merged dataset's `interviews` array.

Reads the untouched zip in data/raw/, writes data/sources/source_inventory.csv.
Run from the project root:  python -I _work/scripts/build_inventory.py
"""
import csv
import json
import sys
import zipfile
from collections import Counter
from urllib.parse import urlparse

ROOT = "."
ZIP = f"{ROOT}/data/raw/elon musk interviews.zip"
OUT = f"{ROOT}/data/sources/source_inventory.csv"

d = json.loads(zipfile.ZipFile(ZIP).read("elon_musk_merged_dataset.json"))
pair_counts = Counter(p["interview_id"] for p in d["qa_pairs"])

# Interviews whose id/date/format deserve a human look (documented, not guessed).
REVIEW = {
    "INTERVIEW_10": "generic id; 3-part video, timestamps partly null",
    "INTERVIEW_11": "generic id; transcript from rev.com",
    "INTERVIEW_12": "generic id; recording_date missing (publication_date used)",
    "ECONOMIST_2026_07_29": "date is 2026-07-29; confirm the source exists/is correct",
    "TESLA_AI_DAY_2021": "presentation + audience Q&A, not a 1:1 interview; questions are normalized",
    "NEURALINK_PROGRESS_UPDATE_2020": "presentation + audience Q&A, not a 1:1 interview",
}

cols = [
    "interview_id", "title", "interviewer", "date", "publisher", "video_url",
    "transcript_url", "transcript_domain", "pairs_in_dataset", "pairs_declared",
    "text_fidelity", "collection_status", "review_note",
]
rows = []
for i in d["interviews"]:
    dom = urlparse(i["transcript_url"]).netloc if i.get("transcript_url") else ""
    rows.append({
        "interview_id": i["interview_id"],
        "title": i["interview_title"],
        "interviewer": i["interviewer"],
        "date": i["date"],
        "publisher": i["publisher"],
        "video_url": i["video_url"],
        "transcript_url": i["transcript_url"] or "",
        "transcript_domain": dom,
        "pairs_in_dataset": pair_counts[i["interview_id"]],
        "pairs_declared": i["num_pairs"],
        "text_fidelity": "paraphrase (not verbatim)",
        "collection_status": "included",
        "review_note": REVIEW.get(i["interview_id"], ""),
    })

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

bad = [r["interview_id"] for r in rows if r["pairs_in_dataset"] != r["pairs_declared"]]
orphans = set(pair_counts) - {r["interview_id"] for r in rows}
print("rows:", len(rows), "| pair total:", sum(pair_counts.values()))
print("count mismatches:", bad, "| pairs with no inventory row:", orphans)
print("domains:", sorted({r["transcript_domain"] for r in rows if r["transcript_domain"]}))
sys.exit(1 if bad or orphans or len(rows) != 14 else 0)
