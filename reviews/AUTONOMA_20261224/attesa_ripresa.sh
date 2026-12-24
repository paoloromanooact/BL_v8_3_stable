#!/bin/bash
# Resume watcher of the 24/12 session (COMPITO step 7: «ogni ripresa avviene alla fine della corsa»). Waits until
#  (1) S5 is done (results/EQ8_SSN/S5_LONG/S5_DONE), or
#  (2) the S5 night script writes a stop line (deadline 08:55, error, early termination) after this watcher started, or
#  (3) Codex leaves a new PER_CLAUDE_* file in reviews/PILOTA_BPHI_20261224/ (review of the Bφ specification),
# then relaunches the session (avvia.sh, which takes the session lock) once the session lock is free.
D=/home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261224
P=/home/gianluca/BL_v8_3_stable/reviews/PILOTA_BPHI_20261224
S5=/home/gianluca/BL_v8_3_stable/results/EQ8_SSN/S5_LONG
start=$(date +%s)
seen=$(ls "$P"/PER_CLAUDE_* 2>/dev/null | sort)
nlines0=$(wc -l < "$S5/NIGHT_STATUS" 2>/dev/null || echo 0)
reason=""
while [ -z "$reason" ]; do
    if [ -e "$S5/S5_DONE" ]; then reason="S5 completato (S5_DONE)"; break; fi
    if [ -e "$S5/NIGHT_STATUS" ]; then
        new=$(tail -n +$((nlines0 + 1)) "$S5/NIGHT_STATUS" | grep -E "errore|mi fermo|fallit|non valido|illeggibile|riprende la notte dopo|terminato in anticipo|non scritto" | tail -1)
        if [ -n "$new" ]; then reason="S5 fermato: $new"; break; fi
    fi
    now=$(ls "$P"/PER_CLAUDE_* 2>/dev/null | sort)
    if [ "$now" != "$seen" ]; then reason="nuovo file PER_CLAUDE_* nel pilota Bφ: $(comm -13 <(echo "$seen") <(echo "$now") | tr '\n' ' ')"; break; fi
    sleep 60
done
# wait for the session lock to be free (a running session keeps it for its whole life)
while true; do
    exec 8> "$D/sessione.lock"
    if flock -n 8; then flock -u 8; exec 8>&-; break; fi
    exec 8>&-; sleep 60
done
echo "$(date -Is) ripresa: $reason" | tee -a "$D/sorveglia.log" > "$D/MOTIVO_RIPRESA"
ts=$(date +%Y%m%d_%H%M%S)_$$
[ -e "$D/sessione.jsonl" ] && mv -n "$D/sessione.jsonl" "$D/sessione_$ts.jsonl"
[ -e "$D/sessione.err" ] && mv -n "$D/sessione.err" "$D/sessione_$ts.err"
export PATH="$HOME/.local/bin:/usr/bin:/bin"
exec "$D/avvia.sh" > "$D/sessione.jsonl" 2> "$D/sessione.err"
