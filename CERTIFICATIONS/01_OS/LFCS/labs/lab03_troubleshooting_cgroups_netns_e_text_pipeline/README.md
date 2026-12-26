# Lab 03 — Avanzato: Text-Processing Pipeline, Network Namespaces + `nftables` NAT, `cgroups v2` Sandboxing e Troubleshooting Drills

> **Modalità**: *Learn by Doing* (esegui ogni comando a mano e verifica ogni risultato)  
> **Durata stimata**: 50–65 minuti  
> **Domini LFCS coperti**: *Essential Commands (20%)*, *Operations Deployment (25%)*, *Networking (25%)*, *Users & Groups (10%)*  
> **Sicurezza**: tutti i file/dataset vivono in `/tmp/lfcs_lab03/` e gli esperimenti di rete usano **Network Namespaces (`ip netns`)** isolati, senza alterare le interfacce di rete reali dell'host!

---

## Obiettivo del Laboratorio

Affrontare quattro scenari avanzati tipici dei task più complessi dell'esame LFCS:
1. **Text-Processing Pipeline & Archiviazione**: analisi di log HTTP/SSH con `awk`, `sed`, `grep -E`, `sort`/`uniq`, gestione sicura di file con spazi (`find -print0 | xargs -0`) e backup `tar` con ACL/xattr.
2. **Networking Isolato (`ip netns`) + Routing + `nftables` NAT**: costruire un mini-router Linux con due namespace (`ns-client` e `ns-router`), coppie `veth`, IP forwarding e masquerading `nftables` verificato con `tcpdump`.
3. **`systemd` cgroups v2 & Sandboxing**: creare una `.slice` custom con `CPUQuota` e `MemoryMax`, avviare un servizio blindato (`ProtectSystem=strict`, `PrivateTmp=true`) e valutarne il punteggio con `systemd-analyze security`.
4. **3 Troubleshooting Drills Reali**: file eliminato ma ancora aperto da un processo (`deleted` in `/proc/<PID>/fd`), ACL mask corrotta da `chmod`, e servizio `systemd` in errore `203/EXEC`.

---

## Step 1 — Generazione del Dataset in `/tmp/lfcs_lab03/`

Crea la directory di lavoro e genera i dataset di log e file di test:

```bash
mkdir -p /tmp/lfcs_lab03/{logs,configs,data}

# 1. Log HTTP sintetico (Nginx-like: IP - - [data] "METHOD URI HTTP/1.1" STATUS BYTES)
cat <<'EOF' > /tmp/lfcs_lab03/logs/access.log
192.168.50.10 - - [03/Dec/2026:10:01:12 +0100] "GET /index.html HTTP/1.1" 200 4096
203.0.113.45 - - [03/Dec/2026:10:01:15 +0100] "POST /wp-login.php HTTP/1.1" 404 512
203.0.113.45 - - [03/Dec/2026:10:01:16 +0100] "POST /wp-login.php HTTP/1.1" 404 512
192.168.50.22 - - [03/Dec/2026:10:02:01 +0100] "GET /api/v1/items HTTP/1.1" 200 16384
198.51.100.7 - - [03/Dec/2026:10:02:10 +0100] "GET /admin HTTP/1.1" 403 256
203.0.113.45 - - [03/Dec/2026:10:02:14 +0100] "GET /xmlrpc.php HTTP/1.1" 404 512
192.168.50.10 - - [03/Dec/2026:10:03:00 +0100] "GET /metrics HTTP/1.1" 500 1024
192.168.50.22 - - [03/Dec/2026:10:03:20 +0100] "GET /api/v1/users HTTP/1.1" 200 8192
EOF

# 2. File di configurazione sporco (commenti, righe vuote, parametri da aggiornare)
cat <<'EOF' > /tmp/lfcs_lab03/configs/service.conf
# Configurazione di sviluppo
   # Commento indentato

APP_ENV=development
LISTEN_ADDR=127.0.0.1:8080
LOG_LEVEL=debug

# Fine file
EOF

# 3. File con spazi nei nomi per testare find -print0 | xargs -0
touch "/tmp/lfcs_lab03/data/report Q1 2026.log"
touch "/tmp/lfcs_lab03/data/audit backup final.log"
touch "/tmp/lfcs_lab03/data/notes.txt"
```

---

## Step 2 — Text-Processing Pipeline Avanzata (`awk`, `sed`, `find`, `tar`)

Esegui i seguenti task sul dataset appena generato:

1. **Top IP per numero di errori HTTP 4xx/5xx** e **somma totale dei byte trasferiti** per le risposte `200`:
   ```bash
   # Contare gli IP con status >= 400 (colonna $9) ordinati per frequenza decrescente
   awk '$9 >= 400 { count[$1]++ } END { for (ip in count) printf "%d %s\n", count[ip], ip }' \
     /tmp/lfcs_lab03/logs/access.log | sort -rn > /tmp/lfcs_lab03/top_errors.txt

   # Sommare i byte ($10) solo per le richieste 200 OK
   awk '$9 == 200 { sum += $10 } END { printf "200_OK_BYTES=%d (%.2f KiB)\n", sum, sum/1024 }' \
     /tmp/lfcs_lab03/logs/access.log

   cat /tmp/lfcs_lab03/top_errors.txt
   ```
   *Output atteso in `top_errors.txt`*: `3 203.0.113.45` in cima, seguito da `1 198.51.100.7` e `1 192.168.50.10`.

2. **Sanificazione configurazione con `sed -E`** (rimuove commenti/righe vuote e passa a produzione):
   ```bash
   sed -E '/^\s*(#|$)/d; s/APP_ENV=development/APP_ENV=production/; s/LOG_LEVEL=debug/LOG_LEVEL=warn/' \
     /tmp/lfcs_lab03/configs/service.conf > /tmp/lfcs_lab03/configs/service.prod.conf

   cat /tmp/lfcs_lab03/configs/service.prod.conf
   ```

3. **Gestione sicura file con spazi + archivio `tar` con `--acls --xattrs`**:
   ```bash
   # Applica una ACL al file con spazi usando find -print0 | xargs -0
   find /tmp/lfcs_lab03/data -type f -name "*.log" -print0 | xargs -0 -I{} setfacl -m u:nobody:r {}

   # Archivia preservando ACL e xattr in formato xz
   tar --acls --xattrs -cJpf /tmp/lfcs_lab03/data_backup.tar.xz -C /tmp/lfcs_lab03 data
   tar -tvf /tmp/lfcs_lab03/data_backup.tar.xz
   ```

---

## Step 3 — Network Namespaces (`ip netns`), Routing Statico e `nftables` NAT

Costruiamo una mini-topologia di rete isolata interamente nel kernel:
```text
[ ns-client ]                          [ ns-router ]                          [ ns-server ]
veth-c: 10.200.1.2/24 <--------------> veth-r1: 10.200.1.1/24
                                       veth-r2: 10.200.2.1/24 <-------------> veth-s: 10.200.2.2/24
                                       (ip_forward=1 + nftables MASQUERADE)
```

```bash
# 1. Crea i 3 network namespace
sudo ip netns add ns-client
sudo ip netns add ns-router
sudo ip netns add ns-server

# 2. Crea le due coppie veth e spostale nei namespace
sudo ip link add veth-c type veth peer name veth-r1
sudo ip link add veth-r2 type veth peer name veth-s

sudo ip link set veth-c  netns ns-client
sudo ip link set veth-r1 netns ns-router
sudo ip link set veth-r2 netns ns-router
sudo ip link set veth-s  netns ns-server

# 3. Configura IP e loopback in ciascun namespace
sudo ip -n ns-client link set lo up
sudo ip -n ns-client link set veth-c up
sudo ip -n ns-client addr add 10.200.1.2/24 dev veth-c
sudo ip -n ns-client route add default via 10.200.1.1

sudo ip -n ns-router link set lo up
sudo ip -n ns-router link set veth-r1 up
sudo ip -n ns-router link set veth-r2 up
sudo ip -n ns-router addr add 10.200.1.1/24 dev veth-r1
sudo ip -n ns-router addr add 10.200.2.1/24 dev veth-r2

sudo ip -n ns-server link set lo up
sudo ip -n ns-server link set veth-s up
sudo ip -n ns-server addr add 10.200.2.2/24 dev veth-s
# NOTA: ns-server NON ha la rotta verso 10.200.1.0/24! Rispondera solo grazie al MASQUERADE!

# 4. Abilita IP forwarding dentro ns-router
sudo ip netns exec ns-router sysctl -w net.ipv4.ip_forward=1

# 5. Applica NAT Masquerade con nftables dentro ns-router
sudo ip netns exec ns-router nft -f - <<'EOF'
table ip nat {
    chain postrouting {
        type nat hook postrouting priority 100; policy accept;
        oifname "veth-r2" ip saddr 10.200.1.0/24 masquerade
    }
}
EOF
```

**Verifica end-to-end con `ping` e `tcpdump`**:
```bash
# Test ping da ns-client (10.200.1.2) verso ns-server (10.200.2.2)
sudo ip netns exec ns-client ping -c 3 10.200.2.2

# Ispeziona la tabella nftables e i pacchetti NATtati
sudo ip netns exec ns-router nft list ruleset
```
*Cosa osservare*: senza la regola `masquerade`, `ns-server` riceverebbe pacchetti da `10.200.1.2` e non saprebbe come rispondere (manca la rotta di ritorno). Con `masquerade`, `ns-server` vede come sorgente `10.200.2.1` e risponde immediatamente!

---

## Step 4 — `systemd` Custom `.slice`, `cgroups v2` e Sandboxing

Creiamo una slice dedicata (`lfcs-lab03.slice`) e un servizio isolato (`lfcs-worker.service`):

```bash
cat <<'EOF' | sudo tee /etc/systemd/system/lfcs-lab03.slice
[Unit]
Description=LFCS Lab 03 Custom Resource Slice
Before=slices.target

[Slice]
CPUQuota=40%
MemoryHigh=64M
MemoryMax=128M
TasksMax=64
EOF

cat <<'EOF' | sudo tee /etc/systemd/system/lfcs-worker.service
[Unit]
Description=LFCS Lab 03 Hardened Worker
After=network.target

[Service]
Type=simple
Slice=lfcs-lab03.slice
User=nobody
ExecStart=/bin/sleep 3600
Restart=on-failure

# Hardening & Sandboxing
NoNewPrivileges=true
PrivateTmp=true
PrivateDevices=true
ProtectSystem=strict
ProtectHome=true
ProtectKernelTunables=true
ProtectKernelModules=true
RestrictNamespaces=true

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now lfcs-worker.service
```

**Verifiche `cgroups v2` e Hardening**:
```bash
systemctl status lfcs-worker.service --no-pager
systemctl show lfcs-worker.service -p Slice -p CPUQuotaPerSecUSec -p MemoryMax
systemd-analyze security lfcs-worker.service | tail -n 5
cat /sys/fs/cgroup/lfcs-lab03.slice/memory.max
```
*(Osserva che il punteggio di esposizione di `systemd-analyze security` scende drasticamente rispetto a una unit non blindata, e `/sys/fs/cgroup/lfcs-lab03.slice/memory.max` riporta esattamente `134217728` byte = 128 MiB!)*

---

## Step 5 — 3 Troubleshooting Drills Reali

### Drill A — File Eliminato ma Ancora Aperto (`deleted` File Descriptor)
Simuliamo un processo che scrive su un file di log che poi viene cancellato con `rm`:
```bash
# Avvia un processo che tiene aperto /tmp/lfcs_lab03/ghost.log e ci scrive 5 MiB
python3 -c '
import time
f = open("/tmp/lfcs_lab03/ghost.log", "wb")
f.write(b"A" * 5 * 1024 * 1024)
f.flush()
time.sleep(300)
' &
GHOST_PID=$!
sleep 1

# Rimuovi il file mentre il processo lo tiene aperto!
rm -f /tmp/lfcs_lab03/ghost.log
ls -l /tmp/lfcs_lab03/ghost.log 2>&1 || true   # Il file non esiste piu nel FS!

# DIAGNOSI: individua il file descriptor "deleted"
ls -l /proc/$GHOST_PID/fd | grep deleted
du -sh /proc/$GHOST_PID/fd/* 2>/dev/null || true

# RISOLUZIONE SENZA UCCIDERE IL PROCESSO: tronca il FD a 0 byte
truncate -s 0 /proc/$GHOST_PID/fd/3
stat -L -c "%s bytes" /proc/$GHOST_PID/fd/3

# Pulizia del processo di test
kill "$GHOST_PID" 2>/dev/null || true
```

### Drill B — ACL Mask Corrotta da `chmod`
```bash
touch /tmp/lfcs_lab03/acl_test.txt
setfacl -m u:nobody:rwx /tmp/lfcs_lab03/acl_test.txt
getfacl /tmp/lfcs_lab03/acl_test.txt | grep -E 'user:nobody|mask'

# Errore tipico: un admin esegue chmod g-wx sul file -> abbassa la ACL mask!
chmod g-wx /tmp/lfcs_lab03/acl_test.txt
getfacl /tmp/lfcs_lab03/acl_test.txt | grep -E 'user:nobody|mask'
# Osserva: "user:nobody:rwx   #effective:r--" !

# RISOLUZIONE: ripristina la mask a rwx
setfacl -m m::rwx /tmp/lfcs_lab03/acl_test.txt
getfacl /tmp/lfcs_lab03/acl_test.txt | grep -E 'user:nobody|mask'
```

### Drill C — `systemd` Exit Code `203/EXEC`
```bash
# Creiamo uno script NON eseguibile e una unit che lo lancia
echo -e '#!/bin/bash\necho "OK"' > /tmp/lfcs_lab03/broken_job.sh
chmod 644 /tmp/lfcs_lab03/broken_job.sh   # Manca +x!

sudo systemd-run --unit=lfcs-broken --wait /tmp/lfcs_lab03/broken_job.sh || true
systemctl status lfcs-broken.service --no-pager || true
# Osserva: status=203/EXEC!

# RISOLUZIONE: aggiungi il bit eseguibile e resetta lo stato failed
chmod +x /tmp/lfcs_lab03/broken_job.sh
sudo systemctl reset-failed lfcs-broken.service 2>/dev/null || true
sudo systemd-run --unit=lfcs-fixed --wait /tmp/lfcs_lab03/broken_job.sh
```

---

## Checklist di Verifica Finale

- [ ] `/tmp/lfcs_lab03/top_errors.txt` riporta `3 203.0.113.45` in prima riga.
- [ ] `/tmp/lfcs_lab03/configs/service.prod.conf` non contiene righe vuote o commenti e ha `APP_ENV=production`.
- [ ] `/tmp/lfcs_lab03/data_backup.tar.xz` include i file con spazi e le relative ACL.
- [ ] `ip netns exec ns-client ping -c 3 10.200.2.2` ottiene `0% packet loss` grazie a `ip_forward=1` + `nftables masquerade`.
- [ ] `lfcs-worker.service` gira in `lfcs-lab03.slice` con `memory.max = 134217728` e punteggio hardening `systemd-analyze security` basso.
- [ ] Tutti e 3 i Troubleshooting Drills sono stati diagnosticati e risolti.

---

## Step 6 — Pulizia Completa (Teardown Sicuro)

```bash
# 1. Rimuovi unit e slice systemd
sudo systemctl disable --now lfcs-worker.service
sudo rm -f /etc/systemd/system/lfcs-worker.service /etc/systemd/system/lfcs-lab03.slice
sudo systemctl daemon-reload

# 2. Elimina i network namespace (rimuove automaticamente veth e regole nft interne!)
sudo ip netns del ns-client
sudo ip netns del ns-router
sudo ip netns del ns-server

# 3. Rimuovi i dataset temporanei
rm -rf /tmp/lfcs_lab03
```
Verifica che non rimanga alcun residuo: `ip netns list`, `ls /tmp/lfcs_lab03 2>&1`.
