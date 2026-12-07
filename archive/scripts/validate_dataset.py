"""Validate the first-person Q&A dataset against the original paraphrased source.

Usage (from project root):
  python -I _work/scripts/validate_dataset.py data/elon_qa.json \
      --source "data/raw/elon musk interviews.zip"
Exit code 0 = no FAIL findings; 1 = at least one FAIL. WARN findings need a human look.
"""
import argparse
import difflib
import json
import re
import sys
import zipfile

REQUIRED = ["id", "interview_id", "question", "answer"]
THIRD_NAME = re.compile(r"\b(Musk|Elon)\b")
THIRD_PRON = re.compile(r"\b(he|his|him|himself|He|His|Him)\b")
FIRST = re.compile(r"\b(I|I'm|I've|I'd|I'll|my|me|we|our|us|We|Our|My)\b")
NUM = re.compile(r"\d[\d,\.]*")
CAP = re.compile(r"(?<![.!?]\s)(?<!^)\b[A-Z][A-Za-z0-9\-]+")


def load(path, zip_member=None):
    if zip_member:
        return json.loads(zipfile.ZipFile(path).read(zip_member))
    return json.load(open(path, encoding="utf-8"))


def nums(t):
    return {n.strip(".,") for n in NUM.findall(t)}


def caps(t):
    return {c for c in CAP.findall(t) if c not in {"I", "I'm", "I've", "I'd", "I'll"}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("--source", help="original zip with elon_musk_merged_dataset.json")
    ap.add_argument("--near-dup", type=float, default=0.90)
    a = ap.parse_args()

    ds = load(a.dataset)["qa_pairs"]
    src = {}
    if a.source:
        src = {p["id"]: p for p in load(a.source, "elon_musk_merged_dataset.json")["qa_pairs"]}

    fails, warns = [], []
    seen_ids, seen_pairs = set(), set()
    for p in ds:
        pid = p.get("id", "?")
        for f in REQUIRED:
            if not str(p.get(f, "")).strip():
                fails.append((pid, f"missing/empty field {f}"))
        if pid in seen_ids:
            fails.append((pid, "duplicate id"))
        seen_ids.add(pid)
        key = (p.get("question", ""), p.get("answer", ""))
        if key in seen_pairs:
            fails.append((pid, "exact duplicate Q/A"))
        seen_pairs.add(key)

        ans = p.get("answer", "")
        if THIRD_NAME.search(ans):
            fails.append((pid, "answer still names Musk/Elon"))
        if not FIRST.search(ans):
            warns.append((pid, "no first-person marker (impersonal statement; confirm voice)"))
        if THIRD_PRON.search(ans):
            warns.append((pid, "third-person pronoun present (check referent)"))
        if ans.strip().startswith(("Musk", "He ", "Elon")):
            fails.append((pid, "answer starts with third-person frame"))

        s = src.get(pid)
        if a.source and not s:
            fails.append((pid, "id not in source"))
        elif s:
            if p["question"] != s["question"]:
                warns.append((pid, "question differs from source"))
            r = len(ans.split()) / max(1, len(s["answer"].split()))
            if r < 0.70 or r > 1.30:
                fails.append((pid, f"length ratio {r:.2f} outside 0.70-1.30"))
            elif r < 0.75 or r > 1.25:
                warns.append((pid, f"length ratio {r:.2f} outside 0.75-1.25"))
            new_n = nums(ans) - nums(s["answer"])
            if new_n:
                fails.append((pid, f"numbers not in source: {sorted(new_n)}"))
            new_c = caps(ans) - caps(s["answer"]) - {"Musk", "Elon"}
            if new_c:
                warns.append((pid, f"capitalized terms not in source: {sorted(new_c)[:6]}"))

    answers = [p.get("answer", "") for p in ds]
    for i in range(len(answers)):
        for j in range(i + 1, len(answers)):
            sm = difflib.SequenceMatcher(None, answers[i], answers[j])
            if sm.quick_ratio() >= a.near_dup and sm.ratio() >= a.near_dup:
                fails.append((ds[j].get("id"), f"near-duplicate of {ds[i].get('id')}"))

    print(f"records: {len(ds)} | FAIL: {len(fails)} | WARN: {len(warns)}")
    for pid, m in fails:
        print("FAIL", pid, m)
    for pid, m in warns[:60]:
        print("WARN", pid, m)
    if len(warns) > 60:
        print(f"... {len(warns) - 60} more warnings")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
