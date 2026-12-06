#!/bin/bash
# BQ-D A3, night 3 -> 4 Dec 2026 (user's go, 3 Dec evening), run from the clean worktree at the freeze commit 189c9fb: in the main tree docs/SEED_REGISTRY.md was extended after the freeze (R1-R5 seeds) and the gate refused. Same jobs and command as a3_night.sh.
# one numeric thread each. Waits until 18:00 on 4 Dec and for any SFT / BQ-D section-5 process to end.
set -u
cd /home/gianluca/BL_wt_a3
Q=reviews/QUEUE_20261203_A3; OUT=reviews/BQ_D_A3_OBSERVED_20261203; LOG=$Q/a3_night.log
RECEIPT=reviews/BQ_D_A3_FREEZE_20261202/RECEIPT.json; SHA=$(cut -d' ' -f1 reviews/BQ_D_A3_FREEZE_20261202/RECEIPT.sha256)
DEADLINE=2026-12-04T08:50:00+01:00
log() { echo "$(date -Iseconds) $*" >> $LOG; }
log "armed for 2026-12-03 now -> 2026-12-04 08:50 (moved from 4->5 Dec), receipt $SHA"
start=$(date +%s)
while [ "$(date +%s)" -lt "$start" ]; do sleep 60; done
busy() { ps -eo args= | awk '$1 ~ /python/ && /sft_observed_dev_run|run_bqd_night|bq_d_synth/ {f=1} END {exit !f}'; }
while busy; do log "waiting: another night job is running"; sleep 300; done
mkdir -p $OUT
log "start"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
xargs -P 6 -L 1 bash -c '
  .venv/bin/python scripts/bq_d_a3_observed.py --receipt '"$RECEIPT"' --receipt-sha256 '"$SHA"' \
    --block $0 --model $1 --out '"$OUT"'/block$0_$1 --deadline '"$DEADLINE"' \
    > '"$OUT"'/block$0_$1.out 2> '"$OUT"'/block$0_$1.err
  echo "$(date -Iseconds) block $0 $1 exit $?" >> '"$LOG"'
' < /home/gianluca/BL_v8_3_stable/reviews/QUEUE_20261204/a3_jobs.txt
log "all jobs ended"
