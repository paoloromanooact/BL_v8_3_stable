#!/bin/bash
# Continuation of queue.sh (27 Nov 2026, Claude): the probe's old per-process rule chose 1 process; restart the S-ID
# sizing pilot (resume: finished chains are kept) with 12 processes, the best total throughput measured by the probe
# (3_probe.log: 1 / 8 / 12 / 16 processes -> throughput 1.0 / 3.4 / 3.8 / 3.2), then step 5.
Q=/home/gianluca/BL_v8_3_stable/reviews/BQ_QUEUE_20261127
cd /home/gianluca/BL_v8_3_stable
export OMP_NUM_THREADS=1
log() { echo "$1 $(date '+%Y-%m-%d %H:%M:%S')" >> $Q/queue.log; }
log "part2 start (pilot resumed with 12 processes)"
.venv/bin/python -u scripts/bq_sizing_pilot.py --out reviews/BQ_SIZING_PILOT_20261127 --reps 2 --procs 12 > $Q/4_pilot_part2.log 2>&1
log "4 pilot end exit $?"
.venv/bin/python -u scripts/bq_export_pilot_bundle.py --pilot reviews/BQ_SIZING_PILOT_20261127 --out reviews/BQ_PILOT_BUNDLES_20261127 \
    --per-chain 5 --cases G1:0:0,G1:0:1,G3:0:1,G4:0:1 > $Q/5_bundles.log 2>&1
log "5 bundles end exit $?"
log "queue completed"
