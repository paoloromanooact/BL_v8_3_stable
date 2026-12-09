#!/bin/bash
# Thu 10 Dec from 09:05: once B4 + power (unit bl-b4-30-anticipo) has ended, independent recount of the 800 power replicates
# (Codex's verifica_potenza.py) -> RICONTEGGIO.json with the candidate threshold T. Writes only untracked files; T enters the
# protocol only by hand, after review. Without a complete power study it records why and stops.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
LOG=$BL/reviews/PROGRAMMA_9_11_DIC/PROGRAMMA.log; PW=reviews/BQ_D_CV30_POWER_20261209
END=$(date -d "2026-12-10 10:30" +%s)
while systemctl --user is-active --quiet bl-b4-30-anticipo.service; do
  [ "$(date +%s)" -ge "$END" ] && { echo "$(date -Is) recount: B4/power still running at 10:30 - not done" >> "$LOG"; exit 1; }
  sleep 120
done
[ -f "$PW/REPS.jsonl" ] || { echo "$(date -Is) recount: no power replicates (power not started or not reached)" >> "$LOG"; exit 0; }
[ -f "$PW/SUMMARY.json" ] || { echo "$(date -Is) recount: no final power summary - threshold not computed" >> "$LOG"; exit 0; }
.venv/bin/python reviews/BQ_D_CV30_B4_TOOLS/verifica_potenza.py "$PW/REPS.jsonl" --base-seed 37110000 > "$PW/RICONTEGGIO.json" 2>> "$LOG"
RC=$?
echo "$(date -Is) recount exit $RC (0 = 800 replicates accounted for; see $PW/RICONTEGGIO.json)" >> "$LOG"
exit "$RC"
