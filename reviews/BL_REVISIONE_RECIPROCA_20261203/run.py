import csv
import datetime as dt
import json
import os
from pathlib import Path
import signal
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo


WORK = Path(__file__).resolve().parent
ROME = ZoneInfo("Europe/Rome")
BL = Path("/home/gianluca/BL_v8_3_stable")
MWO = Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots")
SFT = Path("/home/gianluca/BL_wt_sft")
END = "FINE_CONSEGNA_BL"
ROLES = ("claude", "codex")


def deadline(hour, minute):
    return dt.datetime(2026, 12, 3, hour, minute, tzinfo=ROME)


def remaining(limit):
    return (limit - dt.datetime.now(ROME)).total_seconds()


def write(name, content):
    target = WORK / name
    temp = target.with_suffix(".pending")
    temp.write_text(content, encoding="utf-8")
    temp.replace(target)


def log(message):
    now = dt.datetime.now(ROME).isoformat(timespec="seconds")
    print(f"{now} {message}", flush=True)


def run(role, stage, prompt, limit):
    name = f"{stage}_{role}"
    target = WORK / f"{name}.md"
    if target.exists():
        return "pronto"
    prompt = f"""Leggi {WORK}/PROGRAMMA.md e la consegna locale {MWO}/STATO_3_DIC_PER_CODEX.txt.
    Rispetta tutti i limiti concordati. Lavora in italiano. Usa soltanto file locali.
    Non accedere a credenziali, Git o file di configurazione. Il supervisore salva la tua risposta finale.
    Non avviare altre sessioni. Non scrivere file. Completa con l'ultima riga esatta {END}.
    {prompt}"""
    response = WORK / f"{name}.response"
    if role == "claude":
        args = ["/usr/bin/claude", "--print", "--output-format", "json",
                "--tools", "Read,Glob,Grep", "--no-session-persistence", "--max-turns", "14",
                "--add-dir", str(BL), str(MWO), str(SFT), "--", prompt]
    else:
        args = ["/home/gianluca/.local/bin/codex", "-a", "never", "exec",
                "--skip-git-repo-check", "--sandbox", "read-only", "--ephemeral",
                "--color", "never", "-o", str(response), prompt]
    for attempt in range(2):
        seconds = min(780, remaining(limit))
        if seconds < 45:
            break
        log(f"{name} avvio {attempt + 1}")
        try:
            with subprocess.Popen(args, cwd=WORK, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, start_new_session=True) as process:
                try:
                    out, err = process.communicate(timeout=seconds)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.communicate()
                    log(f"{name} tempo scaduto")
                    continue
            if role == "claude" and process.returncode == 0:
                packet = json.loads(out)
                report = "" if packet.get("is_error") else packet.get("result", "")
            elif role == "codex" and process.returncode == 0 and response.exists():
                report = response.read_text(encoding="utf-8")
            else:
                report = ""
            if report.rstrip().endswith(END):
                write(f"{name}.md", report.rstrip().removesuffix(END).rstrip() + "\n")
                response.unlink(missing_ok=True)
                log(f"{name} consegna salvata")
                return "pronto"
            lower = (out + err).lower()
            reason = "quota" if any(word in lower for word in ("quota", "rate limit", "usage limit", "limit reached")) else "nessuna consegna valida"
            log(f"{name} {reason}, codice {process.returncode}")
        except (OSError, ValueError, AttributeError) as error:
            log(f"{name} {type(error).__name__}")
        response.unlink(missing_ok=True)
        if remaining(limit) > 400 and attempt == 0:
            time.sleep(120)
    return "non consegnato"


def inventory():
    catalog = BL / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
    with catalog.open(newline="") as stream:
        rows = [r for r in csv.DictReader(stream)
                if r["hemisphere"] == "N" and r["CR"].isdigit() and 2285 <= int(r["CR"]) <= 2295]
    counts = {}
    for row in rows:
        counts[row["role"]] = counts.get(row["role"], 0) + 1
    write("CENSIMENTO_LOCALE.json", json.dumps({
        "catalogo": str(catalog), "CR": [2285, 2295], "emisfero": "N",
        "record_per_ruolo": counts,
        "record_primari_incluso_both": counts.get("primary", 0) + counts.get("both", 0),
    }, ensure_ascii=False, indent=2) + "\n")


def launchers():
    processes = subprocess.check_output(["ps", "-eo", "args"], text=True).splitlines()
    lines = []
    for path in ("reviews/QUEUE_20261203_MAPBIP/mapbip_night.sh", "reviews/QUEUE_20261204/a3_night.sh"):
        active = any(line.strip().split()[:2] == ["bash", path] for line in processes)
        lines.append(f"- `{path}` — {'processo presente' if active else 'processo non trovato'}")
    write("CONTROLLO_CODE.md", "# Controllo lanciatori\n\n"
          + dt.datetime.now(ROME).isoformat(timespec="seconds") + "\n\n" + "\n".join(lines) + "\n")


def main():
    os.umask(0o077)
    log("coordinamento avviato")
    inventory()
    launchers()
    drafts = {
        "claude": f"Scrivi una bozza B1 con coorti, definizioni, fondo iniziale, bilancio del trasporto e limiti. Includi inventario dei 19 prodotti SFT e proposta di archiviazione con verifica di integrità. Consulta {SFT}/reviews/SFT_DEV_RUN_20261201/META.json.",
        "codex": f"Fai un audit indipendente B1/B2. Riproduci il censimento di metadati P1 per CR e verifica il significato delle date. Verifica ciò che la serie HMI in {MWO}/results consente rispetto alla previsione di Wang. Usa la sintesi locale e controlla le fonti effettivamente accessibili. Puoi usare come appoggio {WORK}/CENSIMENTO_LOCALE.json.",
    }
    results = {}

    def stage(name, prompts, limit):
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = {role: pool.submit(run, role, name, prompts[role], limit) for role in ROLES}
            results[name] = {role: job.result() for role, job in jobs.items()}

    stage("01_bozza", drafts, deadline(15, 20))
    peers = {"claude": "codex", "codex": "claude"}
    stage("02_revisione", {
        role: f"Rivedi la consegna {WORK}/01_bozza_{peer}.md contro gli artefatti locali. "
              "Identifica fatti verificati, rilievi da correggere, rilievi minori e punti da confermare. "
              "Se manca la consegna, dichiara che la revisione reciproca è in sospeso e fai la verifica indipendente utile."
        for role, peer in peers.items()
    }, deadline(16, 15))
    stage("03_consegna", {
        role: f"Consolida la tua consegna {WORK}/01_bozza_{role}.md dopo aver letto {WORK}/02_revisione_{peer}.md. "
              "Rispondi ai rilievi, correggi la bozza, segnala i disaccordi e i limiti. "
              "Se manca una bozza, prepara la consegna dai dati disponibili. "
              "Includi una sintesi finale utilizzabile dall'utente."
        for role, peer in peers.items()
    }, deadline(17, 20))
    lines = [f"- {name} · " + ", ".join(f"{role} {status}" for role, status in statuses.items())
             for name, statuses in results.items()]
    write("RESOCONTO.md", "# Consegne Codex–Claude\n\n" + "\n".join(lines) + "\n\n"
          "Le conclusioni e i rilievi aperti sono nei documenti 03_consegna e 02_revisione.\n")
    while remaining(deadline(17, 45)) > 0:
        time.sleep(min(60, remaining(deadline(17, 45))))
    launchers()
    log("coordinamento concluso")


if __name__ == "__main__":
    main()
