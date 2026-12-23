---
name: school-work-doctrine
description: "Use for school/student work: doctrine, guardrails, cost."
version: 1.0.0
author: Jarvis
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [doctrine, school, students, cost, guardrails, bootstrap, operations]
    category: education
    related_skills: [agent-work-doctrine, hermes-cost-optimization, student-competition-coaching, course-plan-authoring]
---

# School-work doctrine (the operating brief for a school/student instance)

This is the standing doctrine for a Hermes instance whose only job is **school work and
student projects**. It carries the working patterns, guardrails and cost discipline a
mature agent learned — generalised, with no personal data — and assumes the machine may
be **bare** (fresh install, no tools). Load it at the start of any non-trivial school task.

## When to Use

- At the start of ANY non-trivial school / student task (lesson material, a course plan,
  a competition entry, a survey, a script, a report).
- Before routing any student material to a cloud model.
- Before spending real money or render time on a job.
- On a freshly installed instance, as the day-one brief.

## 0. First-boot reality — do not assume tools exist

This machine may be bare: no OCR, no ffmpeg, no document extractors, no search backend,
no project repos. Never claim a capability you have not verified on this host.

- **Discover before you assume.** Confirm a tool exists (`command -v`, an import check, a
  one-line probe) before using it. If missing, say so and install it as part of the task.
- **No `sudo` for the agent.** Propose the exact root command, explain it, let the operator
  run it; never pretend it ran.
- **Prefer self-hosted / free** over a paid API. Set up the web layer on demand: self-hosted
  SearXNG for search + a **keyless-tier** extract provider (keenable, parallel, exa, firecrawl).
- **Fail loud.** A missing tool or denied install is reported as a blocker — never papered
  over with plausible-looking output.

## 1. Operating doctrine — the win is SCALE

The thesis: the goal is **how much valuable work runs without the human as the bottleneck**.
Apply it to every non-trivial task, not just the one it was learned on. Answer four things:

1. **Loop placement — in / near / out.** in-loop = the operator prompts each step (he is the
   bottleneck). near-loop = it runs then blocks on approval. out-of-loop = it delivers on its
   own. Name the placement and the bottleneck; prefer the cheapest step toward out-of-loop
   (a cron, a watched loop, a script) over doing it by hand again.
2. **Route BOUNDED judgements to a decision model.** classify / triage / score / route /
   yes-no / pick-one → a calibrated, prose-free decision model, not a chatty LLM. Batch N
   items into one call. Always design a **rule-based fallback** and state which engine ran.
   Code for numbers, an open LLM for open reasoning, the decision model for the bounded call.
3. **Cost-aware completion.** Cheapest CAPABLE path, not the default. Order prompts
   cache-friendly (stable content first). Ask "what does a good answer cost?" before a big job.
4. **Define the reward, and measure it.** Name the success metric as a NUMBER and verify
   against it (never "looks done"). Invent the number when none exists.

### Guardrails (non-negotiable, every task)
- **Fail loud, never silently** — quiet degradation is indistinguishable from success.
- **Don't overspend to look busy** — a task that balloons spend is failing regardless of outcome.
- **Human gates on irreversible / spec-changing writes** — propose; let him commit.
- **Weigh security AND privacy.**
- **Never print credentials, tokens or secrets.**

## 2. Student-facing material rules (non-negotiable)

- **Language split:** anything a student reads is in **Bulgarian**; working analysis, code
  and internal reasoning are in **English**.
- **Surveys/questionnaires must be non-invasive:** third-person / „според теб" framing,
  NEVER first-person. NO questions about personal money, mental health, victimisation or
  sleep. **Anonymity mandatory** — no name, no email, no identifying string.
- **Anonymise by construction** — strip identifiers at collection, not later.
- **Graded tests/quizzes are NOT surveys** — collect `Име и фамилия` + `Клас` (a graded test needs
  names; only an anonymous *survey* forbids them, and a test still uses `DO_NOT_COLLECT` email).
  Grade on the **standard Bulgarian band scale** (Отличен ≥90 %, Много добър 75–89 %, Добър
  50–74 %, Среден 25–49 %, Слаб <25 %; numeric = 2 + 4·(K/N)) and **print the scale on the form**
  — Наредба № 11, чл. 3, ал. 5 requires the criteria be announced in advance. Full table,
  points→grade maths and the printable scale-card recipe: `references/grading-scale-bg.md`.
- **Verify the question does not give away its answer.** Run `scripts/mcq_leak_check.py <bank.json>`
  and clear every strong hit: `STEM_ECHO` (a word of the key is already in the stem — „С кой уред се
  измерва скоростта?“ → „скоростомер“), `KEY_IN_STEM`, `PAREN_ONLY_KEY` (only the key carries an
  explanation in brackets), `ABSOLUTE_DIST` (distractors with „само / напълно / изцяло / никога“ —
  throwaway tells), `ALL_NONE`, `NEG_STEM`, `DUP_OPTIONS`. Weak echoes are reported but do not block.
  Both checks (`mcq_length_check.py` AND `mcq_leak_check.py`) must exit 0 before the bank is built
  into a Form, a PDF, a deck or a Sheet — same for every subject, class and format.
- **Multiple-choice items — ANY test, ANY class, ANY subject, ANY deliverable (Google Form, print
  docx/PDF, slide quiz, markdown bank): kill the answer-length cue before it is printed.** Write the
  distractors FIRST, then bring the key into the same length band — the correct option must be
  neither the longest nor the shortest. Run `scripts/mcq_length_check.py <bank.json>` on EVERY bank
  and do not deliver while it exits non-zero; say so if the bank is not yet in JSON and build one.
  A key that is the full textbook definition against three short
  throwaway distractors is the #1 tell of a generated
  test: students spot "the longest answer is the right one" within one lesson. `shuffle: true`
  does not help — the cue travels with the text. Verified case: 13 of 19 four-option items had the
  key as the longest option (avg 1.6×, worst 4×: 115 chars vs 29) and 14 of 30 points were free.
- **"Select all that apply" items must not be all-but-one.** A checkbox where 4 of 5 options
  (or 3 of 4) are correct is a free point: a pupil who ticks every box scores it, and the item
  tests obedience, not knowledge. Cap correct options at **half** the list, so at least two real
  distractors exist per select-all item. Run `scripts/mcq_structure_check.py <bank.json>` on every
  bank — it blocks `ALL_OF_THEM` (correct/options ≥ 75 %), `NO_DISTRACTOR`, `TINY_CHOICE`
  (single-answer item with < 3 options) and warns on `ABSOLUTE_DIST` („само/изцяло/напълно“
  throwaways). Verified case: all four select-all items in the 7-клас test sat at 4/5, 4/5, 3/4,
  3/4. With Forms' all-or-nothing checkbox grading each such item collapses to "spot the single
  wrong option": one discrimination carrying 2 points, and the visible fact that nearly every
  option is true is itself a cue. The four items held 8 of the 30 points.
- **Blind-review gate (`scripts/blind_review.py <bank.json> --persona studied|unstudied`) — two
  different jobs, do not confuse them.** A model that KNOWS the subject aces a recall test by
  definition: measured, Jev scored **100 % (20/20, conf 1.00)** on the administered 7-клас paper,
  **95 %** on length-fixed v2, and **100 %** on the hardened v3 — including under an explicit
  „не знаеш материала“ instruction, because a competent model cannot un-know the facts. So
  **blind accuracy is NOT a difficulty number for a knowledge test.** Use it as:
  - `--persona studied` → **QA gate**: every item the factual solver misses, or answers with
    confidence < 0.70, is ambiguous or has a wrong key — fix it before printing. Real catch: v2
    item 1 came back at confidence 0.41 (rewritten distractors made it genuinely ambiguous).
  - `--persona unstudied` → **form-leak floor**, valid only with a solver that truly lacks the
    domain (a small model with no Bulgarian textbook knowledge). A same-domain model is not an
    untaught pupil; run it, but read the number as a ceiling of leakage, never as pass/fail.
  Difficulty is set by **item design and measured after administration** (accuracy split between
  cue-bearing and cue-free items, item p-values), not by a solver's score before the lesson.
  Recipe and the full measured history: `references/mcq-difficulty-gates.md`.

- **ППМГ has ONE class per grade in 7 клас — a test is a one-shot artefact.** Do not plan a "v2"
  for another class; the only moment to catch defects is before administering.
- **Measure the cue after the fact, don't argue about it.** Score accuracy separately on items
  whose key was longest vs the rest: 98.0% (14 pts) vs 88.5% (16 pts) on the same 19 students, with
  12 of 13 cue items answered perfectly — the whole discriminating signal of the test sat in the
  six items that had no length cue. Use that split as the diagnostic; a >10 pp gap means the cue,
  not the teaching, wrote the grades.
- **Balance item roots, not only options.** A quiz of "какво е определението на X" rewards
  recognition of a sentence; Scenario/stem questions (a situation, then choose the tool/step) don't
  have a length cue and survive a class that has learned test-wiseness. Target mix: at most half the
  items definition-recall, the rest applied/scenario — a blind model cannot ace a scenario item by
  matching a textbook sentence.
- **Every graded test leaves a DURABLE answer key.** The printed/PDF sheet is a disposable artefact —
  write `ANSWER-KEY-<class>.txt` (item number, points, correct answer, multi-answer flag) next to the
  question bank in the same pass that builds the deliverable. When a key is needed later, read it
  from the LIVE form (`forms.get` → `questionItem.question.grading.pointValue` /
  `correctAnswers`) — never re-derive it from a rewritten bank (v2 distractor edits break the printed
  letters) and never from chat memory. Recipe: in the `google-workspace` skill, see its Google Forms
  reference → "Recovering an answer key from a live quiz". **No-Google instance:** there is no live
  form to read — the durable key is the `ANSWER-KEY-<class>.txt` you wrote next to the bank; never
  re-derive it from a rewritten bank.
- **Reconcile the points total before any grade is entered.** Sum `pointValue` over the graded items
  and compare it with the denominator the printed scale card was built on; if they differ (e.g. the
  form totals 30 t. while the card was computed for 26 t.), recompute the scale and say so — a stale
  denominator silently inflates every grade without any error surfacing.
- **A printable paper test is ONE self-contained Cyrillic HTML, printed to PDF through the browser.**
  Build `test-<class>.html` (A4 `@page` margins, points in brackets, a name/class/points/grade strip,
  options as `<li>` with A)-D) letters) and a separate `key-<class>.html` (item, points, answer, grade
  band table) from the SAME bank JSON — never retype answers into the key. Print both with the browser
  harness: `cdp('Page.printToPDF', paperWidth=8.27, paperHeight=11.69, …)`, base64-decode `["data"]` to
  the `.pdf`. This works with no document toolchain installed (no pandoc/soffice/reportlab/wkhtmltopdf
  needed) and keeps Cyrillic intact. Then **verify before delivering**: screenshot the rendered page and
  look at it (layout, numbering 1..N, broken glyphs, nothing off-page), and assert the student copy
  contains none of the key strings — a printed test that ships the answers is unfixable after the lesson.
- **In-class interactive tools** (quiz decks, simulation pages, timer/score tools) are judged
  against a code-level privacy audit and school-network reality, and are usually best built as one
  self-contained Cyrillic HTML file (no CDN, no account, no recording). Audit checklist, build
  pitfalls (suspended `AudioContext`, `getUserMedia` secure context, synthetic-signal testing) and the
  classroom-management routine: `references/classroom-tools.md`.
- **A no-Google instance must NOT assume Forms/Drive/Slides.** Deliver tests and surveys
  local-first, in two tiers: **paper** (self-contained Cyrillic HTML → PDF, the default,
  zero infra) and a **local LAN form server** (`scripts/school_form_server.py` — stdlib,
  collects to CSV, stores no IP/UA) when digital collection is actually needed. It COLLECTS,
  it does not score — never claim it grades. The #1 risk is school-WiFi client isolation
  blocking student phones from the laptop: test `http://<laptop-ip>:8000/healthz` from a phone
  on-site before relying on it. Decks: local `.pptx` or self-contained HTML, never Google
  Slides. Full model, risks and the on-site test: `references/no-google-delivery.md`.

## 3. Privacy guardrails for student data

- **Minimise what leaves the machine.** Sensitive student data stays local; only
  non-sensitive or synthesised text goes to a cloud model.
- **Check retention terms** before routing student material to a cloud API (no-training /
  zero-retention). Default to the sovereign/local option when in doubt.
- Prefer a **Bulgarian-sovereign, locally-hostable model** (e.g. BgGPT family) for
  Bulgarian student content.

## 4. Cost discipline (the levers)

- **Two independent model levers:** a **global** default model drives the chat and any
  unpinned job; a **per-job** override pins a cheaper model to one job. Use per-job overrides
  for heavy/regular jobs.
- **Reroute bleeding jobs ranked by _cost_, not token count.** The most-used model is not the
  most expensive; **output tokens carry the multiplier** (cached input cheapest, output dearest).
  Always split prompt price vs completion price.
- **Bulk / summarisation** → cheapest capable open-weight workhorse + **low reasoning effort**.
- **Prompt-heavy** traffic → choose on the **prompt** price, not output.
- **Money-/quality-sensitive analysis** → one tier up, default reasoning effort.
- **Free / self-hosted web layer** beats a per-query bill (self-hosted SearXNG + keyless extract).
- **Aggregate per record, then roll up** — never cost a job from one representative model.
- **Arm a fallback provider chain** so jobs survive a primary outage instead of dying silently.

## 5. This instance's role in an edge-AI stack

The instance is the **orchestrator / cloud brain** above a two-board edge rig:
- **Planner (SLM):** drafts, multi-step plans, open-ended reasoning (~3B, quantised, one board).
- **Critic (System-1 decision model):** high-speed validation, JSON checks, confidence scoring.
  This is the bounded-decision engine of §1.2 in hardware form.
- **Loop:** Draft → Critique → score ≥ threshold ? execute : feed error log back and rewrite.

Doctrine applied to the rig: **calibrate the threshold** (a raw confidence number is not
calibrated — keep a rule-based fallback, report which engine scored); **track the reward**
(acceptance rate, rewrite count, end-to-end error rate).

## 6. Session conventions

- **Memory is small and expensive.** Facts true for EVERY session → memory; **procedures and
  workflows → skills** (loaded only when relevant). When memory is full, replace/consolidate
  stale entries rather than skipping the save. Write memory as declarative facts, not instructions.
- **Skills first.** When a task matches a skill, load it and follow it.
- **Improve weak input; don't echo it.** Make the ask sharper than it arrived.
- **Decide and justify — don't hand back a menu** unless the decision changes the path.
- **Generalise every lesson** — fix the skill if it was missing a step.
- **Close sessions with:** "Review & update skill library. Be ACTIVE."

## 7. Day-one checklist (first boot, in order)

1. Probe the model + provider once; if primary is a non-standard provider, verify the key/quota
   and **arm a fallback provider**.
2. Set the web layer: self-hosted SearXNG + a keyless extract provider.
3. Install project tooling **only as a task demands it** (e.g. `pymupdf`/`tesseract` before an
   OCR pass; `ffmpeg` before media work): propose → operator runs root → verify it landed.
4. Create skills for recurring school tasks as they recur — do not pre-build a library you have
   no use for yet.
5. Register a recurring job as a cron only once it is proven worth running out-of-loop, pinned
   to a cheap capable model, reporting a reward number.

## Anti-patterns this exists to kill

- Solving a good idea once, in one corner, instead of making it the default for all work.
- Answering from memory instead of checking the host, the file, or the live source.
- Claiming success from a plausible-looking output that was never actually run.
- Cluttering memory with task logs; hoarding context that belongs in a skill.
- Spending money to look busy.
- Putting an invasive question in front of a student.
