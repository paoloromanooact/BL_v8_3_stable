# VERDETTO: MODIFICO

Ho verificato i numeri della tabella. Le correzioni servono solo nella «Lettura».

## Verifica dei numeri

- In ogni riga M0 + M1 + M2 = 100,0%.
- La colonna «M2 fra M1 e M2» si ottiene sia come M2/(M1+M2) sia come BF21/(1+BF21). Gli scarti sono tutti entro l'arrotondamento a una cifra decimale:

| Riga | M2/(M1+M2) | BF21/(1+BF21) | Valore in tabella |
|---|---|---|---|
| HMI R1 | 48,5% | 48,5% | 48,5% |
| HMI C2 | 47,9% | 47,8% | 47,8% |
| ARISE R1 | 50,4% | 50,4–50,5% | 50,5% |
| ARISE C2 | 57,9% | 57,9% | 57,9% |

- BF21 coincide con M2/M1 entro gli intervalli compatibili con l'arrotondamento: 0,942 contro 0,941; 0,918 contro 0,917; 1,016 contro 1,018; 1,375 contro 1,376.
- La formula di conversione è corretta per prior uguali fra i modelli.
- L'intervallo dal 23% al 36% per HMI C2 contiene il valore primario, 32,5%.

## Correzioni

1. **Valore più alto.** «Il valore più alto è il 46,6%» è ambiguo. Il valore più alto della tabella è M0 per ARISE R1, con il 49,0%. Scrivere: «Fra tutti e tre i modelli, la P(M2 | dati) più alta è il 46,6% per ARISE C2, dove BF21 = 1,38».

2. **Prior dei parametri.** L'intervallo dal 48% al 58% vale solo con il prior primario dei parametri. La sensibilità al prior è riportata solo per HMI C2, e lì P(M2 | dati) varia di 13 punti. Scrivere: «Con il prior primario dei parametri, la probabilità di M2 fra M1 e M2 è tra il 48% e il 58%. La sensibilità al prior dei parametri è stata provata solo per HMI C2».

3. **Risposta alla domanda del titolo.** La nota non risponde esplicitamente a «Quanto è sostenuta la forma dinamica?». Aggiungere: «BF21 è compreso fra 0,92 e 1,38, cioè al massimo circa 1,4:1 a favore di M2. Due confronti su quattro favoriscono M1. Il punteggio predittivo fuori blocco di M2 è inferiore in tutti e quattro i confronti. I dati non danno quindi un sostegno apprezzabile al termine in τ²Ṫ² rispetto a M1».

4. **Indipendenza dei confronti.** Accanto a «in tutti e quattro i confronti», ricordare che R1 e C2 condividono le osservazioni, come già scritto più sotto. I quattro confronti non sono quindi repliche indipendenti.
