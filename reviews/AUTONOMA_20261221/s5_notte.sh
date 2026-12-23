#!/bin/bash
# S5 (docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md, frozen 23/12): night run of S5-SSN and S5-Br up to the summaries (no fit:
# the fit comes after the recounts of Claude and Codex). Launched every 30 min by the timer bl-s5-notte; does nothing unless
#  - D3-R has nothing left to do (D1_NON_PROCEDE or D1B_DONE): D1b keeps the precedence (protocol § 5);
#  - the D3 lock is free (never together with D3-R);
#  - the time is between 18:00 and 02:00 (start window; ~6 h of work).
# Resumes by key (replicate files are append-only by seed). Status in results/EQ8_SSN/S5_LONG/NIGHT_STATUS.
set -u
cd /home/gianluca/BL_v8_3_stable || exit 1
PY=.venv/bin/python
OUT=results/EQ8_SSN/S5_LONG
OUTB=results/EQ8_HMI/S5_BR_LONG
st() { echo "$(date -Iseconds) $*" >> "$OUT/NIGHT_STATUS"; }
[ -e "$OUT/S5_DONE" ] && exit 0
exec 8> "$OUT/run.lock"
flock -n 8 || exit 0                                     # an S5 run is already going
D3=results/EQ8_D3
if [ ! -e "$D3/D1_NON_PROCEDE" ] && [ ! -e "$D3/D1B_DONE" ]; then exit 0; fi   # D1/D1b precedence
exec 9> "$D3/run.lock"
flock -n 9 || exit 0                                     # D3 still holds the machine
h=$(date +%H)
if [ "$h" -lt 18 ] && [ "$h" -ge 2 ]; then exit 0; fi
st "avvio"
# repair: drop a truncated last line of an append-only replicate file (interruption during a write); counted in the status
repair() {
    [ -e "$1" ] || return 0
    $PY - "$1" <<'PYX' || { st "riparazione di $1 fallita"; exit 9; }
import json, sys
p = sys.argv[1]
text = open(p).read()
lines = text.split("\n")
idx = [i for i, l in enumerate(lines) if l.strip()]
good, bad = [], 0
for i in idx:
    try:
        json.loads(lines[i]); good.append(lines[i])
    except ValueError:
        if i == idx[-1]:
            bad = 1                                   # only the last non-empty line may be truncated
        else:
            sys.exit(f"{p}: corrupted line {i} not at the end")
if bad or (good and not text.endswith("\n")):
    open(p, "w").write("\n".join(good) + "\n")
    print(f"{p}: dropped {bad} truncated line(s), final newline ensured")
PYX
}
# proceed flag of a precheck file: 0 = proceed, 10 = no hemisphere calibrated, anything else = read/validation error (stop)
proceed() {
    $PY -c "import json,sys; r=json.load(open('$1')); v=r['proceed']; assert isinstance(v,bool); assert v == any(l['calibrated'] is True for l in r['levels'].values()); sys.exit(0 if v else 10)"
}
if [ ! -e "$OUT/SSN_DONE" ]; then
repair "$OUT/REPLICATES_S5.jsonl"; repair "$OUT/REPLICATES_S5_CROSS.jsonl"
if [ ! -e "$OUT/PRECHECK_S5.json" ]; then
    $PY -u scripts/eq8_s5_long_smoothing.py precheck --procs 14 >> "$OUT/run.log" 2>&1 || { st "SSN precheck errore $?"; exit 2; }
    st "SSN precheck fatto"
fi
proceed "$OUT/PRECHECK_S5.json"; pr=$?
if [ $pr -ne 0 ] && [ $pr -ne 10 ]; then st "SSN: PRECHECK_S5.json illeggibile o non valido (codice $pr): mi fermo"; exit 10; fi
if [ $pr -eq 0 ]; then
    $PY -u scripts/eq8_s5_long_smoothing.py power --procs 14 >> "$OUT/run.log" 2>&1 || { st "SSN power errore $?"; exit 3; }
    st "SSN power fatto"
    $PY -u scripts/eq8_s5_long_smoothing.py cross --procs 14 >> "$OUT/run.log" 2>&1 || { st "SSN cross errore $?"; exit 4; }
    st "SSN cross fatto"
    $PY -u scripts/eq8_s5_long_smoothing.py summary >> "$OUT/run.log" 2>&1 || { st "SSN summary errore $?"; exit 5; }
    st "SSN riepiloghi fatti"
else
    st "SSN: verifica preliminare non calibrata in entrambi gli emisferi, potenza non eseguita (esito registrato)"
fi
touch "$OUT/SSN_DONE" || { st "marcatore SSN_DONE non scritto"; exit 11; }
fi
repair "$OUTB/REPLICATES_S5_BR.jsonl"
if [ ! -e "$OUTB/PRECHECK_S5_BR.json" ]; then
    $PY -u scripts/eq8_s5_br_long_smoothing.py precheck --procs 14 >> "$OUTB/run.log" 2>&1 || { st "Br precheck errore $?"; exit 6; }
    st "Br precheck fatto"
fi
proceed "$OUTB/PRECHECK_S5_BR.json"; pr=$?
if [ $pr -ne 0 ] && [ $pr -ne 10 ]; then st "Br: PRECHECK_S5_BR.json illeggibile o non valido (codice $pr): mi fermo"; exit 12; fi
if [ $pr -eq 0 ]; then
    $PY -u scripts/eq8_s5_br_long_smoothing.py power --procs 14 >> "$OUTB/run.log" 2>&1 || { st "Br power errore $?"; exit 7; }
    st "Br power fatto"
    $PY -u scripts/eq8_s5_br_long_smoothing.py summary >> "$OUTB/run.log" 2>&1 || { st "Br summary errore $?"; exit 8; }
    st "Br riepiloghi fatti"
else
    st "Br: verifica preliminare non calibrata, potenza non eseguita (esito registrato)"
fi
touch "$OUT/S5_DONE" || { st "marcatore S5_DONE non scritto"; exit 13; }
st "S5 completato fino ai riepiloghi; fit dopo i riconteggi"
exit 0
