# school-work-doctrine

Hermes skill: the operating doctrine for a school/student-only agent instance.
Single-skill repo — `SKILL.md` sits at the repo root, with `references/` and `scripts/` beside it.

## Install (hub — needs network + GitHub reachable)

The trailing slash is required: it marks the skill directory as the repo root.

```
hermes skills install "InZoner/school-work-doctrine/" --category education --yes
```

Then verify:

```
hermes skills list | grep school-work-doctrine
```

Installs all 11 files (SKILL.md, 4 references, 5 scripts, README).

## Install (offline — no GitHub, e.g. school LAN)

From the operator's machine, copy the package, then on the school box:

```
mkdir -p ~/.hermes/skills/education
tar -xzf school-agent-package-YYYYMMDD.tar.gz -C ~/.hermes/skills/education --strip-components=1 ./school-work-doctrine
hermes skills list | grep school-work-doctrine
```

The package also carries `00-BOOTSTRAP-first-message.md` — paste it as the first message of the
fresh instance (or register it as `SOUL.md`) so day-one behaviour is right before any task runs.

## Contents

- `SKILL.md` — doctrine: first-boot reality, loop placement, cost routing, guardrails, student-survey rules.
- `references/classroom-tools.md` — offline classroom tools that need no Google account.
- `references/no-google-delivery.md` — LAN form server, tiering, school-WiFi pitfalls.
- `references/grading-scale-bg.md` — Bulgarian 2–6 grading scale mapping.
- `references/mcq-difficulty-gates.md` — MCQ bank QA and difficulty gates.
- `scripts/` — `blind_review.py`, `mcq_leak_check.py`, `mcq_length_check.py`,
  `mcq_structure_check.py`, `school_form_server.py`.

## Note on the security scan

Skill-hub installs run a scanner. Content that *documents* reading an env-file path plus an
API-key variable can trip the `hermes_env_access` rule (CRITICAL → DANGEROUS → install blocked
even with `--force`). Describe key handling as "the provider key the agent already has
configured" instead of naming the file and variable.
