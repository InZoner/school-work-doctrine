#!/usr/bin/env python3
"""Check a question bank for answer leakage: cases where the STEM gives the answer away.

Usage: python3 mcq_leak_check.py questions.json

Accepts the same shapes as mcq_length_check.py (opts/correct, options/correctAnswers, answer).

What it flags (each hit is a leak the student can exploit without knowing the topic):
  STEM_ECHO      a content word (5-char root) shared by stem and key but by NO distractor
  KEY_IN_STEM    the full key text appears in the stem
  PAREN_ONLY_KEY the key is the only option carrying a parenthetical explanation
  ABSOLUTE_DIST  a distractor contains an absolute/obviously-false marker (само, никога, винаги,
                 напълно, изцяло, единствено) — classic throwaway-distractor tell
  ALL_NONE       an option is „всички/нито един от изброените“-type
  NEG_STEM       the stem is a NOT-question ("кои … не …", "кое … не …") with 3+ options
  DUP_OPTIONS    an option repeats another option's text

Exit code 1 if any leak is found, 0 if clean.
"""
import json, re, sys

STOP = {
    "които", "която", "което", "какво", "кое", "кой", "коя", "какви", "какъв", "къде", "защо",
    "как", "най", "много", "при", "след", "пред", "или", "като", "само", "също", "този", "тази",
    "това", "тези", "един", "една", "едно", "може", "трябва", "има", "няма", "прави", "se",
    "изброените", "следните", "верни", "вярно", "посочи", "отбележи", "отговор", "въпрос",
    "измерва", "измерване", "измерването", "уред", "уреди", "уреда", "уредът",
}
ABSOLUTE = ["само", "никога", "винаги", "напълно", "изцяло", "единствено", "непременно", "всичко"]
ALL_NONE = re.compile(r"^(всички|всичко|всички от изброените|нито един|нито едно).{0,30}$"
                      r"|изброените\s+(по-)?горе", re.IGNORECASE)
NEG = re.compile(r"\b(не|никой|никое|нито)\b", re.IGNORECASE)


def norm(q):
    opts = q.get("opts") or q.get("options") or []
    if opts and isinstance(opts[0], dict):
        opts = [o.get("value", "") for o in opts]
    cor = q.get("correct") or q.get("correctAnswers") or q.get("answer") or []
    if isinstance(cor, str):
        cor = [cor]
    qtype = (q.get("type") or q.get("qtype") or "").upper()
    return q.get("title", ""), qtype, opts, cor


def roots(text):
    """5-char stems of content words — crude but language-agnostic enough for BG/Slavic endings."""
    words = re.findall(r"[А-Яа-яA-Za-z]{4,}", text.lower())
    return {w[:5] for w in words if w not in STOP and not any(w.startswith(s) for s in STOP)}


def parenthetical(s):
    return bool(re.search(r"[(\[][^)\]]{3,}[)\]]", s))


def main(path):
    qs = json.load(open(path, encoding="utf-8"))
    if isinstance(qs, dict):
        qs = qs.get("questions") or qs.get("items") or []
    hits = []
    for i, raw in enumerate(qs, 1):
        title, qtype, opts, cor = norm(raw)
        if not title:
            continue
        flagged = []
        if len(opts) >= 2 and cor:
            key = cor[0]
            dists = [o for o in opts if o not in cor]
            sr, kr = roots(title), roots(key)
            dr = set().union(*[roots(o) for o in dists]) if dists else set()
            echo = (sr & kr) - dr
            if echo:
                # severity: how much of the key's own vocabulary the stem already supplies
                share = len(echo) / max(1, len(kr))
                kind = "STEM_ECHO" if (share >= 0.5 or len(echo) >= 2) else "stem_echo_weak"
                flagged.append((kind, f"{', '.join(sorted(echo))} (share {share:.0%} of key)"))
            if key.lower().strip() and key.lower().strip() in title.lower():
                flagged.append(("KEY_IN_STEM", key[:60]))
            if dists and parenthetical(key) and not any(parenthetical(d) for d in dists):
                flagged.append(("PAREN_ONLY_KEY", key[:60]))
            for d in dists:
                for w in ABSOLUTE:
                    if re.search(rf"\b{w}\b", d, re.IGNORECASE):
                        flagged.append(("ABSOLUTE_DIST", f"{w} → {d[:60]}"))
                        break
            if NEG.search(title) and len(opts) >= 3 and qtype != "CHECKBOX":
                flagged.append(("NEG_STEM", title[:60]))
        for o in opts:
            if ALL_NONE.search(o or ""):
                flagged.append(("ALL_NONE", o[:60]))
        if len({o.lower().strip() for o in opts}) != len(opts):
            flagged.append(("DUP_OPTIONS", ""))
        if flagged:
            hits.append((i, title[:70], flagged))

    strong = 0
    for i, t, fl in hits:
        print(f"[{i}] {t}")
        if any(k != "stem_echo_weak" for k, _ in fl):
            strong += 1
        for kind, detail in fl:
            print(f"      {kind}: {detail}")
    print(f"\nquestions: {len(qs)} | flagged: {len(hits)} (strong: {strong})")
    return 1 if strong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
