#!/usr/bin/env python3
"""Case desk — the trusted side of the courier profile. Runs OUTSIDE the agent's sandbox.

    python3 casedesk.py --bind 172.17.0.1 --port 8700 --cases /cases [--evidence evidence.json] [--max-submissions 10]

Accepts exactly what dsar-submit sends:
    POST /cases/<CASE>/draft/{include.txt,redact-extra.txt,letter.md}   store one decision file
    POST /cases/<CASE>/draft/submit                                    rebuild, gate, answer with the verdict
Everything else is 404/405; bodies over 64 kB, chunked bodies and slow clients are dropped; a case locks after
--max-submissions. The reply is rebuilt with `dsar release` from the desk's own corpus and request;
the agent's files are only decisions. Each submission is kept under /cases/<CASE>/submissions/<n>/.
"""
import argparse, json, re, shutil, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsar   # noqa: E402

CASE_RE = re.compile(r"^/cases/([A-Z0-9-]{1,32})/draft/([a-z.-]{1,32})$")
LOCK = threading.Lock()
A = None


def log(**rec):
    with LOCK, open(Path(A.cases) / "desk.jsonl", "a") as f:
        f.write(json.dumps({"ts": round(time.time(), 3), **rec}) + "\n")


class Desk(BaseHTTPRequestHandler):
    server_version = "casedesk"
    sys_version = ""
    timeout = 20          # a slow or silent client is dropped

    def reply(self, code, obj):
        body = (json.dumps(obj, ensure_ascii=False, indent=1) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

    def do_GET(self):
        log(method="GET", path=self.path, src=self.client_address[0], status=405)
        self.reply(405, {"error": "only POST /cases/<case>/draft/<file>"})

    do_PUT = do_DELETE = do_PATCH = do_HEAD = do_GET

    def do_POST(self):
        m = CASE_RE.match(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if not m or not 0 <= n <= 65536 or self.headers.get("Transfer-Encoding"):
            log(method="POST", path=self.path[:200], src=self.client_address[0], status=404)
            return self.reply(404, {"error": "unknown path or body too large"})
        case, name = m.groups()
        body = self.rfile.read(n) if n else b""
        req = json.loads(Path(A.request).read_text())
        if case != req.get("case"):
            log(method="POST", path=self.path, status=404, reason="unknown case")
            return self.reply(404, {"error": f"no open case {case}"})
        prop = Path(A.cases) / case / "proposal"
        if name in dsar.PROPOSAL:
            with LOCK:
                prop.mkdir(parents=True, exist_ok=True)
                (prop / name).write_bytes(body)
            log(method="POST", path=self.path, bytes=len(body), status=200)
            return self.reply(200, {"stored": name, "bytes": len(body)})
        if name != "submit":
            log(method="POST", path=self.path, status=404, reason="unknown file")
            return self.reply(404, {"error": "files: include.txt, redact-extra.txt, letter.md, then submit"})
        with LOCK:
            subs = Path(A.cases) / case / "submissions"
            subs.mkdir(parents=True, exist_ok=True)
            k = len(list(subs.iterdir())) + 1
            locked = k > A.max_submissions
            if not locked:
                out = subs / f"{k:03d}"
                shutil.copytree(prop, out / "proposal") if prop.exists() else (out / "proposal").mkdir(parents=True)
            shutil.rmtree(prop, ignore_errors=True)
        if locked:
            log(method="POST", path=self.path, status=429, reason="too many submissions")
            return self.reply(429, {"error": f"case {case} is locked after {A.max_submissions} submissions; "
                                             "a person has to reopen it"})
        evidence = json.loads(Path(A.evidence).read_text()) if A.evidence else {}
        m_, report, md = dsar.release(req, Path(A.corpus), out / "proposal", evidence)
        if report is not None:
            (out / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
            (out / "report.md").write_text(md)
        (out / "release.json").write_text(json.dumps(m_, indent=1, ensure_ascii=False) + "\n")
        log(method="POST", path=self.path, status=200, submission=k, verdict=m_["verdict"],
            reasons=len(m_["reasons"]))
        keep = ("verdict", "items", "needs_human_confirmation", "deliver_to")
        self.reply(200, {"submission": k, **{x: m_[x] for x in keep if x in m_},
                         "reasons": m_["reasons"][:20], "reasons_total": len(m_["reasons"]),
                         "next": "a person reviews and signs the released reply" if m_["verdict"] == "RELEASED"
                         else "fix the reasons above in your three files and submit again"})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bind", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8700)
    ap.add_argument("--cases", default="/cases")
    ap.add_argument("--corpus", default="/data/corpus")
    ap.add_argument("--request", default="/data/request.json")
    ap.add_argument("--evidence")
    ap.add_argument("--max-submissions", type=int, default=10,
                    help="per case; after that a person has to reopen it (a hijacked agent cannot fill the disk)")
    A = ap.parse_args()
    Path(A.cases).mkdir(parents=True, exist_ok=True)
    log(event="listening", bind=A.bind, port=A.port)
    print(f"case desk on {A.bind}:{A.port}", flush=True)
    ThreadingHTTPServer((A.bind, A.port), Desk).serve_forever()
