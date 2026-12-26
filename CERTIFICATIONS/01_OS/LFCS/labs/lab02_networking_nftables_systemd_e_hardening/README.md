# Lab 02 — Networking, Firewall (`ufw`/`nftables`), Custom `systemd` Service/Timer e Hardening

> **Modalità**: *Learn by Doing* (esegui ogni passo a mano nel terminale, nessun script pre-confezionato)  
> **Durata stimata**: 45–60 minuti  
> **Domini LFCS coperti**: *Operations Deployment (25%)*, *Networking (25%)*, *Users & Groups (10%)*  
> **Attenzione**: se esegui il laboratorio su una VM remota via SSH, consenti **sempre** la porta `22/tcp` prima di attivare qualsiasi regola firewall.

---

## Obiettivo del Laboratorio

Configurare un mini-servizio applicativo in produzione rispettando tutte le best practice richieste all'esame LFCS:
1. Tuning persistente del kernel (`sysctl`).
2. Creazione di un utente di servizio isolato + limiti risorse **PAM**.
3. Creazione di una **unit `systemd` custom**, personalizzazione tramite **drop-in override** e automazione con **`systemd` timer**.
4. Configurazione del firewall con **`ufw`** (e verifica equivalente **`nftables`**).
5. **Hardening SSH** sicuro con validazione `sshd -t` / `sshd -T`.

---

## Step 1 — Parametri Kernel Persistenti (`sysctl`)

Abilitiamo la protezione SYN cookies e impostiamo `vm.swappiness = 15` in modo persistente:

```bash
cat <<'EOF' | sudo tee /etc/sysctl.d/99-lfcs-lab02.conf
net.ipv4.tcp_syncookies = 1
vm.swappiness = 15
net.ipv4.conf.all.rp_filter = 1
EOF

sudo sysctl --system
```

**Verifica**:
```bash
sysctl net.ipv4.tcp_syncookies vm.swappiness net.ipv4.conf.all.rp_filter
```

---

## Step 2 — Utente di Servizio e Limiti Risorse PAM

Creiamo l'utente di sistema `lfcsapp` senza shell interattiva, ma con home directory per i suoi dati, e impostiamo i suoi limiti PAM:

```bash
sudo useradd -r -m -d /opt/lfcsapp -s /usr/sbin/nologin lfcsapp

cat <<'EOF' | sudo tee /etc/security/limits.d/99-lfcsapp.conf
lfcsapp soft nofile 4096
lfcsapp hard nofile 16384
lfcsapp hard nproc  128
EOF
```

**Verifica PAM** (eseguendo una shell temporanea come `lfcsapp`):
```bash
sudo su -s /bin/bash - lfcsapp -c "ulimit -Sn && ulimit -Hn && ulimit -Hu"
```
Output atteso: `4096`, `16384`, `128`.

---

## Step 3 — Custom `systemd` Service + Drop-In Override

Creiamo un micro-server HTTP usando Python (`http.server`) gestito da `systemd` sulla porta `8090`:

```bash
echo "LFCS Lab 02 - Service Running" | sudo tee /opt/lfcsapp/index.html
sudo chown -R lfcsapp:lfcsapp /opt/lfcsapp

cat <<'EOF' | sudo tee /etc/systemd/system/lfcs-http.service
[Unit]
Description=LFCS Lab 02 Custom HTTP Service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=lfcsapp
Group=lfcsapp
WorkingDirectory=/opt/lfcsapp
ExecStart=/usr/bin/python3 -m http.server 8090 --bind 127.0.0.1
Restart=on-failure
RestartSec=3s

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now lfcs-http.service
```

Ora aggiungiamo un **drop-in override** per impostare `LimitNOFILE=16384` e una variabile d'ambiente `APP_MODE=lab` (ricorda: `systemd` ignora `/etc/security/limits.d/`!):

```bash
sudo mkdir -p /etc/systemd/system/lfcs-http.service.d
cat <<'EOF' | sudo tee /etc/systemd/system/lfcs-http.service.d/override.conf
[Service]
Environment="APP_MODE=lab"
LimitNOFILE=16384
EOF

sudo systemctl daemon-reload
sudo systemctl restart lfcs-http.service
```

**Verifiche**:
```bash
systemctl status lfcs-http.service --no-pager
systemctl cat lfcs-http.service
ss -tulpn | grep 8090
curl -s http://127.0.0.1:8090/
```

---

## Step 4 — Automazione con `systemd` Timer

Creiamo un timer che ogni 2 minuti interroga il nostro servizio e registra un timestamp + status HTTP in `/var/log/lfcs-probe.log`:

```bash
cat <<'EOF' | sudo tee /etc/systemd/system/lfcs-probe.service
[Unit]
Description=LFCS HTTP Health Probe

[Service]
Type=oneshot
ExecStart=/bin/sh -c 'echo "$(date -Iseconds) $(curl -s -o /dev/null -w %%{http_code} http://127.0.0.1:8090/)" >> /var/log/lfcs-probe.log'
EOF

cat <<'EOF' | sudo tee /etc/systemd/system/lfcs-probe.timer
[Unit]
Description=Run LFCS HTTP Health Probe every 2 minutes

[Timer]
OnBootSec=1min
OnUnitActiveSec=2min
Unit=lfcs-probe.service

[Install]
WantedBy=timers.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now lfcs-probe.timer
```

**Verifiche**:
```bash
systemctl list-timers lfcs-probe.timer
sudo systemctl start lfcs-probe.service
cat /var/log/lfcs-probe.log
```

---

## Step 5 — Firewall con `ufw` (e Ispezione `nftables`)

Configuriamo `ufw` in sicurezza:
```bash
sudo ufw allow 22/tcp comment 'SSH Admin'
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 127.0.0.1 to any port 8090 proto tcp comment 'Local HTTP Probe'
sudo ufw --force enable
```

**Verifiche**:
```bash
sudo ufw status verbose numbered
# Su Ubuntu moderno UFW traduce le regole nel backend nftables del kernel:
sudo nft list ruleset | head -n 40
```

---

## Step 6 — Hardening SSH con Drop-In Prioritario

Creiamo un drop-in di hardening SSH e testiamo la configurazione **senza** rischiare di tagliarci fuori:

```bash
cat <<'EOF' | sudo tee /etc/ssh/sshd_config.d/01-lfcs-lab02.conf
PermitRootLogin no
MaxAuthTries 3
X11Forwarding no
ClientAliveInterval 300
ClientAliveCountMax 2
EOF

# Validazione obbligatoria PRIMA del reload!
sudo sshd -t
sudo sshd -T | grep -E '^(permitrootlogin|maxauthtries|x11forwarding|clientaliveinterval) '
sudo systemctl reload ssh
```

---

## Step 7 — Pulizia Completa (Teardown)

Quando hai terminato le verifiche, ripulisci tutte le risorse del laboratorio:

```bash
sudo systemctl disable --now lfcs-probe.timer lfcs-http.service
sudo rm -rf /etc/systemd/system/lfcs-http.service /etc/systemd/system/lfcs-http.service.d
sudo rm -f /etc/systemd/system/lfcs-probe.service /etc/systemd/system/lfcs-probe.timer
sudo systemctl daemon-reload

sudo rm -f /etc/sysctl.d/99-lfcs-lab02.conf
sudo sysctl --system
sudo rm -f /etc/security/limits.d/99-lfcsapp.conf
sudo rm -f /etc/ssh/sshd_config.d/01-lfcs-lab02.conf
sudo sshd -t && sudo systemctl reload ssh

sudo rm -f /var/log/lfcs-probe.log
sudo userdel -r lfcsapp
```
