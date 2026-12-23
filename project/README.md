# Sorgenti ARM

Questa cartella raccoglie i moduli ARM di riferimento, i costruttori incrementali per il browser e i programmi di prova della 3.12. La distribuzione della pagina usa index.html e src. La ricompilazione dell'intero laboratorio richiede anche input esterni.

- phase252 conserva sorgenti di riferimento per Performance, Precision, BPM, Utility, Phase Meter, menu e waveform. I file grafici generati dagli originali non sono inclusi.
- phase300 contiene l'integrazione con i componenti a monte. Il riferimento Git è specificato nei [crediti](../CREDITI.md). L'integrazione richiede la copia di quella revisione in phase300/ref/evo, l'applicazione ARM di base e gli strumenti di sviluppo indicati negli script.
- phase301–phase308 contengono le successive modifiche del browser e del selettore, in ordine di applicazione. Il costruttore 308 verifica l’impronta della 3.07 prima di assemblare played.S. Impostare SH_ELF_BIN alla cartella degli strumenti GNU SuperH. Leggere [istruzioni di laboratorio](phase308/RICOMPILAZIONE.md).

Questa selezione non è un ambiente di compilazione autonomo. Servono gli originali consentiti, gli ingressi RAW delle fasi precedenti, le dipendenze esterne e le fixture per ripetere l’intero laboratorio. Nessun eseguibile o pacchetto di aggiornamento è incluso. Gli strumenti di prova con percorsi relativi presuppongono una copia di sviluppo separata.

- [phase309](phase309/RICOMPILAZIONE.md) contiene il passaggio dalla 3.08 alla 3.09, le correzioni GRID e Type 2, la cadenza grafica e le relative verifiche. La base e le dipendenze esterne restano necessarie.

- [phase310](phase310/RICOMPILAZIONE.md) contiene il passaggio dalla 3.09 alla 3.10. Servono anche gli ingressi di laboratorio indicati nelle istruzioni.
- [phase311](phase311/RICOMPILAZIONE.md) contiene il passaggio dalla 3.10 alla 3.11 per le griglie e Beat Jump.
- [phase312](phase312/RICOMPILAZIONE.md) contiene il passaggio dalla 3.11 alla 3.12 con la conversione ottimizzata. Gli script di laboratorio completi presuppongono una copia di sviluppo con gli input e gli strumenti esterni indicati nelle note di ciascuna fase.
