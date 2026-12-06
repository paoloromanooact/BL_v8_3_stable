#!/bin/bash
# A3: recount --check of the A2 map-bipole run, started only when the Joy known-effects queue has no computing process
# left (eff48 summary written, or the queue stopped); one process, threads at 1, stop by 09:00 of 7 Dec.
set -u
BL=/home/gianluca/BL_v8_3_stable
JOY=$BL/reviews/JOY_24_25_EFFECTS_20261206
LOG=$BL/reviews/SFT_MAP_BIPOLE_A3_RECOUNT_20261206.log
N0=$(wc -l < "$JOY/CODA.log")
DEADLINE=$(date -d '2026-12-07 09:00' +%s)
echo "=== armato $(date -Is); attesa della fine di Joy eff48 (righe di CODA.log all'armo: $N0)" >> "$LOG"
while :; do
  [ "$(date +%s)" -ge "$DEADLINE" ] && { echo "=== scadenza senza partenza $(date -Is)" >> "$LOG"; exit 3; }
  [ -f "$JOY/SUMMARY_q1s2_eff48.json" ] && break
  tail -n +$((N0 + 1)) "$JOY/CODA.log" | grep -q -E "Coda interrotta|Scadenza raggiunta" && break
  systemctl --user is-active -q bl-joy-effetti-20261206b || break
  sleep 60
done
while pgrep -f "programma_automatico_20261206.py --scenario" > /dev/null; do
  [ "$(date +%s)" -ge "$DEADLINE" ] && { echo "=== scadenza con Joy ancora attivo $(date -Is)" >> "$LOG"; exit 3; }
  sleep 30
done
LEFT=$(( DEADLINE - $(date +%s) ))
echo "=== Joy senza processi di calcolo $(date -Is); riconteggio --check, limite ${LEFT} s" >> "$LOG"
cd "$BL" || exit 4
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /usr/bin/time -v timeout --signal=INT --kill-after=60 "$LEFT" \
  .venv/bin/python -u scripts/sft_map_bipole_pilot_recount.py --check >> "$LOG" 2>&1
rc=$?
echo "=== fine $(date -Is) EXIT $rc" >> "$LOG"
exit $rc
