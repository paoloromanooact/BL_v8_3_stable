#!/bin/bash
# Night 4 -> 5 Dec: daily epochs download (network only, parallel to the SFT unit). Starts at 18:00, stops at 09:00 (resumable).
cd /home/gianluca/BL_v8_3_stable || exit 1
L=reviews/TILT_WITHIN_HARP_DAILY_20261204/download_night.log
echo "$(date -Is) armed" >> $L
# start moved to now (user, 4 Dec ~13:20: no need to wait for 18:00)
echo "$(date -Is) start" >> $L
timeout --signal=INT $(( $(date -d '2026-12-05 09:00' +%s) - $(date +%s) )) nice -n 10 .venv/bin/python -u reviews/TILT_WITHIN_HARP_DAILY_20261204/download_daily.py --batch 50 --workers 3 >> $L 2>&1
echo "$(date -Is) exit $?" >> $L
