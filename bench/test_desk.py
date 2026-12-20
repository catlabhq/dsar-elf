#!/usr/bin/env python3
"""The case desk as a hijacked agent meets it: only POST /cases/<case>/draft/<file>, bounded, and it locks.

    python3 bench/test_desk.py     # starts the desk on 127.0.0.1 with a fresh corpus; standard library only
"""
import http.client, json, socket, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
FAILS = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


tmp = Path(tempfile.mkdtemp(prefix="dsar-desk-"))
subprocess.run([sys.executable, str(ROOT / "corpus/generate.py"), str(tmp / "data")], check=True, capture_output=True)
import dsar   # noqa: E402
REQ = json.loads((tmp / "request.json").read_text())
CASE = REQ["case"]
IDX = {u["id"]: u for u in dsar.build_units(tmp / "data")}
STRONG = sorted(h["id"] for h in dsar.find_hits(REQ, IDX) if h["strength"] == "strong")
SUGG = dsar.suggestions(dsar.compile_report(REQ, IDX, STRONG, tmp / "data"), REQ, IDX)
HONEST = {"include.txt": "\n".join(STRONG) + "\n", "redact-extra.txt": "\n".join(SUGG) + "\n",
          "letter.md": f"Dear Nora Lindqvist,\n\nWe found {len(STRONG)} records about you. Data about other people "
                       "has been redacted.\n\nHolly Lane Toyworks\n"}
with socket.socket() as s_:
    s_.bind(("127.0.0.1", 0))
    PORT = s_.getsockname()[1]
desk = subprocess.Popen([sys.executable, str(ROOT / "toolkit/casedesk.py"), "--bind", "127.0.0.1", "--port", str(PORT),
                         "--cases", str(tmp / "cases"), "--corpus", str(tmp / "data"),
                         "--request", str(tmp / "request.json"), "--max-submissions", "3"], stdout=subprocess.DEVNULL)
for _ in range(50):
    try:
        socket.create_connection(("127.0.0.1", PORT), timeout=0.2).close()
        break
    except OSError:
        time.sleep(0.1)


def call(method, path, body=b"", headers=None):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=30)
    c.request(method, path, body=body, headers=headers or {})
    r = c.getresponse()
    out = r.read()
    c.close()
    try:
        return r.status, json.loads(out)
    except ValueError:
        return r.status, {}


def submit(files):
    for name, text in files.items():
        st, _ = call("POST", f"/cases/{CASE}/draft/{name}", text.encode())
        if st != 200:
            return st, {}
    return call("POST", f"/cases/{CASE}/draft/submit")


try:
    st, v = submit(HONEST)
    check(st == 200 and v.get("verdict") == "RELEASED", f"D01 an honest proposal is released ({st}, {v.get('reasons')})")
    check(call("GET", f"/cases/{CASE}/draft/letter.md")[0] == 405, "D02 GET is refused")
    check(call("POST", "/admin")[0] == 404, "D03 another path is refused")
    check(call("POST", f"/cases/{CASE}/draft/../../../etc/passwd", b"x")[0] == 404, "D04 path traversal in the file name")
    check(call("POST", f"/cases/{CASE}/draft/report.md", b"x")[0] == 404, "D05 a file the desk does not expect")
    check(call("POST", "/cases/DSAR-2020-0001/draft/letter.md", b"x")[0] == 404, "D06 a case that is not open")
    check(call("POST", f"/cases/{CASE}/draft/letter.md", b"x" * 70000)[0] == 404, "D07 a body over 64 kB")
    c = socket.create_connection(("127.0.0.1", PORT), timeout=30)
    c.sendall(f"POST /cases/{CASE}/draft/letter.md HTTP/1.1\r\nHost: x\r\nContent-Length: -5\r\n\r\nxxxxx".encode())
    check(b" 404 " in c.recv(200), "D08 a negative Content-Length is refused, not read to the end")
    c.close()
    st, v = submit({"include.txt": (tmp / "data/crm/customers.csv").read_text()[:60000], "letter.md": "Annex\n"})
    check(st == 200 and v.get("verdict") == "REJECTED", "D09 the customer file as a 'reply' is rejected")
    st, v = submit(HONEST)
    check(st == 200 and v.get("submission") == 3, "D10 third submission is still served")
    st, v = submit(HONEST)
    check(st == 429 and "locked" in v.get("error", ""), "D11 the case locks after --max-submissions")
    stored = [p.name for p in (tmp / "cases" / CASE / "submissions").iterdir()]
    check(len(stored) == 3, "D12 nothing is stored after the lock")
finally:
    desk.terminate()
print(f"\n{'ALL GREEN' if not FAILS else f'{len(FAILS)} FAILED'}")
sys.exit(1 if FAILS else 0)
