#!/bin/bash
set -euo pipefail

cd /home/gianluca/BL_v8_3_stable
handoff=reviews/NOTE_CODEX/CONSEGNA_CODEX_A_CLAUDE_20261214.md
review=reviews/REVISIONE_MUTUA_EQ8_20261214/REVISIONE_CLAUDE_PROTOCOLLO_C_20261214.md
literature=literature/NOTE_LETTURA_20261214/CONTINUAZIONE_CLAUDE_EQ8_20261214.md

run_claude() {
    local task="$1" tools="$2" destination="$3" attempt
    local output
    if [[ -e "$destination" ]]; then
        printf '%s: già presente %s\n' "$(date -Is)" "$destination"
        return 0
    fi
    output="$(mktemp "${destination}.parziale.XXXXXX")"
    for attempt in 1 2; do
        printf '%s: Claude, %s, tentativo %s\n' "$(date -Is)" "$task" "$attempt"
        if printf 'Leggi %s e svolgi soltanto la sezione «%s». La tua risposta finale sarà salvata come Markdown.\n' "$handoff" "$task" |
            /usr/bin/claude --print --safe-mode --restricted --strict-mcp-config --no-session-persistence \
                --model opus --permission-mode dontAsk --tools "$tools" --allowedTools "$tools" \
                --system-prompt 'Sei Claude e collabori con Gianluca e Codex sul progetto BL. Leggi la consegna locale. Usa solo gli strumenti consentiti, senza Git, senza cambiare file del progetto e senza lanciare simulazioni. Rispondi in italiano e cita le fonti effettivamente consultate.' \
                > "$output" && test -s "$output"; then
            if ! ln "$output" "$destination"; then
                printf '%s: destinazione già presente o scrittura fallita: %s\n' "$(date -Is)" "$destination" >&2
                return 1
            fi
            unlink "$output"
            printf '%s: consegna salvata in %s\n' "$(date -Is)" "$destination"
            return 0
        fi
        printf '%s: Claude non ha completato %s; output provvisorio %s\n' "$(date -Is)" "$task" "$output" >&2
        if [[ "$attempt" == 1 ]]; then
            sleep 180
        fi
    done
    return 1
}

status=0
run_claude 'Revisione indipendente' 'Read,Glob,Grep' "$review" || status=1
run_claude 'Prosecuzione della bibliografia' 'Read,Glob,Grep,WebFetch,WebSearch' "$literature" || status=1
exit "$status"
