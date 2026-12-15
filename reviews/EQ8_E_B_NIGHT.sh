#!/usr/bin/env bash
# Eq.8 step E-b, unattended night chain (15->16 Dec 2026): wait for the generator tuning, freeze, smoke + resume test
# (after the receipt, separate file), full run, summary, commit, push. Any failure stops the chain (set -e) and is logged. No Claude/Codex session involved.
set -euo pipefail
cd /home/gianluca/BL_v8_3_stable
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
PY=".venv/bin/python -B scripts/eq8_e_power.py"
OUTD=results/EQ8_E/POWER_E_B
log() { echo "$(date -Is) $*"; }
trap 'log "CATENA FERMATA (errore alla riga $LINENO)"; echo FAILED > $OUTD/NIGHT_STATUS' ERR

log "attesa della fine della taratura"
while pgrep -f "eq8_e_power.py calibrate" >/dev/null; do sleep 30; done
test -f $OUTD/GENERATOR_E_B.json || { log "STOP: nessun generatore (taratura fallita, vedi reviews/EQ8_E_B_CALIBRATE.log)"; echo FAILED > $OUTD/NIGHT_STATUS; exit 1; }
log "generatore: $(.venv/bin/python -c "import json;g=json.load(open('$OUTD/GENERATOR_E_B.json'));print(g['cell'])")"

if [ ! -f $OUTD/FREEZE_E_B.json ]; then
log "congelamento"
git add docs/PROTOCOL_EQ8_E_B_AMENDMENT.md scripts/eq8_e_power.py $OUTD/GENERATOR_E_B.json $OUTD/GENERATOR_TUNING.json reviews/EQ8_E_B_NIGHT.sh reviews/EQ8_E_B_CALIBRATE.log
git diff --cached --quiet || git commit -q -m "Freeze Eq.8 step E-b (amendment, code, generator) for the unattended night run, with Gianluca's go of 15 Dec 2026 («fai E-b», run without intervention); Codex reviews in reviews/REVISIONE_MUTUA_EQ8_20261215/

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
$PY freeze --approval "Gianluca, 15/12/2026: «fai E-b» e «deve essere preparato e fatto senza il mio intervento» (corsa automatica notturna dopo le revisioni di Codex)"
git add $OUTD/FREEZE_E_B.json
git diff --cached --quiet || git commit -q -m "Eq.8 step E-b freeze receipt

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"

else
  log "congelamento gia fatto (ricevuta presente): salto"
fi
if [ ! -f $OUTD/SMOKE_OK ]; then
log "prova a fumo dopo la ricevuta (1 replica per gruppo, file SMOKE separato)"
$PY run --procs 8 --limit 1
log "test di ripresa: tolgo le ultime 5 righe e aggiungo una riga troncata"
.venv/bin/python - <<'P'
from pathlib import Path
p = Path("results/EQ8_E/POWER_E_B/SMOKE_E_B.jsonl")
lines = p.read_text().splitlines()
p.write_text("\n".join(lines[:-5]) + "\n" + lines[-1][:40])
P
$PY run --procs 8 --limit 1
.venv/bin/python - <<'P'
import json, collections
rows = [json.loads(l) for l in open("results/EQ8_E/POWER_E_B/SMOKE_E_B.jsonl")]
c = collections.Counter((r["phase"], r["slot"], r["replica"]) for r in rows)
keys = [(r["phase"], r["slot"], r["replica"], r["truth"], r["design"], r["level"]) for r in rows]
first = {("cal", 0, 0), ("ver", 0, 0)} | {("ver", j, 0) for j in range(1, 7)}
assert set(c.values()) == {36} and len(keys) == len(set(keys)) and first <= set(c), (c, len(keys))
print("ripresa ok:", dict(c))
P

touch $OUTD/SMOKE_OK
else
  log "prova a fumo gia superata: salto"
fi
log "corsa completa"
echo RUNNING > $OUTD/NIGHT_STATUS
$PY run --procs 14
log "riepilogo"
$PY summarize
# replicates (~170 MB) stay out of git: copy on /storage, fingerprint in the repository
mkdir -p /storage/shared/gianluca/EQ8_E_B
cp $OUTD/REPLICATES_E_B.jsonl /storage/shared/gianluca/EQ8_E_B/
(cd $OUTD && sha256sum REPLICATES_E_B.jsonl > REPLICATES_E_B.sha256)
cmp $OUTD/REPLICATES_E_B.jsonl /storage/shared/gianluca/EQ8_E_B/REPLICATES_E_B.jsonl
git add $OUTD/REPLICATES_E_B.sha256 $OUTD/META_E_B.json $OUTD/POWER_E_B.json reviews/EQ8_E_B_NIGHT.log
git diff --cached --quiet || git commit -q -m "Eq.8 step E-b run (unattended night 15->16 Dec): replicates, summary and rule; reading and Codex recount to follow

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
if git push -q; then
  echo DONE > $OUTD/NIGHT_STATUS
  log "FINE"
else
  trap - ERR
  echo PUSH_FAILED > $OUTD/NIGHT_STATUS
  log "risultati committati ma push non riuscito"
  exit 1
fi
