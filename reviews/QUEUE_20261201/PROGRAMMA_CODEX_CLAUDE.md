# Programma Codex–Claude del 1° dicembre 2026

Orari locali Europe/Rome. Il programma prosegue dopo la chiusura del terminale. Lasciare acceso il computer.

## 1° dicembre, prima delle 18:00

- Claude cura l’operatività SFT e le correzioni di protocollo e codice BQ-D. Codex rivede in modo indipendente le prove e i riscontri locali. Le revisioni BQ-D sono nel registro `reviews/BQ_D_CODEX_REVIEW_20261201/`. Il fit sui tilt osservati attende la ricevuta e il via esplicito previsto dalla bozza.
- BQ-HMI ha completato tutte le 80 repliche di potenza L1. Anche le otto corse L2 dei blocchi 3 e 4 sono terminate. `b4_G1_r0_L2_M0_none` ha superato 5 controlli di addestramento su 6 e resta da diagnosticare nella prossima finestra BQ. Le 100 repliche BQ-D attendono la prima notte BQ libera dopo il congelamento.

## 1° dicembre alle 18:00 → 2 dicembre alle 09:00

- Finestra riservata a SFT. Il lanciatore già armato in `BL_wt_sft` usa le sole 24 coppie di sviluppo, con un tetto di 9 GiB, almeno 10 GiB di memoria disponibile all’avvio e fino a tre processi a un thread. Salva per coppia e conserva la directory di lavoro per riprendere le coppie rimaste. Le 48 coppie di verifica restano riservate.
- Verificati il lanciatore e il blocco systemd della sospensione, entrambi senza terminale associato. Il blocco è attivo fino alle 10:00 del 2 dicembre. `Linger=yes` consente al servizio utente dei resoconti di rimanere attivo dopo il logout.

## 2 dicembre, dalle 09:17

- Il servizio `bl-assistant-resume-20261201.service` avvia i resoconti locali di Claude e Codex. Entrambi leggono i prodotti salvati e riportano coppie concluse, diagnostica disponibile di bordo e convergenza, eventuali arresti e coppie da riprendere. I resoconti si salvano in `reviews/QUEUE_20261201/assistant_resume/state/`.
