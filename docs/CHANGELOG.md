# ARM XDJ-700 · Modifiche dalla 3.11 alla 3.12

## Conversione delle griglie

La 3.12 scrive i quattro campi originali e il quinto campo azzerato usando distanze fisse dall'inizio della voce. Avanza di 20 byte una sola volta per beat. Il ciclo SH-4 passa da 17 a 12 istruzioni per beat con un'istruzione aggiuntiva in uscita. La conversione mantiene il terminatore della griglia.

Su 74 caricamenti simulati il lavoro diminuisce sempre rispetto alla 3.11. Nella stessa sequenza di otto analisi che aveva evidenziato il sovraccosto dello 0,42% rispetto alla 3.10, la 3.12 usa 51.022 istruzioni contro 68.554 della 3.11 e 68.264 della 3.10. La riduzione riguarda il lavoro di conversione. Non è stato misurato un incremento degli FPS o della velocità complessiva del lettore.

## Perimetro

31 byte diversi rispetto alla 3.11. Trenta riguardano il ciclo di copia e uno la cifra della versione. Restano invariati gestione della memoria, rilascio delle griglie, griglie lunghe, controlli Beat Jump, 8 Hot Cue, Gate, Precision Pitch, BPM Decimals, Phase Meter, waveform, browser, menu, PRO DJ LINK e DSP. La Stacked rimane assente. Nessuna modifica al recovery.

## Correzioni ereditate dalla 3.11

- Se c'è memoria disponibile la griglia mantiene anche i beat dopo il 4.096° fino alla soglia prudenziale di 65.535. Superata la soglia la nuova griglia viene rifiutata. In emergenza le riserve ospitano fino a 4.095 beat per area. Se mancano spazi liberi la nuova griglia può essere assente.
- La 3.11 ha corretto il riutilizzo degli spazi attivi e il ritiro di un blocco di origine che ricompare durante il rilascio della vecchia griglia. Restano i controlli sulle correzioni interne della griglia a indirizzo invariato.
- La coda Beat Jump trattiene 12 comandi. Il servizio grafico ne esegue al massimo 8 per passaggio. A coda piena un altro comando può essere rifiutato. Un comando in coda da più di 125 ms viene scartato per evitare un salto tardivo.
