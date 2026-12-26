# Lab 01 — Multi-Zone Network Segmentation & Tunneling Architecture

## Obiettivo del Laboratorio
Simulare in locale (in `/tmp/cpent_lab01`) un'architettura multi-zona con un servizio interno raggiungibile solo su loopback, verificare lo stato di rete e configurare un flusso di inoltro controllato tramite Python TCP relay e configurazione SSH multi-hop didattica, consolidando i concetti di segmentazione, routing e port forwarding.

## Domini CPENT Coperti
- **Dominio 01**: Scoping, Metodologia & Multi-Zone Pivoting
- **Dominio 06**: Automazione e documentazione delle evidenze

## Prerequisiti
- Ambiente Linux con `python3`, `ip`, `ss`, `curl` (nessun privilegio `root` richiesto).

---

## Step Operativi

### Step 1 — Creazione della Workspace di Laboratorio
```bash
mkdir -p /tmp/cpent_lab01/{configs,logs}
cd /tmp/cpent_lab01
```

### Step 2 — Verifica della Topologia di Rete Locale
Ispezionare interfacce, rotte e porte in ascolto prima di avviare qualsiasi servizio di test:
```bash
ip -br addr show > logs/interfaces.txt
ip route show > logs/routes.txt
ss -tulpn > logs/ports_before.txt
cat logs/interfaces.txt
```
**Output atteso**: elenco delle interfacce locali (inclusa `lo` su `127.0.0.1/8`) e salvataggio della baseline di rete nei file di log.

### Step 3 — Avvio di un Servizio "Zona Interna" Simulato
Creare una pagina di diagnostica in `/tmp/cpent_lab01/internal_zone` e avviare un server HTTP vincolato esclusivamente a `127.0.0.1:18080`:
```bash
mkdir -p /tmp/cpent_lab01/internal_zone
echo "CPENT_INTERNAL_ZONE_B_OK" > /tmp/cpent_lab01/internal_zone/status.txt
python3 -m http.server 18080 --bind 127.0.0.1 --directory /tmp/cpent_lab01/internal_zone > logs/internal_http.log 2>&1 &
echo $! > logs/internal_http.pid
```

### Step 4 — Simulazione di un Relay / Forwarder di Transito (Porta 19080 -> 18080)
Creare un piccolo forwarder TCP didattico in Python che simula un tunnel `Local Port Forwarding` tra la porta di ingresso `19080` e il servizio interno `18080`:
```bash
cat <<'EOF' > /tmp/cpent_lab01/tcp_forwarder.py
import socket, threading

def pipe(src, dst):
    try:
        while data := src.recv(4096):
            dst.sendall(data)
    finally:
        src.close()
        dst.close()

def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 19080))
    srv.listen(5)
    while True:
        client, _ = srv.accept()
        upstream = socket.create_connection(("127.0.0.1", 18080))
        threading.Thread(target=pipe, args=(client, upstream), daemon=True).start()
        threading.Thread(target=pipe, args=(upstream, client), daemon=True).start()

if __name__ == "__main__":
    main()
EOF

python3 /tmp/cpent_lab01/tcp_forwarder.py > logs/forwarder.log 2>&1 &
echo $! > logs/forwarder.pid
```

### Step 5 — Generazione del Template `~/.ssh/config` per Double Pivoting
Preparare e validare sintatticamente una configurazione SSH multi-hop (`ProxyJump`) pronta per l'esame CPENT:
```bash
cat <<'EOF' > /tmp/cpent_lab01/configs/ssh_multihop_config
Host jump-dmz
    HostName 10.10.0.10
    User analyst
    ServerAliveInterval 30

Host jump-internal
    HostName 172.16.10.20
    User analyst
    ProxyJump jump-dmz

Host target-zone-b
    HostName 192.168.50.100
    User analyst
    ProxyJump jump-internal
EOF
ssh -G -F /tmp/cpent_lab01/configs/ssh_multihop_config target-zone-b | grep -E "^(hostname|user|proxyjump) "
```
**Output atteso**:
```text
user analyst
hostname 192.168.50.100
proxyjump jump-internal
```

---

## Verifica Finale e Pulizia

1. Verificare il raggiungimento del servizio interno attraverso il forwarder sulla porta `19080`:
```bash
curl -s http://127.0.0.1:19080/status.txt
```
**Output atteso**: `CPENT_INTERNAL_ZONE_B_OK`

2. Verificare i socket attivi e arrestare i processi di laboratorio:
```bash
ss -tln | grep -E "18080|19080"
kill "$(cat /tmp/cpent_lab01/logs/internal_http.pid)" "$(cat /tmp/cpent_lab01/logs/forwarder.pid)" 2>/dev/null || true
```
