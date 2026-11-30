#!/bin/bash
# Chain after the 500/1000 particles comparison (agreed order, 30 Nov): (1) SFT all-cells geometry from headers only,
# (2) S-ID warm-up comparison 300 vs 1000 (8 single-thread slice processes, alone). Waits on the particles META status
# (completed or failed) and on the geometry end line, never on pgrep.
Q=/home/gianluca/BL_v8_3_stable/reviews/QUEUE_20261130
cd /home/gianluca/BL_v8_3_stable
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
log() { echo "$1 $(date '+%Y-%m-%d %H:%M:%S')" >> $Q/queue.log; }
log "waiting for the particles comparison"
until python3 -c "import json,sys; m=json.load(open('reviews/BQ_SMC_PARTICLES_500_20261130/META.json')); sys.exit(0 if m['status']!='running' else 1)" 2>/dev/null; do sleep 30; done
sleep 5
log "particles done; start SFT all-cells geometry"
.venv/bin/python -u scripts/sft_observed_tobs_check.py --all-cells-geometry --out reviews/SFT_OBSERVED_TOBS_ALLCELLS_20261130 > $Q/geometry.log 2>&1
log "geometry end exit $?"
log "start S-ID warm-up comparison"
bash reviews/BQ_SID_WARMUP_20261130/run.sh > $Q/warmup.log 2>&1
log "warm-up end exit $?"
log "queue completed"
