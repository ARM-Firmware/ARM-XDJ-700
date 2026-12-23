# Ricompilare ARM XDJ-700 MAIN 3.12 TEST

Le istruzioni seguenti descrivono il laboratorio di sviluppo. Le cartelle Base, Laboratorio e Prove e il pacchetto SORGENTI.zip si riferiscono alla distribuzione privata. Questo repository include i sorgenti incrementali e il generatore web.

## Ingresso e strumenti

Serve la MAIN 3.11 TEST decompressa, lunga 20 368 432 byte, con SHA-256 `cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93`. Il costruttore legge l'applicazione grezza. Un UPD è un contenitore diverso. In SORGENTI.zip, Base contiene il pacchetto della 3.11 e le istruzioni della base. La cartella 312 contiene le modifiche della 3.12 e il materiale delle verifiche. La licenza è inclusa.

Usare Python 3 con le asserzioni attive e la toolchain GNU SuperH su Windows. Impostare SH_ELF_BIN sulla cartella bin contenente sh-elf-gcc, sh-elf-objcopy e sh-elf-objdump. Collocarla all'inizio del PATH. Dalla cartella 312 eseguire

```text
python -B build312.py percorso/311/candidate_application.bin prova
```

Confrontare prova/LAB.json con Prove/LAB.json. Il codice di copia è in grid312.S. L'applicazione attesa ha SHA-256 `03f0f277eef9538448f154e9d9d8ae0f9f0f770f330b557b90e68745d6c8f71c`. La compressione con lzss_optimal.exe produce 7 503 181 byte con SHA-256 `05950f024dbb890956b34f2f9867ebf1382c64e74b2f7168ff591cf476738ac4`. Non installare il binario grezzo o il flusso compresso.

## Riproduzione delle prove

Per il confronto diretto della routine, inserire la base 3.11 in safe/candidate_application.bin e il nuovo risultato in qa/arma/candidate_application.bin. Dalla cartella 312 eseguire `python -B abi312.py`. Viene usato l'interprete SH-4 di tagtests. Il risultato viene scritto in qa/abi312.json.

La suite completa utilizza il laboratorio storico con le cartelle phase252, phase300–311, simboli, dati originali, controlli delle versioni protette, GNU GDB per SH-4, dipendenze Python e Playwright con Chrome. Gli originali e le toolchain non sono inclusi. Laboratorio contiene i test aggiuntivi, con percorsi relativi alla radice work. Nella stessa radice il contenuto di 312 corrisponde a phase312. Il controllo negativo delle prove tagtests rimane la 3.09 in phase310/safe.

Le misure sono riferite a una copia esatta dell'eseguibile. In work/extras312 il confronto con le versioni 3.10 e 3.11 si esegue con

```text
python -B compare312.py 03f0f277eef9538448f154e9d9d8ae0f9f0f770f330b557b90e68745d6c8f71c
```

La pipeline di laboratorio protegge la base, esegue due compilazioni isolate e vincola le prove all'applicazione. release312.py controlla i report, la ricompilazione da archivio, l'UPD decompresso e il pacchetto. Il verificatore HTML incluso controlla il nome e l'impronta della copia destinata alla chiavetta.
