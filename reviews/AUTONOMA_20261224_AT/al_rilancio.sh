#!/bin/bash
# A-L relaunch (attempt 2) after the stop at 06:38:53 of 25/12 (code 1, frozen audit hook vs S5 lock path): execution note
# docs/EQ8_AL_NOTA_ESECUZIONE_LOCK.md, only after Codex ACCETTO. Frozen protocol and code unchanged; the launcher
# scripts/eq8_al_launch.py takes the S5 lock before the frozen module is imported. Same chain conditions as al_attende_at.sh
# (checked again by the frozen chain_check under the lock). Writes its own exit code in al_corsa.log.
cd /home/gianluca/BL_v8_3_stable || exit 1
LOG=reviews/AUTONOMA_20261224_AT/al_corsa.log
ATLOG=reviews/AUTONOMA_20261224_AT/at_corsa.log
echo "$(date -Is) rilancio di A-L, tentativo 2 (nota docs/EQ8_AL_NOTA_ESECUZIONE_LOCK.md; lanciatore scripts/eq8_al_launch.py)" >> "$LOG"
last=$(grep -v '^\s*$' "$ATLOG" | tail -1)
if ! [[ "$last" =~ A-T\ terminato\ con\ codice\ 0[[:space:]]*$ ]]; then
  echo "$(date -Is) A-T non terminato con codice 0: A-L non parte" >> "$LOG"
  echo "$(date -Is) A-L terminato con codice 90" >> "$LOG"
  exit 90
fi
# archive the log of attempt 1 (only the refused line, no product written): A-T-V refuses an A-L run.log with "A-L refused"
if [ -e results/EQ8_AL/run.log ] && grep -q "A-L refused: forbidden input opened (results/EQ8_SSN/S5_LONG/run.lock)" results/EQ8_AL/run.log; then
  if [ -e results/EQ8_AL/RUN_STARTED ] || [ -e results/EQ8_AL/RESPONSE_OPENED ]; then
    echo "$(date -Is) stato inatteso (RUN_STARTED o RESPONSE_OPENED presenti con il log del tentativo 1): A-L non parte" >> "$LOG"
    echo "$(date -Is) A-L terminato con codice 91" >> "$LOG"
    exit 91
  fi
  mv -n results/EQ8_AL/run.log results/EQ8_AL/run_tentativo1_20261225_063853.log || { echo "$(date -Is) A-L terminato con codice 92" >> "$LOG"; exit 92; }
fi
.venv/bin/python -u scripts/eq8_al_launch.py run --procs 12 >> results/EQ8_AL/run.log 2>&1
rc=$?
echo "$(date -Is) A-L terminato con codice $rc" >> "$LOG"
exit $rc
