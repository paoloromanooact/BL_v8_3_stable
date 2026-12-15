# Istruzioni per riprendere il progetto

## SCOPO DEL PROGETTO (Gianluca, 15/12/2026) — leggere per primo, a ogni sessione, Claude e Codex

**Rispondere a tutti i punti delle 5 pagine della nota di aprile** (`docs/sharp_bl_diagnostics.pdf`), **in particolare
l'equazione (8) nelle sue due forme e la stima di τ**. Ogni passo deve dire a quale punto della nota risponde.

Punti della nota, **sezione per sezione, tutti da trattare** (la tabella finale D ha una riga per ciascuno, anche se
l'esito è «non decidibile»):
- **§ 1 Motivazione:** eq. (1) quenching di sola ampiezza, eq. (2) quenching dinamico con τ (tempo di memoria della sorgente).
- **§ 2 Quadro fisico:** eq. (3) contributo dipolare per regione δDᵢ ∝ Φᵢ dᵢ cos λᵢ sin αᵢ (tilt con convenzione di Joy);
  eq. (4) parametro di controllo χ = τ ∂ₜB_φ (|χ| ≪ 1 quasi statico, |χ| ≳ 1 soppressione dinamica).
- **§ 3 Che cosa misurare:** eq. (5) proxy di attività T, (6) sorgente S_BL, (7) efficienza ε_BL; **eq. (8): ε_BL = f(T) oppure
  ε_BL = f(T, τṪ) — le due forme — e la stima di τ.**
- **§ 4 Proxy di sorgente SHARP:** 4.1 proxy migliore eq. (9) Σ Φᵢ dᵢ cos λᵢ sin αᵢ Hᵢ (Hᵢ = ±1 Hale/anti-Hale) ed eq. (10) per
  N, S e totale; 4.2 proxy in area eq. (11); 4.3 proxy minimo eq. (12).
- **§ 5 Efficienza:** 5.1 normalizzata in flusso eq. (13); 5.2 normalizzata in area eq. (14).
- **§ 6 Proxy di attività:** eq. (15) T con segno per ciclo, **in quadratura con il dipolo polare**; eq. (16) Ṫ; eq. (17) χ = τṪ.
- **§ 7 Test:** 7.1 test 1, ampiezza contro controllo dinamico, eq. (18) contro (19); 7.2 test 2, dipendenza dalla fase (eq. 20);
  7.3 test 3, residui del tilt contro T o χ (eq. 21); 7.4 test 4, asimmetria emisferica, efficienza e tempo d'inversione
  (eq. 22); 7.5 test 5, resa del campo polare (eq. 23, prima forma; la seconda usa SSN).
- **§ 8 Dati complementari:** 8.1 cataloghi BMR HMI/MDI o sinottici; 8.2 cataloghi di macchie e tilt (Debrecen, Mount Wilson,
  Kodaikanal); 8.3 serie emisferiche (aree, poi SSN) per T_N, T_S; 8.4 serie del campo radiale delle calotte polari.
- **§ 9 Scelte pratiche:** 9.1 bin mensile; 9.2 tilt SHARP in convenzione di Joy firmata; 9.3 anti-Hale esplicite con Hᵢ;
  9.4 regioni non bipolari scartate o trattate a parte; 9.5 lisciatura di T prima della derivata; 9.6 Ṫ come nella
  ricostruzione SINDy (Savitzky–Golay); 9.7 robustezza a bin, finestra di lisciatura e τ assunto.
- **§ 10 Piano minimo:** 10.1 T e χ mensili; 10.2 S_BL; 10.3 ε_BL; 10.4 correlazioni e regressioni con solo T contro (T, χ);
  10.5 ripetere per N e S; 10.6 sorgente cumulata contro variazione successiva delle calotte polari.
- **§ 11 Previsioni falsificabili:** (1) ε_BL dipende più da χ che da T; (2) a pari ampiezza, fasi o cicli a salita rapida
  hanno efficienza minore; (3) contributo dipolare firmato per BMR ridotto nelle epoche di crescita o declino rapido;
  (4) differenze emisferiche nella velocità di salita → differenze di efficienza e/o del tempo d'inversione; (5) resa polare
  per flusso emerso minore quando |χ| è grande.
- **§ 12 Sintesi:** eq. (24) efficienza BL mensile, confronto modelli di sola ampiezza contro dinamici come nella (8).

Regole: **prima i dati HMI**, § 8 come complemento; protocollo congelato prima di ogni stima; **revisione reciproca
Claude–Codex a ogni passo**; via permanente di Gianluca per congelare ed eseguire dopo l'ACCETTO di Codex (le decisioni vere
restano a Gianluca); nessuna bozza di articolo; corse lunghe di notte, automatiche. Programma, stato e calendario:
`docs/PROGRAMMA_EQ8_NOTA_20261215.md` (§§ 8–11; copertura per sezione al § 11). Codex non usa Git.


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
