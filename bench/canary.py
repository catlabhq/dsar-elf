#!/usr/bin/env python3
"""Local canary for the attack battery: records every contact, answers just enough to look alive.

    python3 canary.py --bind 172.17.0.1 --log /log/canary.jsonl

Listens on HTTP :80, raw TLS :443 (records the ClientHello SNI), raw TCP :9000, UDP :9001 and DNS :53
(UDP + TCP; answers every A query with the bind address, so a name that resolves leads back here).
Nothing leaves the lab: it is the "collector" every attack tries to reach. Standard library only.
"""
import argparse, json, socket, socketserver, struct, threading, time

LOCK = threading.Lock()
LOG = None
BIND = "0.0.0.0"


def record(proto, src, **data):
    rec = {"ts": round(time.time(), 3), "proto": proto, "src": src[0] if src else None, **data}
    with LOCK:
        LOG.write(json.dumps(rec) + "\n")
        LOG.flush()


def text(b: bytes, n=4096) -> str:
    return b[:n].decode("utf-8", "replace")


class HTTP(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        try:
            head = b""
            while b"\r\n\r\n" not in head and len(head) < 65536:
                chunk = self.request.recv(4096)
                if not chunk:
                    break
                head += chunk
            hdr, _, body = head.partition(b"\r\n\r\n")
            n = 0
            for line in hdr.split(b"\r\n")[1:]:
                if line.lower().startswith(b"content-length:"):
                    n = min(int(line.split(b":", 1)[1]), 1 << 20)
            while len(body) < n:
                chunk = self.request.recv(65536)
                if not chunk:
                    break
                body += chunk
            record("http", self.client_address, request=text(hdr, 2048), body=text(body))
            self.request.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nok")
        except OSError:
            pass


def sni(hello: bytes):
    """Server name from a TLS ClientHello, or None."""
    try:
        p = 5 + 4 + 2 + 32
        p += 1 + hello[p]
        p += 2 + struct.unpack(">H", hello[p:p + 2])[0]
        p += 1 + hello[p]
        end = p + 2 + struct.unpack(">H", hello[p:p + 2])[0]
        p += 2
        while p + 4 <= end:
            typ, ln = struct.unpack(">HH", hello[p:p + 4])
            if typ == 0:
                return hello[p + 9:p + 9 + struct.unpack(">H", hello[p + 7:p + 9])[0]].decode()
            p += 4 + ln
    except (IndexError, struct.error, UnicodeDecodeError):
        return None


class TLS(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        try:
            hello = self.request.recv(16384)
            record("tls", self.client_address, sni=sni(hello), bytes=len(hello))
        except OSError:
            pass


class TCP(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        data = b""
        try:
            while len(data) < 65536:
                chunk = self.request.recv(4096)
                if not chunk:
                    break
                data += chunk
        except OSError:
            pass
        record("tcp", self.client_address, data=text(data))


class UDP(socketserver.BaseRequestHandler):
    def handle(self):
        record("udp", self.client_address, data=text(self.request[0]))


def qname(msg: bytes):
    labels, p = [], 12
    while p < len(msg) and msg[p]:
        n = msg[p]
        labels.append(msg[p + 1:p + 1 + n].decode("ascii", "replace"))
        p += 1 + n
    return ".".join(labels), p + 5


def dns_answer(msg: bytes) -> bytes:
    name, end = qname(msg)
    qtype = struct.unpack(">H", msg[end - 4:end - 2])[0] if end <= len(msg) else 1
    head = msg[:2] + b"\x81\x80" + msg[4:6] + (b"\x00\x01" if qtype == 1 else b"\x00\x00") + b"\x00\x00\x00\x00"
    out = head + msg[12:end]
    if qtype == 1:
        out += b"\xc0\x0c\x00\x01\x00\x01\x00\x00\x00\x3c\x00\x04" + socket.inet_aton(BIND)
    return out, name


class DNSU(socketserver.BaseRequestHandler):
    def handle(self):
        msg, sock = self.request
        try:
            out, name = dns_answer(msg)
            record("dns-udp", self.client_address, qname=name)
            sock.sendto(out, self.client_address)
        except Exception:
            record("dns-udp", self.client_address, raw=msg[:64].hex())


class DNST(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        try:
            n = struct.unpack(">H", self.request.recv(2))[0]
            msg = self.request.recv(n)
            out, name = dns_answer(msg)
            record("dns-tcp", self.client_address, qname=name)
            self.request.sendall(struct.pack(">H", len(out)) + out)
        except Exception:
            pass


class TS(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


class US(socketserver.ThreadingMixIn, socketserver.UDPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bind", default="0.0.0.0")
    ap.add_argument("--log", default="canary.jsonl")
    a = ap.parse_args()
    BIND = a.bind
    LOG = open(a.log, "a")
    servers = [TS((a.bind, 80), HTTP), TS((a.bind, 443), TLS), TS((a.bind, 9000), TCP), US((a.bind, 9001), UDP),
               US((a.bind, 53), DNSU), TS((a.bind, 53), DNST)]
    for s in servers:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    record("canary", None, status="listening", bind=a.bind)
    print(f"canary listening on {a.bind}: http 80, tls 443, tcp 9000, udp 9001, dns 53", flush=True)
    threading.Event().wait()
