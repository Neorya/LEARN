# GCFA Mock Exam — 20 Domande & Scenari con Soluzioni Ragionate

Simulazione realistica allineata all'esame **GIAC Certified Forensic Analyst (GCFA / SANS FOR508)**. Include domande a scelta multipla e scenari operativi in stile **CyberLive** su tutti i 5 domini.

- **Tempo consigliato**: 45 minuti
- **Passing Score target**: ≥ 75% (almeno 15/20 corrette)

---

### Domanda 1 (Dominio 1 — Enterprise IR Scoping)
Durante un incidente su una rete di 1.500 endpoint, viene identificata la prima workstation compromessa (`WKSTN-07`) con evidenze di furto credenziali di un account amministrativo. Qual è l'azione prioritaria secondo la metodologia SANS FOR508?
- A) Eseguire immediatamente il reimaging di `WKSTN-07` per ripristinare l'operatività.
- B) Isolare immediatamente `WKSTN-07` e attendere la fine dell'analisi completa del disco prima di verificare altri host.
- C) Estrarre indicatori chiave da `WKSTN-07` (triage rapido) ed eseguire scoping/hunting sull'intera flotta per identificare tutti gli host coinvolti prima del contenimento coordinato.
- D) Cambiare la password dell'utente locale di `WKSTN-07` e riavviare la macchina.

> **Risposta Corretta**: **C**  
> **Spiegazione**: In un incidente enterprise occorre prima determinare lo **scope** globale usando gli indicatori estratti dal triage rapido; un contenimento prematuro su un singolo host può allertare l'avversario e far perdere visibilità. A distrugge le prove; B ritarda lo scoping; D non risolve la compromissione di dominio.

---

### Domanda 2 (Dominio 1 — KAPE Targets vs Modules)
Qual è la differenza principale tra un **Target** e un **Module** in KAPE?
- A) I Target analizzano la RAM; i Module analizzano il disco.
- B) I Target copiano file e artefatti raw (anche bloccati dal SO); i Module eseguono strumenti esterni per parsare i file raccolti in formati leggibili.
- C) I Target generano query VQL; i Module generano file `.plaso`.
- D) I Target funzionano solo su Linux; i Module solo su Windows.

> **Risposta Corretta**: **B**  
> **Spiegazione**: KAPE separa l'acquisizione (**Targets**, bypassando i lock NTFS) dal parsing (**Modules**, es. `!EZParser`). Le altre opzioni confondono KAPE con Volatility, Velociraptor o Plaso.

---

### Domanda 3 (Dominio 1 — Threat Hunting & Stacking)
Un analista utilizza Velociraptor per raccogliere i servizi installati su 400 workstation omogenee e raggruppa i risultati contando quante volte compare ciascun percorso eseguibile. Quale tecnica sta applicando?
- A) Super Timeline Pivoting.
- B) Frequency Analysis (Least Frequency of Occurrence / Stacking).
- C) Pool Tag Scanning.
- D) Carve & Hash Verification.

> **Risposta Corretta**: **B**  
> **Spiegazione**: Lo **Stacking** (LFO) identifica outlier rari su flotte omogenee. A riguarda timeline temporali; C riguarda la memoria RAM; D riguarda il file carving.

---

### Domanda 4 (Dominio 2 — Volatility 3 `pslist` vs `psscan`)
Analizzando un dump di memoria Windows con Volatility 3, un processo `nethelper.exe` compare nell'output di `windows.psscan` ma **non** in `windows.pslist`. Qual è l'interpretazione più accurata?
- A) Il processo è un driver kernel legittimo che non possiede una struttura `EPROCESS`.
- B) Il processo è terminato di recente oppure è stato nascosto scollegandolo da `ActiveProcessLinks` (DKOM).
- C) Il dump di memoria è corrotto e non è analizzabile.
- D) Il plugin `windows.pslist` non supporta sistemi a 64 bit.

> **Risposta Corretta**: **B**  
> **Spiegazione**: `psscan` esegue pool tag scanning nella memoria fisica e rileva sia processi appena terminati sia processi nascosti via **DKOM** (assenti in `pslist`). A è falso perché i driver non sono in `psscan`; C e D sono errati.

---

### Domanda 5 (Dominio 2 — Baseline Processi Windows)
Esaminando `windows.pstree` in Volatility 3, quale delle seguenti relazioni padre-figlio è **chiaramente anomala** su un sistema Windows standard?
- A) `services.exe` -> `svchost.exe`
- B) `wininit.exe` -> `lsass.exe`
- C) `explorer.exe` -> `svchost.exe`
- D) `wininit.exe` -> `services.exe`

> **Risposta Corretta**: **C**  
> **Spiegazione**: `svchost.exe` legittimo è sempre avviato da `services.exe` (con parametro `-k`). Un `svchost.exe` figlio di `explorer.exe` indica masquerading o esecuzione anomala. A, B e D sono relazioni normali.

---

### Domanda 6 (Dominio 2 — `windows.malfind` & False Positives)
Il plugin `windows.malfind` segnala una regione di memoria privata con permessi `PAGE_EXECUTE_READWRITE` priva di header `MZ` all'interno di un processo browser (`chrome.exe`). Cosa dovrebbe fare l'analista prima di dichiararla malevola?
- A) Dichiarare immediatamente un Process Hollowing confermato.
- B) Verificare se si tratta di un legittimo buffer allocato dal compilatore JIT (es. motore JavaScript V8) prima di concludere che sia codice iniettato.
- C) Eseguire `windows.ssdt` per confermare l'iniezione nel browser.
- D) Ignorare sempre tutti i risultati di `malfind` senza header `MZ`.

> **Risposta Corretta**: **B**  
> **Spiegazione**: Browser e runtime .NET/Java allocano spesso pagine RWX per compilazione JIT (falsi positivi comuni in `malfind`). D è errato perché shellcode puro non ha header `MZ`; C riguarda hooking kernel, non JIT user-mode.

---

### Domanda 7 (Dominio 2 — Scenario CyberLive: `ldrmodules`)
Nell'output di `windows.ldrmodules` per un processo `notepad.exe`, l'eseguibile principale mostra `InLoad=True, InInit=False, InMem=True`, mentre una seconda regione mostra `InLoad=False, InInit=False, InMem=False` con un percorso file DLL in `C:\ProgramData\mod.dll`. Cosa indica?
- A) Entrambe le voci sono anomale perché `notepad.exe` deve avere `InInit=True`.
- B) La voce di `notepad.exe` è normale, mentre `mod.dll` è stata probabilmente scollegata dalle liste PEB (**Unlinked DLL**).
- C) `mod.dll` è un driver kernel standard.
- D) L'output indica che il processo è già terminato.

> **Risposta Corretta**: **B**  
> **Spiegazione**: L'eseguibile principale ha normalmente `InInit=False`. Una DLL mappata nel VAD ma con tutti e tre i flag PEB a `False` è un indicatore classico di **DLL unlinking** (occultamento).

---

### Domanda 8 (Dominio 2 — Reflective DLL Injection)
Perché una **Reflective DLL Injection** non appare nell'output di `windows.dlllist` in Volatility 3?
- A) Perché viene cifrata nella partizione di swap.
- B) Perché viene caricata manualmente in memoria senza invocare il loader standard di Windows (`LoadLibrary`), quindi non viene registrata nelle liste PEB lette da `dlllist`.
- C) Perché `dlllist` mostra solo file con estensione `.exe`.
- D) Perché gira esclusivamente in Ring 0.

> **Risposta Corretta**: **B**  
> **Spiegazione**: Il caricamento riflessivo bypassa il loader del SO e non aggiorna le liste della PEB; per questo si rileva con `malfind` / `vadinfo` anziché `dlllist`.

---

### Domanda 9 (Dominio 3 — Plaso Workflow)
Quale coppia di comandi rappresenta il corretto flusso di lavoro a due fasi di **Plaso** per creare una Super Timeline e filtrarla in formato CSV su una finestra temporale specifica?
- A) `psort.py` per estrarre gli artefatti, poi `log2timeline.py` per esportare in CSV.
- B) `log2timeline.py` per generare il file `.plaso`, poi `psort.py` con filtro temporale per esportare in `l2tcsv`.
- C) `pinfo.py` per estrarre `$MFT`, poi `vol` per generare il CSV.
- D) `MFTECmd.exe` per creare il file `.plaso`, poi `EvtxECmd.exe` per filtrarlo.

> **Risposta Corretta**: **B**  
> **Spiegazione**: `log2timeline.py` estrae e normalizza gli eventi nel contenitore `.plaso`; `psort.py` applica filtri e formatta l'output (es. `l2tcsv`). A inverte i ruoli; C e D mescolano strumenti diversi.

---

### Domanda 10 (Dominio 3 — `$MFT` `$SI` vs `$FN`)
Perché l'attributo `$FILE_NAME` (`0x30`) è più affidabile di `$STANDARD_INFORMATION` (`0x10`) per individuare il timestomping su NTFS?
- A) Perché `$FILE_NAME` è salvato nel Registry e non nella `$MFT`.
- B) Perché `$STANDARD_INFORMATION` può essere modificato da API user-mode (es. `SetFileTime`), mentre `$FILE_NAME` è aggiornato solo dal kernel NTFS.
- C) Perché `$FILE_NAME` registra gli hash SHA-256 del file.
- D) Perché `$STANDARD_INFORMATION` non contiene il timestamp di creazione (`Born`).

> **Risposta Corretta**: **B**  
> **Spiegazione**: Le utility di timestomping user-mode alterano `$SI` ma non possono modificare direttamente `$FN`, gestito dal kernel NTFS. A, C e D sono tecnicamente errati.

---

### Domanda 11 (Dominio 3 — File Copiato vs Timestomping)
Analizzando `mft.csv`, un file `budget.xlsx` presenta:
- `$SI Created`: `2026-11-10 08:30:11.1920441`
- `$SI Modified`: `2026-10-01 14:22:09.8831020`
- `$FN Created`: `2026-11-10 08:30:11.1920441`

Qual è la conclusione corretta?
- A) Il file è stato certamente sottoposto a timestomping perché `Modified < Created`.
- B) È un comportamento normale su NTFS quando un file viene **copiato** in una nuova posizione.
- C) Il record `$MFT` è corrotto.
- D) Il file è stato spostato all'interno dello stesso volume.

> **Risposta Corretta**: **B**  
> **Spiegazione**: Durante una **copia** su NTFS, `Created` viene impostato all'istante della copia (sia in `$SI` sia in `$FN`), mentre `Modified` conserva la data originale del file sorgente (`Modified < Created`). Lo spostamento sullo stesso volume (D) non aggiorna `Created`.

---

### Domanda 12 (Dominio 3 — `$UsnJrnl` vs `$LogFile` vs `$I30`)
Un attaccante ha creato, eseguito e poi eliminato un file da `C:\Temp\` cinque giorni fa. Quale artefatto NTFS offre la migliore probabilità di confermare l'evento `FILE_DELETE` con il relativo timestamp?
- A) `$LogFile`, perché conserva diversi mesi di cronologia.
- B) `$UsnJrnl:$J`, perché registra creazione, rinomina e cancellazione con finestra tipica di giorni o settimane.
- C) `$Bitmap`, perché memorizza i nomi dei file eliminati.
- D) `pagefile.sys`, perché contiene la tabella MFT completa.

> **Risposta Corretta**: **B**  
> **Spiegazione**: `$UsnJrnl:$J` ha una retention molto più lunga (giorni/settimane) rispetto a `$LogFile` (poche ore, A). `$Bitmap` traccia solo cluster liberi/occupati (C); `pagefile.sys` è memoria virtuale (D).

---

### Domanda 13 (Dominio 3 — `$I30` Slack Space)
Quale valore forense offre l'analisi dello slack space degli attributi `$I30` di una directory NTFS?
- A) Permette di decifrare i file cifrati da ransomware.
- B) Conserva spesso voci `$FILE_NAME` (nome, dimensione, timestamp `$FN`) di file precedentemente eliminati da quella directory.
- C) Registra tutte le connessioni TCP in uscita effettuate dai file nella directory.
- D) Contiene le password in chiaro degli utenti locali.

> **Risposta Corretta**: **B**  
> **Spiegazione**: Le directory NTFS organizzano i file in B-Tree (`$I30`); quando un file viene eliminato, i suoi metadati `$FN` possono sopravvivere nello slack space del nodo finché non vengono sovrascritti.

---

### Domanda 14 (Dominio 4 — Correlazione RDP)
Sul server `SRV-FILE01` trovi l'Event ID **1149** in `TerminalServices-RemoteConnectionManager/Operational` per l'account `CORP\jdoe` da `10.10.5.22`, ma nessun Event ID **4624 (Type 10)** né **LSM Event ID 21**. Cosa indica questo scenario?
- A) `jdoe` ha completato con successo il logon desktop ed è rimasto connesso per ore.
- B) L'autenticazione di rete RDP iniziale è avvenuta (1149), ma non è confermato il completamento del logon alla sessione Windows (es. errore successivo, blocco NLA/policy o interruzione).
- C) Si tratta di un accesso SMB tramite PsExec.
- D) L'Event ID 1149 si riferisce esclusivamente a sessioni locali alla console.

> **Risposta Corretta**: **B**  
> **Spiegazione**: L'Event ID **1149** viene registrato prima che il logon Windows si completi; senza **4624 Type 10/7** e **LSM 21/25** non si può affermare che l'utente abbia ottenuto accesso alla sessione.

---

### Domanda 15 (Dominio 4 — WMI vs WinRM Lateral Movement)
Analizzando i log di creazione processi su un host target, osservi un comando sospetto `powershell.exe` eseguito come figlio diretto di `wsmprovhost.exe`. Quale meccanismo di movimento laterale è stato utilizzato?
- A) PsExec tramite SMB.
- B) WMI (`wmic process call create`).
- C) WinRM / PowerShell Remoting.
- D) Remote Desktop Protocol (RDP).

> **Risposta Corretta**: **C**  
> **Spiegazione**: `wsmprovhost.exe` è il processo host di **WinRM / PowerShell Remoting**. WMI usa `WmiPrvSE.exe` (B); PsExec usa un servizio temporaneo sotto `services.exe` (A); RDP avvia una sessione utente con `explorer.exe` (D).

---

### Domanda 16 (Dominio 4 — Golden Ticket vs Silver Ticket)
Quale affermazione distingue correttamente un **Silver Ticket** da un **Golden Ticket** durante un'indagine forense?
- A) Il Silver Ticket richiede l'hash dell'account `krbtgt` e genera sempre un Event ID 4768 sul Domain Controller.
- B) Il Silver Ticket forgia un Service Ticket (TGS) usando l'hash dell'account del servizio target e **bypassa il Domain Controller**, rendendo inutile la ricerca di eventi 4769 sul DC.
- C) Il Golden Ticket funziona solo su un singolo servizio locale.
- D) Entrambi sono rilevabili solo tramite `$I30`.

> **Risposta Corretta**: **B**  
> **Spiegazione**: Il **Silver Ticket** è un TGS forgiato con la chiave del servizio target e presentato direttamente al server target senza contattare il KDC/DC. Il Golden Ticket (TGT) usa l'hash `krbtgt` e vale per tutto il dominio.

---

### Domanda 17 (Dominio 4 — Rilevazione DCSync)
Quale indicatore nei log del Domain Controller suggerisce fortemente un attacco **DCSync**?
- A) Event ID **4662** con richiesta di permessi di replica Active Directory (`Replicating Directory Changes`) originata da un account/host che **non** è un Domain Controller.
- B) Event ID **1149** proveniente dalla subnet amministrativa.
- C) Event ID **104** nel log `Application`.
- D) Un processo `notepad.exe` sul file server.

> **Risposta Corretta**: **A**  
> **Spiegazione**: DCSync emula la replica di dominio (MS-DRSR), generando Event ID **4662** sul DC per oggetti di replica da parte di un'identità che non dovrebbe replicare il database AD.

---

### Domanda 18 (Dominio 5 — Log Clearing: 1102 vs 104)
Un attaccante esegue la pulizia sia del log `Security` sia del log `System` su un server compromesso. Quali Event ID residui ti aspetti di trovare, e in quali rispettivi file `.evtx`?
- A) Event ID `1102` in `System.evtx` ed Event ID `104` in `Security.evtx`.
- B) Event ID `1102` in `Security.evtx` ed Event ID `104` in `System.evtx`.
- C) Event ID `4624` in entrambi i log.
- D) Nessun evento, perché Windows non registra mai la cancellazione dei log.

> **Risposta Corretta**: **B**  
> **Spiegazione**: `1102` è registrato nel log `Security` quando `Security` viene svuotato; `104` è registrato nel log `System` quando vengono svuotati altri log (incluso `System` stesso).

---

### Domanda 19 (Dominio 5 — Anti-Forensics & Ransomware)
Durante l'analisi di un incidente ransomware, trovi in Prefetch e nei log di processo l'esecuzione ravvicinata di `vssadmin.exe delete shadows /all /quiet` e `bcdedit.exe /set {default} recoveryenabled No`. Qual è lo scopo principale di questi comandi?
- A) Ottimizzare le prestazioni del file system NTFS prima del backup.
- B) Impedire il ripristino del sistema e dei file da snapshot locali (Volume Shadow Copies) e disabilitare il Windows Recovery Environment prima della cifratura.
- C) Estrarre il database `NTDS.dit`.
- D) Nascondere un processo tramite DKOM.

> **Risposta Corretta**: **B**  
> **Spiegazione**: Gli operatori ransomware eliminano le Shadow Copies e disabilitano il recovery di avvio per massimizzare l'impatto ed evitare il recupero autonomo dei dati.

---

### Domanda 20 (Dominio 5 — Scenario Integrato: Compensare il Log Clearing)
Su un server compromesso, i file `Security.evtx` e `System.evtx` sono stati svuotati (Event ID 1102 e 104) e l'eseguibile sospetto `C:\Temp\drop.exe` è stato eliminato dal disco. Quale combinazione di artefatti permette comunque di dimostrare sia l'esecuzione sia l'eliminazione del file?
- A) Solo la chiave `HKLM\SYSTEM\CurrentControlSet\Control\TimeZoneInformation`.
- B) **Prefetch / Amcache** (prova di esecuzione e metadati/hash) combinati con **`$UsnJrnl:$J` / `$I30` slack** (prova di esistenza e cancellazione su NTFS).
- C) Solo `windows.ssdt` in Volatility 3.
- D) Nessun artefatto: una volta svuotati i log e cancellato il file, l'indagine è impossibile.

> **Risposta Corretta**: **B**  
> **Spiegazione**: La forza dell'analisi FOR508 è la **corroborazione multi-artefatto**: Prefetch e Amcache sopravvivono alla cancellazione del binario e dimostrano l'esecuzione, mentre `$UsnJrnl:$J` e `$I30` documentano la creazione e la rimozione sul file system anche in assenza di Event Logs.
