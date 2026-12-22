#!/bin/bash
# M-AQ (legge delle osservazioni estesa), corsa notturna D1 -> D1b ripresa per chiave (protocollo docs/PROTOCOL_EQ8_D_MAQ.md).
# Lanciata da unità systemd con RuntimeMaxSec fino alle 08:55; ogni sera alle 18:00 riparte da dove si era fermata.
# Scrive lo stato in results/EQ8_D_MAQ/NIGHT_STATUS; con D1B_DONE o D1_NON_PROCEDE presenti non fa più nulla.
set -u
cd /home/gianluca/BL_v8_3_stable || exit 1
OUT=results/EQ8_D_MAQ
mkdir -p "$OUT"
st() { echo "$(date -Iseconds) $*" >> "$OUT/NIGHT_STATUS"; }
if [ -e "$OUT/D1B_DONE" ] || [ -e "$OUT/D1_NON_PROCEDE" ]; then st "nulla da fare"; exit 0; fi
h=$(date +%H%M)
if [ "$h" -ge 0855 ] && [ "$h" -lt 1800 ]; then st "fuori dalla finestra 18:00-08:55: non parto"; exit 0; fi
st "avvio"
python3 -u scripts/eq8_maq_dynamo.py d1 --procs 14 >> "$OUT/d1.log" 2>&1
rc=$?
st "d1 exit $rc"
[ $rc -eq 0 ] || exit $rc
python3 -c "import json,sys; sys.exit(0 if json.load(open('$OUT/D1_ADEQUACY.json'))['proceed'] is True else 10)"
pr=$?
if [ $pr -eq 10 ]; then
    touch "$OUT/D1_NON_PROCEDE"; st "D1 non procede (fit fallito, modello inadeguato, non calibrato o fit instabile): D1b non si esegue"; exit 0
elif [ $pr -ne 0 ]; then
    st "errore di lettura di D1_ADEQUACY.json (codice $pr)"; exit 3
fi
python3 -u scripts/eq8_maq_dynamo.py d1b --procs 14 >> "$OUT/d1b.log" 2>&1
rc=$?
st "d1b exit $rc"
[ $rc -eq 0 ] || exit $rc
if python3 -c "import json; r=json.load(open('$OUT/D1B_SUMMARY.json')); assert r['stage']=='D1b' and 'power' in r and 'calibrated' in r"; then
    touch "$OUT/D1B_DONE"; st "D1b completato, riepilogo valido"
else
    st "D1b: validazione del riepilogo fallita"; exit 4
fi
exit 0
