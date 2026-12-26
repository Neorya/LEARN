# Lab 01 — Reconnaissance, Scanning & Enumeration Sicura in Ambiente Locale

## 1. Obiettivo del Laboratorio
Imparare a eseguire in modo controllato e riproducibile le fasi di **Footprinting**, **Network Scanning** e **Service Enumeration** su un target locale isolato (`127.0.0.1`), analizzando porte aperte, banner HTTP, record DNS locali e producendo un report strutturato in formato grep/XML pronto per il triage delle vulnerabilità.

- **Domini CEH v13 Coperti**: Moduli 02 (Footprinting & Recon), 03 (Scanning Networks), 04 (Enumeration), 05 (Vulnerability Analysis).
- **Durata Stimata**: 30–40 minuti.
- **Ambiente**: Workstation Linux autorizzata, directory isolata `/tmp/ceh_lab01`.

---

## 2. Prerequisiti
Verifica che siano disponibili gli strumenti base di rete e Python 3:

```bash
which python3 nmap curl ss dig || echo "Installa i pacchetti mancanti (es. sudo apt install nmap dnsutils curl iproute2)"
```

---

## 3. Procedura Operativa Step-by-Step

### Step 1 — Preparazione Workspace e Servizi di Test Locali
Creiamo una directory di lavoro isolata e avviamo un micro-server HTTP di test in ascolto **solo su loopback (`127.0.0.1`)** sulla porta `18080`, simulando una superficie web con header e file esposti da analizzare.

```bash
mkdir -p /tmp/ceh_lab01/webroot
cd /tmp/ceh_lab01

cat << 'EOF' > /tmp/ceh_lab01/webroot/index.html
<!DOCTYPE html>
<html>
<head><title>Corp Intranet Portal - Lab01</title></head>
<body><h1>Benvenuto nel Portale di Test CEH v13</h1></body>
</html>
EOF

cat << 'EOF' > /tmp/ceh_lab01/webroot/robots.txt
User-agent: *
Disallow: /backup_old/
Disallow: /admin_panel/
EOF

mkdir -p /tmp/ceh_lab01/webroot/backup_old
echo "CONFIG_ENV=staging" > /tmp/ceh_lab01/webroot/backup_old/app.conf

# Avvio server HTTP in background legato esclusivamente a 127.0.0.1
python3 -m http.server 18080 --bind 127.0.0.1 --directory /tmp/ceh_lab01/webroot > /tmp/ceh_lab01/server.log 2>&1 &
echo $! > /tmp/ceh_lab01/server.pid
sleep 1
```

### Step 2 — Verifica Locale delle Porte in Ascolto (`ss`)
Prima della scansione esterna, verifichiamo i socket attivi dal punto di vista del sistema (utile in White Box / Gray Box audit):

```bash
ss -tlnp | grep 18080
```

**Output atteso**:
```text
LISTEN 0      5          127.0.0.1:18080      0.0.0.0:*    users:(("python3",pid=...,fd=3))
```

### Step 3 — Scanning Mirato con Nmap (Connect Scan, Version & Default Scripts)
Eseguiamo una scansione TCP Connect (`-sT`, non richiede `root`) con rilevamento versione (`-sV`), script sicuri di default (`-sC`) e salvataggio in tutti i formati (`-oA`):

```bash
nmap -sT -sV -sC -p 18080,18081 127.0.0.1 -oA /tmp/ceh_lab01/nmap_lab01
```

**Output atteso (estratto)**:
```text
PORT      STATE  SERVICE VERSION
18080/tcp open   http    SimpleHTTPServer 0.6 (Python 3.x)
|_http-title: Corp Intranet Portal - Lab01
| http-robots.txt: 2 disallowed entries
|_/backup_old/ /admin_panel/
18081/tcp closed unknown
```

> **Osservazione CEH**: Nota come lo script NSE `http-robots.txt` abbia individuato immediatamente i percorsi elencati in `robots.txt` — una classica fonte di *information disclosure* nella fase di footprinting/enumeration.

### Step 4 — Banner Grabbing e Enumerazione HTTP Manuale
Utilizziamo `curl` per ispezionare gli header di risposta del server e verificare l'esposizione di file di configurazione:

```bash
# Ispezione header HTTP (Banner Grabbing)
curl -I http://127.0.0.1:18080/

# Analisi del file robots.txt e verifica esposizione percorso
curl -s http://127.0.0.1:18080/robots.txt
curl -s -o /dev/null -w "HTTP Status /backup_old/app.conf: %{http_code}\n" http://127.0.0.1:18080/backup_old/app.conf
```

**Output atteso**:
- L'header `Server:` rivela esplicitamente `SimpleHTTP/0.6 Python/3.x` (esempio di banner non offuscato).
- Il codice di stato per `/backup_old/app.conf` è `200`, confermando un'esposizione indesiderata da segnalare nel Vulnerability Assessment Report.

### Step 5 — Estrazione Automatica Dati dai Report Nmap
Negli esami pratici e nei report reali è fondamentale saper filtrare rapidamente il formato greppable (`.gnmap`):

```bash
grep "open" /tmp/ceh_lab01/nmap_lab01.gnmap
ls -lh /tmp/ceh_lab01/nmap_lab01.*
```

---

## 4. Verifica Finale e Pulizia dell'Ambiente
1. Verifica che esistano i tre file di output Nmap: `nmap_lab01.nmap`, `nmap_lab01.gnmap`, `nmap_lab01.xml`.
2. Annota le **due vulnerabilità/misconfigurazioni** riscontrate: (a) *Server Banner Disclosure*, (b) *Sensitive Directory/File Exposure via robots.txt*.
3. Termina il server di test e ripulisci `/tmp/ceh_lab01`:

```bash
kill "$(cat /tmp/ceh_lab01/server.pid)" 2>/dev/null || true
rm -rf /tmp/ceh_lab01
```
