# Preparazione per GitHub Pages

Il pacchetto contiene una pagina statica autosufficiente. Nessun servizio di generazione remoto, chiave API o account dei visitatori.

## Prima della pubblicazione

1. Completare il [collaudo sui lettori](COLLAUDO.md) e registrare versione, esiti e limiti. Lasciare TEST finché l'accettazione rimane aperta.
2. Verificare [crediti](../CREDITI.md), licenze, contenuto della ricetta e disponibilità del codice sorgente corrispondente per i componenti distribuiti. La ricetta contiene dati compilati della modifica. Il controllo automatico dei formati del repository non determina i diritti di distribuzione.
3. Controllare il contenuto dell'archivio del sito. Non pubblicare la cartella di laboratorio, il pacchetto privato con le prove, gli UPD, i due originali commerciali o i backup.
4. Eseguire i comandi del README nella radice e confrontare il file prodotto con il digest della build approvata.

## Quando si decide di pubblicare

Usare un repository dedicato. Inserire i contenuti di questa cartella nella radice del ramo main, inclusi index.html e .nojekyll. In Settings → Pages scegliere Deploy from a branch, main e /(root). Salvare e verificare la pagina HTTPS dopo il completamento della distribuzione. Il link GitHub del footer compare automaticamente sugli indirizzi standard di progetto github.io.

Ricontrollare da una finestra privata le due lingue, il download della copia offline, un rifiuto e una generazione valida. Conservare una copia della revisione pubblicata e il digest del risultato.

[Documentazione ufficiale di GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
