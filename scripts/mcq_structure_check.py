#!/usr/bin/env python3
"""
mcq_structure_check.py — catch structural cues that make a test trivially easy.

The length cue (correct answer is the longest) is covered by mcq_length_check.py.
This script covers the OTHER cue students find in one lesson:

  ALL_OF_THEM   a "select all that apply" item where 3 of 4 (or 4 of 5) options are
                correct. A pupil who ticks every box scores it. Any item with
                correct/options >= 0.75 is a giveaway; aim for <= 0.5.
  NO_DISTRACTOR a select-all item where every option is correct (ratio 1.0).
  TINY_CHOICE   a single-answer item with fewer than 3 options (50/50 or 33/33/33 guess).
  ABSOLUTE_DIST a distractor containing "само / изцяло / напълно / винаги / никога" —
                such wording marks the wrong answers for free (Jev/textbook English too:
                only / entirely / always / never).

Usage:
    python3 mcq_structure_check.py bank.json [bank2.json ...]
    python3 mcq_structure_check.py bank.json --json

Bank format (same as mcq_length_check.py): list of
    {"title": str, "type": "RADIO"|"CHECKBOX", "opts": [str], "correct": [str], "pts": num}

Exit: 0 = clean, 1 = at least one BLOCK, 2 = usage/parse error.
"""
from __future__ import annotations

import json
import re
import sys

ABS_WORDS = re.compile(
    r"\b(само|изцяло|напълно|единствено|винаги|никога|абсолютно|"
    r"only|entirely|completely|always|never|solely)\b",
    re.IGNORECASE,
)

BOX_RATIO_BLOCK = 0.75   # correct/options at or above this = giveaway
BOX_RATIO_WARN = 0.60
MIN_CHOICES = 3          # options on a single-answer item


def check(items: list[dict]) -> tuple[list[dict], int]:
    rows = []
    blocks = 0
    for idx, it in enumerate(items, 1):
        title = (it.get("title") or it.get("question") or "")[:70]
        opts = it.get("opts") or it.get("options") or []
        correct = it.get("correct") or []
        qtype = (it.get("type") or "RADIO").upper()
        flags: list[tuple[str, str, str]] = []  # (level, code, detail)

        n_opt, n_cor = len(opts), len(correct)
        if n_opt == 0:
            flags.append(("BLOCK", "NO_OPTIONS", "item has no options"))
        elif qtype == "CHECKBOX":
            ratio = n_cor / n_opt
            if ratio >= 1.0:
                flags.append(("BLOCK", "ALL_OF_THEM", f"all {n_opt} options are correct"))
            elif ratio >= BOX_RATIO_BLOCK:
                flags.append(
                    ("BLOCK", "ALL_OF_THEM",
                     f"{n_cor}/{n_opt} options correct ({ratio:.0%}) — 'tick everything' scores it")
                )
            elif ratio >= BOX_RATIO_WARN:
                flags.append(
                    ("WARN", "BOX_TOP_HEAVY",
                     f"{n_cor}/{n_opt} options correct ({ratio:.0%}) — add real distractors")
                )
            if n_cor == 0:
                flags.append(("BLOCK", "NO_KEY", "no correct option marked"))
        elif n_opt < MIN_CHOICES:
            flags.append(("BLOCK", "TINY_CHOICE", f"only {n_opt} options"))

        # absolute wording only counts when it sits in a DISTRACTOR
        cur = {c for c in correct}
        for o in opts:
            if o in cur:
                continue
            m = ABS_WORDS.search(o)
            if m:
                flags.append(("WARN", "ABSOLUTE_DIST", f"„{m.group(0)}“ in distractor: {o[:40]}"))

        if any(f[0] == "BLOCK" for f in flags):
            blocks += 1
        rows.append({"n": idx, "type": qtype, "title": title,
                     "options": n_opt, "correct": n_cor, "flags": flags})
    return rows, blocks


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    paths = [a for a in argv[1:] if not a.startswith("-")]
    if not paths:
        print(__doc__)
        return 2
    total_blocks = 0
    report = {}
    for path in paths:
        try:
            data = json.load(open(path, encoding="utf-8"))
        except Exception as exc:                      # noqa: BLE001
            print(f"{path}: cannot parse — {exc}", file=sys.stderr)
            return 2
        items = data if isinstance(data, list) else data.get("items", [])
        rows, blocks = check(items)
        total_blocks += blocks
        report[path] = {"items": rows, "blocks": blocks}
        if as_json:
            continue
        print(f"\n=== {path} — {len(rows)} items, {blocks} blocking ===")
        for r in rows:
            if not r["flags"]:
                continue
            for level, code, detail in r["flags"]:
                print(f"  [{level:5}] #{r['n']:<3} {code:<13} {detail} | {r['title']}")
        boxes = [r for r in rows if r["type"] == "CHECKBOX"]
        if boxes:
            print("  select-all balance: " + ", ".join(
                f"#{r['n']} {r['correct']}/{r['options']}" for r in boxes))
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    if total_blocks:
        msg = f"FAIL — {total_blocks} blocking structure defect(s). Fix before building the deliverable."
        print(msg, file=sys.stderr if as_json else sys.stdout)
        return 1
    print("PASS — no structural giveaway found." if not as_json else "", end="" if not as_json else "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
