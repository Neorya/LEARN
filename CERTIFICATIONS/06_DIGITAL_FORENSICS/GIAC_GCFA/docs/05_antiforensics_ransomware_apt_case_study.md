# Dominio 5: Anti-Forensics Detection & Ransomware/APT Case Study

Gli avversari avanzati (gruppi APT e operatori ransomware) impiegano tecniche di **Anti-Forensics** per ostacolare l'indagine, distruggere le prove e impedire il ripristino dei sistemi. Questo dominio unisce il rilevamento dell'anti-forensics alla ricostruzione end-to-end di una **Kill Chain**.

---

## 1. Rilevazione del Log Clearing

La cancellazione dei registri eventi Windows lascia sempre una traccia residua nel log stesso e spesso nei metadati del file system.

| Event ID | Log Windows | Significato Forense |
| :---: | :--- | :--- |
| **1102** | `Security.evtx` | Il log di Sicurezza (`Security`) è stato svuotato (*The audit log was cleared*). Registra il SID/username dell'account che ha eseguito l'operazione. |
| **104** | `System.evtx` | Un qualsiasi altro log (es. `System`, `Application`, `PowerShell`) è stato svuotato (*The log file was cleared*). |

### Tecniche di Corroborazione
- **Buchi temporali (Log Gaps)**: un file `.evtx` molto piccolo o con un salto cronologico brusco rispetto ai file vicini e a `$UsnJrnl`.
- **Artefatti di esecuzione**: l'uso di utility di sistema (es. `wevtutil.exe cl ...` o PowerShell `Clear-EventLog`) lascia tracce in **Prefetch** (`WEVTUTIL.EXE-*.pf`), **ConsoleHost_history.txt** o nel log di creazione processi (4688) prima della cancellazione.
- **Spazio non allocato / Shadow Copies**: copie precedenti dei file `.evtx` possono essere recuperate da Volume Shadow Copies (se non eliminate) o tramite carving su spazio non allocato.

> **Trappola d'esame**: L'Event ID **1102** compare **solo** nel log `Security` quando viene svuotato il log `Security`. Se un attaccante svuota il log `System` o `Windows PowerShell`, l'evento registrato sarà l'Event ID **104** nel log `System`.

---

## 2. Timestomping & Cancellazione Sicura di File

### Rilevazione del Timestomping (Riepilogo Operativo)
Come approfondito nel Dominio 3, la manipolazione delle date di un file si smaschera incrociando più sorgenti temporali indipendenti:
1. **`$MFT` `$SI` vs `$FN`**: timestamp `$SI` retrodatato rispetto a `$FN` (che richiede privilegi kernel per essere modificato).
2. **Precisione sub-secondo**: nanosecondi azzerati (`.0000000`) nel campo `$SI`.
3. **Cross-Artifact Correlation**: confronto con `$UsnJrnl:$J`, Prefetch (prima/ultima esecuzione) e Amcache/Shimcache.

### Cancellazione di Artefatti e Tooling
Quando un attaccante elimina i propri strumenti al termine dell'intrusione, l'analista FOR508 verifica:
- **`$UsnJrnl:$J`**: registra `FILE_DELETE` e `CLOSE` con il nome del file e il timestamp esatto della rimozione.
- **`$I30` Slack Space**: può ancora contenere la voce del file eliminato nella directory in cui era stato depositato.
- **Prefetch & Amcache**: mantengono prove dell'avvenuta esecuzione (percorso, hash SHA-1 in Amcache, run count in Prefetch) anche dopo che l'eseguibile è stato cancellato dal disco.

---

## 3. Volume Shadow Copy Deletion (Indicatore Chiave Ransomware)

Prima di avviare la cifratura dei file, gli operatori ransomware eliminano sistematicamente le **Volume Shadow Copies (VSS)** per impedire il ripristino rapido senza pagare il riscatto.

### Tracce Forensi Principali
- **Comandi tipici osservati nei log di processo / Prefetch / PowerShell**:
  - `vssadmin.exe delete shadows /all /quiet`
  - `wmic.exe shadowcopy delete`
  - `wbadmin.exe delete catalog -quiet`
  - `bcdedit.exe /set {default} recoveryenabled No`
- **Eventi di sistema correlati**: arresto del servizio `VSS` (Volume Shadow Copy), eventi nel log `Application`/`System` relativi alla rimozione degli snapshot e modifica delle impostazioni di avvio.

---

## 4. Case Study Integrato: Ricostruzione Kill Chain Ransomware / APT

Un tipico scenario d'esame GCFA richiede di mettere in sequenza temporale artefatti provenienti da più host per ricostruire l'intera intrusione:

```
[Fase 1: Accesso Iniziale]
  └─ Compromissione VPN / RDP esposto o phishing -> Primo foothold su Workstation (Patient Zero)
          │
          ▼
[Fase 2: Discovery & Credential Access]
  └─ Enumerazione AD -> Estrazione credenziali in memoria (LSASS) o DCSync sul Domain Controller
          │
          ▼
[Fase 3: Lateral Movement & Staging]
  └─ Accesso RDP (1149 / 4624 Type 10) e SMB/WMI verso File Server e Backup Server
          │
          ▼
[Fase 4: Anti-Forensics & Impact]
  └─ Cancellazione Shadow Copies (vssadmin) -> Log Clearing (1102 / 104) -> Cifratura massa (Ransomware)
```

### Come Rispondere alle Domande di Case Study all'Esame
1. **Ancora sempre la timeline in UTC**: tutti gli artefatti (`$MFT`, Event Logs, Prefetch) devono essere normalizzati allo stesso fuso orario (UTC) prima di correlare eventi tra host diversi.
2. **Distingui esecuzione da presenza**: trovare un file in `$MFT` prova la presenza su disco; trovare una voce in **Prefetch**, **Amcache** o **Memory (Volatility)** prova l'esecuzione.
3. **Corrobora sempre con almeno due artefatti**: se i log sono stati svuotati (1102/104), affidati alla combinazione `$MFT` + `$UsnJrnl` + Prefetch + Memory Dump per chiudere i buchi temporali.

---

## 5. Checklist Rapida Dominio 5
- Distinguere **Event ID 1102** (`Security` cleared) da **Event ID 104** (altri log cleared).
- Riconoscere i comandi di distruzione backup/ripristino (`vssadmin`, `wmic shadowcopy`, `wbadmin`, `bcdedit`).
- Saper compensare il log clearing usando artefatti di file system (`$MFT`, `$UsnJrnl`, `$I30`) e di esecuzione (Prefetch, Amcache).
- Normalizzare sempre i timestamp in **UTC** durante la ricostruzione della kill chain multi-host.
