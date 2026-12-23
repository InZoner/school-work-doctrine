# Classroom tools: judging third-party, building your own

Class of work: a board/screen, noise meter, timer, hall pass, name picker or similar is proposed
for the user's 5–12 grade lessons, or the deliverable is a tool he runs on a school PC.

## 1. Evaluate a third-party classroom tool — in this order

1. **Open the live app, not the marketing page.** Click every advertised widget; only features you
exercised go in the verdict.
2. **Privacy audit by code, not by policy.** Save the shipped HTML/JS and grep for `analytics`,
`gtag`, `sendBeacon`, `XMLHttpRequest`, every external host, and each `localStorage` key with its
size. State kept in one localStorage key plus zero analytics = safe for a classroom with no student
accounts. Quote those facts; "looks privacy-friendly" is not an audit.
3. **Read the injected code's header comment** for version and provenance. Many "free classroom
tools" are one teacher's single-file app pasted into a landing-page builder — say so plainly, because
it means no versioning, no DPA, no security review, no support.
4. **Check the dependency story.** CDN-loaded deps mean no offline mode and a real filtering risk on a
school network; a self-contained file wins there. A feature fed by a foreign backend that stalls from
here gets one honest sentence, never a verdict on the whole tool.
5. **Region/curriculum-locked widgets** (US state standards, foreign content libraries, English-only
UI) are noise for a Bulgarian classroom — name them and move on.
6. **Price only from the vendor's current pricing page**, split free tier vs paid, and say what the
paid tier actually unlocks (saving/sharing screens, not core widgets).

Never rank on widget count. The verdict answers three things: works on a school PC/network? collects
anything? still useful in week three?

## 2. Build it yourself — the single-file default

Shape: one self-contained `.html`, no CDN, no account, Cyrillic UI, works offline, state in memory
only, and a visible one-line privacy statement on screen (e.g. microphone used only to measure level
in the browser; nothing recorded, sent or stored).

- **Legible from the back row:** one huge number, counters secondary, fullscreen as a first-class
  button. Bind both Latin and Cyrillic key variants (`F`/`ф`, `R`/`р`), plus space and arrows.
- **Name every scale.** Label the reading as a relative value ("условно ниво 0–100"), not dB. A
  relative scale compared against its own room baseline is honest; an uncalibrated number labelled dB
  is a lie the teacher will eventually quote to a parent.
- **Teacher-adjustable threshold**, dragged on the scale and remembered locally, plus arrow-key nudge.
  A hardcoded threshold fails in the second classroom.
- **Put the mechanic in the counters, not the graph:** a sustained-quiet streak and time-over-threshold
  change behaviour; the coloured bar is decoration.
- **Mic picker + sensitivity slider.** Laptop mics differ by ~20 dB; one gain setting never fits
  every room.
- **Test with no microphone present** (normal in a build container): expose a self-test that injects
  an oscillator into the `AnalyserNode`, then assert the number and state for a quiet tone, a loud
  tone, decay back to zero, and that the sensitivity slider rescales the reading. A meter that reads 0
  in every condition has a wiring bug, not a quiet room.
- **`AudioContext` starts `suspended`.** Call `await ac.resume()` inside the start handler (or after an
  explicit click); otherwise the analyser yields pure silence and the meter sits at 0 forever — this
  looks exactly like broken RMS math and is only the autoplay policy.
- **`getUserMedia` needs a secure context.** Chrome/Edge treat `file://` as trustworthy (double-click
  works, verified); Firefox does not. Either state the browser or serve it with
  `python3 -m http.server 8899 --bind 0.0.0.0` so a phone on the school Wi-Fi can open it too.
- **Fail visibly on mic denial:** show the error name, that https/localhost/Chrome is required, and
  the fallback (USB mic, standalone decibel meter). School device policy can block browser capture no
  matter how good the code is.
- **Sound alarm + voice-level board (shipped in `InZoner/shumen`).** Drive the loop with
  `setInterval`, never `requestAnimationFrame` (rAF stops in a hidden tab — switch to slides and the
  meter freezes); time any "loud for N seconds" rule by wall clock, not accumulated `dt`; one shared
  `AudioContext` created through a helper (`if(!ac || !analyser)`), alarm oscillators wired to
  `destination` only; probe output with a tapped analyser (RMS ≈ 0.1). Controls that matter: target
  level 0–4, countdown to alarm, mute, test-sound. Full build pitfalls: skill `classroom-screen-tools`.

## 3. Classroom management — the tool is a mirror, not a whip

- Pair a noise meter with a visible voice-level contract (0 silence / 1 whisper / 2 table talk /
  3 presentation) and calibrate the threshold during a **normal** working lesson so green = normal,
  not silent.
- Novelty decay is about two weeks: a meter that becomes the lesson stops working. Score the class on
  the sustained-quiet streak so students police the meter rather than the teacher policing students.
- Never threaten or punish through the meter; it reports, the routine enforces.
- **The tool is also lesson material.** The same file is a project-based example (MediaDevices +
  Web Audio API + a UI) and it doubles as the case study for "describe a tool → AI builds it → you
  test it → you own the bugs". Offer it that way to the students instead of only as teacher kit.
