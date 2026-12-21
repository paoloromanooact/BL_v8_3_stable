#!/bin/bash
# D-L, corsa notturna D1 -> D1b ripresa per chiave (protocollo docs/PROTOCOL_EQ8_D_L.md, rev. 5 congelata).
# Lanciata da unità systemd con RuntimeMaxSec fino alle 08:55; ogni sera alle 18:00 riparte da dove si era fermata.
# Scrive lo stato in results/EQ8_D_L/NIGHT_STATUS; con D1B_DONE o D1_NON_PROCEDE presenti non fa più nulla.
set -u
cd /home/gianluca/BL_v8_3_stable || exit 1
OUT=results/EQ8_D_L
mkdir -p "$OUT"
st() { echo "$(date -Iseconds) $*" >> "$OUT/NIGHT_STATUS"; }
if [ -e "$OUT/D1B_DONE" ] || [ -e "$OUT/D1_NON_PROCEDE" ]; then st "nulla da fare"; exit 0; fi
st "avvio"
python3 -u scripts/eq8_dl_dynamo.py d1 --procs 14 >> "$OUT/d1.log" 2>&1
rc=$?
st "d1 exit $rc"
[ $rc -eq 0 ] || exit $rc
if ! python3 -c "import json,sys; sys.exit(0 if json.load(open('$OUT/D1_ADEQUACY.json'))['proceed'] else 1)"; then
    touch "$OUT/D1_NON_PROCEDE"; st "D1 non procede (modello inadeguato o non calibrato): D1b non si esegue"; exit 0
fi
python3 -u scripts/eq8_dl_dynamo.py d1b --procs 14 >> "$OUT/d1b.log" 2>&1
rc=$?
st "d1b exit $rc"
[ $rc -eq 0 ] && [ -s "$OUT/D1B_SUMMARY.json" ] && touch "$OUT/D1B_DONE" && st "D1b completato"
exit $rc
