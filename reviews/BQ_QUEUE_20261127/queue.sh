#!/bin/bash
# BQ-HMI development queue of 27 Nov 2026 (Claude). Runs detached (setsid nohup) and survives the end of the session.
# Rule of 27 Nov: one memory-bandwidth-heavy job at a time; parallel width chosen by a probe.
#   1) SMC benchmark completion on the 395-record block (L1/L2/L3 x 8, one process; canonical seeds = original run)
#   2) log-lambda grid 200 vs 400 points on the 395 block (one process, 4 paired replicates)
#   3) concurrency probe (1 vs 16/12/8 processes of the slice sampler; >= 60 % speed)
#   4) S-ID sizing pilot with the recommended number of processes
#   5) export of thinned pilot draws + Codex's independent dense recount
# Logs in this directory; queue.log has start/end times, exit codes and the SHA-256 of the sources at start.
Q=/home/gianluca/BL_v8_3_stable/reviews/BQ_QUEUE_20261127
cd /home/gianluca/BL_v8_3_stable
export OMP_NUM_THREADS=1
log() { echo "$1 $(date '+%Y-%m-%d %H:%M:%S')" >> $Q/queue.log; }
log "start"
sha256sum python/sharpbl/bq_smc.py python/sharpbl/bq_core.py python/sharpbl/bq_cv.py python/sharpbl/bq_cvpred.py python/sharpbl/bq_diag.py \
    python/sharpbl/bq_export.py scripts/bq_smc_stability.py scripts/bq_l2_grid_refine.py scripts/bq_l2_resolution_compare.py \
    scripts/bq_concurrency_probe.py scripts/bq_sizing_pilot.py scripts/bq_identifiability_pilot.py scripts/bq_export_pilot_bundle.py \
    reviews/BQ_L2_RESOLUTION_20261127/bq_smc_revised.py >> $Q/queue.log
.venv/bin/python -u scripts/bq_smc_stability.py --out reviews/BQ_SMC_STABILITY_395_20261127 --sizes 395 --kinds L1,L2,L3 --reps 8 --particles 1000 > $Q/1_benchmark395.log 2>&1
log "1 benchmark395 end exit $?"
.venv/bin/python -u scripts/bq_l2_grid_refine.py --res reviews/BQ_L2_RESOLUTION_20261127 --out reviews/BQ_L2_GRID_REFINE_20261127 --size 395 --reps 4 --procs 1 > $Q/2_grid400.log 2>&1
log "2 grid400 end exit $?"
.venv/bin/python -u scripts/bq_concurrency_probe.py --procs 16,12,8 --iters 30 > $Q/3_probe.log 2>&1
P=$(grep RECOMMENDED_PROCS $Q/3_probe.log | awk '{print $2}')
[ -z "$P" ] && P=8
log "3 probe end: procs $P"
.venv/bin/python -u scripts/bq_sizing_pilot.py --out reviews/BQ_SIZING_PILOT_20261127 --reps 2 --procs $P > $Q/4_pilot.log 2>&1
log "4 pilot end exit $?"
.venv/bin/python -u scripts/bq_export_pilot_bundle.py --pilot reviews/BQ_SIZING_PILOT_20261127 --out reviews/BQ_PILOT_BUNDLES_20261127 \
    --per-chain 5 --cases G1:0:0,G1:0:1,G3:0:1,G4:0:1 > $Q/5_bundles.log 2>&1
log "5 bundles end exit $?"
log "queue completed"
