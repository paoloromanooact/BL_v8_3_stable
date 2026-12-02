#!/bin/bash
# Verification of the L2 configuration with 500 particles (Codex, 30 Nov): block 8, G1, M0 and MQ, cap 400, checkpoints
# 240/320/400, early stop at the first established checkpoint, one estimate per psi draw plus one control every ten per
# chain; same training settings and seeds as the weekend runs (36_403_000 + 10 c, SMC 36_403_500 + 100_000 r + i), so the
# fits equal those of the 1000-particle runs and only the particles change. Recount against the LF manifest.
# Started early (user, 30 Nov 15:1x: nothing else running); night_blocks.py still waits for 18:00 before block 3.
Q=/home/gianluca/BL_v8_3_stable/reviews/QUEUE_20261130
OUT=/home/gianluca/BL_v8_3_stable/reviews/BQ_L2_P500_B8_20261130
cd /home/gianluca/BL_v8_3_stable
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
log() { echo "$1 $(date '+%Y-%m-%d %H:%M:%S')" >> $Q/queue.log; }
until grep -q "^full-posterior queue completed" $Q/queue.log 2>/dev/null; do sleep 30; done
# day/night rule (user, 30 Nov): long runs only from 18:00, everything ends by 09:00
# 18:00 wait removed: started early at 15:1x on the user's request (30 Nov), still one SMC run at a time
mkdir -p $OUT
for M in M0 MQ; do
  D=$OUT/b8_G1_r0_L2_${M}_none
  log "start p500 $M (block 8, G1, L2)"
  .venv/bin/python -u scripts/bq_cv_psi_smc.py --kind L2 --model $M --v none --block-id 8 --response G1 --response-rep 0 \
      --chains 4 --warm 300 --keep 1500 --thin 6 --particles 500 --smc-reps 1 --repeat-every 10 --extra-reps 1 \
      --checkpoints 240,320,400 --budget-draws 400 --stop-when-established 240 --budget-hours 12 --deadline 2026-12-01T09:00 --deadline-margin-min 10 --out $D > $D.log 2>&1
  log "p500 $M end exit $?"
  .venv/bin/python scripts/bq_cv_check_run.py $D --manifest reviews/BQ_WEEKEND_20261127/preflight_lf > $D.check.json 2>&1
  log "p500 $M check exit $?"
done
log "p500 queue completed"
