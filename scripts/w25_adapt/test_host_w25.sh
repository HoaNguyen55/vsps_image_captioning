#!/bin/bash
# Laptop test of host_w25.sh's staging, hand-off and deletion, on 20 synthetic JPEGs served by a local http.server (no
# COCO image). The adapter's decide is covered by `w25_adapt.py --selftest`; here a stub stands in for it and checks
# that it receives --restval-images-dir with the staged files. Usage: bash test_host_w25.sh PY
set -euo pipefail
PY=$1 HERE=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d) PORT=$((20000 + RANDOM % 20000)) SHM=/dev/shm/w25adapt_test_$$
trap 'kill $SRV 2>/dev/null; rm -rf "$T" "$SHM"' EXIT
mkdir -p "$T/srv/val2014"
"$PY" -I -B -c "
import sys
from PIL import Image
for i in range(1, 21):
    Image.new('RGB', (64, 48), (i * 10, 0, 0)).save(f'{sys.argv[1]}/srv/val2014/COCO_val2014_{i:012d}.jpg')
" "$T"
for i in $(seq 1 20); do printf 'val2014/COCO_val2014_%012d.jpg\n' $i; done > "$T/names.txt"
cat > "$T/stub.py" <<'PY'
import sys
from pathlib import Path
a = sys.argv[1:]
assert a[0] == "decide" and "--restval-images-dir" in a and a[-2] == "--restval-images-dir", a
d = Path(a[-1]); n = len(list(d.glob("*.jpg")))
print(f"stub decide: {n} staged; args {a[1:3]}")
raise SystemExit(0 if n == 20 and not list(d.glob("*.part")) else 1)
PY
(cd "$T/srv" && exec "$PY" -I -B -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1) & SRV=$!
sleep 1
fail() { echo "TEST FAIL: $*"; cat "$T"/*.log 2>/dev/null | tail -n 12; exit 1; }
W="bash $HERE/host_w25.sh"
# (1) all 20 staged, the stub sees them, tmpfs deleted and logged
$W "$T/1.log" "$T/names.txt" "http://127.0.0.1:$PORT" "$SHM" "$PY" "$T/stub.py" -- --query-list q.txt > /dev/null || fail "1 rc"
[ ! -e "$SHM" ] || fail "1 tmpfs left"
grep -q "fetch pass 1: 20 of 20 staged" "$T/1.log" && grep -q "deleted $SHM: 20 restval file(s); exists after: no" "$T/1.log" \
  && grep -q "decide rc=0" "$T/1.log" || fail "1 log"
echo "case 1 ok: 20 of 20 staged, decide got the folder, 20 files deleted and logged"
# (2) one image lost on the server: three passes, the hand-off still happens (the adapter FAULTs), rc 1, tmpfs deleted
mv "$T/srv/val2014/COCO_val2014_000000000007.jpg" "$T/"
if $W "$T/2.log" "$T/names.txt" "http://127.0.0.1:$PORT" "$SHM" "$PY" "$T/stub.py" -- > /dev/null; then fail "2 passed"; fi
[ "$(grep -c 'fetch pass [123]: 19 of 20 staged' "$T/2.log")" = 3 ] || fail "2 three passes"
[ ! -e "$SHM" ] && grep -q "deleted $SHM: 19 restval file(s); exists after: no" "$T/2.log" || fail "2 deletion"
echo "case 2 ok: a lost image -> 3 fetch passes, decide rc 1, 19 files deleted and logged"
mv "$T/COCO_val2014_000000000007.jpg" "$T/srv/val2014/"
# (3) an existing tmpfs folder is refused and left as it is
mkdir "$SHM"; touch "$SHM/keep"
if $W "$T/3.log" "$T/names.txt" "http://127.0.0.1:$PORT" "$SHM" "$PY" "$T/stub.py" -- > /dev/null; then fail "3 passed"; fi
[ -e "$SHM/keep" ] || fail "3 removed a folder it did not make"
rm -rf "$SHM"
echo "case 3 ok: an existing SHM folder is refused and not touched"
# (4) the decide step crashes: the trap still deletes the images
printf 'raise RuntimeError("crash")\n' > "$T/crash.py"
if $W "$T/4.log" "$T/names.txt" "http://127.0.0.1:$PORT" "$SHM" "$PY" "$T/crash.py" -- > /dev/null; then fail "4 passed"; fi
[ ! -e "$SHM" ] && grep -q "deleted $SHM: 20 restval file(s)" "$T/4.log" || fail "4 trap"
echo "case 4 ok: a crashed decide -> images deleted by the trap"
# (5) an SHM path outside /dev/shm is refused and nothing is made there
if $W "$T/5.log" "$T/names.txt" "http://127.0.0.1:$PORT" "$T/notshm" "$PY" "$T/stub.py" -- > /dev/null; then fail "5 passed"; fi
[ ! -e "$T/notshm" ] && grep -q "REFUSED: SHM must be under /dev/shm" "$T/5.log" || fail "5 path"
echo "case 5 ok: an SHM path outside /dev/shm is refused"
echo "ALL 5 CASES PASS"
