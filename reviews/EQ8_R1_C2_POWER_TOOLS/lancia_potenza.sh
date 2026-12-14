#!/bin/bash
# Eq. 8 R1/C2 power study (docs/PROTOCOL_EQ8_HMI_R1_C2.md, stage A): R1 then C2 at the given scale (sqrt = variant A,
# faithful to the April note, run first; direct = variant B), 12 processes, hard deadline 09:00 next morning, then the two
# summaries. The runner itself verifies the stage-A receipt at start, resume and summary. Refuses with another bl-* job.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
SCALE=${1:?sqrt|direct}; OUT=results/EQ8_HMI/R1/POWER; LOG=$BL/reviews/EQ8_R1_C2_POWER_${SCALE}.log
OTHER=$(systemctl --user list-units --state=active --plain --no-legend 'bl-*' | awk '{print $1}' | grep '\.service$' | grep -v '^bl-eq8-potenza')
[ -n "$OTHER" ] && { echo "$(date -Is) refused: other bl-* job active ($(echo $OTHER))" >> "$LOG"; exit 1; }
DL=$(date -d "tomorrow 09:00" +%s)
echo "=== $(date -Is) power $SCALE start HEAD $(git rev-parse HEAD) deadline $(date -d @$DL -Is)" >> "$LOG"
for L in R1 C2; do
  LEFT=$(( DL - $(date +%s) )); [ $LEFT -lt 600 ] && { echo "$(date -Is) $L not started: deadline" >> "$LOG"; exit 1; }
  timeout --signal=TERM --kill-after=60 $LEFT .venv/bin/python -u scripts/eq8_hmi_r1.py power --level $L --procs 12 --scale $SCALE --out $OUT >> "$LOG" 2>&1
  echo "$(date -Is) $L power exit $?" >> "$LOG"
done
for L in R1 C2; do
  .venv/bin/python scripts/eq8_hmi_r1.py summary --level $L --scale $SCALE --out $OUT > $OUT/SUMMARY_PRINT_${L}_${SCALE}.txt 2>> "$LOG"
  echo "$(date -Is) $L summary exit $?" >> "$LOG"
done
echo "=== $(date -Is) power $SCALE end" >> "$LOG"
