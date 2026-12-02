#!/bin/bash
# BQ-HMI, L2 full-sample fits with the time-varying Joy slope v = HN20 (rows full_sample variant 1 of the frozen manifest
# reviews/BQ_OBSERVED_MANIFEST_20261130_R3), M0 and MQ in parallel, one numeric thread each. Started 2 Dec by day with the
# user's general consent to start earlier when the machine is free.
cd /home/gianluca/BL_v8_3_stable || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
O=reviews/BQ_HMI_HN20_20261202
for M in MQ M0; do
  ( echo "start $M $(date -Is)" >> $O/STATUS.txt
    .venv/bin/python -u scripts/bq_full_posterior.py --kind L2 --model $M --v hn20 --response observed \
       --observed-manifest reviews/BQ_OBSERVED_MANIFEST_20261130_R3/META.json --chains 4 --warm 300 --keep 3000 --thin 6 \
       --beta-sd 10 --variant 1 --out $O/L2_${M}_hn20 > $O/L2_${M}_hn20.log 2>&1
    echo "$M exit $? $(date -Is)" >> $O/STATUS.txt ) &
done
wait
echo "completed $(date -Is)" >> $O/STATUS.txt
