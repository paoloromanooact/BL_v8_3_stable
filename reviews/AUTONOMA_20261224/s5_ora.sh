#!/bin/bash
# S5 (docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md, frozen 23/12): night run of S5-SSN and S5-Br up to the summaries (no fit:
# the fit comes after the recounts of Claude and Codex). Launched every 30 min by the timer bl-s5-notte; does nothing unless
#  - D3-R2 is closed (24/12, decision of Gianluca of 23/12 17:55: D3-R2 replaces the exploratory fit of D3-R, which is not
#    run): results/EQ8_D3R2/D1_NON_PROCEDE, results/EQ8_D3R2/D1B_DONE or results/EQ8_D3R2/D3R2_CHIUSO (written by the
#    session if D3-R2 is closed without D1, e.g. if it is not frozen); D1b of D3-R2 keeps the precedence (protocol § 5);
#  - the common D3 lock results/EQ8_D3/run.lock is free (never together with D3-R or D3-R2);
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
R2=results/EQ8_D3R2
# D3-R2 first (realigned 24/12, Codex review D3R2_S5): D1 of D3-R2 not proceeding, D1b of D3-R2 done, or D3-R2 closed
if [ ! -e "$R2/D1_NON_PROCEDE" ] && [ ! -e "$R2/D1B_DONE" ] && [ ! -e "$R2/D3R2_CHIUSO" ]; then exit 0; fi
exec 9> "$D3/run.lock"
flock -n 9 || exit 0                                     # D3 still holds the machine
h=$(date +%H)
# daytime start requested by Gianluca on 24/12 ~14:00: no start-window check
st "avvio diurno (richiesta di Gianluca 24/12, copia s5_ora.sh dello script notturno)"
# hard stop at 08:55 (long runs only at night): every step runs under timeout; SIGINT lets the driver's Pool terminate its
# workers, replicates are append-only by seed and resume the next night (a truncated last line is repaired at start)
DEADLINE=$(date -d "tomorrow 08:55" +%s)   # daytime start 24/12: deadline is tomorrow 08:55
run() {   # run a step until the deadline; exit 0 (resume next night) if the deadline stops it
    local rem=$(( DEADLINE - $(date +%s) ))
    if [ $rem -le 60 ]; then st "scadenza 08:55: mi fermo, riprendo la notte dopo"; exit 0; fi
    timeout -s INT -k 120 $rem "$@"
    local rc=$?
    if [ $rc -eq 124 ] || [ $rc -eq 137 ]; then
        if [ "$(date +%s)" -ge $(( DEADLINE - 5 )) ]; then
            st "fermato dalla scadenza 08:55 durante: $*; riprende la notte dopo"; exit 0
        fi
        st "terminato in anticipo (codice $rc, non per scadenza) durante: $*: mi fermo"; exit 16
    fi
    return $rc
}
# repair: drop a truncated last line of an append-only replicate file (interruption during a write); counted in the status
repair() {
    [ -e "$1" ] || return 0
    run $PY - "$1" <<'PYX' || { st "riparazione di $1 fallita"; exit 9; }
import json, os, sys, tempfile
p = sys.argv[1]
text = open(p).read()
lines = text.split("\n")
idx = [i for i, l in enumerate(lines) if l.strip()]
good, bad = [], 0
for i in idx:
    try:
        json.loads(lines[i]); good.append(lines[i])
    except ValueError:
        if i == idx[-1] and not text.endswith("\n"):
            bad = 1                                   # only an unterminated last line may be a truncated write
        else:
            sys.exit(f"{p}: corrupted line {i} (complete or not final): manual check needed")
if bad or (good and not text.endswith("\n")):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(p)), prefix=".repair_")
    with os.fdopen(fd, "w") as fh:
        fh.write("\n".join(good) + "\n")
        fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp, p)                                # atomic on the same filesystem
    print(f"{p}: dropped {bad} truncated line(s), final newline ensured")
PYX
}
# proceed flag of a precheck file: 0 = proceed, 10 = no hemisphere calibrated, anything else = read/validation error (stop)
proceed() {   # $1 precheck file, $2 expected primary levels (comma separated)
    run $PY - "$1" "$2" <<'PYP'
import json, sys
def bad(msg):
    print(msg, file=sys.stderr); sys.exit(1)
try:
    r = json.load(open(sys.argv[1]))
except (OSError, ValueError) as e:
    bad(f"precheck unreadable: {e}")
want = set(sys.argv[2].split(","))
v, lv = r.get("proceed"), r.get("levels")
if not isinstance(v, bool) or not isinstance(lv, dict) or set(lv) != want:
    bad("levels or proceed malformed")
cal = [lv[k].get("calibrated") if isinstance(lv[k], dict) else None for k in sorted(want)]
if not all(isinstance(c, bool) for c in cal):
    bad("calibrated not boolean")
if v != any(cal):
    bad("proceed inconsistent with calibrated flags")
sys.exit(0 if v else 10)
PYP
}
# generator archive interrupted while being written: move it aside (the driver rebuilds it deterministically from the
# observed response; replicates are kept)
fix_generator() {   # $1 generator, $2 precheck, $3 expected number of regions
    local ok=1
    if [ -e "$1" ]; then
        run $PY -c "
import sys, numpy as np
n = int(sys.argv[2])
try:
    g = np.load(sys.argv[1])
    ok = all(k in g.files and g[k].ndim == 1 and g[k].shape[0] == n and np.all(np.isfinite(g[k])) for k in ('y_obs', 'u_i', 'eps'))
except Exception:
    ok = False
sys.exit(0 if ok else 3)" "$1" "$3" 2>/dev/null
        local rc=$?
        if [ $rc -eq 3 ]; then ok=0
        elif [ $rc -ne 0 ]; then st "controllo del generatore $1 non eseguito (codice $rc): mi fermo"; exit 17
        fi
    else
        ok=0
    fi
    [ $ok -eq 1 ] && return 0
    ts=$(date +%Y%m%d_%H%M%S)
    # invalidate the precheck FIRST (the generator is rebuilt only by the precheck), then the broken generator; stop on failure
    if [ -e "$2" ]; then
        mv "$2" "$2.moved_$ts" || { st "spostamento di $2 fallito: mi fermo"; exit 14; }
        st "precheck $2 spostato da parte: generatore assente o non valido, verrà rifatto"
    fi
    if [ -e "$1" ]; then
        mv "$1" "$1.broken_$ts" || { st "spostamento di $1 fallito: mi fermo"; exit 15; }
        st "generatore $1 non valido: spostato da parte, verrà rifatto"
    fi
}
# precheck file interrupted while being written: move it aside (timestamped) and redo the precheck (its replicates resume by seed)
fix_precheck() {
    [ -e "$1" ] || return 0
    run $PY -c "
import json, sys
try:
    json.load(open('$1'))
except ValueError:
    sys.exit(3)" 2>/dev/null
    local rc=$?
    if [ $rc -ne 0 ] && [ $rc -ne 3 ]; then st "controllo del precheck $1 non eseguito (codice $rc): mi fermo"; exit 18; fi
    if [ $rc -eq 3 ]; then
        mv "$1" "$1.broken_$(date +%Y%m%d_%H%M%S)" && st "precheck $1 illeggibile: spostato da parte, verrà rifatto"
    fi
}
if [ ! -e "$OUT/SSN_DONE" ]; then
repair "$OUT/REPLICATES_S5.jsonl"; repair "$OUT/REPLICATES_S5_CROSS.jsonl"; fix_generator "$OUT/GENERATOR_S5.npz" "$OUT/PRECHECK_S5.json" 1668; fix_precheck "$OUT/PRECHECK_S5.json"
if [ ! -e "$OUT/PRECHECK_S5.json" ]; then
    run $PY -u scripts/eq8_s5_long_smoothing.py precheck --procs 14 >> "$OUT/run.log" 2>&1 || { st "SSN precheck errore $?"; exit 2; }
    st "SSN precheck fatto"
fi
proceed "$OUT/PRECHECK_S5.json" MONTH_N,MONTH_S; pr=$?
if [ $pr -ne 0 ] && [ $pr -ne 10 ]; then st "SSN: PRECHECK_S5.json illeggibile o non valido (codice $pr): mi fermo"; exit 10; fi
if [ $pr -eq 0 ]; then
    run $PY -u scripts/eq8_s5_long_smoothing.py power --procs 14 >> "$OUT/run.log" 2>&1 || { st "SSN power errore $?"; exit 3; }
    st "SSN power fatto"
    run $PY -u scripts/eq8_s5_long_smoothing.py cross --procs 14 >> "$OUT/run.log" 2>&1 || { st "SSN cross errore $?"; exit 4; }
    st "SSN cross fatto"
    run $PY -u scripts/eq8_s5_long_smoothing.py summary >> "$OUT/run.log" 2>&1 || { st "SSN summary errore $?"; exit 5; }
    st "SSN riepiloghi fatti"
else
    st "SSN: verifica preliminare non calibrata in entrambi gli emisferi, potenza non eseguita (esito registrato)"
fi
touch "$OUT/SSN_DONE" || { st "marcatore SSN_DONE non scritto"; exit 11; }
fi
repair "$OUTB/REPLICATES_S5_BR.jsonl"; fix_generator "$OUTB/GENERATOR_S5_BR.npz" "$OUTB/PRECHECK_S5_BR.json" 793; fix_precheck "$OUTB/PRECHECK_S5_BR.json"
if [ ! -e "$OUTB/PRECHECK_S5_BR.json" ]; then
    run $PY -u scripts/eq8_s5_br_long_smoothing.py precheck --procs 14 >> "$OUTB/run.log" 2>&1 || { st "Br precheck errore $?"; exit 6; }
    st "Br precheck fatto"
fi
proceed "$OUTB/PRECHECK_S5_BR.json" CR_N; pr=$?
if [ $pr -ne 0 ] && [ $pr -ne 10 ]; then st "Br: PRECHECK_S5_BR.json illeggibile o non valido (codice $pr): mi fermo"; exit 12; fi
if [ $pr -eq 0 ]; then
    run $PY -u scripts/eq8_s5_br_long_smoothing.py power --procs 14 >> "$OUTB/run.log" 2>&1 || { st "Br power errore $?"; exit 7; }
    st "Br power fatto"
    run $PY -u scripts/eq8_s5_br_long_smoothing.py summary >> "$OUTB/run.log" 2>&1 || { st "Br summary errore $?"; exit 8; }
    st "Br riepiloghi fatti"
else
    st "Br: verifica preliminare non calibrata, potenza non eseguita (esito registrato)"
fi
touch "$OUT/S5_DONE" || { st "marcatore S5_DONE non scritto"; exit 13; }
st "S5 completato fino ai riepiloghi; fit dopo i riconteggi"
exit 0
