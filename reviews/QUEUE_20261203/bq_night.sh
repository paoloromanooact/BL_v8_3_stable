#!/bin/bash
# BQ night 3 -> 4 Dec 2026 (Codex and user, 2 Dec): first the registered synthetic verification of BQ-D §5 (100 replicates,
# scripts/bq_d_synth.py --reps 20), deadline 09:00 with per-replicate resume. Not before 18:00 of 3 Dec; refused if an SFT
# or BQ process is running (exclusive night). Out-of-sample validation (appendix to BQ-D) starts only when its protocol is
# frozen and its runs fit the remaining window: not armed here.
cd /home/gianluca/BL_v8_3_stable || exit 1
Q=reviews/QUEUE_20261203
log() { echo "$(date -Is) $*" >> $Q/bq_night.log; }
log "armed for the night 2026-12-03 18:00 -> 2026-12-04T09:00"
until [ "$(date +%s)" -ge "$(date -d '2026-12-03 18:00' +%s)" ]; do sleep 60; done
if ps -eo args | grep -E "sft_observed_dev_run\.py|bq_cv_psi_smc\.py|bq_full_posterior\.py|bq_d_synth\.py|bq_power_l1\.py" | grep -v grep >/dev/null; then
  log "NOT STARTED: an SFT or BQ process is running (exclusive night)"; exit 2
fi
log "MemAvailable $(awk '/MemAvailable/{printf "%.1f", $2/1048576}' /proc/meminfo) GiB; git $(git rev-parse --short HEAD)"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 nice -n 5 \
  .venv/bin/python -u scripts/bq_d_synth.py --out reviews/BQ_D_SYNTH_20261203 --reps 20 --deadline 2026-12-04T09:00 >> $Q/bq_d_synth.out 2>&1
log "bq_d_synth exit $?"
log "bq night completed"
