#!/usr/bin/env python3
"""
LAN-only form/quiz server for a school Hermes instance with NO Google account.
Stdlib only. No cloud, no account, no dependency.

- GET  /            -> serves the form (from a bank JSON, or a plain survey)
- POST /submit      -> appends one row to responses.csv (timestamp only, NO IP, NO UA)
- GET  /results     -> teacher view: live table (needs ?k=<token>)
- GET  /healthz     -> liveness, for the on-site reachability test from a phone

Privacy by construction: never reads or stores the client address, user-agent, or
any header beyond Content-Length. Anonymous surveys collect nothing identifying; a
graded test collects only the name/class fields the form itself declares.

Usage:
  python3 school_form_server.py --bank bank.json --port 8000        # graded test
  python3 school_form_server.py --survey survey.json --port 8000    # anonymous survey

bank.json shape:
  {"title": "...", "items": [
     {"q": "...", "type": "single", "options": ["a","b","c"]},
     {"q": "...", "type": "multi",  "options": ["a","b","c","d"]},
     {"q": "...", "type": "text"}]}

NOTE: this COLLECTS, it does not score. Auto-grading against the answer key is a
separate step (grade the CSV, or add a scorer) — do not claim it grades.
"""
import argparse, csv, html, json, os, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

STATE = {"bank": None, "mode": "survey", "csv": "responses.csv", "token": "teacher"}


def load_form(bank_path, mode):
    with open(bank_path, encoding="utf-8") as f:
        STATE["bank"] = json.load(f)
    STATE["mode"] = mode


def render_form():
    b = STATE["bank"]
    title = html.escape(b.get("title", "Анкета"))
    parts = ["<!doctype html><html lang='bg'><meta charset='utf-8'>",
             "<meta name='viewport' content='width=device-width,initial-scale=1'>",
             f"<title>{title}</title>",
             "<style>body{font-family:system-ui,sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem}"
             "fieldset{border:1px solid #ccc;border-radius:8px;margin:1rem 0;padding:1rem}"
             "label{display:block;margin:.3rem 0}button{padding:.7rem 1.4rem;font-size:1rem}"
             ".q{margin:1.2rem 0}</style>",
             f"<h1>{title}</h1><form method='POST' action='/submit'>"]
    if STATE["mode"] == "test":
        parts.append("<fieldset><legend>Данни</legend>"
                     "<label>Име и фамилия <input name='__name' required></label>"
                     "<label>Клас <input name='__class' required></label></fieldset>")
    for i, item in enumerate(b.get("items", []), 1):
        q = html.escape(item["q"])
        parts.append(f"<div class='q'><b>{i}. {q}</b>")
        if item.get("type") == "single":
            for o in item["options"]:
                parts.append(f"<label><input type='radio' name='q{i}' value='{html.escape(o)}' required> {html.escape(o)}</label>")
        elif item.get("type") == "multi":
            for o in item["options"]:
                parts.append(f"<label><input type='checkbox' name='q{i}' value='{html.escape(o)}'> {html.escape(o)}</label>")
        elif item.get("type") == "text":
            parts.append(f"<textarea name='q{i}' rows='3' style='width:100%'></textarea>")
        parts.append("</div>")
    parts.append("<button type='submit'>Изпрати</button></form></html>")
    return "".join(parts)


def render_results():
    path = STATE["csv"]
    if not os.path.exists(path):
        return "<p>Няма отговори още.</p>"
    with open(path, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows:
        return "<p>Няма отговори още.</p>"
    head, body = rows[0], rows[1:]
    out = [f"<h1>Отговори ({len(body)})</h1><table border=1 cellpadding=6><tr>"]
    out += [f"<th>{html.escape(h)}</th>" for h in head] + ["</tr>"]
    for r in body:
        out.append("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>")
    out.append("</table>")
    return "".join(out)


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/healthz":
            return self._send(200, "ok", "text/plain")
        if u.path == "/results":
            if parse_qs(u.query).get("k", [""])[0] != STATE["token"]:
                return self._send(403, "forbidden")
            return self._send(200, render_results())
        return self._send(200, render_form())

    def do_POST(self):
        if urlparse(self.path).path != "/submit":
            return self._send(404, "not found")
        n = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(n).decode("utf-8"))
        cols = (["__name", "__class"] if STATE["mode"] == "test" else [])
        cols += [f"q{i}" for i in range(1, len(STATE["bank"].get("items", [])) + 1)]
        row = [time.strftime("%Y-%m-%d %H:%M:%S")]
        for c in cols:
            row.append("; ".join(form.get(c, [])))
        new = not os.path.exists(STATE["csv"])
        with open(STATE["csv"], "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["timestamp"] + cols)
            w.writerow(row)
        return self._send(200, "<h1>Благодаря!</h1><p>Отговорът е записан.</p>")


def lan_ip():
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bank")
    ap.add_argument("--survey")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--csv", default="responses.csv")
    ap.add_argument("--token", default="teacher")
    a = ap.parse_args()
    STATE["csv"], STATE["token"] = a.csv, a.token
    if a.bank:
        load_form(a.bank, "test")
    elif a.survey:
        load_form(a.survey, "survey")
    else:
        sys.exit("need --bank or --survey")
    srv = ThreadingHTTPServer(("0.0.0.0", a.port), H)
    print(f"Serving on http://{lan_ip()}:{a.port}  (results: /results?k={a.token})")
    srv.serve_forever()
