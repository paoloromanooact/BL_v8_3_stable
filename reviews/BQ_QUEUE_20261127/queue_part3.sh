#!/bin/bash
# Part 3 (Codex decision of 27 Nov): after the whole queue (pilot + bundles), particles vs replicates on the 395-record
# block, L2, ISOLATED single process, bq_smc as integrated in 3383084.
Q=/home/gianluca/BL_v8_3_stable/reviews/BQ_QUEUE_20261127
cd /home/gianluca/BL_v8_3_stable
export OMP_NUM_THREADS=1
log() { echo "$1 $(date '+%Y-%m-%d %H:%M:%S')" >> $Q/queue.log; }
until grep -q "queue completed" $Q/queue.log 2>/dev/null; do sleep 60; done
while pgrep -f "scripts/bq_" >/dev/null; do sleep 30; done            # isolated: nothing else of ours running
log "part3 start (particles vs replicates, 395 block)"
sha256sum scripts/bq_smc_particles_vs_reps.py python/sharpbl/bq_smc.py python/sharpbl/bq_core.py >> $Q/queue.log
.venv/bin/python -u scripts/bq_smc_particles_vs_reps.py --out reviews/BQ_SMC_PARTICLES_VS_REPS_20261127 --repeats 6 > $Q/6_particles_vs_reps.log 2>&1
log "6 particles_vs_reps end exit $?"
log "part3 completed"
