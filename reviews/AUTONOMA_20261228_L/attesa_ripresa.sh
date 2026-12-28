#!/bin/bash
# Generic resume watcher of the programme session (COMPITO, «Attese»). Usage: attesa_ripresa.sh <attesa-id> (= its unit name,
# also written by the session in ATTESA_ID). Reads ATTESA_CONDIZIONI, one condition per line (paths relative to the BL repository
# or absolute):
#   file <path>                    the file exists
#   inattiva <unit>                the systemd --user unit is inactive or failed (also when already collected: LoadState not-found);
#                                  a manager that cannot be queried or an activating/reloading/deactivating unit is NOT a match
#   riga <path> <n0> <inode> <regex>  a line matching the extended regex appears after the first <n0> lines of <path> (<n0> =
#                                  `wc -l`, <inode> = `stat -c %d:%i` when the wait was registered, or - if the file did not
#                                  exist). If the device:inode changes, the file has fewer than n0 lines, or its first n0
#                                  lines change (fingerprint taken at start), the file was rotated or truncated: it is then
#                                  scanned from the first line
# Malformed conditions (unknown kind, missing fields, invalid regex, non-numeric n0) -> immediate recovery relaunch with the
# reason; so does a file with no valid condition. On the first true condition: avvia.sh ripresa (which takes the session lock before touching the logs). No deadline.
D=/home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261228_L
cd /home/gianluca/BL_v8_3_stable || exit 1
id="${1:?attesa-id mancante}"
C="$D/ATTESA_CONDIZIONI"
log() { echo "$(date -Is) attesa $id: $*" >> "$D/sorveglia.log"; }
bad() { log "condizioni non valide: $*"; exec "$D/avvia.sh" recupero "$id" "attesa $id con condizioni non valide: $*"; }
[ -e "$C" ] || bad "ATTESA_CONDIZIONI assente"
fp() { head -n "$2" "$1" 2>/dev/null | sha256sum | cut -c1-64; }
declare -A base h0 ino0
nvalid=0
while read -r kind a b c d || [ -n "$kind" ]; do
    [ -z "$kind" ] && continue
    case "$kind" in
        file|inattiva) [ -n "$a" ] && [ -z "$b" ] || bad "riga «$kind $a $b $c $d»" ;;
        riga) [ -n "$a" ] && [[ "$b" =~ ^[0-9]+$ ]] && [ -n "$c" ] && [ -n "$d" ] || bad "riga «$kind $a $b $c $d»"
              grep -qE -- "$d" /dev/null 2>/dev/null; [ $? -eq 2 ] && bad "regex non valida «$d»"
              ino=$(stat -c %d:%i "$a" 2>/dev/null || echo -); n=$(wc -l < "$a" 2>/dev/null || echo 0)
              if [ "$ino" = "$c" ] && [ "$n" -ge "$b" ]; then base[$a]=$b; else base[$a]=0; fi
              ino0[$a]=$ino                                    # the dev:inode that chose base (no second stat)
              h0[$a]=$(fp "$a" "${base[$a]}") ;;
        *) bad "tipo sconosciuto «$kind»" ;;
    esac
    nvalid=$((nvalid + 1))
done < "$C"
[ "$nvalid" -gt 0 ] || bad "nessuna condizione valida"
log "in attesa ($(tr '\n' ';' < "$C"))"
reason=""
while [ -z "$reason" ]; do
    # a superseded wait exits (Codex 28/12): new ATTESA_ID or IN_ATTESA_CORSA removed -> no accumulation of watchers
    [ -e "$D/IN_ATTESA_CORSA" ] && [ "$(cat "$D/ATTESA_ID" 2>/dev/null)" = "$id" ] || { log "attesa superata: uscita"; exit 0; }
    while read -r kind a b c d || [ -n "$kind" ]; do
        [ -z "$kind" ] && continue
        case "$kind" in
            file) [ -e "$a" ] && { reason="file presente: $a"; break; } ;;
            inattiva)
                st=$(systemctl --user show -p ActiveState -p LoadState -p Result "$a" 2>/dev/null) || continue
                as=$(sed -n 's/^ActiveState=//p' <<< "$st"); ls_=$(sed -n 's/^LoadState=//p' <<< "$st"); rs=$(sed -n 's/^Result=//p' <<< "$st")
                case "$as" in inactive|failed) reason="unità $a non più attiva (ActiveState=$as, LoadState=$ls_, Result=$rs)"; break ;; esac ;;
            riga)
                [ -e "$a" ] || continue
                ino=$(stat -c %d:%i "$a" 2>/dev/null || echo -); n=$(wc -l < "$a")
                if [ "$ino" != "${ino0[$a]}" ] || [ "$n" -lt "${base[$a]}" ] || [ "$(fp "$a" "${base[$a]}")" != "${h0[$a]}" ]; then
                    log "$a ruotato o troncato: riletto dalla prima riga"; base[$a]=0; h0[$a]=$(fp "$a" 0); ino0[$a]=$ino
                fi
                m=$(tail -n +"$(( ${base[$a]} + 1 ))" "$a" | grep -nE -- "$d" | tail -1)   # -n: empty matching lines count too
                [ -n "$m" ] && { reason="riga in $a: $m"; break; } ;;
        esac
    done < "$C"
    [ -n "$reason" ] || sleep 60
done
log "condizione verificata: $reason"
exec "$D/avvia.sh" ripresa "$id" "$reason"
