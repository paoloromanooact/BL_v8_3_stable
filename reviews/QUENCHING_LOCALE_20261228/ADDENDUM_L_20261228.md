# Addendum L — quenching dinamico nella singola regione HMI (28/12/2026, versione 2)

Programma deciso da Gianluca il 28/12 con priorità sopra P11 (P11 in pausa). Verifica locale delle eq. (1)–(2), delle due forme
dell'eq. (8) e della previsione 3 del § 11 della nota, in revisione mutua Claude–Codex. Le risposte giornaliere di L restano chiuse.
L4 le aprirà solo per i contrasti che superano calibrazione e potenza in L2.

## 1. Domanda

Nella stessa regione HMI, a parità di campo locale T (Bmax), una variazione più rapida del campo si associa a un contributo BL
istantaneo per unità di flusso più debole? Il confronto valuta un'associazione entro regione. M1 usa il solo campo locale; M2
aggiunge il termine dinamico: q⁻¹ = 1 + aT̃² + bṪ̃². Nel caso fisico con a, b > 0, τ_loc = √(b/a) giorni. È una scala regionale
distinta dal τ emisferico dell'eq. (8).

## 2. L0 — fattibilità (chiuso)

- Protocollo `docs/PROTOCOL_LOCAL_DQ_L0.md` congelato dopo 5 giri con Codex (ricevuta 7c68c27); codice `scripts/local_dq_l0.py`
  rivisto in 3 giri (ACCETTO, 5b177bb); corsa su 19 435 mappe (17 976 giornaliere alle 12:00 TAI + 1 459 per il rumore), 5 minuti.
- Riconteggio indipendente di Codex: **CONFERMO** su coppie, rumore e copertura. Esito: `reviews/QUENCHING_LOCALE_20261228/ESITO_L0.md`.

| Coppie / HARP distinte (T = Bmax) | N crescita | N decadimento | S crescita | S decadimento |
|---|---|---|---|---|
| tutte | 548 / 207 | 1 275 / 491 | 607 / 222 | 1 171 / 461 |
| \|ΔLON\| ≤ 30° | 388 / 188 | 903 / 464 | 437 / 206 | 852 / 430 |
| \|ΔLON\| ≤ 15° | 220 / 160 | 499 / 356 | 255 / 175 | 483 / 350 |

- Coppie «di intensità»: stessa regione, stesso ramo (crescita o decadimento rispetto al massimo orario di USFLUX), |Δ ln T| ≤ 0,10,
  differenza dei moduli di Ṫ (pendenza centrata su ~48 h) > 2σ. L0 conta almeno 160 HARP per cella anche con |ΔLON| ≤ 15° fra le
  due epoche. La potenza del confronto si valuta in L2.
- Coppie dirette +Ṫ/−Ṫ: 2 in 2 HARP al Nord, 4 in 3 HARP al Sud. La simmetria si valuta confrontando i cali entro ramo sul supporto
  comune di T, |Ṫ| e longitudine, con margine di ±10 punti percentuali.
- Rumore di Bmax: 2,5 % (regola concordata a 1 h; intercetta del semivariogramma instabile); 1,9 % per il 99,9° percentile.
- Distanza mediana in longitudine fra le epoche di una coppia ≈ 25°: la posizione sul disco va controllata (L2).
- D-L1 ha esito formale «no». La cadenza resta non valutabile sul campione: R per USFLUX è disponibile per tre HARP per ramo (le ore
  06 e 18 TAI sono quasi sempre segnalate in QUALITY). La frazione mediana degli incrementi orari direzionali osservati entro ±60° che
  ricade entro ±50° è 63,2 % in crescita e 82,5 % in decadimento.

## 3. τ_loc e cadenza delle mappe

Per le pendenze distinguibili dal rumore, il tempo di evoluzione mediano (T/|Ṫ|) è circa 12 giorni e il 10° percentile è circa 4
giorni; |Ṫ|/T ha mediana 8 %/giorno, la soglia di rilevazione è ≈ 3 %/giorno. Per le pendenze misurate, il rapporto (τ_loc Ṫ/T)² tra il termine dinamico e quello statico è molto più
piccolo per τ_loc di ore che per τ_loc di qualche giorno. Su scale di poche ore, l'effetto potrebbe essere maggiore durante
variazioni rapide attenuate dalla media su circa 48 ore. L2 cercherà, negli scenari simulati, il primo τ_loc rilevabile sulla griglia da 0,25
a 16 giorni, con calibrazione valida e limite inferiore di Wilson al 95 % almeno dell'80 %. Valuterà separatamente la possibilità di
stimare τ_loc con un intervallo calibrato e finito. Gianluca ha autorizzato l'acquisizione a 3 ore di 148 464 record delle stesse
2 483 HARP, per circa 159 GB stimati. L1–L4 usano le mappe giornaliere. L'analisi a 3 ore richiederà un protocollo dedicato che
stabilisca come trattare l'oscillazione orbitale di SDO.

## 4. L1 e L2 — modello e prova di sensibilità (in corso)

- **L1** rev. 2 ha ricevuto l'ACCETTO di Codex e attende il congelamento congiunto con L2: risposta e = d cos λ sin γ H per epoca,
  confronto con il dipolo assiale dai pixel; modello moltiplicativo e_ir · q(T, Ṫ) · G(LON, B0) con livello per regione e ramo;
  test M2 contro M1 calibrato; stima primaria = calo percentuale a riferimento fisso; contrasti secondari: simmetria
  crescita/decadimento e Nord−Sud.
- **L2** usa due nulli, statistico e geometrico (bipoli sintetici sulle date e posizioni reali, con separazione e tilt che evolvono
  senza quenching: 20 → 45 Mm e tilt da ~0° a Joy in due giorni, Schunker et al. 2020, verificato), più perturbazioni congiunte
  delle stesse mappe e cali noti, con al massimo 62 falsi favori su 1 000 repliche di verifica per ciascun nullo. Per il recupero del
  calo primario del 20 % richiede un limite inferiore di Wilson al 95 % almeno dell'80 %. Il tetto è di 48 ore di parete, pilota
  incluso. Pilota di costo in corso.

## 5. Stato e calendario indicativo

Da 16:40 il programma prosegue in una **sessione autonoma** (`reviews/AUTONOMA_20261228_L/`, compito ACCETTO di Codex dopo 4 giri)
con revisione mutua obbligatoria a ogni passo e sorvegliante ogni 30 minuti. Stima: congelamento L1+L2 nella notte del 28/12;
codice il 29/12; campagna L2 il 30–31/12; esito di L2 (con τ_loc minimo) intorno al 31/12; eventuale risultato sui dati osservati
(solo per i contrasti che superano calibrazione e potenza) 31/12–1/1; poi ripresa di P11. Il calendario è indicativo e dipende dall'esito del pilota, dalle revisioni e dai limiti d'uso.
