# ARM XDJ-700 · Verifica MAIN 3.12 TEST

**Esito delle verifiche software** — Eliminato il sovraccosto nella sequenza che lo aveva evidenziato. La 3.12 richiede meno istruzioni della 3.11 in tutti i 74 caricamenti confrontati. Le prove sono eseguite sul binario SH-4 in simulazione. Mancano misure di fluidità, audio e stabilità sui due lettori reali.

## Come è stato misurato il miglioramento

Nel percorso di caricamento ogni beat occupa 16 byte in origine e 20 nella struttura convertita. Il nuovo ciclo usa un avanzamento unico per voce e mantiene l'azzeramento del quinto campo. Risparmia cinque istruzioni per beat, con una istruzione fissa in più all'uscita. Il risultato previsto su una conversione di N beat è un risparmio di 5 × N − 1 istruzioni rispetto alla 3.11.

| Versione | Istruzioni nelle otto analisi | Differenza dalla 3.10 |
|---|---:|---:|
| 3.10 | 68.264 | riferimento |
| 3.11 | 68.554 | +290 (+0,42%) |
| **3.12** | **51.022** | **−17.242 (−25,26%)** |

I brani sintetici della prova hanno rispettivamente 256, 128, 1.000, 256, 192, 420, 1.000 e 256 beat. Il risparmio rispetto alla 3.11 è di 17.532 istruzioni (−25,57%). Sono invariati i conteggi degli aggiornamenti periodici e dei ritiri della griglia. Il dato non misura millisecondi, FPS o carico complessivo del lettore.

La prova estesa include le otto analisi, 18 griglie molto brevi, 20 conversioni ai limiti, 8 con dati diversificati, 6 in riserva, 6 con oltre 4.096 voci e 8 relative al riuso degli indirizzi. Nel gruppo molto breve la 3.12 esegue 23.754 istruzioni contro 24.431 della 3.11 e 23.681 della 3.10. Alcuni caricamenti da 1–9 beat restano più costosi della 3.10. Sono state conservate le protezioni della 3.11. I dettagli per caricamento sono in [Performance.json](Prove/Live/Performance.json).

## Fedeltà dei dati

- Confronto diretto con la 3.11 su 140 griglie e 32.449 beat, inclusi campi a 32 bit variabili, indirizzi con diversi allineamenti a multipli di 4 e lunghezze fino a 5.000. Identici dati, registri controllati al ritorno e sequenza delle scritture. Controllati anche i limiti prima e dopo l'area di destinazione e il terminatore. Vedere [GridABI.json](Prove/Live/GridABI.json).
- Superati 38 casi dedicati alle griglie, con e senza memoria dinamica, inclusi rifiuti dell'allocatore, esaurimento delle riserve e conversioni fino a 65.535 beat. Superati i 6 casi di riutilizzo dello stesso indirizzo senza rilasci prematuri. Identico alla 3.11 l'esito delle simulazioni di correzione interna del tempo di un beat.
- 320 cambi di traccia con riutilizzo degli indirizzi, 640 aggiornamenti, 318 coppie ritirate e 2 ancora nel ciclo previsto. Nessuna griglia errata o errore di rilascio rilevato.

## Funzioni esistenti

- **Browser e LINK** — 4.096 pagine, 4.095 cambi USB/LINK, 17.920 righe, 83.070 allocazioni e altrettanti rilasci. 53.696 cursori aperti e chiusi. Ulteriori 420 rifiuti di allocazione recuperati con nuovo tentativo esplicito, senza dimostrazione di recupero automatico. Le due prove totalizzano 6.541.996 controlli senza errori.
- **Cache dei dati di analisi** — 2.332 richieste su due istanze, 56 nuovi tentativi in condizioni di memoria scarsa. 142 verifiche sui tag e 20 alterazioni dei dati di prova rifiutate. Controllo negativo dei tag sulla 3.09.
- **Performance** — 36 casi Beat Jump e touch per 100.002 verifiche senza errori, inclusi 512 tocchi prolungati, 128 cambi banco e 384 salti prima delle raffiche. Confermati 12 posti, massimo 8 comandi per servizio e scadenza oltre 125 ms. Gate su tutti gli 8 pad in 72 casi. Impostazioni con 2.048 scritture alternate e 4.096 letture dei record simulate.
- **Loop e fase** — 1.800 posizioni sulle sequenze di uscita, poi ulteriori 3.528 posizioni locali e 3.840 campioni remoti sintetici. Nessuno scarto nei casi previsti. Le sequenze continuative sono controllate separatamente dalle singole prove di offset.
- **Interfaccia** — Passati 15 gruppi di regressione e 5 gruppi di integrazione, inclusi Precision Pitch, BPM Decimals, Utility, touch, waveform, jog e Phase Meter. Simulati 12.000 interrupt. Il periodo configurato rimane 33 ms.
- **Trasporto** — Otto gruppi di controlli, compresi avvio, cambio brano, stato e cancellazione dei pad e marcatori. Immagine DSP port8 di 445.488 byte identica alla base ARM 3.00 e alla 3.11. I casi riferiti alla gestione rimossa dal vecchio DSP restano esclusi come indicato in Prove/Live/Transport.json.

## Integrità della consegna

Verificati 320 file protetti. Rispetto alla 3.11 cambiano 30 byte del ciclo e una cifra della versione. Nessuna differenza esterna ai due intervalli. Doppia compilazione e compressione, seguite dalla ricompilazione da SORGENTI.zip. Applicazione di 20.368.432 byte, SHA-256 `03f0f277eef9538448f154e9d9d8ae0f9f0f770f330b557b90e68745d6c8f71c`.

Il parser nativo in simulazione ha superato 18 controlli sul contenitore di laboratorio e 20 sul solo MAIN. Identici 8.257.536 byte di preparazione in memoria. Per la consegna viene usato esclusivamente XDJ700M.UPD, senza PANL. Verificati 238.559 record, CRC16 pari a 2.422 in decimale e decompressione completa. Rifiutati 9 campioni non validi del contenitore e 7 del singolo MAIN. Il verificatore USB ha superato 10 casi in Chrome offline.

SHA-256 di XDJ700M.UPD, 18.607.530 byte

`abdd4677dec3c2c5dd33c3207544d331fb64e30ca66ec3ffde915810e43ac0f6`

## Limiti

I test simulano supporti, risposte del database, tempi di rete, disponibilità della memoria, eventi touch e parti del sistema operativo. Non riproducono il montaggio simultaneo di due chiavette reali, il carico elettrico, la contesa fra attività, la risposta audio e la latenza effettiva. Rimane da verificare la precedente segnalazione di blocco con due USB. Serve il [collaudo a due lettori](COLLAUDO.md) prima di considerare questa versione per un live.
