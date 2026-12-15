# MAIN 3.09 TEST · Verifica software

L’immagine SH4 deriva dalla 3.08 conservata e differisce per 103 byte. Le due compilazioni e le due compressioni coincidono. La compressione occupa 7 502 186 byte, 62 in più della 3.08. Il DSP caricato e le routine di disegno di waveform, pad e browser conservano i byte della 3.08.

## Griglia e Phase Meter

| Prova controllata | Casi | Scarti 3.08 | Scarti 3.09 |
|---|---:|---:|---:|
| Conversione griglia con e senza memoria disponibile | 72 | 54 | 0 |
| Lettura del valore confermato | 6 | 6 | 0 |
| Destinazione della pulizia al caricamento | 2 | 2 | 0 |
| Posizioni simulate su loop da 16, 32 e 64 beat | 1 800 | 1 440 | 0 |
| Type 2 in assenza di un campione LINK preciso al confine di battuta | 1 680 | 1 200 | 0 |
| Continuità del Type 2 con e senza una breve interruzione | 224 | 40 | 0 |

Il test da 1 800 posizioni usa 120, 137,43, 143 e 149,99 BPM, con spostamenti di −85, −17, 0, +12 e +100 ms. Usa la conversione del record e la pubblicazione nativa dell’offset per la waveform e il calcolo di fase SH4. I dati di ingresso, il passaggio al motore, i cursori e le uscite sono simulati. Lo scarto è una differenza dal valore previsto sulla griglia, non una misura dei pixel del display o del segnale audio. Con offset zero le due versioni passano questa prova. Nei 224 fotogrammi, la 3.08 mostra 24 dei 40 scarti dopo il ritorno del dato preciso. Entrambe le versioni passano con dati continui. I casi sono costruiti per esercitare i difetti e non stimano quanto siano frequenti in uso reale.

## Ritmo grafico

L’interprete ha eseguito 798 controlli dell’attesa, altri 40 di configurazione di fabbrica e 768 combinazioni di stato del pannello. Su 600 aggiornamenti simulati a 60 Hz, con immagini disponibili in tempo, si contano 300 visualizzazioni contro le 200 modellate a 50 ms della 3.08. Nella sequenza con ritardi artificiali la 3.09 ne presenta 210. Questa prova esegue il codice della richiesta e del cambio di buffer. La durata del disegno è imposta e non misura il carico della CPU reale. Il ciclo grafico più frequente può lasciare meno tempo alla ricerca e alle copertine.

## Regressioni e integrità

Superati i 15 gruppi della suite SH4, Hot Cue 260/260, Gate 18/18 e 2 048 casi sul salvataggio simulato. Il browser conserva i metadati in tutte le 5 373 righe già suonate su 10 752 righe provate. Su LINK, 185 pagine e 365 018 controlli con 6 417 allocazioni liberate su 6 417. Provati scorrimento, rotella, touch, precisione, passaggio al DSP, Type 1 e 2, Utility, pad e consegna della waveform.

Lettura del caricatore simulata con 18 verifiche sul contenitore di laboratorio e 20 sul singolo MAIN. Confrontati 8 257 536 byte preparati dal caricatore. Respinti 9 campioni di laboratorio e 7 varianti difettose di MAIN. Il solo file di aggiornamento distribuito è XDJ700M.UPD, 18 605 112 byte, 238 528 record, CRC16 0x08F3. Il generatore web e la compilazione indipendente producono lo stesso file. Verificatore USB offline provato in sette casi.

**Limite del risultato.** Nessuna scrittura in memoria flash, prova su due XDJ-700, misura fisica degli FPS o verifica del tasto RELOOP/EXIT sul segnale audio. Il difetto segnalato non si può dichiarare risolto sull’hardware. Vedere COLLAUDO.md.
