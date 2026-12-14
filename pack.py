"""Build a self-contained, offline capable GitHub Pages document."""
from pathlib import Path
from html import escape
import re
def read(name):return (Path("src")/name).read_text(encoding="utf-8")
def tr(tag,it,en):
 return f'<{tag} data-en="{escape(en)}">{escape(it)}</{tag}>'
features=[
("Hot Cue A–H","Hot Cue A–H","Quattro pad per banco. Tocca BANK per passare da A–D a E–H. DELETE/CALL richiama i punti. Tienilo premuto per la cancellazione. I colori esportati sono letti da rekordbox. Per i nuovi punti attiva HOT CUE COLOR nelle Utility.","Four pads per bank. Tap BANK to swap A–D and E–H. Use DELETE/CALL to recall cues and hold to enable deletion. Exported colours come from rekordbox. Enable HOT CUE COLOR in Utility for new points."),
("Gate Cue","Gate Cue","Da pausa, con GATE attivo (tasto chiaro), tieni premuto un pad per ascoltare dal cue. Rilascia per tornare al punto. Premi PLAY mentre lo tieni premuto per continuare. La preferenza si salva.","From pause with GATE on (light button), hold a pad to play from its cue. Release to return. Press PLAY while holding to keep playing. The setting is saved."),
("Playlist a colori","Colour playlists","Sette righe con copertine, titolo, artista, BPM e tonalità. Scorrono i testi lunghi della riga selezionata. BPM e nota restano fermi. Usa due 3.08 per questa vista su LINK.","Seven rows with artwork, title, artist, BPM and key. Long text scrolls in the selected row while BPM and key stay fixed. Use 3.08 on both players for this LINK view."),
("Precision Pitch","Precision Pitch","Tocca il campo BPM per la lettura a due decimali. Precision consente una regolazione più fine. La risoluzione del fader e il range influiscono sui valori raggiungibili.","Tap the BPM field for two decimals. Precision enables finer adjustments. The fader resolution and selected range affect which values are reachable."),
("Beat Jump e Loop","Beat Jump and Loop","Passa da HOT CUE a BEAT JUMP per saltare di 1, 2 o 4 beat nei due sensi. I sei Beat Loop vanno da ½ a 16 beat. Vinyl Brake offre 1×, 2× e 4×.","Switch from HOT CUE to BEAT JUMP to move 1, 2 or 4 beats in either direction. Six Beat Loops cover ½ to 16 beats. Vinyl Brake offers 1×, 2× and 4×."),
("Waveform e fase","Waveforms and phase","Blue, RGB e 3-Band con panoramica inferiore. Phase Meter Type 1 e Type 2 per confrontare la fase. Tocca il misuratore per cambiare vista.","Blue, RGB and 3-Band with track overview. Compare phase with Phase Meter Type 1 and Type 2. Tap the meter to change view."),
("Shortcut","Shortcut","Tieni premuto REKORDBOX per raggiungere le scorciatoie. Premi BACK per uscire. Le impostazioni rapide affiancano il menu Utility.","Hold REKORDBOX to open shortcuts. Press BACK to exit. Quick settings complement the Utility menu."),
("Matching e Track Filter","Matching and Track Filter","Tocca FILTER per attivare il filtro. Tienilo premuto per modificarlo. Matching dipende dalle informazioni disponibili nella libreria rekordbox.","Tap FILTER to toggle filtering. Hold to edit criteria. Matching depends on the information available in your rekordbox library."),
("USB e PRO DJ LINK","USB and PRO DJ LINK","Le colonne estese usano i metadati delle playlist rekordbox. Con sorgenti diverse o lettori precedenti le informazioni possono ridursi alla vista nativa.","Extended columns use rekordbox playlist metadata. Other sources and older players may fall back to the native view.")]
versions=[
("3.08","Anche le righe dei brani già suonati mantengono artista, BPM e tonalità nelle playlist USB.","Played tracks keep their artist, BPM and key in USB playlists."),
("3.07","Al cambio di riga si ferma lo scorrimento del nome precedente.","Changing rows stops the previous artist name from scrolling."),
("3.06","BPM e tonalità tornano visibili su tutte e sette le righe. Un artista lungo scorre anche se il titolo è corto.","Restored BPM and key on all seven rows. A long artist name scrolls even with a short title."),
("3.05","Prima versione delle tonalità colorate e dello scorrimento separato dell’artista.","First implementation of colour-coded keys and independent artist scrolling."),
("3.04","Allineamento del selettore Performance con GATE e relativa area touch.","Performance selector aligned with GATE, including its touch area."),
("3.03","Metadati estesi anche su PRO DJ LINK tra lettori compatibili.","Extended metadata over PRO DJ LINK between compatible players."),
("3.02","Titolo, artista, BPM e tonalità insieme nelle playlist USB.","Title, artist, BPM and key together in USB playlists."),
("3.01","Playlist scura a sette righe con copertine e selezione evidenziata.","Dark seven-row playlist with artwork and highlighted selection."),
("3.00","Otto Hot Cue colorati, selettore BANK e Gate Cue.","Eight colour Hot Cues, BANK and Gate Cue.")]
guide=[
("Prepara la chiavetta","Prepare a drive","Usa una chiavetta FAT32 con il solo XDJ700M.UPD nella cartella principale. Conserva il nome esatto. Controlla la copia prima di espellere la chiavetta.","Place only XDJ700M.UPD in the root of a FAT32 drive. Keep the exact file name. Check the copy before ejecting the drive."),
("Avvia la modalità di aggiornamento","Start update mode","A lettore spento, scollega USB, computer e LINK. Con alimentazione stabile, tieni premuti IN e RELOOP/EXIT mentre accendi il lettore. Attendi la richiesta della chiavetta.","With the player off, disconnect USB, computer and LINK. Use stable power. Hold IN and RELOOP/EXIT while switching on. Wait for the USB prompt."),
("Attendi il completamento","Wait for completion","Inserisci la chiavetta solo alla richiesta. Durante l’aggiornamento lascia inserita la chiavetta e non interrompere l’alimentazione. Se il file viene rifiutato, non forzare l’installazione.","Insert the drive only when prompted. Keep it connected and do not interrupt power during the update. If the file is rejected, do not force installation."),
("Verifica MAIN 3.08","Check MAIN 3.08","Solo dopo la conferma di completamento, spegni il lettore, rimuovi la chiavetta e riaccendilo. Verifica che nelle Utility compaia MAIN 3.08 TEST. Se leggi 3.06 o 3.07 è attiva una versione precedente. Prova audio, jog e Performance su un lettore prima di passare al secondo.","Only after the completion message, turn the player off, remove the drive and restart. Look for MAIN 3.08 TEST in Utility. If it says 3.06 or 3.07, an older version is active. Test audio, jog and Performance on one player before moving to the second.")]
faq=[
("Come leggo i colori delle tonalità?","How do I read the key colours?","La palette ARM distingue le dodici note. Sulla selezione i colori diventano più scuri. Il verde ha priorità se la riga riceve il relativo segnale nativo. Il confronto con il MASTER richiede verifica sul lettore. Un trattino indica un dato assente o non visualizzabile.","The ARM palette distinguishes twelve notes. Selected rows use darker colours. Green takes priority when the row receives the native flag. Matching against the MASTER still needs hardware verification. A dash means missing or unavailable data."),
("Posso leggere qualsiasi nome per intero?","Can I read every artist name in full?","La vista estesa conserva fino a 47 unità UTF-16 per artista. I nomi più lunghi possono ancora essere troncati. L’animazione della demo è illustrativa.","The extended view preserves up to 47 UTF-16 units per artist. Longer names may still be truncated. The demo animation is illustrative."),
("Quali controlli sono stati eseguiti?","What has been checked?","Il test sul lettore ha dato esito positivo. In simulazione la 3.08 ha conservato i dati in tutte le 5.373 righe già suonate. Sono state verificate anche 185 pagine LINK simulate. Restano da confermare le sessioni prolungate con due lettori.","The on-player test was positive. In simulation, all 5,373 played rows kept their metadata in 3.08. We also checked 185 simulated LINK pages. Extended two-player sessions still need confirmation."),
("Perché il generatore rifiuta il file?","Why is a file rejected?","Servono le due versioni ufficiali esatte. Un aggiornamento ARM o un’altra versione non superano la verifica. Se lo ZIP non è riconosciuto, seleziona l’UPD estratto. Non installare il firmware del modello MK2 sul 700.","Use the two exact official versions. An ARM build or another version will fail verification. If the ZIP is not recognised, try the extracted UPD. Never install MK2 firmware on the 700."),
("Dove finiscono i miei file?","Where do my files go?","La generazione avviene in memoria, anche offline. Azzera file libera i dati del generatore. I link esterni si aprono solo se li selezioni. Usa un browser desktop recente.","Generation takes place in memory and works offline. Reset files clears the builder data. External links open only when selected. Use a current desktop browser."),
("È una versione ufficiale?","Is this an official build?","ARM è un progetto indipendente. Le parti derivate da XDJ-700 EVO sono indicate nei crediti. Questa pagina non fornisce i firmware Pioneer DJ originali. Verifica i tuoi diritti di utilizzo prima di procedere.","ARM is an independent project. Credits identify work derived from XDJ-700 EVO. This page does not provide original Pioneer DJ firmware. Check your usage rights before proceeding.")]
def panel(name,ver,file,url):
 return f'<div class="file"><div class="filetop"><h3>{name} <small>v{ver}</small></h3><a target="_blank" rel="noopener" class="line" href="https://www.pioneerdj.com/en/news/2024/{url}/">Pioneer DJ ↗</a></div><input hidden type="file" accept=".zip,.upd,.UPD,.ZIP"><button class="pick" data-name="{file}" aria-label="{name} {ver}"><svg class="ic"><use href="#up"/></svg><b aria-live="polite"></b><span></span></button></div>'
usb='<button class="line" id="usbcheck" data-en="Check USB copy">Verifica copia USB</button><input id="usbfile" type="file" hidden accept=".upd,.UPD"><div id="usbstatus" role="status"></div>'
html=read("head.html").replace("/*CSS*/",read("theme.css"))+read("page.html")
parts={
"features":''.join(f'<article><div class="num">/ {i:02}</div>'+tr('h3',a,b)+tr('p',c,d)+'</article>' for i,(a,b,c,d) in enumerate(features,1)),
"versions":''.join(tr('p',v+' · '+a,v+' · '+b) for v,a,b in versions),
"guide":''.join('<li>'+tr('h3',a,b)+tr('p',c,d)+(usb if i==0 else '')+'</li>' for i,(a,b,c,d) in enumerate(guide)),
"faq":''.join('<details>'+tr('summary',a,b)+tr('p',c,d)+'</details>' for a,b,c,d in faq),
"files":panel("XDJ-700","1.15","XDJ700.UPD","xdj-700-firmware-update-ver-115")+panel("XDJ-1000MK2","1.45","XDJ1KMK2.UPD","xdj-models-and-squid-firmware"),
"hash":re.search("const expected='([a-f0-9]{64})'",read("engine.js"))[1],
"worker":read("recipe.js")+"\n"+read("engine.js"),
"app":read("generator.js")+"\n"+read("demo.js")}
for key,val in parts.items():html=html.replace('@@'+key+'@@',val)
assert '@@' not in html and '__SIZE__' not in html and 'stacked' not in html.lower()
Path('index.html').write_bytes(html.encode('utf8'))

