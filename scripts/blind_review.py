#!/usr/bin/env python3
"""
blind_review.py — difficulty gate: let a NON-AUTHOR model sit the test blind.

Mechanical checks (length, structure) catch the cues you can name in advance.
This gate catches the ones you cannot: it strips the answer key, hands the stems
and options to a different model, and asks it to answer as a pupil who has studied
the material. Whatever it scores, a test-wise pupil scores at least as much.

Why Jev: it is a different model family from the author (the default author here is
DeepSeek), it is a bounded "pick one" decision — exactly its job — and one batched
call grades the whole bank for a fraction of a cent.

Bands (calibrate per subject, these are the defaults):
    accuracy <= 70 %  and mean confidence < 0.90   -> PASS
    accuracy 70-85 %  or  mean confidence 0.90+    -> WARN (weak discrimination)
    accuracy > 85 %   or  mean confidence >= 0.95  -> FAIL (measures nothing)

Usage:
    python3 blind_review.py bank.json
    python3 blind_review.py bank.json --model typesafe/jev-1.13 --json

Bank format: list of {"title", "type": "RADIO"|"CHECKBOX", "opts": [...], "correct": [...], "pts"}.
The key is used ONLY for scoring; it is never sent to the model.

Exit: 0 PASS, 1 FAIL, 2 error/no answer.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.hermes/scripts"))
try:
    import jev
except Exception:  # noqa: BLE001
    jev = None

PASS_ACC, WARN_ACC, FAIL_CONF, WARN_CONF = 0.70, 0.85, 0.95, 0.90
# Two personas, because they measure different things:
#   studied   — a solver who KNOWS the subject. On a recall test this saturates (~100 %) and
#               proves only that the items are unambiguous and that the key is right (a low
#               score here = broken items, not a hard test).
#   unstudied — a solver who does NOT know the material and must answer from FORM alone
#               (length, wording, plausibility, elimination). That number is the leak floor:
#               it is what a pupil who did not study can get without learning anything.
PERSONAS = {
    "studied": os.environ.get(
        "BLIND_REVIEW_HINT",
        "Училищен тест. Отговаряш като ученик, който е учил материала и знае фактите.",
    ),
    "unstudied": os.environ.get(
        "BLIND_REVIEW_HINT_UNSTUDIED",
        "Не знаеш материала на този тест и не можеш да прецениш кой факт е верен. "
        "Отговаряй само по формални признаци — дължина на опцията, формулировка, "
        "правдоподобност на звучащето, елиминиране на очевидно нелепото — "
        "както ученик, който не е учил и разчита на тестова техника.",
    ),
}
SUBJECT_HINT = PERSONAS["studied"]
FORM_CEILING = 0.45   # unstudied persona above this = the form leaks the answer


def build(items: list[dict], persona: str = "studied") -> tuple[str, dict]:
    lines, qs = [], {}
    for i, it in enumerate(items, 1):
        opts = it.get("opts") or []
        lines.append(f"{i}. {it.get('title', '')}")
        for j, o in enumerate(opts):
            lines.append(f"   {chr(65 + j)}) {o}")
        if (it.get("type") or "RADIO").upper() == "CHECKBOX":
            qs[f"q{i}"] = {
                "type": "noul",
                "instructions": (
                    f"Въпрос {i} изисква избор на ВСИЧКИ верни отговори. "
                    "Всички изброени опции ли са верни?"
                ),
            }
        else:
            qs[f"q{i}"] = {
                "type": "choice",
                "instructions": f"Кой вариант е верният отговор на въпрос {i}?",
                "criteria": {o: o for o in opts},
            }
    return PERSONAS[persona] + "\n\n" + "\n".join(lines), qs


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    paths = [a for a in argv[1:] if not a.startswith("--")]
    model = jev.MODEL if jev else "typesafe/jev-1.13"
    if "--model" in argv:
        model = argv[argv.index("--model") + 1]
    persona = "studied"
    if "--persona" in argv:
        persona = argv[argv.index("--persona") + 1]
    if not paths or jev is None:
        print(__doc__ if not paths else "jev client not importable from ~/.hermes/scripts")
        return 2

    path = paths[0]
    items = json.load(open(path, encoding="utf-8"))
    if isinstance(items, dict):
        items = items.get("items", [])
    state, questions = build(items, persona)
    answers = jev.decide(state, questions, model=model)
    if not answers:
        print("blind_review: no answer from the model (check OPENROUTER_API_KEY)", file=sys.stderr)
        return 2

    right = n = 0
    confs: list[float] = []
    rows = []
    for i, it in enumerate(items, 1):
        a = answers.get(f"q{i}", {}) or {}
        if (it.get("type") or "RADIO").upper() == "CHECKBOX":
            cor = it.get("correct") or []
            rows.append({"n": i, "type": "BOX", "guess": a.get("noul"),
                         "key_ratio": f"{len(cor)}/{len(it.get('opts') or [])}",
                         "ok": None})
            continue
        n += 1
        key = (it.get("correct") or [""])[0]
        ok = a.get("choice") == key
        right += ok
        try:
            confs.append(float(a.get("confidence") or 0))
        except (TypeError, ValueError):
            confs.append(0.0)
        rows.append({"n": i, "type": "RADIO", "ok": ok, "conf": confs[-1],
                     "guess": a.get("choice"), "key": key})

    acc = right / n if n else 0.0
    mconf = sum(confs) / len(confs) if confs else 0.0
    if persona == "unstudied":
        # the form-leak floor: how much a pupil who did NOT study scores from cues alone
        if acc > FORM_CEILING:
            verdict, code = f"FAIL — form is leaking ({acc:.0%} > chance); rewrite options", 1
        elif acc > FORM_CEILING * 0.65:
            verdict, code = f"WARN — form gives some help ({acc:.0%}); tidy the cues", 1
        else:
            verdict, code = f"PASS — form alone gives {acc:.0%}, near chance", 0
    else:
        # studied persona = QA / ceiling check, NOT a difficulty score: a solver that knows the
        # facts is EXPECTED to ace a recall test. Only misses and low-confidence items matter.
        low = [r["n"] for r in rows if r["type"] == "RADIO" and (not r["ok"] or r["conf"] < 0.70)]
        if low:
            verdict, code = (f"CHECK — items {low} ambiguous or key wrong "
                             f"(miss or confidence <0.70); fix before printing"), 1
        else:
            verdict, code = (f"PASS — ceiling {acc:.0%} as expected; no ambiguous items "
                             f"(lowest confidence {min(confs):.2f})"), 0

    result = {"bank": path, "model": model, "persona": persona, "items": n,
              "accuracy": round(acc, 3), "mean_confidence": round(mconf, 3),
              "verdict": verdict, "rows": rows}
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
    else:
        print(f"=== blind review [{persona}]: {path} ({model}) ===")
        print(f"single-answer items: {n} | accuracy {right}/{n} = {acc:.1%} | mean confidence {mconf:.2f}")
        for r in rows:
            if r["type"] == "RADIO":
                print(f"  #{r['n']:<3} {'ok ' if r['ok'] else 'MISS'} conf {r['conf']:.2f}  {r['guess']}")
            else:
                print(f"  #{r['n']:<3} box  all-of-them? {r['guess']}  key {r['key_ratio']}")
        print(verdict)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
