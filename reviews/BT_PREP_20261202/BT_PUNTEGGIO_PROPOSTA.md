# BT-HMI — proposta operativa per il punteggio primario

Nota di preparazione, 2 dicembre 2026. La bozza BT resta da rivedere dopo
il completamento dello sviluppo SFT e prima di leggere gli esiti delle 48
coppie riservate. Questa nota usa il protocollo in bozza, lo schema delle
uscite SFT e un esempio aritmetico.

## Dato e confronto

Per ogni coppia usare una sola riga `kind=raw` e la stessa osservazione
`obs_D_g` per tutti i candidati. Le tre previsioni del dipolo sul dominio
comune, in gauss, sono `persistence_D_g`, `rotation_D_g` e
`eta466.8_du0.025_D_g`. Legare la riga a HARPNUM, ai due T_OBS e alla
componente del campione congelato. I tre modelli si valutano sulle stesse
coppie misurabili. Conservare i denominatori per strato e motivo di
esclusione. La griglia di trasporto è una sensibilità separata.

## Modello d'errore da chiudere sullo sviluppo

La versione minima della densità di lavoro ha come centro la previsione
SFT o del riferimento e usa la stessa famiglia e la stessa regola per la
scala degli scarti. Una prima proposta è una scala residua comune,
calibrata sullo sviluppo e propagata al punteggio. Va deciso prima
quali scarti informano quella scala e se differenziarla per intervallo
o geometria. Le tre previsioni della stessa coppia condividono la stessa
osservazione, quindi i tre scarti non vanno conteggiati come tre repliche
indipendenti per stimare la scala.

La scala residua combina misura, evoluzione non descritta e geometria.
C a 1–2 ore dà un riferimento empirico della variabilità a breve distanza.
Per separare l'errore dei due istanti, la loro correlazione e la
discrepanza del trasporto servono ipotesi o dati aggiuntivi. Se si usa
una densità di lavoro, il confronto riguarda le previsioni dei tre
candidati nella popolazione del pilota.

## Punteggio e controlli da portare alla revisione

- Unità di confronto: differenza appaiata di log-densità predittiva
  sulla stessa osservazione. Ogni densità integra l'incertezza dei
  parametri stimati nello sviluppo. Con estrazioni posteriori si
  calcola log della media delle densità, con logsumexp numericamente
  stabile.
- Prima della verifica stabilire se l'obiettivo è la previsione
  marginale della singola coppia oppure la previsione congiunta per
  componente. Nella seconda, con un effetto condiviso, si integra
  dopo avere combinato le likelihood condizionali della componente.
- Dichiarare se aggregare sul campione o usare i pesi N/n per il
  bacino eleggibile. Conservare comunque punteggi per coppia, strato
  e componente, così si può ricontare l'aggregazione e rispettare
  le dipendenze nell'incertezza.
- Controlli aritmetici: previsioni identiche devono dare differenza
  zero. Con errori gaussiani e scala comune pari a 1 G, passare da
  uno scarto di 2 G a uno di 1 G deve dare +1,5 unità di log-score.
  Una coppia misurabile per un solo candidato non entra nella
  differenza appaiata e va contata nel rapporto.
- Verificare anche la copertura predittiva, la dipendenza degli
  scarti da durata e geometria e l'effetto delle code. Un punteggio
  relativo può favorire un candidato anche se la sua densità è
  inadeguata in assoluto.

La decisione sul riuso delle 48 coppie per BT va presa prima di aprirne
gli esiti SFT. L'attuale alternativa in un campione separato ha solo
1 e 5 candidati nelle due celle da 1–3 giorni.
