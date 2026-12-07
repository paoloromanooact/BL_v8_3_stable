#!/bin/bash
# The single observed fit of docs/PROTOCOL_BMAX_LOCAL_QUENCHING.md (frozen 76aa0ee, approval of Gianluca on 7 Dec), on a free
# machine: 8 Dec after the night SFT service has stopped (waits until 10:00), one process, one thread. The script's gates
# (receipt, fingerprints, clean tree) decide; the output folder must not exist (one run only). Writes only untracked files.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/BMAX_LOCAL_FIT_20261207.log; OUT=reviews/BMAX_LOCAL_FIT_20261207
LIMIT=$(date -d "today 10:00" +%s)
while systemctl --user is-active --quiet bl-sft-verify-nightly.service; do
  [ "$(date +%s)" -ge "$LIMIT" ] && { echo "refused $(date -Is): SFT still active at 10:00" >> "$LOG"; exit 1; }
  sleep 60
done
[ -e "$OUT" ] && { echo "refused $(date -Is): $OUT already exists (one fit only)" >> "$LOG"; exit 1; }
echo "=== fit start $(date -Is) HEAD $(git rev-parse HEAD)" >> "$LOG"
/usr/bin/time -v .venv/bin/python -u scripts/bmax_local_fit.py --fit --out "$OUT" >> "$LOG" 2>&1
echo "=== fit end $(date -Is) EXIT $?" >> "$LOG"
