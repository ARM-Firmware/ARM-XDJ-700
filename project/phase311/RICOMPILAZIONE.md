# Ricompilare ARM XDJ-700 MAIN 3.11 TEST

## Base

Serve la MAIN 3.10 TEST decompressa, lunga 20 368 432 byte. Il suo SHA-256 è `1cc7e13875dbc1f5599e9abcb46caabbb2ae6cc2e907e7df12d666778f625a28`. Non usare il file UPD come ingresso del costruttore. L'originale e il recovery rimangono separati.

SORGENTI.zip contiene in Base il pacchetto dei sorgenti della 3.10 con la relativa procedura e la licenza. La cartella 311 contiene le modifiche della 3.11. Per riprodurre la compilazione incrementale su Windows usare Python 3 con le asserzioni attive e la toolchain GNU SuperH. Impostare SH_ELF_BIN sulla cartella bin che contiene sh-elf-gcc, sh-elf-objcopy e sh-elf-objdump e collocarla all'inizio del PATH. Dalla cartella 311 eseguire

```text
python -B build311.py percorso/310/candidate_application.bin prova
```

Il costruttore verifica l'impronta di partenza e i moduli grid311.S e jump311.S. Confrontare prova/LAB.json con Prove/LAB.json. L'applicazione attesa ha SHA-256 `cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93`. La compressione con lzss_optimal.exe produce 7 503 159 byte con SHA-256 `6ed3495dd45e0b4cf22f41e9b1183d40fbc181b9a66cb0e57bb6b2e850e8531b`. Il file binario grezzo e il flusso compresso sono intermedi di compilazione e non vanno installati.

## Prove

Per le prove complete serve il laboratorio storico con le cartelle phase252, phase300–310, simboli, dati originali, controlli delle versioni protette, GNU GDB per SH-4, dipendenze Python e Playwright con Chrome per il verificatore USB. Non sono inclusi gli aggiornamenti originali o le toolchain.

Le prove aggiuntive sono in Laboratorio, con percorsi relativi alla radice work. Nella stessa radice il contenuto di 311 corrisponde a phase311. La cartella safe di phase311 contiene la base 3.10. La prova tagtests usa come controllo negativo la 3.09 in phase310/safe. Per il confronto griglie passare al test il percorso della nuova applicazione decompressa.

```text
python -B tests311/test_grid.py phase311/qa/arma/candidate_application.bin --out delivery311.json
python -B review311/replay_grid311.py phase311/safe/candidate_application.bin phase311/qa/arma/candidate_application.bin
python -B jump311/verify_jump311.py phase311/qa/arma/candidate_application.bin
python -B jump311/verify_timer.py phase311/qa/arma/candidate_application.bin
```

La pipeline di laboratorio protegge la base, esegue due compilazioni isolate, prepara i test per il candidato e confronta l'UPD decompresso. release311.py verifica le prove già prodotte, l'integrità dei sorgenti e la ricompilazione da archivio prima della consegna. Per verificare la propria copia dell'UPD è sufficiente il verificatore HTML incluso.
