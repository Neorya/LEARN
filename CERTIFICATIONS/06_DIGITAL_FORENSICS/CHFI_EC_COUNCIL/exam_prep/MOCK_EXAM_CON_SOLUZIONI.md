# Mock Exam CHFI v11 (`312-49`) — 20 Domande & Scenari con Soluzioni

Simulazione mirata ad alta difficoltà coprente tutti i 6 macro-domini dell'esame **EC-Council CHFI v11 (312-49)**. Tempo consigliato per questa batteria: **32 minuti**. Target minimo di superamento: **16/20 (80%)**.

---

## Domanda 1 — Ordine di Volatilità (RFC 3227)
Arrivi sulla scena di un incidente e trovi una workstation Windows accesa, connessa alla rete aziendale, sospettata di ospitare malware fileless e volumi BitLocker montati. Secondo la **RFC 3227**, quale dato devi acquisire per **primo** tra i seguenti?
- **A.** Immagine bit-stream dell'SSD locale tramite Hardware Write Blocker
- **B.** Contenuto della memoria RAM e tabelle di rete/processi attivi
- **C.** Log salvati sul server SIEM remoto
- **D.** Backup su nastro archiviati nella sala server

> **Risposta Corretta:** **B**
> **Spiegazione:** La RFC 3227 impone di raccogliere i dati dal più volatile al meno volatile: la RAM, le tabelle di routing/ARP e la process table vengono prima dei file temporanei e dei dischi locali. Scollegare la macchina per fare un'immagine dead (A) distruggerebbe il malware fileless e le chiavi BitLocker in RAM. I log SIEM (C) e i backup (D) sono molto meno volatili.

---

## Domanda 2 — Acquisizione con `dd` e Settori Danneggiati
Durante l'acquisizione bit-stream di un HDD con alcuni bad sectors, esegui `dd if=/dev/sdb of=/cases/img.dd bs=4096 conv=noerror,sync`. Perché il flag `sync` è forensicamente critico insieme a `noerror`?
- **A.** Sincronizza automaticamente l'orologio di sistema con un server NTP
- **B.** Calcola l'hash SHA-256 in tempo reale durante la copia
- **C.** Riempie con byte nulli (padding) i blocchi illeggibili preservando l'allineamento degli offset nell'immagine
- **D.** Attiva un write blocker software sul dispositivo di origine `/dev/sdb`

> **Risposta Corretta:** **C**
> **Spiegazione:** Con `noerror`, `dd` non si arresta sui settori danneggiati; `sync` assicura che ogni blocco di input difettoso venga riempito di zeri fino a `bs`, mantenendo intatti tutti gli offset successivi del file system. `dd` non calcola hash (B, lo fa `dc3dd`), non sincronizza NTP (A) e non funge da write blocker (D).

---

## Domanda 3 — Chain of Custody vs Integrità
In un procedimento giudiziario, la difesa contesta che non esiste alcuna prova documentale di chi abbia custodito il disco sequestrato tra il 2 e il 5 marzo. Quale principio forense è stato violato?
- **A.** Best Evidence Rule
- **B.** Chain of Custody
- **C.** Locard's Exchange Principle
- **D.** Daubert Standard

> **Risposta Corretta:** **B**
> **Spiegazione:** La **Chain of Custody** documenta la continuità cronologica del possesso e dei trasferimenti di un reperto. La Best Evidence Rule (A) riguarda la validità della copia bit-stream verificata; Locard (C) riguarda il trasferimento di tracce; Daubert (D) riguarda la validità scientifica di metodi e strumenti.

---

## Domanda 4 — Partizionamento MBR vs GPT
Analizzando un disco da 4 TiB con `mmls`, osservi al settore LBA 0 un Protective MBR e al settore LBA 1 la signature ASCII `EFI PART`. Se l'header primario a LBA 1 risultasse corrotto, dove cercheresti la copia di backup della tabella delle partizioni?
- **A.** Al settore LBA 2
- **B.** Negli ultimi 33 settori fisici del disco
- **C.** Nel file `$MFTMirr` di NTFS
- **D.** Nella partizione estesa MBR

> **Risposta Corretta:** **B**
> **Spiegazione:** La specifica GPT memorizza un Backup GPT Header e una copia della Partition Entry Array negli ultimi 33 settori del disco. LBA 2 (A) è l'inizio della tabella primaria; `$MFTMirr` (C) è una struttura NTFS di file system, non di partizionamento; GPT non usa partizioni estese MBR (D).

---

## Domanda 5 — Rilevazione Timestomping in NTFS
Ispezionando il record `$MFT` di un eseguibile sospetto, noti che il timestamp `Born` nell'attributo `$STANDARD_INFORMATION` è `2021-01-01 00:00:00.0000000`, mentre nell'attributo `$FILE_NAME` è `2026-12-01 14:32:18.4921034`. Cosa indica questa discrepanza?
- **A.** Un normale fuso orario UTC vs locale
- **B.** Un'alterazione deliberata dei timestamp (*timestomping*) su `$STANDARD_INFORMATION`
- **C.** Una corruzione del file `$Bitmap`
- **D.** L'esecuzione del comando TRIM su SSD

> **Risposta Corretta:** **B**
> **Spiegazione:** I tool di *timestomping* modificano tipicamente `$STANDARD_INFORMATION` (`0x10`), mentre `$FILE_NAME` (`0x30`) è aggiornato dal kernel NTFS. Un `$SI` Born anteriore al `$FN` Born (specialmente con sub-secondi azzerati) è un classico indicatore di timestomping. Non è un problema di fuso orario (A), `$Bitmap` (C) o TRIM (D).

---

## Domanda 6 — Alternate Data Streams (ADS)
Un utente afferma di non aver mai scaricato un file eseguibile trovato sul proprio desktop. Quale flusso NTFS associato al file può confermare che il file proviene da Internet (`ZoneId=3`)?
- **A.** `$LogFile`
- **B.** `Zone.Identifier`
- **C.** `$UsnJrnl:$Max`
- **D.** `UserAssist`

> **Risposta Corretta:** **B**
> **Spiegazione:** I browser Windows creano l'Alternate Data Stream `:Zone.Identifier` (*Mark of the Web*) contenente `ZoneId=3` (Internet) e spesso `HostUrl`/`ReferrerUrl`. `$LogFile` (A) e `$UsnJrnl` (C) sono journal NTFS generici; `UserAssist` (D) è una chiave di Registro.

---

## Domanda 7 — Data Carving e File Signatures
Durante il carving di spazio non allocato trovi un file denominato `archivio.doc` i cui primi 8 byte in esadecimale sono `89 50 4E 47 0D 0A 1A 0A`. Di che tipo di file si tratta realmente?
- **A.** Documento Microsoft Word legacy (OLE)
- **B.** Archiviazione ZIP / DOCX
- **C.** Immagine PNG
- **D.** Eseguibile Windows PE

> **Risposta Corretta:** **C**
> **Spiegazione:** `89 50 4E 47 0D 0A 1A 0A` è il magic number standard del formato **PNG**. I file ZIP/DOCX iniziano con `50 4B 03 04` (B), gli eseguibili PE con `4D 5A` (D) e i file OLE `.doc` con `D0 CF 11 E0` (A).

---

## Domanda 8 — Windows Registry: Tracciamento USB
Devi dimostrare quale **specifico utente** locale di Windows ha utilizzato una determinata chiavetta USB (di cui conosci il GUID volume) su una workstation condivisa. Quale chiave di Registro fornisce questo collegamento diretto?
- **A.** `SYSTEM\CurrentControlSet\Enum\USBSTOR`
- **B.** `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\MountPoints2`
- **C.** `SAM\Domains\Account\Users`
- **D.** `SOFTWARE\Microsoft\Windows\CurrentVersion\Run`

> **Risposta Corretta:** **B**
> **Spiegazione:** `MountPoints2` risiede nell'hive per-utente `NTUSER.DAT` e associa i GUID dei volumi montati al profilo dello specifico utente. `USBSTOR` (A) è a livello di sistema (non identifica l'utente); `SAM` (C) contiene account locali; `Run` (D) riguarda la persistenza all'avvio.

---

## Domanda 9 — Artefatti di Esecuzione Windows
Quale artefatto Windows fornisce contemporaneamente la **prova di esecuzione**, il **conteggio delle esecuzioni** e fino agli **ultimi 8 timestamp di esecuzione** di un eseguibile?
- **A.** Shimcache (`AppCompatCache`)
- **B.** Prefetch (`.pf`)
- **C.** Recycle Bin (`$I` file)
- **D.** Shellbags (`UsrClass.dat`)

> **Risposta Corretta:** **B**
> **Spiegazione:** I file Windows **Prefetch** (`.pf`, a partire da Windows 8/10/11) memorizzano run count, ultimi 8 timestamp di esecuzione e file/DLL referenziati. Shimcache (A) non prova con certezza l'esecuzione; `$I` (C) traccia file eliminati; Shellbags (D) tracciano cartelle esplorate.

---

## Domanda 10 — Windows Event Logs (Anti-Forensics)
Analizzando `Security.evtx` di un server Windows, noti un solo evento recente con **Event ID 1102**. Cosa indica questo evento?
- **A.** Creazione di un nuovo servizio Windows
- **B.** Login RDP riuscito (Logon Type 10)
- **C.** Il Security Event Log è stato cancellato (*Audit Log Cleared*)
- **D.** Tentativo di brute-force fallito

> **Risposta Corretta:** **C**
> **Spiegazione:** L'Event ID **1102** in `Security.evtx` segnala esplicitamente che il registro di sicurezza è stato svuotato (indicatore chiave di anti-forensics). I servizi nuovi sono Event ID 7045 in `System` (A), il logon riuscito è 4624 (B), il logon fallito è 4625 (D).

---

## Domanda 11 — Linux Forensics: Processi con Binario Eliminato
Su un server Linux live sospettato di compromissione, sospetti che un processo attivo sia stato avviato da un binario poi rimosso da disco per nascondere le tracce. Dove puoi verificare il percorso e persino recuperare il binario ancora in esecuzione?
- **A.** `/var/log/btmp`
- **B.** `/proc/<PID>/exe`
- **C.** `/etc/fstab`
- **D.** `/var/spool/cron`

> **Risposta Corretta:** **B**
> **Spiegazione:** Finché il processo è in esecuzione, il kernel Linux mantiene aperto il file descriptor dell'eseguibile accessibile via `/proc/<PID>/exe` (che appare con il suffisso `(deleted)`), permettendone la copia forense diretta. `btmp` (A) registra login falliti; `fstab` (C) i mount point; `cron` (D) i job pianificati.

---

## Domanda 12 — Network Forensics: PCAP vs NetFlow
Un'azienda subisce una compromissione durata 45 giorni. Non dispone di Full Packet Capture per l'intero periodo, ma conserva 90 giorni di **NetFlow**. Quale attività investigativa puoi eseguire efficacemente tramite NetFlow?
- **A.** Estrarre il file eseguibile scaricato via HTTP
- **B.** Ricostruire il testo in chiaro di una sessione Telnet
- **C.** Identificare volumi anomali di traffico, beaconing periodico e IP coinvolti nel movimento laterale
- **D.** Decifrare il payload TLS 1.3

> **Risposta Corretta:** **C**
> **Spiegazione:** NetFlow registra i metadati dei flussi (IP, porte, protocollo, byte, pacchetti, durata), risultando ideale per individuare beaconing, esfiltrazioni voluminose e movimenti laterali su lunghi periodi. Non contiene payload, quindi non consente di estrarre file (A), leggere sessioni (B) o decifrare TLS (D).

---

## Domanda 13 — Email Forensics: Ordine `Received:` e DMARC
In un'email di phishing, `Authentication-Results` riporta `spf=pass` per `mailer.attacker.net`, ma `dmarc=fail` per `From: ceo@company.com`. Come è possibile che SPF passi mentre DMARC fallisce?
- **A.** SPF controlla il dominio dell'`Envelope-From` (`Return-Path`), che l'attaccante controlla, mentre DMARC richiede l'allineamento (*alignment*) con l'header `From:`
- **B.** SPF è deprecato e non controlla gli indirizzi IP
- **C.** DMARC verifica esclusivamente gli allegati MIME
- **D.** Il server SMTP ha letto gli header dall'alto verso il basso

> **Risposta Corretta:** **A**
> **Spiegazione:** SPF valida solo l'IP rispetto al dominio di `Return-Path` (`MAIL FROM`). Un attaccante può usare un proprio dominio legittimo in `Return-Path` e falsificare l'header visibile `From:`. **DMARC** impone l'allineamento tra `From:` e SPF/DKIM, rilevando lo spoofing.

---

## Domanda 14 — Web Attack Forensics
Nei log Apache trovi la seguente riga:
`198.51.100.12 - - [03/Dec/2026:11:05:00 +0000] "GET /view.php?page=..%2f..%2f..%2fetc%2fpasswd HTTP/1.1" 200 1842`
Quale attacco è rappresentato e qual è l'esito apparente?
- **A.** Cross-Site Scripting (XSS) bloccato dal server
- **B.** Path Traversal / Local File Inclusion probabilmente riuscito (HTTP 200 con 1842 byte restituiti)
- **C.** Distributed Denial of Service (DDoS)
- **D.** SQL Injection blind basata su tempo

> **Risposta Corretta:** **B**
> **Spiegazione:** La sequenza `..%2f..%2f..%2fetc%2fpasswd` (URL-encoded `../../../etc/passwd`) indica **Path Traversal / LFI**, e il codice `200` con 1842 byte suggerisce che il contenuto del file sia stato effettivamente restituito.

---

## Domanda 15 — Memory Forensics con Volatility 3
Analizzando un dump RAM Windows con Volatility 3, noti un processo `svchost.exe` visibile in `windows.psscan` ma completamente assente in `windows.pslist`. Qual è la causa più probabile in uno scenario di intrusione?
- **A.** Il processo utilizza troppa memoria swap
- **B.** Un rootkit ha rimosso il processo dalla lista `ActiveProcessLinks` tramite tecnica **DKOM** (oppure il processo è appena terminato)
- **C.** Volatility 3 non supporta i processi di sistema
- **D.** Il file `pagefile.sys` è cifrato con BitLocker

> **Risposta Corretta:** **B**
> **Spiegazione:** `pslist` attraversa la lista collegata del kernel (`ActiveProcessLinks`), mentre `psscan` scansiona la memoria fisica alla ricerca di pool tag `EPROCESS`. La presenza in `psscan` e l'assenza in `pslist` indica un processo terminato di recente o nascosto via **DKOM**.

---

## Domanda 16 — Analisi Statica Malware (Entropia)
Durante l'analisi statica di un eseguibile PE sospetto, noti che la sezione `.text` ha un'entropia Shannon di **7.85** (su una scala 0–8) e pochissime funzioni importate nella IAT (`LoadLibraryA`, `GetProcAddress`). Cosa indica questo comportamento?
- **A.** Il file è corrotto e non eseguibile
- **B.** Il binario è molto probabilmente **packed** o cifrato per ostacolare l'analisi statica
- **C.** Il file è un documento PDF rinominato
- **D.** Il binario è stato compilato in modalità Debug con tutti i simboli

> **Risposta Corretta:** **B**
> **Spiegazione:** Un'entropia prossima a 8 indica dati altamente casuali (compressione o cifratura, tipica di packer/crypter) e una IAT minimale con `LoadLibrary`/`GetProcAddress` è caratteristica della risoluzione dinamica delle API a runtime.

---

## Domanda 17 — Database Forensics (SQLite & MSSQL)
Devi acquisire un database SQLite da un endpoint compromesso e un database Microsoft SQL Server da un server aziendale per ricostruire record recentemente inseriti o eliminati. Quali file ausiliari **non devi mai dimenticare** di acquisire rispettivamente per SQLite e MSSQL?
- **A.** `.ini` per SQLite e `.bak` per MSSQL
- **B.** `-wal` (e `-shm`) per SQLite e `.ldf` (Transaction Log) per MSSQL
- **C.** `.log` per SQLite e `.tmp` per MSSQL
- **D.** `.csv` per SQLite e `.evtx` per MSSQL

> **Risposta Corretta:** **B**
> **Spiegazione:** In SQLite in modalità WAL, le transazioni recenti risiedono nel file **`-wal`** finché non avviene il checkpoint. In MSSQL, tutte le transazioni (`INSERT`, `UPDATE`, `DELETE`) sono registrate nel Transaction Log **`.ldf`**.

---

## Domanda 18 — Mobile Forensics (Isolamento e Crittografia)
Sequestri uno smartphone moderno acceso e sbloccato (stato **AFU** — *After First Unlock*). Perché è fondamentale isolarlo dalla rete (Modalità Aereo / Faraday Bag) **senza riavviarlo** prima dell'acquisizione?
- **A.** Per evitare che il Wi-Fi scarichi aggiornamenti di sistema
- **B.** Per prevenire comandi di **Remote Wipe** e preservare lo stato AFU, in cui molte chiavi FBE sono già in memoria (un riavvio riporterebbe il telefono allo stato BFU bloccato)
- **C.** Perché la modalità aereo disabilita automaticamente la crittografia hardware
- **D.** Perché i tool forensi funzionano solo con batteria inferiore al 20%

> **Risposta Corretta:** **B**
> **Spiegazione:** L'isolamento blocca eventuali comandi di wipe remoto (Find My / MDM), mentre evitare il riavvio mantiene lo stato **AFU**, consentendo l'estrazione di molti più dati rispetto allo stato **BFU** (*Before First Unlock*).

---

## Domanda 19 — Cloud Forensics (AWS EC2 & CloudTrail)
Un'istanza AWS EC2 Linux risulta compromessa. Qual è la sequenza forense corretta per preservare le evidenze senza distruggere dati volatili o contaminare l'ambiente di produzione?
- **A.** Terminare immediatamente l'istanza EC2 e scaricare i log da S3
- **B.** Isolare l'istanza tramite Security Group di quarantena, acquisire la RAM live, creare uno **snapshot EBS**, copiarlo in un account forense isolato e analizzare il volume montato in sola lettura
- **C.** Riavviare l'istanza e lanciare un antivirus sul volume di produzione
- **D.** Eliminare l'utente IAM sospetto e disabilitare AWS CloudTrail

> **Risposta Corretta:** **B**
> **Spiegazione:** Terminare l'istanza (A) distruggerebbe la RAM e potenzialmente i volumi EBS (`DeleteOnTermination`). Isolare con Security Group, fare il dump della RAM e lavorare su uno **snapshot EBS** in un account forense isolato preserva integrità e volatilità.

---

## Domanda 20 — Reportistica Peritale
Quale delle seguenti pratiche compromette l'ammissibilità e la credibilità di una relazione tecnica forense in tribunale?
- **A.** Normalizzare tutti i timestamp in UTC specificando l'eventuale offset dell'host
- **B.** Riportare le versioni esatte degli strumenti forensi e gli hash SHA-256 dei reperti
- **C.** Mescolare ipotesi non verificate con i fatti osservati utilizzando linguaggio emotivo o accusatorio
- **D.** Includere un glossario dei termini tecnici per facilitare la comprensione al giudice

> **Risposta Corretta:** **C**
> **Spiegazione:** Una relazione peritale deve essere **oggettiva, neutrale, riproducibile** e separare chiaramente i fatti provati dalle conclusioni tecniche. UTC (A), versioni/hash (B) e glossario (D) sono best practice obbligatorie.
