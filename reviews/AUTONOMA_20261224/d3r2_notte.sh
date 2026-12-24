#!/bin/bash
# D3-R2 (docs/PROTOCOL_EQ8_D3R2.md), night run D1 -> D1b resumed by key; copy of d3_notte.sh (D3-R) with the D3-R2 driver
# and products. Launched by a systemd unit with RuntimeMaxSec up to 08:55; every evening at 18:00 it resumes where it stopped
# (timer bl-d3r2-notte). Common lock with D3-R and S5: results/EQ8_D3/run.lock. Status in results/EQ8_D3R2/NIGHT_STATUS;
# with D1B_DONE, D1_NON_PROCEDE or D3R2_CHIUSO present it does nothing; after D1 it stops (D1_PROCEDE) and D1b starts only
# when the session has written RICONTEGGI_D1_OK after the two concordant recounts of D1 (Codex, D3R2_PROT_R1).
set -u
cd /home/gianluca/BL_v8_3_stable || exit 1
OUT=results/EQ8_D3R2
mkdir -p "$OUT"
st() { echo "$(date -Iseconds) $*" >> "$OUT/NIGHT_STATUS"; }
exec 9> results/EQ8_D3/run.lock
flock -n 9 || { st "un'altra corsa D3 o S5 tiene il lock: non parto"; exit 0; }
if [ -e "$OUT/D1B_DONE" ] || [ -e "$OUT/D1_NON_PROCEDE" ] || [ -e "$OUT/D3R2_CHIUSO" ]; then st "nulla da fare"; exit 0; fi
h=$(date +%H%M)
if [ "$h" -ge 0855 ] && [ "$h" -lt 1800 ]; then st "fuori dalla finestra 18:00-08:55: non parto"; exit 0; fi
if [ -e "$OUT/D1_PROCEDE" ] && [ ! -e "$OUT/RICONTEGGI_D1_OK" ]; then st "D1 procede: D1b attende i due riconteggi concordi di D1 (RICONTEGGI_D1_OK)"; exit 0; fi
st "avvio"
if [ ! -e "$OUT/D1_PROCEDE" ]; then
    python3 -u scripts/eq8_d3r2_dynamo.py d1 --procs 14 >> "$OUT/d1.log" 2>&1
    rc=$?
    st "d1 exit $rc"
    [ $rc -eq 0 ] || exit $rc
    # validated D1 summary: stage D1 and boolean proceed (Codex, D3R2_PROT_R1)
    python3 -c "
import json, sys
r = json.load(open('$OUT/D1_ADEQUACY.json'))
if r.get('stage') != 'D1' or not isinstance(r.get('proceed'), bool):
    sys.exit(3)
sys.exit(0 if r['proceed'] else 10)"
    pr=$?
    if [ $pr -eq 10 ]; then
        touch "$OUT/D1_NON_PROCEDE"; st "D1 non procede (fit fallito, modello inadeguato, non calibrato o fit instabile): D1b non si esegue"; exit 0
    elif [ $pr -ne 0 ]; then
        st "D1_ADEQUACY.json illeggibile o non valido (codice $pr)"; exit 3
    fi
    touch "$OUT/D1_PROCEDE"; st "D1 procede: mi fermo; D1b parte solo dopo i due riconteggi concordi di D1 (RICONTEGGI_D1_OK)"; exit 0
fi
python3 -u scripts/eq8_d3r2_dynamo.py d1b --procs 14 >> "$OUT/d1b.log" 2>&1
rc=$?
st "d1b exit $rc"
[ $rc -eq 0 ] || exit $rc
if python3 -c "import json; r=json.load(open('$OUT/D1B_SUMMARY.json')); assert r['stage']=='D1b' and 'power' in r and isinstance(r['calibrated'], bool)"; then
    touch "$OUT/D1B_DONE"; st "D1b completato, riepilogo valido"
else
    st "D1b: validazione del riepilogo fallita"; exit 4
fi
exit 0
