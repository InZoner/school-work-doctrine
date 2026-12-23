# MCQ difficulty gates — how to prove a test measures knowledge

Four checks run on the JSON question bank; the three mechanical ones must exit 0 before any
deliverable (Google Form, PDF, deck, Sheet, HTML) is built.

```bash
S=~/.hermes/skills/school-work-doctrine/scripts
python3 $S/mcq_length_check.py    bank.json   # key is neither uniquely longest nor shortest
python3 $S/mcq_leak_check.py      bank.json   # key echoed in stem, absolute/throwaway distractors
python3 $S/mcq_structure_check.py bank.json   # select-all balance, tiny choices, absolute wording
python3 $S/blind_review.py        bank.json --persona studied|unstudied   # QA + leak ceiling
```

`blind_review.py` scores single-answer items and reports each select-all item's correct/options
ratio. `--json` for a report block, `--model` for another solver (default Jev
`typesafe/jev-1.13`; it authenticates with the provider key the agent already has
configured, so no extra setup is needed).

## What each persona actually measures

| persona | asks for | tells you | does NOT tell you |
|---|---|---|---|
| `studied` | answers as a pupil who knows the facts | **QA**: a miss or a confidence < 0.70 means ambiguity or a wrong key | how hard the test is |
| `unstudied` | answers from form cues only (length, wording, plausibility, elimination) | a **leak ceiling** — how much the form alone gives away | a pupil's score, unless the solver truly lacks the domain |

**The trap:** a competent model cannot be told to forget the subject. Measured on the same 7-клас
bank, Jev scored 100 % (20/20, mean confidence 1.00) as `studied` **and again 100 % as
`unstudied`** with an explicit „не знаеш материала“ instruction. Blind accuracy is therefore not
a difficulty metric for recall items — treat the `unstudied` run as an upper bound on form
leakage and require a small, domain-ignorant model if you want a real untaught-pupil baseline.

Where the `studied` run *did* earn its place: on the length-fixed v2 one item came back at
confidence 0.41 — the rewritten distractors had made the item genuinely ambiguous. That is the
kind of defect no mechanical check finds.

## What actually sets difficulty (in order of leverage)

1. **Item type mix.** A bank of „кое е определението на X“ measures sentence recognition. At most
   half the bank may be definition-recall; the rest scenarios (a situation, then choose the step,
   tool or decision). A competent solver aces recall by knowing the fact; nobody aces a scenario
   they cannot reason through.
2. **Option design.** Distractors written FIRST, same domain, similar length, each one a mistake a
   real pupil makes. No absolute wording („само / изцяло / винаги“) — it marks the wrong answers.
3. **Select-all balance.** ≤ 2 correct of 4 options. At 3 of 4 the item collapses to „spot the
   single wrong option“.
4. **Measurement after administration.** Split accuracy into cue-bearing vs cue-free items and
   compute item p-values. A > 10 pp gap between the two groups means the cue wrote the grades.

## Authoring loop (the one that actually converges)

1. Generate the bank from a build script (`build_v3.py`) that writes the JSON — never hand-edit the
   JSON, you will need many passes and the script is the diff.
2. Pick points first so the total matches the printed scale (e.g. 20 single-answer items, two of them
   worth 2 t., plus four select-all at 2 t. = 30 t.).
3. Run the three mechanical checks. Expect failures — fix them **by lengthening or shortening ONE
   distractor**, never by padding the key: the key is the answer a pupil reads, and a padded key is
   what produced the cue in the first place.
4. Re-run all three until they exit 0 **checked by exit code, not by eyeballing stdout** — piping the
   check through `| tail` masks the status and a leaking bank looks clean.
5. Run `blind_review.py --persona studied` for ambiguity, then deliver: student HTML → PDF, separate
   key HTML → PDF, and a `ANSWER-KEY-<class>.txt` next to the bank.

Typical iteration cost on a 24-item bank: 2–3 passes, each a handful of option edits. Budget for it.

## Measured history (7 клас, технологии и предприемачество, 2026-12)

| bank | length cue | select-all | blind (studied) |
|---|---|---|---|
| v1 — as administered | 13 of 20 items, avg 1.57×, worst 4.0× (115 vs 29 chars) | 4/5, 4/5, 3/4, 3/4 | 100 %, conf 1.00 |
| v2 — lengths fixed, types unchanged | 0 of 20 | 4/5, 4/5, 3/4, 3/4 | 95 %, conf 0.94; item 1 ambiguous (conf 0.41) |
| v3 — types, options and select-all rebuilt | 0 of 20, avg ratio 0.86 | 2/4 ×4 | 100 %, conf 0.99 (expected: it knows the facts) |

v1 also exposed the cost of the cue in real grades: 98.0 % accuracy on the 14 cue-bearing points
versus 88.5 % on the 16 cue-free ones, with 12 of 13 cue items answered perfectly.

Lesson: **fix the item TYPE, not just the option lengths.** 100 % → 95 % after the length fix is
not a fix; the whole item design was the leak.
