#!/bin/bash
# Watchdog of the autonomous L session (timer bl-sorveglia-l, every 30 min). Acts only after AVVIATA exists and while FINITO /
# FERMO_PER_DECISIONE are absent. Relaunches the session after a usage/credit limit (last write >= 30 min ago) or after an
# ordinary stop without FINITO (>= 2 min, at most 6 per day); recovers a wait left without a live watcher or past its deadline
# (ATTESA_SCADENZA, epoch seconds). Any other anomaly -> FERMO_PER_DECISIONE (no relaunch).
D=/home/gianluca/BL_v8_3_stable/reviews/AUTONOMA_20261228_L
LOG=$D/sorveglia.log
say() { echo "$(date -Is) $*" >> "$LOG"; }
stop() { echo "$* ($(date -Is)); il sorvegliante non rilancia. Vedere sessione*.jsonl/err e STATO.md." > "$D/FERMO_PER_DECISIONE"; say "FERMO: $*"; exit 0; }
exec 7> "$D/sorveglia.lock"; flock -n 7 || exit 0                    # one watchdog at a time (whole run under this lock)
{ [ -e "$D/FINITO" ] || [ -e "$D/FERMO_PER_DECISIONE" ]; } && exit 0
[ -e "$D/AVVIATA" ] || exit 0                                       # the session has not been started yet
relaunch() {  # single launch path: avvia.sh takes the session lock before rotating the logs
    systemd-run --user --unit="bl-claude-l-rilancio-$(date +%Y%m%d_%H%M%S)_$$" --collect -p MemoryMax=12G -p MemorySwapMax=0 \
      -E PATH="$HOME/.local/bin:/usr/bin:/bin" -E HOME="$HOME" "$D/avvia.sh" "$@" || stop "rilancio systemd non riuscito"
    say "sessione rilanciata: $*"; exit 0; }
if [ -e "$D/IN_ATTESA_CORSA" ]; then
    # recovery of a wait left without a live watcher (failed start, or the session died before clearing IN_ATTESA_CORSA)
    u=$(cat "$D/ATTESA_ID" 2>/dev/null); [ -n "$u" ] || stop "IN_ATTESA_CORSA senza ATTESA_ID"
    # deadline of the wait (Codex 28/12): checked here too, because a timer firing while the lock is busy exits without effect
    dl_id=; dl=; [ -e "$D/ATTESA_SCADENZA" ] && read -r dl_id dl < "$D/ATTESA_SCADENZA"   # "<attesa-id> <epoch>": only for that wait
    if [ "$dl_id" = "$u" ] && [[ "$dl" =~ ^[0-9]+$ ]] && [ "$(date +%s)" -ge "$dl" ]; then
        exec 8> "$D/sessione.lock"; flock -n 8 || { say "scadenza dell'attesa $u superata ma sessione attiva"; exit 0; }
        flock -u 8; exec 8>&-
        relaunch recupero "$u" "scadenza dell'attesa $u superata"
    fi
    units=("$u.service")
    case "$u" in
        bl-claude-l-crediti-*) units+=("$u.timer") ;;
    esac
    for unit in "${units[@]}"; do
        info=$(systemctl --user show -p LoadState -p ActiveState "$unit" 2>/dev/null)
        load=$(sed -n 's/^LoadState=//p' <<< "$info")
        st=$(sed -n 's/^ActiveState=//p' <<< "$info")
        [ "$load" = not-found ] && continue
        case "$st" in
            inactive|failed) ;;
            "") say "stato non disponibile per $unit"; exit 0 ;;
            *) exit 0 ;;
        esac
    done
    st="inactive/failed"
    exec 8> "$D/sessione.lock"; flock -n 8 || exit 0; flock -u 8; exec 8>&-
    relaunch recupero "$u" "attesa $u senza processo (ActiveState=$st) con IN_ATTESA_CORSA presente"
fi
exec 8> "$D/sessione.lock"
flock -n 8 || { say "sessione attiva (lock occupato)"; exit 0; }
flock -u 8; exec 8>&-
{ [ -e "$D/FINITO" ] || [ -e "$D/FERMO_PER_DECISIONE" ] || [ -e "$D/IN_ATTESA_CORSA" ]; } && exit 0  # re-checked after the lock test
[ -s "$D/sessione.jsonl" ] || stop "registro della sessione assente dopo l avvio (lancio iniziale fallito?)"
last=$(stat -c %Y "$D/sessione.jsonl"); [ -e "$D/sessione.err" ] && e=$(stat -c %Y "$D/sessione.err") && [ "$e" -gt "$last" ] && last=$e
age=$(( $(date +%s) - last ))
python3 - "$D/sessione.jsonl" <<'PY'
# terminal event only, and only an API error: the last «result» must have is_error = true with a limit text; if the process
# died without a result, the last assistant event must be an API error message (is_api_error_message, error = rate_limit or
# a limit text)
import json, re, sys
pat = re.compile(r"^\s*(You've hit your (session|usage|weekly|daily) limit\b|Claude AI usage limit reached\b|API Error: (Overloaded|Rate limit|429|529)\b|(Error: )?(Your (workspace|account) is )?out of credits\b)", re.I)
# explicit limit / transient-overload messages only, anchored at the start of the terminal message; «API Error: Overloaded»
# is a transient API condition and is treated like a limit (retry after 30 minutes), not as a decision for Gianluca
last_result, last_assistant = None, None
for l in open(sys.argv[1], errors="replace"):
    try:
        d = json.loads(l)
    except Exception:
        continue
    if d.get("type") == "result":
        last_result = d
    elif d.get("type") == "assistant":
        last_assistant = d
def text(d):
    m = d.get("message") if isinstance(d.get("message"), dict) else {}
    return " ".join(c.get("text", "") for c in (m.get("content") or []) if isinstance(c, dict) and c.get("type") == "text")
if last_result is not None:
    ok = last_result.get("is_error") is True and bool(pat.search(str(last_result.get("result", ""))))
elif last_assistant is not None:
    ok = last_assistant.get("is_api_error_message") is True and (
        last_assistant.get("error") == "rate_limit" or bool(pat.search(text(last_assistant))))
else:
    ok = False
sys.exit(0 if ok else 1)
PY
if [ $? -ne 0 ]; then
    # ordinary end of the session without FINITO/FERMO and without a usage limit (e.g. a turn closed while sub-agents were
    # running, 27/12): relaunch after 2 minutes instead of stopping (Gianluca 28/12: «abbiamo perso una notte»), at most 6
    # ordinary relaunches per day; beyond that, stop for a human check
    if [ "$age" -lt 120 ]; then say "sessione terminata senza limite, ultima scrittura ${age}s fa: attendo"; exit 0; fi
    today=$(date +%F); n=$(grep -c "^$today" "$D/RILANCI_ORDINARI" 2>/dev/null); n=${n:-0}
    [ "$n" -ge 6 ] && stop "sessione terminata senza FINITO e senza limite per la settima volta oggi"
    echo "$today $(date +%T)" >> "$D/RILANCI_ORDINARI"
    relaunch rilancio "sessione terminata senza FINITO né limite d'uso (rilancio ordinario $((n + 1))/6 di oggi)"
fi
if [ "$age" -lt 1800 ]; then say "limite d'uso, ultima scrittura ${age}s fa: attendo 30 minuti"; exit 0; fi
relaunch rilancio "limite d'uso superato da ${age}s"
