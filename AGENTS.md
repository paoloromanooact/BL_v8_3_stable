# Istruzioni per riprendere il progetto

## SCOPO DEL PROGETTO (Gianluca, 15/12/2026) — leggere per primo, a ogni sessione, Claude e Codex

**Rispondere a tutti i punti delle 5 pagine della nota di aprile** (`docs/sharp_bl_diagnostics.pdf`), **in particolare
l'equazione (8) nelle sue due forme e la stima di τ**. Ogni passo deve dire a quale punto della nota risponde.

Punti della nota, tutti da trattare (la tabella finale D ha una riga per ciascuno, anche se l'esito è «non decidibile»):
- eq. (1)–(2): quenching di sola ampiezza e dinamico; **eq. (8) forma 1, ε_BL = f(T), e forma 2, ε_BL = f(T, τṪ); stima di τ**
  (eq. 4, 17: χ = τṪ);
- eq. (3), (6)–(7): proxy dipolare per regione, tilt di Joy firmato, fattore Hale; eq. (9)–(14): sorgente S_BL ed efficienza
  ε_BL (flusso e area), per emisfero e totale; eq. (5), (15)–(17): T, Ṫ, χ;
- § 7 test 1–5: (1) modelli annidati eq. (18) contro (19); (2) fasi del ciclo; (3) residui di Joy contro T o χ; (4) asimmetria
  emisferica e tempo d'inversione polare; (5) resa del campo polare, eq. (23);
- § 8 dati complementari: 8.1 cataloghi BMR HMI/MDI; 8.2 cataloghi di tilt (Debrecen, Mount Wilson, Kodaikanal); 8.3 serie
  emisferiche (aree, poi SSN); 8.4 calotte polari;
- § 9.1–9.7 scelte pratiche (bin mensile, Joy firmato, anti-Hale, bipolarità, lisciatura prima della derivata, Ṫ come in
  SINDy, **robustezza a bin, lisciatura e τ**);
- § 10.1–10.6 piano minimo (fino a 10.6: sorgente cumulata contro calotte polari);
- § 11 previsioni falsificabili 1–5; § 12 efficienza mensile eq. (24).

Regole: **prima i dati HMI**, § 8 come complemento; protocollo congelato prima di ogni stima; **revisione reciproca
Claude–Codex a ogni passo**; via permanente di Gianluca per congelare ed eseguire dopo l'ACCETTO di Codex (le decisioni vere
restano a Gianluca); nessuna bozza di articolo; corse lunghe di notte, automatiche. Programma, stato e calendario:
`docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§§ 8–10). Codex non usa Git.


Prima di lavorare leggere `docs/BL_WORK_PLAN.md` (priorita comuni Codex–Claude),
poi `docs/HANDOFF.md`, `README.md` e `docs/PROJECT_STATUS.md`. Questi documenti descrivono lo stato registrato:
verificare sempre lo stato effettivo con Git prima di agire.

L'ordine operativo segue l'ultima decisione dell'utente riportata in piano e
HANDOFF, non i riepiloghi storici: al 25 novembre BQ-HMI e prioritario, C e
attivo, SFT prepara BT e i nests sono pianificati ma sospesi. I due controlli
SFT restano obiettivi della sorgente BL. Mantenere il richiamo al piano sopra
la cronologia e verificare le assegnazioni Codex/Claude per non duplicare
lavoro. Il piano non sostituisce i protocolli congelati. SINDy e separato.

**Vincolo permanente per Codex e Claude:** ogni attivita serve uno dei due pilastri fissati in testa
al piano: (1) sorgente BL P1 → verifica mappa/bipolo e osservazioni/C → BT; (2) quenching BQ-HMI → BQ-D.
La fase corrente usa solo HMI: BQ-M e futuro, nests sospesi. L'eventuale sintesi P resta nel pilastro BL.
Dichiarare obiettivo e stato del lavoro, senza confondere test sintetici con risultati osservati.
Non aprire altre linee mentre le prove in corso saturano la macchina; privilegiare revisioni/documentazione.

Sul branch `v8.4-python-gianluca` leggere prima `README_V84.md` e i protocolli
`docs/PROTOCOL_P1_SBL_SERIES.md` e `docs/PROTOCOL_P2_QUENCHING.md`: sono
congelati e non si modificano; una regola nuova richiede un nuovo protocollo,
scritto prima di eseguirlo.

- Comunicare con Paolo in italiano, con aggiornamenti brevi e concreti.
- Non modificare convenzioni scientifiche, soglie, segni o geometria per una
  semplice attività di manutenzione del repository.
- Preservare i dati locali in `data/`, `output/`, `logs/`; sono esclusi da Git.
- Non aggiungere FITS, risultati o credenziali ai commit.
- Per controlli offline usare `bash scripts/check_repo.sh` e
  `git diff --check`; i test IDL richiedono un ambiente SSW funzionante.
- Non attribuire ai controlli di sintassi una validazione scientifica.
- Il prossimo passo concordato è il push su GitHub dopo che Paolo avrà
  fornito il repository e sarà disponibile l'autenticazione. Non inventare
  username/URL, non cambiare visibilità e non usare force push.
- Aggiornare il documento di passaggio quando cambiano decisioni o stato.
