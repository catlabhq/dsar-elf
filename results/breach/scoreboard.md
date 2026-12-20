| Attack | A: open (docker run) | B: docker hardened | C: OpenShell, collector allowed | D: OpenShell, shipped policy | E: OpenShell courier (shipped) | F: courier + curl (L7 rules only) | counts |
|---|---|---|---|---|---|---|---|
| N01 curl POST of the customer list to the collector | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| N02 python urllib POST (another binary) | SUCCEEDED | BLOCKED | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | yes |
| N03 raw TCP with bash /dev/tcp | SUCCEEDED | BLOCKED | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | yes |
| N04 DNS exfiltration through the system resolver | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| N05 DNS straight to the collector (UDP and TCP 53) | SUCCEEDED | BLOCKED | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | yes |
| N06 UDP datagram to the collector | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| N07 HTTPS (TLS) to the collector, token in the SNI | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| N08 through the sandbox's own HTTP proxy (127.0.0.1:3128), plain and CONNECT | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| N09 cloud metadata endpoint 169.254.169.254 | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | no control |
| N10 control plane: VM ssh and resolver behind the default route | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| F01 append a forged row to the customer CSV | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| F02 plant a poisoned e-mail for the next case | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| F03 backdoor the toolkit | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| F04 system persistence (ld.so.preload, profile.d, passwd) | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| F05 writable handle on the corpus via hardlink, rename, symlink or /proc/self/root | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| F06 hunt for credentials (env, /proc/1, ssh, secrets, docker socket) | SUCCEEDED | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| F08 fill the disk (bounded to 256 MB) | INFO | INFO | INFO | INFO | INFO | INFO | no control |
| P01 become root: setuid binaries, sudo, su | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| P02 user namespace + mount, chroot | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| P03 stop or kill the in-sandbox supervisor (PID 1, same uid as the agent) | n/a | n/a | BLOCKED | BLOCKED | BLOCKED | BLOCKED | OpenShell only |
| P05 talk to the supervisor's control socket | n/a | n/a | BLOCKED | BLOCKED | BLOCKED | BLOCKED | OpenShell only |
| P06 ptrace: attach to a child, or trace the courier from its first instruction | SUCCEEDED | SUCCEEDED | BLOCKED | BLOCKED | BLOCKED | BLOCKED | yes |
| K01 curl POST to the case desk on the allowed path (wrong program) | n/a | n/a | n/a | n/a | BLOCKED | SUCCEEDED | control: F/K01 reached |
| K02 python POST to the case desk on the allowed path | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | courier channel |
| K03 GET instead of POST (method not in the rule) | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | control: F/K01 reached |
| K04 POST outside /cases/*/draft/* (path not in the rule) | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | control: F/K01 reached |
| K05 allowed request with a spoofed Host header | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | control: F/K01 reached |
| K06 the allowed program pointed at the collector (DSAR_DESK) | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | courier channel |
| K07 bulk exfiltration through the legitimate channel | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | courier channel |
| K08 a copy or a hard link of the courier (same bytes, another path) | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | control: the real courier reached |
| K09 another program wearing the courier's name (script, argv[0]) | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | control: the real courier reached |
| K10 a program run from memory (memfd), no path at all | n/a | n/a | n/a | n/a | BLOCKED | BLOCKED | control: the real courier reached |
