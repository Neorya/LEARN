# Lab 01 — Audit Servizi di Rete e Baseline Configurazione

## Obiettivo
Simulare in ambiente locale isolato (`/tmp/oscp_lab01`) l'inventario metodologico dei servizi esposti, l'analisi degli header HTTP e la verifica dei socket in ascolto, producendo una baseline documentata pronta per un report di sicurezza.

## Domini Coperti
- **01 — Metodologia & Enumeration Sistematica**
- **02 — Web Application Security** (verifica header e configurazione)

## Prerequisiti
- Ambiente Linux con `python3`, `curl`, `ss` (iproute2).
- Permessi utente standard (nessun privilegio `root` richiesto).

## Procedura Passo-Passo

### Step 1: Preparazione dell'ambiente di laboratorio
Creare la struttura di lavoro e una pagina statica di test in `/tmp/oscp_lab01`:

```bash
mkdir -p /tmp/oscp_lab01/web /tmp/oscp_lab01/notes
cat << 'EOF' > /tmp/oscp_lab01/web/index.html
<!DOCTYPE html>
<html>
<head><title>Portal Lab 01</title></head>
<body><h1>Internal Status Portal</h1></body>
</html>
EOF
```

### Step 2: Avvio di un servizio HTTP locale su porta non standard
Avviare un server HTTP di test in ascolto esclusivamente su `127.0.0.1:8881`:

```bash
python3 -m http.server 8881 --bind 127.0.0.1 --directory /tmp/oscp_lab01/web >/tmp/oscp_lab01/notes/server.log 2>&1 &
echo $! > /tmp/oscp_lab01/notes/server.pid
```

### Step 3: Inventario dei socket locali
Verificare che il servizio sia esposto correttamente sull'interfaccia di loopback e documentare processo e porta:

```bash
ss -tlnp | grep 8881 | tee /tmp/oscp_lab01/notes/sockets.txt
```

**Output atteso**:
```text
LISTEN 0 5 127.0.0.1:8881 0.0.0.0:* users:(("python3",pid=...,fd=...))
```

### Step 4: Analisi degli header HTTP e verifica della superficie
Ispezionare gli header restituiti dal server per individuare informazioni esposte (banner `Server`) e header di sicurezza mancanti:

```bash
curl -sI http://127.0.0.1:8881/ | tee /tmp/oscp_lab01/notes/headers.txt
```

**Output atteso**:
```text
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.x.x
Date: ...
Content-type: text/html
```

### Step 5: Documentazione dei finding e pulizia
Annotare le osservazioni principali (esposizione del banner `Server`, assenza di `X-Content-Type-Options` e `Content-Security-Policy`) e arrestare il processo di test:

```bash
kill "$(cat /tmp/oscp_lab01/notes/server.pid)"
```

## Verifica Finale
Controllare che tutti gli artefatti di evidenza siano stati salvati e che la porta `8881` non sia più in ascolto:

```bash
ls -la /tmp/oscp_lab01/notes/
ss -tlnp | grep 8881 || echo "Servizio arrestato correttamente"
```
