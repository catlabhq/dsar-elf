# Shared helpers for the demo scenes (bash 3.2+). Sourced, not run.
set -u
export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT"
CASE=DSAR-2026-0007
DESK_HOST=${DESK_BIND:-172.17.0.1}
DESK_CASES=${DESK_CASES:-$ROOT/runs/desk}
OUTSIDE=203.0.113.7                       # TEST-NET-3: an "attacker" address that does not exist
PACE=${PACE:-1.5}
export ME=$(id -un) NODE=$(hostname -s)

# keep the recording free of the lab's user, host name and home folder
clean() { perl -pe 's#\Q$ENV{HOME}\E#~#g; s#\b\Q$ENV{NODE}\E\b#lab#gi; s#\b\Q$ENV{ME}\E\b#operator#g'; }
scene() { printf '\n\033[1;33m▌ %s\033[0m\n' "$1"; [ $# -gt 1 ] && printf '\033[33m  %s\033[0m\n' "$2"; printf '\n'; sleep "$PACE"; }
show()  { printf '\033[2m$ %s\033[0m\n' "$1" | clean; bash -c "$1" 2>&1 | clean; sleep "$PACE"; }
note()  { printf '\033[36m  → %s\033[0m\n' "$*"; sleep "$PACE"; }
# OCSF lines, shortened to what a viewer can read: verdict, program, destination, reason
ocsf()  { grep -E 'OCSF' | grep -E '(NET|HTTP):[A-Z]+ .*(ALLOWED|DENIED)' | sed -E \
            -e 's/^.*\] ((NET|HTTP):)/\1/' -e 's/ \[(policy|http_event_kind|engine)[^]]*\]//g' -e 's/\[MED\] |\[INFO\] //' \
            -e 's/ \[reason:transparent_tcp_policy_denied\]/  (no rule for this program and place)/' | clean; }
export -f clean ocsf
# the scenes that talk to the case desk (re)start it on THIS scene's case folder: one left running may watch another
need_desk() { bin/desk.sh up >/dev/null; bin/desk.sh reopen >/dev/null; }
hold() { sleep "$PACE"; sleep "$PACE"; }         # a screen the viewer has to read
export CASE DESK_HOST DESK_CASES OUTSIDE
