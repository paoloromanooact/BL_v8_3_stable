#!/bin/bash
# BQ-D A3, night 4 -> 5 Dec 2026 (user's go, 2 Dec). 20 jobs (10 blocks x D1/D3), longest first, 6 in parallel,
# one numeric thread each. Waits until 18:00 on 4 Dec and for any SFT / BQ-D section-5 process to end.
set -u
cd /home/gianluca/BL_v8_3_stable
Q=reviews/QUEUE_20261204; OUT=reviews/BQ_D_A3_OBSERVED_20261204; LOG=$Q/a3_night.log
RECEIPT=reviews/BQ_D_A3_FREEZE_20261202/RECEIPT.json; SHA=$(cut -d' ' -f1 reviews/BQ_D_A3_FREEZE_20261202/RECEIPT.sha256)
DEADLINE=2026-12-05T08:50:00+01:00
log() { echo "$(date -Iseconds) $*" >> $LOG; }
log "armed for 2026-12-04 18:00 -> 2026-12-05 08:50, receipt $SHA"
start=$(date -d "2026-12-04 18:00:00" +%s)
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
' < $Q/a3_jobs.txt
log "all jobs ended"
