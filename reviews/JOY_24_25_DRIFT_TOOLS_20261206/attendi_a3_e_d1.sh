#!/bin/bash
# D1 (Joy slow drift, amendment D1 frozen bc94c7a, receipt 79b56e2): queued after the A3 recount, never together with it
# or with Joy effects. Revised after Codex review (6 Dec, RISPOSTA_CODEX_14): starts only when
#   - the A3 unit is positively terminated (ActiveState inactive or failed; any other state or a systemctl error = wait),
#   - no Joy scenario / recount process is left,
#   - both Joy effects summaries exist and say complete: true;
# re-checks the time left after --check (never timeout 0). 6 workers, threads at 1; SIGINT at 09:00 of 7 Dec (saved
# replicates kept; the frozen code resumes in the same folder with the same manifest; a resume needs a NEW deadline).
set -u
BL=/home/gianluca/BL_v8_3_stable
JOY=$BL/reviews/JOY_24_25_EFFECTS_20261206
OUT=reviews/JOY_24_25_DRIFT_20261206
LOG=$BL/reviews/JOY_24_25_DRIFT_RUN_20261206.log
DEADLINE=$(date -d '2026-12-07 09:00' +%s)
echo "=== armato $(date -Is) (script rivisto dopo Codex); attesa: A3 terminata, nessun processo, eff24/eff48 completi" >> "$LOG"
a3_done() {
  local st
  st=$(systemctl --user show -p ActiveState --value bl-mapbip-a3-recount-20261206 2>/dev/null) || return 1
  [ "$st" = "inactive" ] || [ "$st" = "failed" ]
}
no_procs() {
  ! pgrep -f "programma_automatico_20261206.py --scenario" > /dev/null && ! pgrep -f "sft_map_bipole_pilot_recount.py" > /dev/null
}
complete() { grep -q '"complete": true' "$JOY/SUMMARY_$1.json" 2>/dev/null; }
until a3_done && no_procs; do
  [ "$(date +%s)" -ge "$DEADLINE" ] && { echo "=== scadenza senza partenza $(date -Is)" >> "$LOG"; exit 3; }
  sleep 60
done
echo "=== A3 terminata ($(systemctl --user show -p ActiveState -p Result --value bl-mapbip-a3-recount-20261206 | tr '\n' ' '))" \
     "ultima riga del log: $(tail -n 1 $BL/reviews/SFT_MAP_BIPOLE_A3_RECOUNT_20261206.log)" >> "$LOG"
if ! complete q1s2_eff24 || ! complete q1s2_eff48; then
  echo "=== effetti Joy non completi: D1 NON lanciata $(date -Is)" >> "$LOG"; exit 6
fi
[ $(( DEADLINE - $(date +%s) )) -le 600 ] && { echo "=== meno di 10 minuti alla scadenza: D1 non lanciata $(date -Is)" >> "$LOG"; exit 3; }
cd "$BL" || exit 4
echo "=== check D1 $(date -Is)" >> "$LOG"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python -u scripts/joy_24_25_drift.py --check >> "$LOG" 2>&1 \
  || { echo "=== check D1 fallito: corsa NON lanciata $(date -Is)" >> "$LOG"; exit 5; }
LEFT=$(( DEADLINE - $(date +%s) ))
[ "$LEFT" -le 600 ] && { echo "=== meno di 10 minuti dopo il check: D1 non lanciata $(date -Is)" >> "$LOG"; exit 3; }
echo "=== avvio D1 $(date -Is); limite ${LEFT} s" >> "$LOG"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /usr/bin/time -v timeout --signal=INT --kill-after=60 "$LEFT" \
  .venv/bin/python -u scripts/joy_24_25_drift.py --calibrate --reps 500 --workers 6 --out "$OUT" >> "$LOG" 2>&1
rc=$?
echo "=== fine $(date -Is) EXIT $rc" >> "$LOG"
exit $rc
