#!/bin/bash
# After the 30 Nov queue (particles -> SFT geometry -> S-ID warm-up): full-sample posterior on the HMI design with the
# synthetic response G1 (MQ then M0, L2, operational settings 4 x (300 + 1500), thin 6), test seeds 36_461_100 + c
# (not the reserved 36_445_xxx of the real fits). Waits on the "queue completed" line, never on pgrep.
Q=/home/gianluca/BL_v8_3_stable/reviews/QUEUE_20261130
cd /home/gianluca/BL_v8_3_stable
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
log() { echo "$1 $(date '+%Y-%m-%d %H:%M:%S')" >> $Q/queue.log; }
until grep -q "^queue completed" $Q/queue.log 2>/dev/null; do sleep 30; done
for M in MQ M0; do
  log "start full-sample posterior $M (HMI design, synthetic G1)"
  .venv/bin/python -u scripts/bq_full_posterior.py --kind L2 --model $M --response G1 --seed-base 36461100 --out reviews/BQ_FULL_POSTERIOR_HMI_SYNTH_20261130/$M > $Q/fullpost_$M.log 2>&1
  log "full-sample posterior $M end exit $?"
done
log "full-posterior queue completed"
