# Equazione (8), protocollo E1 — confronto dell'efficienza per regione: nostra eᵢ contro ARISE e Yeates 2020

Bozza di Claude, 15/12/2026, non congelata, da rivedere con Codex. Richiesta di Gianluca (15/12): «scrivila e
revisionati con codex». Segue il pilota P0 (`docs/PROTOCOL_EQ8_ARISE_MATCH_P0.md`, ricevuta
`results/EQ8_HMI/ARISE_P0/FREEZE_P0.json`, esito fattibile, riconteggio di Codex: CONFERMO) e il § 6 dei protocolli C e C1.

## 0. Domanda, ruolo e cecità

- **Domanda.** La nostra efficienza per regione eᵢ, la risposta dell'eq. (8) in R1, concorda con quella ricavata da due
  procedure indipendenti di identificazione e misura sugli stessi dati HMI (ARISE v4.0 e Yeates 2020)? La discordanza
  dipende dal tasso Ṫ o dall'ampiezza T? Una discordanza che dipende da Ṫ potrebbe creare o nascondere un effetto
  della seconda formula.
- **Che cosa non è.** Non è un test dell'eq. (8) e non emette verdetti sulla dinamica. Le tre procedure usano gli stessi
  dati HMI: la concordanza verifica identificazione, maschere e bipolo, non l'indipendenza strumentale. D_f (trasporto)
  resta fuori.
- **Cecità.** Le nostre eᵢ sono note. I valori ARISE di Dᵢ, Dᵢᴮ e dei flussi, e le colonne 6–11 di Yeates, non sono mai
  stati analizzati: P0 ha letto solo CR, etichette e baricentri (ARISE) e le colonne 1–5 (Yeates); il 15/12 è stata
  vista solo la prima riga di dati ARISE (CR 1909, era MDI, fuori perimetro). Questo protocollo si congela prima di
  aprirli.

## 1. Campioni

- **E1-A (ARISE, primario).** Le regioni del campione R1 (`ROWS_R1_sqrt_masked.csv`) la cui HARP forma una coppia 1:1
  **netta** in P0 a θ_max = 4° (`MATCH_TABLE_HARP.csv`, classe `net`): attese 1055. Sensibilità: coppie nette a 3° e 6°
  (ricostruite con lo stesso abbinatore congelato di P0, senza nuova corsa di P0) e tutte le coppie nette del catalogo
  primario con `valid_bl` (non solo R1).
- **E1-Y (Yeates).** Regioni R1 la cui HARPNUM compare in Yeates 2020 (chiave vera; ciclo 24, fino al 5/4/2020).
- **Unità di analisi.** La regione con il suo record primario (lo stesso della nostra eᵢ).

## 2. Efficienze da confrontare

Tutte in Mm, positive per una regione normale (Hale e Joy):

- **Nostra:** eᵢ = dᵢ cos λᵢ sin γᵢ Hᵢ (colonna `response_e_mm`).
- **ARISE, mappa:** e^A = σ_c · 8πR³ Dᵢ / (3Φ_A), con Φ_A = Flux(pos) + |Flux(neg)| (flusso unsigned totale, Φ = 2Φ̄
  dopo il bilanciamento), R = 6,96·10¹⁰ cm, Dᵢ in G: G·cm³/Mx = cm, diviso per 10⁸.
- **ARISE, bipolo:** e^{A,B} come sopra con Dᵢ_bmr.
- **Yeates, mappa e bipolo:** e^Y = σ_c · 8πR³ D / (3Φ_Y), con D = `Dipole` (col. 8) o `Bip-Dipole` (col. 11) e Φ_Y =
  `Unsgnd flux` (col. 6, linea di vista).
- **σ_c** = +1 per il ciclo 24 e −1 per il 25, dal `cycle` della nostra regione in R1. È il segno di −`expected_leading_sign`
  al Nord nel catalogo (verificato il 15/12: −1 nel 24, +1 nel 25; il valore 0, segno non definito, non serve perché σ_c
  si fissa dal ciclo). Dᵢ porta il segno assiale assoluto, uguale nei due emisferi per una regione normale. La
  convenzione di ciclo è condivisa con la nostra eᵢ e non è verificata da E1.
- Il fattore MDI/HMI (1,36) non entra: tutto il perimetro è HMI e il rapporto D/Φ è adimensionale rispetto alla scala di B.

## 3. Controllo d'ingresso (convenzione di segno)

Prima di ogni altra statistica, su E1-A: la frazione di coppie con segno concorde fra e^A (mappa) ed eᵢ deve avere
limite inferiore Wilson 95% > 0,5. Altrimenti E1 si ferma con «convenzione da verificare» e nessuna statistica si
interpreta (si correggono le definizioni con un emendamento). Stesso controllo per E1-Y.

## 4. Statistiche

Per ciascun confronto (A mappa, A bipolo, Y mappa, Y bipolo) contro la nostra eᵢ:

1. **Concordanza di rango.** ρ di Spearman, con intervallo al 95% da bootstrap a blocchi mobili per CR (blocchi di 12 CR
   come `BLOCK` del runner; si ricampionano blocchi di CR consecutive con tutte le loro regioni; 2000 repliche;
   percentili 2,5 e 97,5).
2. **Segno.** Frazione con segno concorde, Wilson 95%.
3. **Scala (descrittiva).** Pendenza di Theil–Sen di e^A su eᵢ e rapporto delle mediane di |e|; nessuna soglia, perché
   soglie di campo (ARISE 30 G, noi 100 G) e componente (Yeates in linea di vista) cambiano la scala.
4. **Dipendenza della discordanza dai predittori dell'eq. (8)** (punto centrale per la seconda formula). ρ di Spearman
   entro i terzili di R7 (tasso, w = 7) e di T0 (ampiezza) del campione E1, con la differenza ρ(terzile alto) − ρ(terzile
   basso) e il suo intervallo dallo stesso bootstrap a blocchi. In più, la regressione dei ranghi normalizzati
   r(e^A) − r(eᵢ) su R7 e T0 standardizzati, pendenze con lo stesso bootstrap.
5. **Copertura (da P0).** Si ripete il confronto pesando ogni regione con l'inverso della copertura del suo terzile di T0
   (Codex, esito P0: copertura 63% → 53% dal terzile basso all'alto).

## 5. Lettura fissata prima

- **Concordanza** (A mappa, primaria): «buona» se il limite inferiore di ρ ≥ 0,6; «moderata» se ≥ 0,3; altrimenti
  «scarsa». Le altre tre si riportano con la stessa scala, senza gerarchia.
- **Dipendenza dal tasso:** «non rilevata» se gli intervalli della differenza fra terzili di R7 e della pendenza su R7
  contengono 0; altrimenti «rilevata», con verso e ampiezza. Lo stesso per T0. Una dipendenza rilevata da R7 va
  riportata come possibile artefatto di misura nella risposta dell'eq. (8), da trattare prima di altre analisi.
- Nessuna conclusione sulla dinamica (dT/dt) viene da E1.

## 6. Parte B, descrittiva (facoltativa, da decidere in revisione)

Sul sottoinsieme E1-A, con il runner congelato `scripts/eq8_hmi_r1.py` e il livello R1 ristretto (funzione `subset` di
`eq8_hmi_r1_observed.py`): fit di M1 e M2 (profilo di τ) e della statistica di rilevazione fuori blocco, una volta con eᵢ e
una con e^A (mappa, riscalata sulla mediana di |eᵢ|). Solo descrittiva: nessuna soglia, perché il sottoinsieme non ha uno
studio di potenza; nessun verdetto. Serve a vedere se la scelta della procedura di misura sposta le stime di a e di τ.

## 7. Semi, codice, prodotti

- Semi: intervallo `37_500_000–37_509_999` (verificato libero il 15/12, da registrare al congelamento):
  default_rng(37_500_000 + 1000·k), k = indice del confronto (0–3) e della sensibilità.
- Script: `scripts/eq8_arise_efficiency_e1.py` (selftest sintetico; lettore ARISE esteso alle colonne K, L, N, P; Yeates
  colonne 6, 8, 11), che legge le coppie dal prodotto congelato di P0 e verifica gli hash della sua ricevuta di corsa.
- Prodotti in `results/EQ8_HMI/ARISE_E1/`: `E1_PAIRS.csv` (una riga per regione con le quattro efficienze), `E1_SUMMARY.json`,
  ricevuta di corsa con gli hash. Una sola corsa, come in P0.

## 8. Ordine

1. Revisione di Codex di questo testo; poi script e selftest; revisione del codice.
2. Via di Gianluca, congelamento con ricevuta, corsa (pochi minuti), riconteggio di Codex.
