"""Restart incomplete BL-HMI morning tasks after a quota or temporary API error."""

import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from zoneinfo import ZoneInfo

ROME = ZoneInfo("Europe/Rome")
ROOT = Path("/home/gianluca/BL_v8_3_stable")
SFT = Path("/home/gianluca/BL_wt_sft")
STATE = Path(__file__).resolve().parent / "state"
DONE = "BL_ASSISTENTE_COMPLETATO"
RETRY_SECONDS = 900
TEMPORARY = re.compile(
    r"rate.limit|usage.limit|hit (?:your|the) [^.\n]{0,32}limit|quota|too many requests|limit reached|"
    r"try again|overloaded|temporar(?:ily|y)|connection (?:reset|refused)|timed?\s*out|"
    r"service unavailable|\b(?:429|502|503|504|529)\b", re.I,
)
SECRET = re.compile(
    r"(?:https?://[^\s/@]+:[^\s/@]+@|gh[pousr]_[\w]+|github_pat_[\w]+|sk-[A-Za-z0-9_-]{16,})"
)

COMMON = """Lavora sui file locali BL, in italiano. Non usare Git, remote o credenziali.
Non avviare o modificare code, protocolli o fit da questo incarico.
Non leggere mappe o risposte osservate grezze. Usa solo rapporti e prodotti salvati.
Distingui risultati completi, parziali e mancanti. Non attribuire prove che non risultano.
Aggiungi come ultima riga esatta BL_ASSISTENTE_COMPLETATO quando hai fornito il resoconto o la revisione.
"""
TASKS = {
    1: """Riferisci lo stato BQ fino alle 09:00 del 1 dicembre. Leggi reviews/QUEUE_20261130/queue.log,
reviews/BQ_BLOCKS_L2_P500_20261130/REPORT_NIGHT.jsonl e gli eventuali prodotti di
reviews/BQ_POWER_L1_20261130. Indica quante repliche di potenza risultano complete, se disponibili.
Per il lavoro diurno prepara una proposta testuale per chiudere generatori, ampiezze e criteri di conteggio
della bozza docs/PROTOCOL_BQ_D_HMI_DRAFT.md, a partire dalla versione più recente e dalla consegna condivisa.
Se sono già fissati, controllali. Il confronto principale è D3 contro D1. Non congelare nulla.
""",
    2: f"""Riferisci lo stato SFT riferito alle 09:00 del 2 dicembre, solo sviluppo. Leggi il log
{SFT}/reviews/QUEUE_20261201/sft_dev_night.log e i prodotti in
{SFT}/reviews/SFT_DEV_RUN_20261201. Indica coppie concluse, esiti disponibili di bordo e convergenza,
eventuali arresti e quali coppie vanno riprese. Le coppie di verifica restano riservate.
""",
}


def atomic_write(path, content):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as tmp:
        tmp.write(content)
        name = tmp.name
    os.replace(name, path)


def log(kind, day, role):
    print(f"{dt.datetime.now(ROME).isoformat(timespec='seconds')} {day:02d} {role} {kind}", flush=True)


def classify(code, output, report):
    if code == 0 and report.rstrip().endswith(DONE):
        return "done"
    if TEMPORARY.search(output):
        return "retry"
    return "blocked"


def call(role, prompt, report_file):
    if role == "claude":
        cmd = [shutil.which("claude") or "claude", "--print", "--output-format", "json",
               "--tools", "Read,Glob,Grep", "--add-dir", str(SFT), "--no-session-persistence", prompt]
    else:
        codex = shutil.which("codex") or "/home/gianluca/.local/bin/codex"
        cmd = [codex, "-a", "never", "exec", "--skip-git-repo-check", "--sandbox", "read-only",
               "--add-dir", str(SFT), "--ephemeral", "-o", str(report_file), prompt]
    result = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=600)
    stdout = result.stdout
    if role == "claude":
        try:
            parsed = json.loads(stdout)
            report = parsed.get("result", "")
            code = result.returncode or int(bool(parsed.get("is_error")))
        except (ValueError, AttributeError):
            report, code = "", result.returncode or 1
    else:
        report = report_file.read_text() if report_file.exists() else ""
        code = result.returncode
    return classify(code, stdout + "\n" + result.stderr, report), report


def run_task(day, role):
    target = STATE / f"2026-12-{day:02d}-{role}.md"
    blocked = target.with_suffix(".blocked")
    if target.exists() or blocked.exists():
        return True
    prompt = COMMON + TASKS[day]
    if role == "codex":
        peer = STATE / f"2026-12-{day:02d}-claude.md"
        prompt += f"Fai una revisione indipendente. Se esiste, confronta il resoconto Claude in {peer}.\n"
    with tempfile.TemporaryDirectory(dir=STATE) as tmp:
        try:
            status, report = call(role, prompt, Path(tmp) / "response.md")
        except subprocess.TimeoutExpired:
            status, report = "retry", ""
        except OSError:
            status, report = "blocked", ""
    log(status, day, role)
    if status == "done":
        cleaned = SECRET.sub("[redatto]", report.rstrip().removesuffix(DONE).rstrip())
        atomic_write(target, cleaned + "\n")
    elif status == "blocked":
        atomic_write(blocked, "Avvio o risposta non validi. Verificare login, permessi e configurazione.\n")
    else:
        return False
    return True


def main():
    os.umask(0o077)
    STATE.mkdir(mode=0o700, exist_ok=True)
    with (STATE / "lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        start = dt.datetime(2026, 11, 30, 19, 50, tzinfo=ROME)
        while dt.datetime.now(ROME) < start:
            time.sleep(min(60, max(1, (start - dt.datetime.now(ROME)).total_seconds())))
        print("Avvio coordinamento BL dalle 19:50 ora italiana", flush=True)
        while True:
            pending = False
            next_time = None
            for day in TASKS:
                due = dt.datetime(2026, 12, day, 9, 17, tzinfo=ROME)
                now = dt.datetime.now(ROME)
                if now < due:
                    pending = True
                    next_time = due if next_time is None else min(due, next_time)
                    continue
                for role in ("claude", "codex"):
                    if not run_task(day, role):
                        pending = True
            if not pending:
                return
            delay = RETRY_SECONDS
            if next_time is not None:
                delay = min(delay, max(1, int((next_time - dt.datetime.now(ROME)).total_seconds())))
            time.sleep(delay)


if __name__ == "__main__":
    main()
