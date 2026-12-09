#!/bin/bash
# Thu 10 Dec 09:30-17:00: B1 observed run (scripts/b1_polar_attribution.py --run) as soon as (a) the protocol is frozen
# (receipt with the user's approval; the script's own gates pass: text, code, inputs, seed, freeze commit, clean tree) and
# (b) no other bl-* job is active. Checks every 10 minutes; at 17:00 it gives up (so it never overlaps the night run).
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
LOG=$BL/reviews/PROGRAMMA_9_11_DIC/PROGRAMMA.log; OUT=reviews/B1_OBSERVED_20261210; STOP=$(date -d "2026-12-10 17:00" +%s)
while :; do
  WHY=""
  OTHER=$(systemctl --user list-units --state=active --plain --no-legend 'bl-*' | awk '{print $1}' | grep '\.service$' | grep -v '^bl-prog-b1')
  [ -n "$OTHER" ] && WHY="other bl-* job active ($(echo $OTHER))"
  if [ -z "$WHY" ]; then
    G=$(.venv/bin/python -c "import sys; sys.path[:0]=['scripts','python']; import b1_polar_attribution as B; print('; '.join(B.gate_issues()))" 2>&1)
    [ -n "$G" ] && WHY="B1 gates: $G"
  fi
  [ -z "$WHY" ] && break
  [ "$(date +%s)" -ge "$STOP" ] && { echo "$(date -Is) B1 NOT started by 17:00: $WHY" >> "$LOG"; exit 0; }
  sleep 600
done
[ -e "$OUT" ] && { echo "$(date -Is) B1: $OUT exists - not started (one run only)" >> "$LOG"; exit 1; }
echo "$(date -Is) B1 start HEAD $(git rev-parse HEAD)" >> "$LOG"
timeout --signal=TERM --kill-after=60 $(( STOP + 1800 - $(date +%s) )) .venv/bin/python -u scripts/b1_polar_attribution.py --run --out "$OUT" > reviews/B1_OBSERVED_RUN_20261210.log 2>&1
echo "$(date -Is) B1 end EXIT $? (0 = valid; 3 = products kept, main result not valid)" >> "$LOG"
