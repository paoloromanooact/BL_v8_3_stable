#!/bin/bash
# 3-hourly SHARP maps (Gianluca, 28 Dec 2026). Network only; resumable; retries until complete (max 20 passes).
cd /home/gianluca/BL_v8_3_stable || exit 1
L=reviews/DOWNLOAD_3H_20261228/download.log
for pass in $(seq 1 20); do
  echo "$(date -Is) pass $pass start" >> $L
  nice -n 10 .venv/bin/python -u reviews/DOWNLOAD_3H_20261228/download_3h.py --batch 50 --workers 3 >> $L 2>&1
  rc=$?; echo "$(date -Is) pass $pass exit $rc" >> $L
  [ $rc -eq 0 ] && { echo "$(date -Is) FINITO" >> $L; exit 0; }
  sleep 600
done
echo "$(date -Is) FERMO after 20 passes" >> $L
