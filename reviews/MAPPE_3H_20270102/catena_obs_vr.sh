#!/bin/bash
# Waits for the full inventory (unit bl-inventario-3h) to end, then fetches OBS_VR for the intact slots (3H0 § 1.3).
cd /home/gianluca/BL_v8_3_stable
while systemctl --user is-active -q bl-inventario-3h; do sleep 30; done
echo "$(date '+%F %T') inventory ended: $(systemctl --user show bl-inventario-3h -p Result --value)"
if grep -q '"status_counts"' reviews/MAPPE_3H_20270102/inventario.log; then
  .venv/bin/python reviews/MAPPE_3H_20270102/fetch_obs_vr.py --workers 3 > reviews/MAPPE_3H_20270102/fetch_obs_vr.log 2>&1
  echo "$(date '+%F %T') fetch exit $?"
else
  echo "$(date '+%F %T') inventory summary missing: fetch not started"
fi
