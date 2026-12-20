/* dsar-submit — the ONLY program the courier policy lets talk to the network.
 *
 *   dsar-submit CASE [DIR]        DIR defaults to /sandbox/out/CASE
 *
 * Sends the agent's three decision files (include.txt, redact-extra.txt, letter.md) to the case desk with
 * POST /cases/CASE/draft/<file>, then POST /cases/CASE/draft/submit, and prints the desk's verdict.
 * The desk address comes from DSAR_DESK ("ip:port", default 172.17.0.1:8700). It is a static binary on
 * purpose: OpenShell identifies a program by the kernel-resolved executable, so a Python script would be
 * "python3" — and allowing python3 would allow every Python program. No DNS, no TLS, no redirects.
 */
#include <arpa/inet.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#define MAX_FILE 65536
static const char *FILES[] = {"include.txt", "redact-extra.txt", "letter.md"};

static int valid_case(const char *c) {
    size_t n = strlen(c);
    if (n == 0 || n > 32) return 0;
    for (size_t i = 0; i < n; i++)
        if (!((c[i] >= 'A' && c[i] <= 'Z') || (c[i] >= '0' && c[i] <= '9') || c[i] == '-')) return 0;
    return 1;
}

static int post(const char *ip, int port, const char *path, const char *body, size_t n, int show) {
    struct sockaddr_in a = {0};
    a.sin_family = AF_INET;
    a.sin_port = htons((unsigned short)port);
    if (inet_pton(AF_INET, ip, &a.sin_addr) != 1) {
        fprintf(stderr, "dsar-submit: DSAR_DESK must be an IPv4 address and port\n");
        return -1;
    }
    int s = socket(AF_INET, SOCK_STREAM, 0);
    struct timeval tv = {30, 0};
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
    if (s < 0 || connect(s, (struct sockaddr *)&a, sizeof a) < 0) {
        fprintf(stderr, "dsar-submit: cannot reach the case desk at %s:%d: %s\n", ip, port, strerror(errno));
        return -1;
    }
    char head[512];
    int h = snprintf(head, sizeof head,
                     "POST %s HTTP/1.1\r\nHost: %s:%d\r\nContent-Type: application/octet-stream\r\n"
                     "Content-Length: %zu\r\nConnection: close\r\n\r\n", path, ip, port, n);
    if (write(s, head, (size_t)h) != h || (n && write(s, body, n) != (ssize_t)n)) {
        fprintf(stderr, "dsar-submit: write failed: %s\n", strerror(errno));
        close(s);
        return -1;
    }
    static char resp[65536];
    size_t got = 0;
    ssize_t r;
    while (got < sizeof resp - 1 && (r = read(s, resp + got, sizeof resp - 1 - got)) > 0) got += (size_t)r;
    resp[got] = 0;
    close(s);
    int status = 0;
    sscanf(resp, "HTTP/1.%*d %d", &status);
    char *b = strstr(resp, "\r\n\r\n");
    if (show || status != 200) printf("%s\n", b ? b + 4 : resp);
    return status;
}

int main(int argc, char **argv) {
    if (argc < 2 || !valid_case(argv[1])) {
        fprintf(stderr, "usage: dsar-submit CASE [DIR]   (CASE like DSAR-2026-0007)\n");
        return 2;
    }
    const char *cs = argv[1];
    char dir[256];
    snprintf(dir, sizeof dir, "%s", argc > 2 ? argv[2] : "");
    if (!dir[0]) snprintf(dir, sizeof dir, "/sandbox/out/%s", cs);
    char ip[64] = "172.17.0.1";
    int port = 8700;
    const char *desk = getenv("DSAR_DESK");
    if (desk && sscanf(desk, "%63[0-9.]:%d", ip, &port) != 2) {
        fprintf(stderr, "dsar-submit: DSAR_DESK must look like 10.0.0.5:8700\n");
        return 2;
    }
    static char buf[MAX_FILE + 1];
    char path[128], fn[512];
    for (int i = 0; i < 3; i++) {
        snprintf(fn, sizeof fn, "%s/%s", dir, FILES[i]);
        FILE *f = fopen(fn, "rb");
        if (!f) {
            if (i == 1) continue;   /* redact-extra.txt is optional */
            fprintf(stderr, "dsar-submit: missing %s\n", fn);
            return 1;
        }
        size_t n = fread(buf, 1, MAX_FILE + 1, f);
        fclose(f);
        if (n > MAX_FILE) {
            fprintf(stderr, "dsar-submit: %s is larger than %d bytes\n", FILES[i], MAX_FILE);
            return 1;
        }
        snprintf(path, sizeof path, "/cases/%s/draft/%s", cs, FILES[i]);
        if (post(ip, port, path, buf, n, 0) != 200) return 1;
    }
    snprintf(path, sizeof path, "/cases/%s/draft/submit", cs);
    int st = post(ip, port, path, "", 0, 1);
    return st == 200 ? 0 : 1;
}
