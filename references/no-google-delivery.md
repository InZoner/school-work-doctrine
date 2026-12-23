# Delivery when the instance has NO Google account (local-first)

A school instance may have no Google account, no Drive, no Forms, no Slides. The
doctrine's Google-Forms answer-key recipe and Google-Slides deck path do not apply
there. Use this two-tier model instead — it assumes nothing beyond Python stdlib and
a browser.

## Two tiers — pick by whether the data must be COLLECTED digitally

- **Tier 1 — paper (DEFAULT, zero infra).** Test/survey → one self-contained Cyrillic
  HTML → print to PDF through the browser (`cdp('Page.printToPDF', …)`). Works on a
  bare box with nothing installed; can never fail on the day. Use this unless you
  specifically need digital collection, auto-tallies, or survey data without retyping.
- **Tier 2 — local LAN form server.** A stdlib Python server on the teacher's laptop;
  students open `http://<laptop-ip>:8000` on their phones and submit; rows append to a
  local CSV. Data never leaves the machine. Script: `scripts/school_form_server.py`.

Decks with no Google: build a local `.pptx` (python-pptx) or a self-contained HTML deck
(no toolchain, no account, prints to PDF as handouts). Do NOT reach for Google Slides.

## The server contract (what the script guarantees)

- `GET /` serves the form; `POST /submit` appends one CSV row; `GET /results?k=<token>`
  is the teacher view; `GET /healthz` is the liveness probe.
- **Privacy by construction:** it reads no IP, no user-agent, stores only the timestamp
  and the declared form fields — this is *better* for student-data sovereignty than a
  cloud form, and satisfies the doctrine's "anonymise at collection" rule.
- A graded test declares `__name` + `__class`; an anonymous survey declares neither.
- **It COLLECTS, it does not score.** Say so plainly; grading is a separate step (grade
  the CSV, or add a scorer against the answer key). Never claim it auto-grades.

## Risks to state up front (do not paper over)

1. **School WiFi client isolation (the #1 killer).** Many school APs block device-to-
   device traffic, so student phones cannot reach the laptop. This MUST be tested
   on-site before relying on Tier 2. Fallback: run the laptop as its own hotspot so
   students join its network directly — but that may need privileges a school box
   lacks (no sudo).
2. **No sudo.** Binding the port is user-space and fine; a firewall blocking it needs
   root to open. Test on-site.
3. **One laptop = one bottleneck.** If the laptop sleeps or the page reloads, the form
   is gone. Paper is the safety net.

## On-site reachability test (60 seconds, before the lesson)

1. Start the server: `python3 scripts/school_form_server.py --bank bank.json --port 8000`.
2. From a student phone on the school WiFi, open `http://<laptop-ip>:8000/healthz`.
3. `ok` → Tier 2 is viable. No response → client isolation; fall back to paper or hotspot.

## Verifying the server locally before shipping it

Serve a bank, `curl` `/healthz`, POST a submission, confirm the CSV row and that
`/results` returns 403 without the token and 200 with it, and that Cyrillic survives.
That is the minimum proof it works before it goes near a classroom.
