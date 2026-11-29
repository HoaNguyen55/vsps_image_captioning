#!/bin/bash
# Host wrapper of w25_adapt.py (CC-547a): stage every Karpathy restval image into tmpfs, run the adapter's decide on
# them, then delete the images (logged). Runs on the rented host before night_t0; CPU only; descriptors only.
#   bash host_w25.sh LOG NAMES URLBASE SHM PY ADAPTER -- <w25_adapt.py decide arguments, without --restval-images-dir>
# NAMES: `w25_adapt.py names --split restval` output (val2014/COCO_val2014_*.jpg, one per line); URLBASE:
# http://images.cocodataset.org; SHM: a new folder under /dev/shm. A lost image after three fetch passes is left to the
# adapter, which FAULTs and writes no record. The images are deleted on every exit (trap), the count logged.
# night_t0 is written only by `w25_adapt.py gate` (complete=true on this query list; hits do not block).
set -euo pipefail
[ $# -ge 7 ] && [ "$7" = -- ] || { echo "usage: $0 LOG NAMES URLBASE SHM PY ADAPTER -- decide-args"; exit 2; }
LOG=$1 NAMES=$2 URLBASE=$3 SHM=$4 PY=$5 ADAPTER=$6
shift 7
say() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; echo "$*"; }
[ ! -e "$SHM" ] || { say "REFUSED: $SHM exists"; exit 1; }
case $SHM in /dev/shm/?*) ;; *) say "REFUSED: SHM must be under /dev/shm"; exit 1 ;; esac
N=$(grep -c . "$NAMES")
FREE=$(df -Pk /dev/shm | awk 'NR==2 {print $4}')
[ "$FREE" -ge $((N * 250)) ] || { say "REFUSED: /dev/shm has ${FREE} kB free, need about $((N * 250)) kB"; exit 1; }
cleanup() {
  local n=0
  [ -d "$SHM" ] && n=$(find "$SHM" -type f | wc -l)
  rm -rf "$SHM"
  say "deleted $SHM: $n restval file(s); exists after: $([ -e "$SHM" ] && echo yes || echo no)"
}
trap cleanup EXIT
mkdir "$SHM"
say "stage: $N restval images from $URLBASE into $SHM"
for pass in 1 2 3; do
  missing=$(while read -r rel; do [ -s "$SHM/${rel##*/}" ] || echo "$rel"; done < "$NAMES")
  [ -n "$missing" ] || break
  printf '%s\n' "$missing" | xargs -P 16 -I{} sh -c 'f="$1/$(basename "$2")"; curl -sSf --retry 3 -A generic-client \
    -o "$f.part" "$3/$2" && mv "$f.part" "$f" || rm -f "$f.part"' _ "$SHM" {} "$URLBASE" || true
  say "fetch pass $pass: $(find "$SHM" -name '*.jpg' | wc -l) of $N staged"
done
rc=0
"$PY" -I -B "$ADAPTER" decide "$@" --restval-images-dir "$SHM" >> "$LOG" 2>&1 || rc=$?
say "decide rc=$rc"
exit $rc
