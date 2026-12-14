# MAIN 3.08 TEST · Differenze dalla 3.07 TEST

- La colonna estesa accetta anche le varianti di traccia 91 e 96 prodotte dal classificatore nativo. Il firmware conserva i flag di visualizzazione e i dati originali.
- I controlli su sorgente, indice, ID, copertina, titolo e validità della lista rimangono attivi. Se mancano dati affidabili la riga conserva il formato nativo.
- La modifica resta nella routine di composizione della playlist. Nessun nuovo timer, buffer o accesso ai file. Nessuna modifica a scorrimento, grafica, pacchetti LINK, audio o comandi.
- Nuova identificazione MAIN 3.08 TEST. La versione 3.07 rimane conservata separatamente.

> 14 dicembre 2026 · Il cambio di riga è stato provato con esito positivo sul lettore con MAIN 3.07 TEST.

# ARM XDJ-700 · 3.07 TEST rispetto a 3.06 TEST

- Quando la selezione cambia o la riga dell’artista viene sostituita, il browser richiama la routine originale di arresto per la colonna dell’artista. Chiude l’animazione precedente, libera la superficie temporanea e ripristina il testo fermo.
- Un aggiornamento che lascia intatti nome e selezione mantiene la posizione di scorrimento. Il firmware conserva i tempi di attesa e la velocità della 3.06.
- Gli eventi di avvio e avanzamento della colonna artista vengono confrontati con lo stato del timer attivo. Un evento incompatibile viene ignorato.
- Nessuna modifica alle palette, alle dimensioni delle colonne, ai metadati USB o LINK e ai comandi di Performance. Restano le impostazioni e le funzioni della 3.06. Nessun nuovo timer o buffer permanente.

