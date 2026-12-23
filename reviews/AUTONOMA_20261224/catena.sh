#!/bin/bash
# Chain launcher (Gianluca 23/12: «fai tutto in sequenza invece di lasciare stacchi»): wait until the D3-R2 diagnosis has finished
# and the evening session has stopped (FERMO_PER_DECISIONE or FINITO, lock free), then launch the 24/12 session at once.
N=/home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261224
S=/home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261222_SERA
while true; do
    if ! systemctl --user is-active --quiet bl-d3r2-diagnosi && { [ -e "$S/FERMO_PER_DECISIONE" ] || [ -e "$S/FINITO" ]; }; then
        exec 6> "$S/sessione.lock"
        if flock -n 6; then flock -u 6; exec 6>&-; break; fi
        exec 6>&-
    fi
    sleep 120
done
echo "$(date -Is) catena: diagnosi finita e sessione serale ferma, avvio della sessione del 24/12" >> "$N/sorveglia.log"
touch "$N/AVVIATA"
exec "$N/avvia.sh"
