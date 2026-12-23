# Crediti · ARM 3.12

ARM XDJ-700 è un progetto indipendente. Nessuna affiliazione con Pioneer DJ o AlphaTheta.

- [700EVO 1.0.1](https://github.com/700EVO/XDJ-700-EVO/tree/6d5d17e214609884ed1092d2e0de2e62e21cb2ee) per la base integrata nella 3.08, le note sul ritmo grafico e l’interprete SH4. ARM usa un proprio gestore con una parola di stato e il periodo iniziale della GUI a 33 ms.
- [700EVO 1.0.2](https://github.com/700EVO/XDJ-700-EVO/tree/27ec8b696c02b479e4b9c54219cf6f7e0ada25eb) per il recupero del valore GRID e la mappa dei campi nell’XDJ-700. Adattamento di gc_off, GRID_SIGN e dei tre siti relativi alla griglia di DECK_FIX, con il codice e le prove negli indirizzi ARM. Nessuna importazione completa del firmware EVO.
- Licenza GPL-3.0 per il codice derivato, come indicato in LICENSE. I diritti sui materiali dei rispettivi titolari restano separati.

- [700EVO XDJ-700-EVO 1.0.2](https://github.com/700EVO/XDJ-700-EVO/tree/27ec8b696c02b479e4b9c54219cf6f7e0ada25eb/Firmware%20Mods/XDJ-700) per anlz_src e tg_guard di build_link.py, adattati in anlz.S e reserve.S. Il secondo ramo di reserve.S e il recupero di entry.S sono specifici di questa integrazione. Per la suite di controllo dei tag e le modifiche apportate vedere 312/tagtests/README.md in SORGENTI.zip.

- La 3.11 estende il registro delle griglie di 700EVO integrato nella linea ARM 3.00. Adattamenti SH-4, prove di memoria e gestione Beat Jump sono inclusi nei sorgenti incrementali.

- La 3.12 ottimizza il ciclo di copia della griglia sul percorso SH-4 di gc_own già integrato. La modifica e i confronti sono inclusi nei sorgenti incrementali.
