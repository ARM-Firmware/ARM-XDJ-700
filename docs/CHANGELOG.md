# ARM XDJ-700 · MAIN 3.09 TEST

## Differenze dalla 3.08

- Il ciclo grafico normale passa da 50 a 33 ms. Il programma avanza i timer grafici di 33 ms per ciclo e lascia almeno due aggiornamenti del pannello tra immagini nuove. Se un fotogramma è in ritardo, il display attende quello pronto. Il limite obiettivo è 30 FPS a 60 Hz.
- Il lettore conserva lo spostamento positivo o negativo della beatgrid anche quando riutilizza una griglia già convertita. Dopo una modifica, il programma legge il valore confermato nel campo dell’XDJ-700.
- Entrambe le procedure di carico azzerano il puntatore corretto alla griglia ed evitano di scrivere nella struttura adiacente.
- Phase Meter Type 2 conserva il tempo trascorso oltre il confine della battuta quando manca un aggiornamento LINK preciso e non è arrivato un nuovo beat utilizzabile.
- Restano invariati grafica e colori di Blue, RGB e 3-Band. Rimangono gli otto Hot Cue, Gate Cue, Beat Jump, Precision Pitch, BPM a due decimali, Shortcut, filtri, Phase Meter Type 1 e vista estesa USB e LINK, inclusa la correzione della 3.08 sui brani già suonati.

Non ci sono modifiche al codice DSP, ai comandi di raddoppio o uscita dal loop, ai pacchetti LINK o ai parametri elettrici del display. Le correzioni di griglia recuperate possono incidere sul punto usato dalla quantizzazione. Verificare sempre sul lettore sia il suono sia le linee.
