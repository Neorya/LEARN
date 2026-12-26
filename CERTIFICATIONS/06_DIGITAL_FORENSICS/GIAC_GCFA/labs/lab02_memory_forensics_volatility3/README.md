# Lab 02 — Analisi Forense della Memoria con Volatility 3

## Obiettivo
Simulare l'output strutturato dei principali plugin di **Volatility 3** (`pslist`, `psscan`, `ldrmodules`, `malfind`) per identificare:
1. Un processo nascosto tramite **DKOM** (presente in `psscan` ma assente in `pslist`).
2. Un processo legittimo soggetto a **Process Hollowing / Reflective Injection** tramite correlazione `ldrmodules` + `malfind`.

## Domini GCFA Coperti
- **Dominio 2**: Advanced Memory Forensics con Volatility 3

## Prerequisiti
- Shell Linux (`bash`), `diff`, `grep`, `python3`
- Directory di lavoro temporanea: `/tmp/gcfa_lab02`

---

## Step 1: Generazione degli Artefatti Simulati di Volatility 3

```bash
mkdir -p /tmp/gcfa_lab02

cat << 'EOF' > /tmp/gcfa_lab02/pslist.txt
PID	PPID	ImageFileName	CreateTime
4	0	System	2026-11-10 07:00:01
384	4	smss.exe	2026-11-10 07:00:02
520	384	wininit.exe	2026-11-10 07:00:05
612	520	services.exe	2026-11-10 07:00:06
628	520	lsass.exe	2026-11-10 07:00:06
1420	612	svchost.exe	2026-11-10 07:00:10
3180	1800	explorer.exe	2026-11-10 08:05:12
4120	3180	notepad.exe	2026-11-10 09:14:22
EOF

cat << 'EOF' > /tmp/gcfa_lab02/psscan.txt
PID	PPID	ImageFileName	CreateTime
4	0	System	2026-11-10 07:00:01
384	4	smss.exe	2026-11-10 07:00:02
520	384	wininit.exe	2026-11-10 07:00:05
612	520	services.exe	2026-11-10 07:00:06
628	520	lsass.exe	2026-11-10 07:00:06
1420	612	svchost.exe	2026-11-10 07:00:10
3180	1800	explorer.exe	2026-11-10 08:05:12
4120	3180	notepad.exe	2026-11-10 09:14:22
4992	612	sysmon_drv.exe	2026-11-10 09:18:45
EOF

cat << 'EOF' > /tmp/gcfa_lab02/malfind.txt
PID	Process	StartVPN	Protection	Tag	HexHeader
4120	notepad.exe	0x000001a840000000	PAGE_EXECUTE_READWRITE	VadS	4d 5a 90 00 (MZ)
EOF

cat << 'EOF' > /tmp/gcfa_lab02/ldrmodules.txt
PID	Process	Base	InLoad	InInit	InMem	MappedPath
4120	notepad.exe	0x7ff712000000	True	False	True	\Windows\System32\notepad.exe
4120	notepad.exe	0x1a840000000	False	False	False	(unbacked)
EOF
```

---

## Step 2: Rilevazione di Processi Nascosti (DKOM Diff)

Confronta `pslist.txt` con `psscan.txt` per evidenziare eventuali strutture `EPROCESS` scollegate da `ActiveProcessLinks`:

```bash
diff -u /tmp/gcfa_lab02/pslist.txt /tmp/gcfa_lab02/psscan.txt
```

### Output Atteso
```text
+4992	612	sysmon_drv.exe	2026-11-10 09:18:45
```

**Analisi**: Il PID `4992` (`sysmon_drv.exe`) appare in `psscan` ma non in `pslist`, indicando o un processo terminato di recente o un occultamento tramite **DKOM**.

---

## Step 3: Correlazione `malfind` + `ldrmodules` su PID 4120

Ispeziona gli indicatori di iniezione in memoria su `notepad.exe` (PID 4120):

```bash
cat /tmp/gcfa_lab02/malfind.txt
echo "---"
cat /tmp/gcfa_lab02/ldrmodules.txt
```

### Output Atteso e Interpretazione
- `malfind` rileva una regione privata (`VadS`) con protezione `PAGE_EXECUTE_READWRITE` e header PE `4d 5a` (`MZ`) all'indirizzo `0x1a840000000`.
- `ldrmodules` conferma `InLoad=False, InInit=False, InMem=False` e `MappedPath=(unbacked)` allo stesso indirizzo base.
- **Conclusione forense**: `notepad.exe` (che non utilizza un runtime JIT) contiene un eseguibile PE iniettato direttamente in memoria (tipico di **Reflective DLL Injection** o **Process Hollowing**).

---

## Step 4: Comandi Reali Equivalenti su Immagine `.raw`

In ambiente CyberLive o su un dump reale `memory.raw`, il workflow corrispondente è:

```bash
vol -f memory.raw windows.pslist > pslist.txt
vol -f memory.raw windows.psscan > psscan.txt
vol -f memory.raw windows.malfind --pid 4120 --dump
vol -f memory.raw windows.ldrmodules --pid 4120
vol -f memory.raw windows.netscan | grep 4120
```

### Pulizia
```bash
rm -rf /tmp/gcfa_lab02
```
