#!/bin/bash
# Night 10 -> 11 Dec from 18:00: observed D3 - D1 with 30 blocks (reviews/BQ_D_CV30_OBS_TOOLS/lancia_osservato.sh, deadline
# Fri 11 Dec 09:00). Waits up to 20:00 for other bl-* jobs to end; the launcher and every job re-check the frozen receipt
# (threshold T, approval, code, clean tree): without the receipt nothing reads the tilt and the reason is logged.
BL=/home/gianluca/BL_v8_3_stable; cd "$BL" || exit 1
LOG=$BL/reviews/PROGRAMMA_9_11_DIC/PROGRAMMA.log; WAIT=$(date -d "2026-12-10 20:00" +%s)
[ -f docs/PROTOCOL_BQ_D_CV30_FREEZE.json ] || { echo "$(date -Is) D3-D1 NOT started: protocol not frozen (no receipt)" >> "$LOG"; exit 0; }
while OTHER=$(systemctl --user list-units --state=active --plain --no-legend 'bl-*' | awk '{print $1}' | grep '\.service$' | grep -v -E '^bl-(cv30-oss|prog-d3d1)'); [ -n "$OTHER" ]; do
  [ "$(date +%s)" -ge "$WAIT" ] && { echo "$(date -Is) D3-D1 NOT started: still active at 20:00: $(echo $OTHER)" >> "$LOG"; exit 0; }
  sleep 300
done
echo "$(date -Is) D3-D1 night run started" >> "$LOG"
exec "$BL/reviews/BQ_D_CV30_OBS_TOOLS/lancia_osservato.sh" "2026-12-11 09:00"
