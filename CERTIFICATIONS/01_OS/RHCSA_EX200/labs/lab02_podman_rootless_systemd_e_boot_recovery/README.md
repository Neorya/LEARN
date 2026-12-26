# Lab 02 — Podman Rootless, Systemd User Services, Boot Recovery e Journald Persistente

In questo secondo laboratorio *Learn by Doing* affronterai i task più delicati della parte moderna dell'esame **RHCSA EX200**:
1. Esecuzione di un **container rootless con Podman**, volume persistente SELinux (`:Z`), port mapping non privilegiato e persistenza automatica al reboot tramite **`systemd --user`** (`podman generate systemd` e **Quadlet**) + **`loginctl enable-linger`**.
2. Configurazione di **`systemd-journald` persistente** e creazione di un **systemd timer**.
3. **Simulazione guidata di Boot Recovery (`rd.break`)** per il reset della password di `root` con relabeling SELinux.

> [!NOTE]
> **Prerequisiti**:
> - Una VM RHEL 9 / Rocky 9 / AlmaLinux 9 con accesso `root` e console virtuale (per il Passo 5 di boot recovery).
> - Connettività verso un registry OCI (es. `registry.access.redhat.com` o `docker.io`) oppure un'immagine già presente localmente.

---

## Passo 1 — Preparazione Ambiente e Utente Non Privilegiato

Come **`root`**, installa `container-tools`, crea l'utente `devpod` e apri la porta `8088/tcp` su `firewalld`:

```bash
dnf install -y container-tools
useradd -m devpod
echo "RedHat123!" | passwd --stdin devpod

# Verifica che l'utente abbia un range subuid/subgid allocato automaticamente per rootless Podman
grep devpod /etc/subuid /etc/subgid

# Apri la porta host 8088/tcp su firewalld
firewall-cmd --permanent --add-port=8088/tcp
firewall-cmd --reload
```

---

## Passo 2 — Container Rootless con Volume Persistente `:Z`

> [!IMPORTANT]
> Accedi **SEMPRE** tramite `ssh devpod@localhost` (MAI con `su - devpod`!), così `systemd-logind` inizializza correttamente `XDG_RUNTIME_DIR` e il bus D-Bus utente.

```bash
ssh devpod@localhost
```

Ora, dentro la sessione SSH di **`devpod`**:
```bash
# 1. Verifica che la sessione systemd --user risponda senza errori
systemctl --user status --no-pager | head -n 5

# 2. Crea una directory dedicata per i dati persistenti del container
mkdir -p ~/webdata
echo "<h2>Container Rootless Podman Persistente - Lab 02</h2>" > ~/webdata/index.html

# 3. Scarica un'immagine HTTP rootless-friendly (es. ubi9/httpd-24 o nginxinc/nginx-unprivileged)
podman pull registry.access.redhat.com/ubi9/httpd-24:latest

# 4. Avvia il container mappando porta 8088 host -> 8080 container e volume con flag :Z
podman run -d \
    --name labweb \
    -p 8088:8080 \
    -v /home/devpod/webdata:/var/www/html:Z \
    registry.access.redhat.com/ubi9/httpd-24:latest

# 5. Verifica il contesto SELinux applicato automaticamente da :Z e testa il sito
ls -Zd ~/webdata
# Atteso: container_file_t con categoria MCS (es. s0:c123,c456)
podman ps
curl http://localhost:8088/
```

---

## Passo 3 — Persistenza al Reboot con `systemd --user` e `loginctl enable-linger`

Scegli **uno** dei due metodi seguenti (entrambi validi su RHEL 9; il Metodo A è il classico richiesto quando il nome unit è `container-<nome>.service`, il Metodo B è il nuovo standard Quadlet).

### Metodo A — `podman generate systemd`
```bash
# 1. Crea directory unit utente e genera il file unit con --new
mkdir -p ~/.config/systemd/user
cd ~/.config/systemd/user
podman generate systemd --name labweb --files --new

# 2. Ispeziona il file generato
cat ~/.config/systemd/user/container-labweb.service

# 3. Ferma e rimuovi il container avviato manualmente
podman stop labweb
podman rm labweb

# 4. Ricarica systemd utente, abilita e avvia il servizio
systemctl --user daemon-reload
systemctl --user enable --now container-labweb.service
systemctl --user status container-labweb.service
```

### Metodo B (Alternativa Moderna RHEL 9.2+) — Quadlet (`.container`)
*(Se vuoi provare Quadlet al posto del Metodo A, ferma/rimuovi prima `labweb` e `container-labweb.service`)*:
```bash
mkdir -p ~/.config/containers/systemd
cat <<'EOF' > ~/.config/containers/systemd/labweb.container
[Unit]
Description=Lab 02 Rootless Web Container (Quadlet)
After=network-online.target

[Container]
Image=registry.access.redhat.com/ubi9/httpd-24:latest
ContainerName=labweb
PublishPort=8088:8080
Volume=/home/devpod/webdata:/var/www/html:Z

[Service]
Restart=always

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user start labweb.service
systemctl --user status labweb.service
```

### Passo Obbligatorio per Entrambi i Metodi: `loginctl enable-linger`
```bash
loginctl enable-linger devpod
loginctl show-user devpod -p Linger
# Output atteso: Linger=yes
```
Esci dalla sessione SSH di `devpod` (`exit`).

---

## Passo 4 — `journald` Persistente e Systemd Timer (come `root`)

### 4.1 Rendi `journald` Persistente
```bash
mkdir -p /etc/systemd/journald.conf.d /var/log/journal
cat <<'EOF' > /etc/systemd/journald.conf.d/persistent.conf
[Journal]
Storage=persistent
EOF

systemd-tmpfiles --create --prefix /var/log/journal
systemctl restart systemd-journald
ls -ld /var/log/journal
```

### 4.2 Crea un Systemd Timer che registra un heartbeat ogni 2 minuti
```bash
cat <<'EOF' > /etc/systemd/system/lab-heartbeat.service
[Unit]
Description=Lab 02 Heartbeat Logger

[Service]
Type=oneshot
ExecStart=/usr/bin/logger -t lab-heartbeat "Sistema operativo e sano"
EOF

cat <<'EOF' > /etc/systemd/system/lab-heartbeat.timer
[Unit]
Description=Esegue lab-heartbeat ogni 2 minuti

[Timer]
OnBootSec=1min
OnUnitActiveSec=2min
Unit=lab-heartbeat.service

[Install]
WantedBy=timers.target
EOF

systemctl daemon-reload
systemctl enable --now lab-heartbeat.timer
systemctl list-timers --all | grep lab-heartbeat
```
Attendi 1–2 minuti e verifica nei log:
```bash
journalctl -t lab-heartbeat
```

---

## Passo 5 — Simulazione Guidata di Boot Recovery (`rd.break`)

> [!WARNING]
> Esegui questo passo **solo su una VM di laboratorio** di cui controlli la console (KVM/VirtualBox/VMware), MAI su un server remoto di produzione.

1. Riavvia la VM:
   ```bash
   systemctl reboot
   ```
2. Alla schermata del menu **GRUB2**, premi un tasto freccia per fermare il countdown, seleziona la prima voce RHEL 9 e premi **`e`**.
3. Spostati sulla riga che inizia con `linux`, vai alla fine (`End` / `Ctrl+e`) e aggiungi:
   ```text
   rd.break
   ```
4. Premi **`Ctrl+x`** per avviare nella shell di emergenza `switch_root:/#`.
5. Esegui la procedura completa:
   ```bash
   mount -o remount,rw /sysroot
   chroot /sysroot
   passwd root
   # Inserisci la nuova password due volte
   touch /.autorelabel
   exit
   exit
   ```
6. Attendi il completamento del relabeling SELinux e il riavvio finale.

---

## Verifica Finale Post-Reboot
Dopo il riavvio, accedi come **`root`** con la nuova password e verifica **senza fare login come `devpod`**:
- [ ] `getenforce` restituisce `Enforcing`.
- [ ] `curl http://localhost:8088/` risponde subito `<h2>Container Rootless Podman Persistente - Lab 02</h2>` (dimostrando che il container rootless di `devpod` è partito automaticamente al boot grazie a `enable-linger`!).
- [ ] `journalctl --list-boots` mostra almeno 2 boot (`-1` e `0`).
- [ ] `systemctl is-active lab-heartbeat.timer` restituisce `active`.
