# Fit Joy 24–25 osservato — lettura concordata Claude–Codex (7 dicembre 2026)

**Risultato (finestra di fase comune, 2187 HARP, procedura del §3 congelata, B = 399, 0 fallimenti).**
Il contrasto ciclo 25 meno ciclo 24 a 16° è +1,78°, intervallo al 97,5 % [−1,27°; +4,61°] (+6,46 per unità di sin λ,
[−4,61; +16,72]): **non distinguibile da zero**. La stima puntuale va nel verso opposto al calo atteso. La finestra T2
(2238 HARP) dà lo stesso esito: +1,75° [−1,16°; +4,37°]. Per emisfero, solo descrittivo: N +2,16° ± 1,71°,
S +1,40° ± 1,58°.

**Sensibilità misurata.** Il test ha rilevato cali di 0,66° e 1,32° a 16° (Δ = −2,4 e −4,8 per unità di sin λ)
rispettivamente nel 2,2 % e nell'8,6 % delle simulazioni, contro l'1,1 % di verdetti di calo sotto il nullo critico.
Non si scrive che l'intervallo «esclude» cali di una certa ampiezza.

**Persistenza.** φ̂ = 0,68 sui dati, contro φ = 0,9 nel nullo critico.

**Non confrontare** con M0 +1,57° della lettura descrittiva del 4/12: quella era sull'intero campione (2485 HARP).

**Sequenza dei controlli d'ingresso (registrata).** Il `--run` è partito alle 09:54 (HEAD 6f668e0) con i controlli
dello script: ricevuta Joy, nullo critico ricontato, serie successive complete, albero pulito. Codex ha chiesto due
controlli più stretti (manifest del nullo confrontato per intero; serie di robustezza q1s5 e q1s8 incluse) quando il
tilt era già stato letto. Il fit non è stato fermato né ripetuto. I due controlli sono stati fatti subito dopo, sugli
stessi file, e passano: `GATE_RECHECK_AFTER_CODEX.json`. Codex: «terrei il fit già eseguito».

**Concordanza del §3 (L2 a 4 catene, MQ):** non ancora eseguita; da pianificare a parte con job autorizzati, senza
ritardare il 3e.
