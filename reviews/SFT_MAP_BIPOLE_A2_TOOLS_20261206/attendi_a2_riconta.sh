#!/bin/bash
# Waits for the A2 run unit to end, then runs the recount only if the run wrote its products and declared itself valid.
cd /home/gianluca/BL_v8_3_stable
LOG=reviews/SFT_MAP_BIPOLE_A2_RUN_20261206.log
REC=reviews/SFT_MAP_BIPOLE_A2_RECOUNT_20261206.log
while systemctl --user is-active --quiet bl-mapbip-a2-20261206; do sleep 60; done
echo "=== A2 finita $(date -Is)" >> $REC
if [ -f results/SFT_MAP_BIPOLE_PILOT_A2/META.json ] && grep -q 'run valid True' $LOG; then
  echo "=== riconteggio --check $(date -Is)" >> $REC
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -u scripts/sft_map_bipole_pilot_recount.py --check >> $REC 2>&1
  echo "RECOUNT_EXIT $? $(date -Is)" >> $REC
else
  echo "A2 senza prodotti o non valida: riconteggio NON lanciato" >> $REC
fi
