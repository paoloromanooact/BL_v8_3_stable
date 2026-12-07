#!/bin/bash
# 3e production calibration, night 7->8 Dec 2026: started by a systemd user timer at 18:00, stopped at 09:00 (SIGTERM;
# resumable from REPS.jsonl). Refuses to start unless the tracked tree is clean and the runner and the 3e code equal HEAD.
BL=/home/gianluca/BL_v8_3_stable
cd "$BL" || exit 1
OUT=reviews/TILT_3E_CALIBRATION_20261207
LOG=$BL/reviews/TILT_3E_CALIBRATION_RUN_20261207.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
echo "=== start $(date -Is) HEAD $(git rev-parse HEAD)" >> "$LOG"
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then echo "refused: tracked tree not clean" >> "$LOG"; exit 1; fi
for f in scripts/tilt_3e_calibrate.py scripts/tilt_3e_prepost.py scripts/tilt_within_harp.py; do
  if [ "$(git hash-object "$f")" != "$(git rev-parse HEAD:"$f")" ]; then echo "refused: $f differs from HEAD" >> "$LOG"; exit 1; fi
done
LEFT=$(( $(date -d "2026-12-08 09:00:00" +%s) - $(date +%s) ))   # fixed stop: 8 Dec 09:00 (also on a restart after midnight)
if [ "$LEFT" -lt 600 ]; then echo "refused: less than 10 minutes before 09:00" >> "$LOG"; exit 1; fi
echo "=== limit ${LEFT} s" >> "$LOG"
/usr/bin/time -v timeout --signal=TERM --kill-after=120 "$LEFT" .venv/bin/python -u scripts/tilt_3e_calibrate.py --run --reps 2500 --workers 4 --out "$OUT" >> "$LOG" 2>&1
RC=$?
echo "=== end $(date -Is) EXIT $RC" >> "$LOG"
exit $RC
