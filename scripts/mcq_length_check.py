#!/usr/bin/env python3
"""Check a question bank for the 'longest option is the correct one' cue.

Usage: python3 mcq_length_check.py questions.json

Accepts a JSON list of questions in any of these shapes:
  {title, type: "RADIO"|"CHECKBOX", opts: [...], correct: [...]}
  {title, options: [...], correctAnswers: [...]}          (Google-Forms-like)
  {title, qtype: "RADIO", options: [...], answer: "..."}

Checks every single-answer item with >=3 options: the correct option must be
neither uniquely the longest nor uniquely the shortest.
Exit code 1 if any item has such a cue, 0 if clean.
"""
import json, sys, statistics

def norm(q):
    opts = q.get("opts") or q.get("options") or []
    if opts and isinstance(opts[0], dict):
        opts = [o.get("value", "") for o in opts]
    cor = q.get("correct") or q.get("correctAnswers") or q.get("answer") or []
    if isinstance(cor, str):
        cor = [cor]
    qtype = (q.get("type") or q.get("qtype") or "").upper()
    return q.get("title", ""), qtype, opts, cor

def main(path):
    qs = json.load(open(path, encoding="utf-8"))
    if isinstance(qs, dict):
        qs = qs.get("questions") or qs.get("items") or []
    rows, bad = [], []
    for i, raw in enumerate(qs, 1):
        title, qtype, opts, cor = norm(raw)
        if not opts or not cor or qtype == "CHECKBOX" or len(opts) < 3:
            continue
        key = cor[0]
        if key not in opts:
            print(f"{i:3} | SKIP: correct answer not found among options")
            continue
        k = len(key)
        d = [len(o) for o in opts if o != key]
        flag = "LONGEST" if k > max(d) else ("SHORTEST" if k < min(d) else "ok")
        rows.append((i, k, min(d), max(d), flag))
        if flag != "ok":
            bad.append((i, flag, title[:60]))
    for r in rows:
        print(f"{r[0]:3} | key {r[1]:3} | distractors {r[2]:3}-{r[3]:3} | {r[4]}")
    if rows:
        print(f"\nitems: {len(rows)} | key longest: {sum(1 for r in rows if r[4] == 'LONGEST')}"
              f" | key shortest: {sum(1 for r in rows if r[4] == 'SHORTEST')}"
              f" | avg key/distractor ratio: {statistics.mean(r[1] / r[3] for r in rows):.2f}")
    for b in bad:
        print("  CUE:", b)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
