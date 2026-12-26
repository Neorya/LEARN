# Dominio 2: Advanced Memory Forensics con Volatility 3

L'analisi della memoria volatile (RAM) permette di rilevare minacce *fileless*, codice iniettato, connessioni di rete attive, processi nascosti e artefatti decifrati che non compaiono mai su disco. L'esame GCFA richiede padronanza operativa di **Volatility 3** su immagini Windows.

---

## 1. Architettura di Volatility 3 e Workflow Operativo

A differenza di Volatility 2, **Volatility 3** non richiede più il flag `--profile`: identifica automaticamente il sistema operativo tramite gli **ISF (Intermediate Symbol Format)** scaricati o salvati localmente.

### Il Processo in 6 Passi (SANS Memory Analysis Methodology)
1. **Identificare processi anomali** (`windows.pslist`, `windows.pstree`, `windows.psscan`).
2. **Analizzare DLL, handle e linea di comando** (`windows.cmdline`, `windows.dlllist`, `windows.handles`).
3. **Verificare le connessioni di rete** (`windows.netscan`, `windows.netstat`).
4. **Cercare iniezioni di codice e anomalie di memoria** (`windows.malfind`, `windows.ldrmodules`).
5. **Indagare meccanismi di occultamento e rootkit** (`windows.ssdt`, `windows.modules`, `windows.driverscan`).
6. **Estrarre binari e dumpare artefatti sospetti** (`--dump` sui plugin supportati).

---

## 2. Analisi dei Processi: `pslist` vs `psscan` vs `pstree`

| Plugin Volatility 3 | Fonte Dati in Memoria | Cosa Rivela | Limiti |
| :--- | :--- | :--- | :--- |
| `windows.pslist` | Lista doppiamente concatenata `ActiveProcessLinks` (`EPROCESS`) | Processi attivi ordinati per creazione | Non vede processi scollegati (DKOM unlinking) o terminati |
| `windows.pstree` | Stessa fonte di `pslist`, organizzata per relazione `PPID -> PID` | Gerarchie anomale (es. `cmd.exe` figlio di un processo inatteso) | Non mostra processi unlinked |
| `windows.psscan` | Pool tag scanning nella RAM fisica per strutture `EPROCESS` | Processi terminati recentemente e processi nascosti via **DKOM** | Può produrre artefatti residui di vecchi processi |

### Comandi CLI Principali

```bash
# 1. Informazioni di base sull'immagine di memoria
vol -f memory.raw windows.info

# 2. Albero dei processi e linee di comando
vol -f memory.raw windows.pstree
vol -f memory.raw windows.cmdline --pid 4120

# 3. Confronto per rilevare processi nascosti (presenti in psscan ma assenti in pslist)
vol -f memory.raw windows.pslist > pslist.txt
vol -f memory.raw windows.psscan > psscan.txt
```

### Baseline Processi Core di Windows (Know Normal to Find Evil)
Riconoscere le relazioni padre-figlio legittime è fondamentale per GCFA:

```
System (PID 4)
 └── smss.exe (Session Manager, 1 istanza master)
      ├── csrss.exe (per sessione)
      ├── wininit.exe (Session 0)
      │    ├── services.exe
      │    │    ├── svchost.exe (sempre figlio di services.exe, con flag -k)
      │    │    └── spoolsv.exe
      │    └── lsass.exe (1 sola istanza, percorso C:\Windows\System32\lsass.exe)
      └── winlogon.exe (Session 1+)
           └── userinit.exe -> explorer.exe
```

> **Trappola d'esame**: Un'istanza di `svchost.exe` senza il parametro `-k`, o con un genitore diverso da `services.exe`, oppure più di una istanza di `lsass.exe` (o un `lsass.exe` lanciato da una directory diversa da `System32`) è un indicatore diretto di anomalia.

---

## 3. Rete, DLL e Handle

```bash
# Connessioni TCP/UDP attive e listener (include connessioni chiuse di recente)
vol -f memory.raw windows.netscan

# Lista delle DLL caricate da un processo specifico (dalla PEB)
vol -f memory.raw windows.dlllist --pid 4120

# Confronto tra le 3 liste PEB e le VAD (rileva DLL unlinked o iniettate)
vol -f memory.raw windows.ldrmodules --pid 4120

# Handle aperti (file, mutex, chiavi di registro, sezioni)
vol -f memory.raw windows.handles --pid 4120
```

### Interpretazione di `windows.ldrmodules`
Il plugin confronta tre liste nella **PEB** (`InLoad`, `InInit`, `InMem`) con i file mappati nei **VAD** (Virtual Address Descriptors):
- **Normale**: `True | True | True` per le DLL standard (l'eseguibile principale del processo ha normalmente `InInit = False`).
- **Sospetto (Unlinked DLL)**: `False | False | False` con un percorso file mappato nel VAD.
- **Sospetto (Process Hollowing / Injection)**: regione eseguibile mappata senza corrispondente voce nelle liste PEB o senza file su disco.

---

## 4. Rilevazione di Code Injection: `malfind`, Process Hollowing e Reflective DLL

### `windows.malfind`
`malfind` ispeziona i **VAD** dei processi alla ricerca di regioni di memoria che presentano contemporaneamente:
1. Protezione **`PAGE_EXECUTE_READWRITE` (RWX)** (o permessi di esecuzione anomali).
2. Tipo di memoria **Privata** (`VadS` / non mappata a un file legittimo su disco).
3. Contenuto sospetto, come un header PE (`MZ` / `4D 5A`) o codice eseguibile disassemblato.

```bash
# Esecuzione di malfind con estrazione (dump) delle regioni sospette su disco
vol -f memory.raw -o /tmp/mem_dump windows.malfind --pid 4120 --dump
```

### Confronto tra Tecniche di Iniezione (Prospettiva Forense)

| Tecnica | Come appare in Volatility 3 | Plugin Chiave |
| :--- | :--- | :--- |
| **Classic DLL Injection** | La DLL appare in `dlllist` e nelle liste PEB, spesso caricata da percorsi insoliti (`%TEMP%`, `ProgramData`) | `dlllist`, `ldrmodules` |
| **Reflective DLL Injection** | La DLL viene caricata direttamente in memoria senza usare il loader di Windows: **assente** da `dlllist`, ma rilevata da `malfind` come regione RWX con header `MZ` | `malfind`, `ldrmodules` |
| **Process Hollowing** | Un processo legittimo viene avviato sospeso e la sua immagine in memoria viene sostituita: discrepanza tra percorso PEB (`cmdline`/`dlllist`) e file effettivamente mappato nel VAD (`vadinfo`/`ldrmodules`) | `malfind`, `ldrmodules`, `vadinfo` |

> **Trappola d'esame**: Non tutte le regioni segnalate da `malfind` sono malevole: processi con compilatori JIT (es. browser, .NET, Java) allocano legittimamente pagine `PAGE_EXECUTE_READWRITE`. Occorre sempre verificare l'eventuale presenza di header `MZ`, shellcode o l'assenza di un legittimo runtime JIT.

---

## 5. Rootkit Detection in Memoria

I rootkit in modalità kernel mirano a nascondere processi, driver o file manipolando le strutture interne del SO:
- **DKOM (Direct Kernel Object Manipulation)**: scollega un processo da `ActiveProcessLinks`. Si rileva confrontando `windows.pslist` con `windows.psscan`.
- **Driver nascosti**: confrontare `windows.modules` (lista driver caricati) con `windows.driverscan` (pool scanning degli oggetti `DRIVER_OBJECT`).
- **SSDT Hooking**: manipolazione della *System Service Descriptor Table* per intercettare chiamate di sistema; verificabile con `windows.ssdt` cercando puntatori che non risiedono in `ntoskrnl.exe` o `win32k.sys`.

```bash
# Verifica moduli kernel e driver nascosti
vol -f memory.raw windows.modules
vol -f memory.raw windows.driverscan
vol -f memory.raw windows.ssdt
```

---

## 6. Checklist Rapida Dominio 2
- Usare `psscan` vs `pslist` per individuare processi nascosti tramite DKOM.
- Conoscere la gerarchia normale dei processi core di Windows (`smss`, `wininit`, `services`, `svchost`, `lsass`).
- Riconoscere i segnali di `malfind`: memoria privata + `PAGE_EXECUTE_READWRITE` + header `MZ` o codice eseguibile.
- Usare `ldrmodules` per smascherare DLL unlinked e **Process Hollowing**.
