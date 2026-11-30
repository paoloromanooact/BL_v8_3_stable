#!/bin/bash
# After the BQ night queue (night_blocks.py writes "finished" in REPORT_NIGHT.jsonl): L1 sensitivity study of the HMI
# design (docs/BQ_POWER_L1_SPEC_20261130.md), one process, deadline 09:00 with per-replicate resume. Never before 18:00.
cd /home/gianluca/BL_v8_3_stable || exit 1
R=reviews/BQ_BLOCKS_L2_P500_20261130/REPORT_NIGHT.jsonl
until grep -q '"event": "finished"\|"event": "stop"' $R 2>/dev/null; do sleep 60; done
until [ "$(date +%s)" -ge "$(date -d '2026-11-30 18:00' +%s)" ]; do sleep 60; done
echo "power start $(date -Is)" >> reviews/QUEUE_20261130/queue.log
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 nice -n 5 .venv/bin/python -u scripts/bq_power_l1.py \
   --out reviews/BQ_POWER_L1_20261130 --reps 20 --deadline 2026-12-01T09:00 > reviews/QUEUE_20261130/power.log 2>&1
echo "power end exit $? $(date -Is)" >> reviews/QUEUE_20261130/queue.log
