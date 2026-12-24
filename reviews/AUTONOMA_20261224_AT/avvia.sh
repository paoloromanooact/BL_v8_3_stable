#!/bin/bash
cd /home/gianluca/BL_v8_3_stable
# one session at a time: the lock is held by the claude process (fd 9 inherited) for its whole life
exec 9> reviews/AUTONOMA_20261224_AT/sessione.lock
flock -n 9 || { echo "$(date -Is) un'altra sessione tiene il lock: uscita" >> reviews/AUTONOMA_20261224_AT/sorveglia.log; exit 0; }
exec claude -p "Esegui il compito descritto in reviews/AUTONOMA_20261224_AT/COMPITO.md (leggilo tutto prima di iniziare): A-T (calibrazione bayesiana delle due forme dell'eq. 8 con SSN e aree) e A-L (confronto bayesiano calibrato M0/M1/M2 e posteriore di tau sulla resa polare secolare 1907-2016), SEMPRE in revisione mutua con Codex. Sei una sessione autonoma: nessuno risponde a domande; documenta tutto in STATO.md. Se STATO.md mostra lavoro già fatto (sessione rilanciata dopo un limite o dopo un'attesa), cancella IN_ATTESA_CORSA se esiste e riprendi dal passo interrotto." \
  --model claude-opus-5-5 \
  --allowedTools "Bash" "Edit" "Write" "Read" "Glob" "Grep" \
  --disallowedTools "Bash(git push --force*)" "Bash(git push -f*)" "Bash(git reset --hard*)" "Bash(rm -rf /*)" "Bash(git clean*)" "Bash(git add -A*)" \
  --add-dir /storage/shared/gianluca /tmp /home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots \
  --output-format stream-json --verbose
