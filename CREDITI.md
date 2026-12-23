# Crediti e provenienza

ARM XDJ-700 Firmware Mod è un progetto indipendente. Marchi e firmware originali appartengono ai rispettivi titolari. Il repository non contiene pacchetti UPD ufficiali né l’UPD generato.

- Base ARM 2.52 e modifiche ARM 3.00–3.08. Il nuovo layout web e il generatore sono una continuazione del progetto ARM.
- [700EVO / XDJ-700-EVO](https://github.com/700EVO/XDJ-700-EVO/tree/6d5d17e214609884ed1092d2e0de2e62e21cb2ee) alla revisione 6d5d17e214609884ed1092d2e0de2e62e21cb2ee. Integrazione e rilocazione di componenti per Hot Cue, colori, indicatori, Gate e motore a otto slot, con il lavoro sui menu. I file di progetto conservano i riferimenti alle modifiche e alle sorgenti a monte.
- Per la parte derivata da EVO consultare il testo [GPL](LICENSE) e le [note originali sui componenti di terzi](THIRD_PARTY/README.md). Queste note descrivono l'intero progetto a monte. Non tutte le opzioni EVO fanno parte del firmware ARM.
- Le indicazioni di licenza del progetto a monte non estendono automaticamente le autorizzazioni per risorse di terzi o del produttore. Controllare i diritti sulle modifiche, sulle risorse e sulla ricetta prima della distribuzione pubblica.
- I brani e le copertine nella demo sono esempi grafici sintetici. Il disegno nel browser web non rappresenta una fotografia del display.

## Novità della 3.09

ARM XDJ-700 è un progetto indipendente. Nessuna affiliazione con Pioneer DJ o AlphaTheta.

- [700EVO 1.0.1](https://github.com/700EVO/XDJ-700-EVO/tree/6d5d17e214609884ed1092d2e0de2e62e21cb2ee) per la base integrata nella 3.08, le note sul ritmo grafico e l’interprete SH4. ARM usa un proprio gestore con una parola di stato e il periodo iniziale della GUI a 33 ms.
- [700EVO 1.0.2](https://github.com/700EVO/XDJ-700-EVO/tree/27ec8b696c02b479e4b9c54219cf6f7e0ada25eb) per il recupero del valore GRID e la mappa dei campi nell’XDJ-700. Adattamento di gc_off, GRID_SIGN e dei tre siti relativi alla griglia di DECK_FIX, con il codice e le prove negli indirizzi ARM. Nessuna importazione completa del firmware EVO.
- Licenza GPL-3.0 per il codice derivato, come indicato in LICENSE. I diritti sui materiali dei rispettivi titolari restano separati.

## Novità della 3.10

- [700EVO XDJ-700-EVO 1.0.2](https://github.com/700EVO/XDJ-700-EVO/tree/27ec8b696c02b479e4b9c54219cf6f7e0ada25eb/Firmware%20Mods/XDJ-700) per anlz_src e tg_guard di build_link.py, adattati in anlz.S e reserve.S. Il secondo ramo di reserve.S e il recupero di entry.S sono specifici di questa integrazione. Per la suite di controllo dei tag e le modifiche apportate vedere [project/phase310/tagtests/README.md](project/phase310/tagtests/README.md).

I componenti derivati conservano la [licenza GPL-3.0](LICENSE).

## Novità della 3.11 e della 3.12

[grid311.S](project/phase311/grid311.S) estende il registro delle griglie di 700EVO integrato nella linea ARM 3.00. [jump311.S](project/phase311/jump311.S) gestisce la coda Beat Jump. [grid312.S](project/phase312/grid312.S) ottimizza la conversione delle voci della griglia. Per i moduli derivati vale la [licenza GPL-3.0](LICENSE).
