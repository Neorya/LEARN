# Dominio 1: Enterprise Threat Hunting & Incident Response

Questo modulo copre il ciclo di risposta agli incidenti su scala enterprise, lo scoping rapido delle compromissioni, la raccolta selettiva di artefatti tramite **KAPE** e **Velociraptor**, la mappatura ad alto livello su **MITRE ATT&CK** e le tecniche di **Threat Hunting** orientate al movimento laterale.

---

## 1. Metodologia di Incident Response & Scoping su Scala

In un incidente enterprise, l'acquisizione forense completa del disco (`dd`/`E01`) su centinaia di host è spesso impraticabile nelle fasi iniziali. Il framework SANS FOR508 privilegia il **Rapid Triage & Scoping**:

```
+--------------------+     +--------------------+     +---------------------+     +--------------------+
| 1. Identification  | --> | 2. Rapid Triage    | --> | 3. Enterprise Scope | --> | 4. Containment &   |
| (Alert / Hypothesis|     | (KAPE / Velocirapt)|     | (Hunt IOC / Pivot)  |     |    Remediation     |
+--------------------+     +--------------------+     +---------------------+     +--------------------+
```

### Principi Chiave dello Scoping
1. **Partire dal Patient Zero (o primo host noto)** per estrarre indicatori comportamentali (account compromessi, host sorgente/destinazione, artefatti di esecuzione).
2. **Pivoting orizzontale**: usare gli indicatori trovati per interrogare l'intera flotta endpoint e identificare tutti i sistemi toccati prima di avviare il contenimento.
3. **Contenimento coordinato**: isolare un singolo host troppo presto può allertare l'attaccante, spingendolo ad attivare meccanismi di distruzione o a spostarsi su canali secondari.

> **Trappola d'esame**: L'errore più frequente nei quesiti di IR scoping è scegliere l'isolamento immediato o il reimaging del primo host compromesso prima di aver determinato l'estensione (scope) dell'intrusione nell'ambiente Active Directory.

---

## 2. Raccolta Artefatti: KAPE vs Velociraptor

La scelta dello strumento dipende dalla scala, dall'accesso di rete e dalla necessità di interrogare dati live rispetto alla raccolta di file bloccati dal sistema operativo.

| Caratteristica | **KAPE** (Kroll Artifact Parser and Extractor) | **Velociraptor** |
| :--- | :--- | :--- |
| **Architettura** | Eseguibile standalone (CLI/GUI), ideale per triage locale o via script/EDR | Client-Server scalabile su migliaia di endpoint con query VQL live |
| **Meccanismo chiave** | **Targets** (raccolta file raw, bypass file lock NTFS) + **Modules** (parsing automatizzato) | **Artifacts** basati su **VQL** (Velociraptor Query Language) per hunting e triage |
| **Caso d'uso ideale** | Triage rapido su singolo host o piccoli gruppi, output già parsato in CSV/JSON | Threat hunting su larga scala, ricerca IOC live, raccolta distribuita su tutta la flotta |
| **Punto di forza** | Velocità estrema su NTFS (`$MFT`, `$UsnJrnl`, Event Logs, Registry Hives) | Visibilità real-time, automazione di hunt centralizzati e raccolta offline collector |

### Comandi CLI Principali — KAPE

Raccolta dei principali artefatti triage Windows (`KapeTriage`) e parsing automatico con i moduli di Eric Zimmerman (`!EZParser`):

```powershell
# Raccolta e parsing combinato su directory di destinazione
kape.exe --tsource C: --tdest D:\Cases\HOST01\tout --target KapeTriage ^
         --msource D:\Cases\HOST01\tout --mdest D:\Cases\HOST01\mout --module !EZParser ^
         --vhdx HOST01_triage
```

Flag critici da conoscere per l'esame:
- `--tsource` / `--tdest`: sorgente e destinazione per i **Targets** (raccolta raw).
- `--msource` / `--mdest`: sorgente e destinazione per i **Modules** (elaborazione/parsing).
- `--tflush` / `--mflush`: pulisce le cartelle di destinazione prima dell'esecuzione.
- `--vhdx` o `--zip`: incapsula la raccolta in un contenitore preservando l'integrità.

### Query VQL di Base — Velociraptor

Velociraptor utilizza **VQL** (simile a SQL) per interrogare artefatti endpoint in tempo reale:

```sql
-- Ricerca processi attivi con linea di comando sospetta su tutta la flotta
SELECT Pid, Ppid, Name, CommandLine, Exe
FROM pslist()
WHERE CommandLine =~ "(?i)(encodedcommand|bypass|rundll32)"
```

```sql
-- Generazione di un Offline Collector Velociraptor via CLI
velociraptor config generate -i
velociraptor artifacts collect Windows.KapeFiles.Targets --output HOST01_collection.zip
```

---

## 3. Threat Hunting & Mappatura MITRE ATT&CK

Il **Threat Hunting** è un processo proattivo basato su ipotesi (*hypothesis-driven*), non reattivo su alert.

### Ciclo Operativo di Threat Hunting
1. **Formulazione dell'ipotesi**: basata su threat intelligence, anomalie architetturali o comportamenti tipici degli avversari.
2. **Raccolta e normalizzazione**: estrazione mirata tramite Velociraptor, EDR o SIEM.
3. **Analisi per frequenza (Stacking / Least Frequency of Occurrence)**: raggruppare i dati di tutta la flotta (es. servizi installati, binary path, scheduled tasks) e ispezionare gli elementi più rari (outlier).
4. **Arricchimento e conversione in detection**: trasformare i pattern confermati in regole di monitoraggio continuo.

### Tattiche MITRE ATT&CK Prioritarie in FOR508
Per l'analisi di compromissioni enterprise, FOR508 concentra l'attenzione su tre macro-tattiche ad alto impatto investigativo:
- **Initial Access & Execution**: punto di ingresso e meccanismi di avvio di codice non autorizzato.
- **Credential Access & Lateral Movement**: acquisizione di credenziali di dominio e spostamento tra sistemi della rete interna.
- **Persistence & Defense Evasion**: mantenimento dell'accesso nel tempo e occultamento delle tracce forensi.

---

## 4. Lateral Movement Hunting: Indicatori ad Alto Segnale

Quando si esegue hunting per movimento laterale in un ambiente Windows/AD, la correlazione avviene tra **host sorgente** (da cui parte la connessione) e **host destinazione** (su cui avviene l'esecuzione):

| Prospettiva | Cosa cercare durante l'Hunt | Scopo Analitico |
| :--- | :--- | :--- |
| **Sorgente (Source Host)** | Artefatti di esecuzione recente (Prefetch, Amcache, Shimcache), connessioni in uscita verso porte amministrative interne, sessioni remote avviate | Dimostrare chi ha originato lo spostamento e quali utility sono state invocate |
| **Destinazione (Target Host)** | Logon remoti anomali, creazione di servizi o task temporanei, nuovi processi figli di servizi di sistema | Confermare l'avvenuta esecuzione remota e identificare l'account utilizzato |
| **Rete / Active Directory** | Ticket Kerberos anomali, picchi di autenticazione di un singolo account verso più workstation | Misurare lo scope globale della compromissione (pivoting) |

> **Trappola d'esame**: Il metodo di **Frequency Analysis (Stacking)** funziona su insiemi di dati omogenei (es. tutte le workstation dello stesso reparto). Se applicato a un singolo host isolato, perde efficacia perché non esiste una baseline con cui confrontare gli outlier.

---

## 5. Checklist Rapida Dominio 1
- Distinguere quando usare **KAPE** (triage rapido su disco/host) rispetto a **Velociraptor** (hunting distribuito e query VQL live).
- Ricordare la sequenza: **Identifica -> Raccogli -> Scope Enterprise -> Contieni in modo coordinato**.
- Comprendere la differenza tra **Target** (copia file raw) e **Module** (esecuzione parser) in KAPE.
- Applicare il **Least Frequency of Occurrence (Stacking)** per individuare outlier in servizi, processi e artefatti di esecuzione su scala.
