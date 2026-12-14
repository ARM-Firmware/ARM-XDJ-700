# ARM XDJ-700 · MAIN 3.08 TEST
14 dicembre 2026 · Rapporto di laboratorio

## Difetto e correzione

Su USB il proprietario ha visto soltanto la tonalità nelle righe 2, 3, 4 e 7. Ha confermato che erano brani già suonati. Il difetto si può riprodurre attivando lo stato della riga, senza attendere ore. Questa osservazione spiega il comportamento della foto. Non esclude altri difetti di durata.

Il classificatore nativo a 0x08B8EA8C può emettere 0x025B e 0x0260. Il decodificatore a 0x08DAD946 riconosce i codici bassi 91 e 96 come tracce e conserva lo stato indicato dal byte alto. Il filtro USB della 3.07 accettava solo 4, 47 e 90. Quando scartava una riga, restava il campo secondario nativo, in questo caso la tonalità.

La 3.08 accetta anche 91 e 96. La modifica a 0x092A1C3E occupa gli stessi 32 byte. Cambiano 21 byte effettivi più la cifra di versione. Il controllo della sorgente resta attivo, insieme a quelli su identificatore, titolo, copertina e validità della lista. Le modifiche precedenti alla rotella rimangono invariate.

## Confronto riproducibile nel simulatore SH4

| Prova | 3.07 TEST | 3.08 TEST |
|---|---:|---:|
| Righe senza campi estesi nella pagina di riferimento | 2, 3, 4, 7 | Nessuna |
| Righe già suonate senza campi estesi | 5 373 su 5 373 | 0 su 5 373 |
| Righe ordinarie con campi estesi | 5 379 su 5 379 | 5 379 su 5 379 |
| Residui del nome precedente nei 189 cambi di selezione | 0 | 0 |

Il test simula 1 536 pagine per versione su dati sintetici con tutte le 128 combinazioni di stato delle sette righe. Esegue il classificatore, il percorso locale di lettura, la composizione e la decodifica del firmware. Sono modellati il supporto, gli ingressi della cronologia, il confronto di tonalità e i servizi del dispositivo. Il campo photo in Prove/Played/result.json è una maschera delle righe prive di dati estesi. Il valore 78 corrisponde alle posizioni 2, 3, 4 e 7. La prova non misura la durata di una sessione reale.

Una prova separata passa una pagina mista alla grafica simulata. I record secondari USB coincidono con il riferimento LINK, con 3 229 controlli di presentazione per percorso. Il trasporto fisico e la copia tra i buffer del dispositivo sono simulati. Il percorso di rete della mod è invariato.

## Regressioni e integrità

- 4 096 prove del filtro sulle due versioni. Stessi registri nei 576 confronti di disposizione delle colonne.
- 261 casi USB, 185 pagine e 803 righe LINK con 6 417 allocazioni e altrettanti rilasci nel test. 420 casi per gli eventi del browser.
- 15 gruppi generali superati, fra cui waveform, Phase Meter, pitch, decimali, touch, Beat Jump e Utility. 260 controlli Hot Cue, 18 Gate e 2 048 casi del registro impostazioni.
- Due compilazioni e due compressioni identiche. Applicazione di 20 368 432 byte, compressione di 7 502 124 byte, due byte in più rispetto alla 3.07. Dimensione UPD invariata.
- Il pacchetto di prova locale è solo MAIN. Verifiche previste dal confezionamento su intestazione, CRC, record S2, decompressione, caricatore simulato, confronto con il binario di prova e ricostruzione dai sorgenti. I percorsi di laboratorio si riferiscono all’archivio privato di collaudo.

## Limiti del laboratorio

I conteggi si riferiscono ai casi eseguiti. Restano aperti il collaudo prolungato sul lettore, la conferma della resa fisica delle righe attenuate, il funzionamento con due lettori via LINK e la verifica audio. Nessuna scrittura flash effettuata dal laboratorio. Vedere COLLAUDO.md.
 
## Esito della rilettura

Il confronto dell’UPD decompresso ha confermato tutti i 20 368 432 byte dell’applicazione. I 4 080 record di avvio e aggiornamento sotto 0x40000 coincidono con l’originale. Verificati 238 526 record e CRC16 4920. Il simulatore del caricatore supera 18 controlli sul pacchetto completo di laboratorio e 20 sul solo MAIN. Le due aree di preparazione coincidono su 8 257 536 byte. Il controllo del solo MAIN ha rifiutato sette campioni non validi.

Il verificatore USB offline ha riconosciuto il file corretto, le versioni 3.06 e 3.07 e i tre casi di nome errato, contenuto alterato e file troncato. Il test è avvenuto in Chrome con file locali, senza una chiavetta fisica.


## Riscontro successivo sul lettore

Il proprietario ha comunicato un esito positivo per la 3.08 dopo la segnalazione sulle righe dei brani già suonati. La durata della prova e la configurazione LINK non sono documentate. I conteggi della tabella si riferiscono al simulatore.
