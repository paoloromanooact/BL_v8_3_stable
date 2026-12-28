#!/bin/bash
# Single launch path of the programme session (first start, resume after a wait, watchdog relaunch, recovery).
# Usage: avvia.sh [avvio | ripresa <attesa-id> <reason> | rilancio <reason> | recupero <attesa-id> <reason>]
# ripresa and recupero act only if IN_ATTESA_CORSA exists and ATTESA_ID equals <attesa-id>, both checked under the lock.
# Order: session lock first (kept by the claude process through fd 9 for its whole life) -> marker re-check under the lock ->
# log rotation with verified mv -> new logs -> claude. Nothing is truncated before the lock is held.
D=/home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261228_L
cd /home/gianluca/BL_v8_3_stable || exit 1
say() { echo "$(date -Is) avvia(${mode}): $*" >> "$D/sorveglia.log"; }
mode="${1:-avvio}"
exec 9> "$D/sessione.lock"
flock -n 9 || { say "un'altra sessione tiene il lock: uscita"; exit 0; }
{ [ -e "$D/FINITO" ] || [ -e "$D/FERMO_PER_DECISIONE" ]; } && { say "FINITO o FERMO_PER_DECISIONE presente: uscita"; exit 0; }
case "$mode" in
    avvio) reason="primo avvio" ;;
    ripresa) [ -e "$D/IN_ATTESA_CORSA" ] && [ "$(cat "$D/ATTESA_ID" 2>/dev/null)" = "$2" ] \
                 || { say "attesa $2 superata (IN_ATTESA_CORSA assente o ATTESA_ID diverso): uscita"; exit 0; }
             reason="ripresa dall'attesa $2: $3" ;;
    rilancio) [ -e "$D/IN_ATTESA_CORSA" ] && { say "in attesa: nessun rilancio"; exit 0; }; reason="rilancio del sorvegliante: $2" ;;
    recupero) [ -e "$D/IN_ATTESA_CORSA" ] && [ "$(cat "$D/ATTESA_ID" 2>/dev/null)" = "$2" ] \
                 || { say "recupero dell'attesa $2 superato (IN_ATTESA_CORSA assente o ATTESA_ID diverso): uscita"; exit 0; }
              reason="recupero dell'attesa $2: $3" ;;
    *) say "modo sconosciuto"; exit 1 ;;
esac
ts=$(date +%Y%m%d_%H%M%S)_$$
for f in sessione.jsonl sessione.err; do
    if [ -e "$D/$f" ]; then
        mv -n "$D/$f" "$D/${f%.*}_$ts.${f##*.}" && [ ! -e "$D/$f" ] || {
            echo "archiviazione di $f non riuscita ($(date -Is))" > "$D/FERMO_PER_DECISIONE"; say "FERMO: archiviazione di $f"; exit 1; }
    fi
done
echo "$(date -Is) $reason" > "$D/MOTIVO_RIPRESA"; say "$reason"
touch "$D/AVVIATA"
exec > "$D/sessione.jsonl" 2> "$D/sessione.err"
export PATH="$HOME/.local/bin:/usr/bin:/bin"
exec claude -p "Esegui il compito descritto in reviews/AUTONOMA_20261228_L/COMPITO.md (leggilo tutto prima di iniziare): il programma L (quenching dinamico nella singola regione HMI: L2 pilota e calibrazione, congelamento L1+L2, codice, campagna L2, eventuale apertura L4, esito), SEMPRE in revisione mutua con Codex. Sei una sessione autonoma: nessuno risponde a domande; documenta tutto in reviews/AUTONOMA_20261228_L/STATO.md e raccogli le decisioni per Gianluca in DECISIONI_PER_GIANLUCA.md. Se STATO.md mostra lavoro già fatto (sessione rilanciata dopo un limite o dopo un'attesa), cancella IN_ATTESA_CORSA se esiste e riprendi dal passo interrotto." \
  --model claude-opus-5-5 \
  --allowedTools "Bash" "Edit" "Write" "Read" "Glob" "Grep" \
  --disallowedTools "Bash(git push --force*)" "Bash(git push -f*)" "Bash(git reset --hard*)" "Bash(rm -rf /*)" "Bash(git clean*)" "Bash(git add -A*)" \
  --add-dir /storage/shared/gianluca /tmp /home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots \
  --output-format stream-json --verbose
