#!/bin/bash
# BQ-HMI stage 1, L2 full-sample Bayesian fits on the observed response (after the freeze receipt 187d5d6): MQ then M0.
cd /home/gianluca/BL_v8_3_stable || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
O=reviews/BQ_HMI_OBSERVED_20261130
for M in MQ M0; do
  echo "start $M $(date -Is)" >> $O/STATUS_L2.txt
  .venv/bin/python -u scripts/bq_full_posterior.py --kind L2 --model $M --v none --response observed \
     --observed-manifest reviews/BQ_OBSERVED_MANIFEST_20261130_R3/META.json --chains 4 --warm 300 --keep 3000 --thin 6 \
     --beta-sd 10 --variant 0 --out $O/L2_$M > $O/L2_$M.log 2>&1
  echo "$M exit $? $(date -Is)" >> $O/STATUS_L2.txt
done
echo "L2 completed $(date -Is)" >> $O/STATUS_L2.txt
