# Capitolo 2 — Operations Deployment, systemd, Virtualizzazione e Container

> **Dominio LFCS**: *Operations Deployment* — **Peso d'esame: 25%**  
> **Obiettivo**: gestire l'intero ciclo di vita del sistema operativo Linux: parametri del kernel a runtime, processo di boot e GRUB2, orchestrazione dei servizi e dei timer con `systemd`, logging centralizzato, package management cross-distro, Git, container (Docker/Podman), macchine virtuali KVM/`virsh` e pianificazione (`cron`/`at`).

---

## 1. Parametri Kernel a Runtime (`sysctl` e `/proc/sys`)

Il kernel Linux espone centinaia di parametri modificabili a caldo tramite lo pseudo-filesystem `/proc/sys/`. Il comando `sysctl` fornisce un'interfaccia coerente che traduce i separatori di directory `/` in punti `.` (es. `/proc/sys/net/ipv4/ip_forward` $\leftrightarrow$ `net.ipv4.ip_forward`).

### Lettura e Modifica Temporanea vs Persistente

```bash
# Leggere un parametro singolo o cercare per pattern
sysctl net.ipv4.ip_forward
sysctl -a | grep swappiness

# Modifica TEMPORANEA (persa al reboot)
sudo sysctl -w vm.swappiness=10
# Equivalente diretto: echo 10 | sudo tee /proc/sys/vm/swappiness
```

Per rendere i parametri **persistenti al riavvio**, si creano file `.conf` in `/etc/sysctl.d/` (preferibile a modificare direttamente `/etc/sysctl.conf`, poiché i drop-in vengono letti in ordine lessicografico, ad es. `99-custom.conf` vince sui default di distribuzione in `/usr/lib/sysctl.d/`):

```ini
# /etc/sysctl.d/99-lfcs-tuning.conf
net.ipv4.ip_forward = 1
vm.swappiness = 10
fs.file-max = 2097152
net.ipv4.icmp_echo_ignore_broadcasts = 1
```

```bash
# Applicare subito tutti i file in /etc/sysctl.d/ e /etc/sysctl.conf senza riavviare
sudo sysctl --system

# Oppure applicare un singolo file specifico
sudo sysctl -p /etc/sysctl.d/99-lfcs-tuning.conf
```

---

## 2. Processo di Boot Linux e Configurazione GRUB2

```mermaid
flowchart LR
    FW["UEFI / BIOS"] --> GRUB["Bootloader GRUB2"]
    GRUB --> KERN["Kernel vmlinuz + initramfs"]
    KERN --> PID1["PID 1: /sbin/init (systemd)"]
    PID1 --> TGT["default.target (multi-user / graphical)"]
```

1. **UEFI/BIOS**: inizializza l'hardware e carica il bootloader dalla EFI System Partition (`/boot/efi/EFI/ubuntu/grubx64.efi`) o dall'MBR.
2. **GRUB2**: legge `/boot/grub/grub.cfg` (file **generato automaticamente**, mai editarlo a mano!), carica in RAM il kernel (`vmlinuz`) e l'`initramfs` (`initrd.img`, filesystem temporaneo con i driver per montare `/` reale, LVM, RAID, LUKS).
3. **Kernel & PID 1**: il kernel monta la root reale in sola lettura, esegue `/sbin/init` (symlink a `/lib/systemd/systemd`), che rimonta `/` in lettura-scrittura e avvia i target.

### Modifica Persistente di GRUB2 (Ubuntu LTS vs RHEL)
I parametri si configurano in `/etc/default/grub`:
```bash
# /etc/default/grub (estratto)
GRUB_DEFAULT=0
GRUB_TIMEOUT_STYLE=menu
GRUB_TIMEOUT=5
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"
GRUB_CMDLINE_LINUX="net.ifnames=0 biosdevname=0"
```
Dopo ogni modifica a `/etc/default/grub`, **rigenerare** `grub.cfg`:
```bash
# Su Ubuntu / Debian
sudo update-grub
# Equivalente cross-distro (BIOS):
sudo grub-mkconfig -o /boot/grub/grub.cfg

# Su RHEL / Rocky / CentOS
sudo grub2-mkconfig -o /boot/grub2/grub.cfg
```

### Recupero di Sistema al Boot
- **Rescue target**: aggiungere `systemd.unit=rescue.target` alla riga `linux` di GRUB (equivale a single-user mode con `/` montata).
- **Emergency target**: `systemd.unit=emergency.target` (solo shell di root, `/` in read-only; rimontare con `mount -o remount,rw /`).
- **Reset password root**: `init=/bin/bash` nella riga `linux` di GRUB $\rightarrow$ `mount -o remount,rw /` $\rightarrow$ `passwd root` $\rightarrow$ `exec /sbin/init`.

---

## 3. Architettura `systemd`: Unit, Drop-In Override, Target, Timer e `journalctl`

`systemd` gestisce risorse di sistema chiamate **unit** (`.service`, `.socket`, `.timer`, `.mount`, `.target`, `.path`).

### Gerarchia di Precedenza dei File Unit
1. `/etc/systemd/system/` — **massima priorità** (unit custom e override dell'amministratore).
2. `/run/systemd/system/` — unit generate a runtime.
3. `/lib/systemd/system/` (o `/usr/lib/systemd/system/`) — unit fornite dai pacchetti (mai modificare direttamente!).

### Comandi Fondamentali `systemctl`
```bash
systemctl status nginx --no-pager      # Stato, PID, memoria e ultime righe di log
systemctl start|stop|restart|reload nginx
systemctl enable --now nginx           # Abilita al boot E avvia immediatamente
systemctl disable --now nginx          # Disabilita al boot E ferma
systemctl mask nginx                   # Symlink a /dev/null: impedisce avvio anche manuale o da dipendenze
systemctl unmask nginx
systemctl list-units --type=service --state=failed
systemctl list-unit-files --type=service
systemctl daemon-reload                # OBBLIGATORIO dopo aver creato o modificato unit a mano!
```

### Creazione di una Custom Service Unit
File `/etc/systemd/system/webapp.service`:
```ini
[Unit]
Description=Custom Python Web Application
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=appuser
Group=appuser
WorkingDirectory=/opt/webapp
Environment="APP_ENV=production"
ExecStart=/usr/bin/python3 /opt/webapp/server.py
Restart=on-failure
RestartSec=5s
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
```
Attivazione:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now webapp.service
```

### Drop-In Overrides (`systemctl edit`)
Per personalizzare un servizio di sistema (es. cambiare `Restart=always` o aggiungere una variabile d'ambiente) senza copiare l'intera unit:
```bash
# Crea automaticamente /etc/systemd/system/nginx.service.d/override.conf ed esegue daemon-reload
sudo systemctl edit nginx.service

# Verifica la configurazione effettiva fusa (unit base + tutti i drop-in)
systemctl cat nginx.service
```
> **Nota**: se in un drop-in vuoi sostituire una direttiva accumulabile come `ExecStart=`, devi prima svuotarla con una riga `ExecStart=` vuota, poi scrivere il nuovo `ExecStart=/nuovo/comando`.

### Target (ex Runlevel)
| Target `systemd` | Ex Runlevel | Descrizione |
| :--- | :---: | :--- |
| `poweroff.target` | `0` | Spegnimento del sistema |
| `rescue.target` | `1` | Modalità single-user con filesystem montati |
| `multi-user.target` | `3` | Multi-utente con rete, senza GUI (standard server) |
| `graphical.target` | `5` | Multi-utente con ambiente grafico |
| `reboot.target` | `6` | Riavvio del sistema |

```bash
systemctl get-default
sudo systemctl set-default multi-user.target
sudo systemctl isolate rescue.target   # Cambia target immediatamente
```

### `systemd` Timers (Alternativa Moderna a `cron`)
Un timer richiede **due file** con lo stesso prefisso: `backup.service` (`Type=oneshot`) e `backup.timer`:

```ini
# /etc/systemd/system/backup.service
[Unit]
Description=Backup giornaliero configurazioni

[Service]
Type=oneshot
ExecStart=/usr/bin/tar -czf /var/backups/etc.tar.gz /etc
```

```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Esegue backup.service ogni giorno alle 02:30

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
```
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now backup.timer
systemctl list-timers --all
systemd-analyze calendar "Mon..Fri 09:00"   # Verifica la sintassi OnCalendar!
```

### Resource Control (`cgroups v2`) e Sandboxing in `systemd`
Su Ubuntu 22.04/24.04 LTS `systemd` gestisce i limiti di CPU, memoria e I/O direttamente tramite **cgroups v2**, senza dipendere da `/etc/security/limits.conf`:
```ini
[Service]
# Limiti risorse cgroups v2
CPUQuota=50%              # Max 50% di 1 core CPU
MemoryHigh=256M           # Soglia di throttling dolce
MemoryMax=512M            # Limite rigido (oltre il quale interviene OOM killer nel cgroup)
TasksMax=128              # Numero massimo di thread/processi

# Sandboxing & Hardening
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/var/lib/webapp
AmbientCapabilities=CAP_NET_BIND_SERVICE   # Permette bind su porta < 1024 senza root
```
Comandi di ispezione e diagnostica `systemd`:
```bash
systemctl set-property webapp.service CPUQuota=50% MemoryMax=512M   # Applica subito + persistente
systemd-cgtop -n 1                         # Utilizzo risorse per cgroup/slice
systemd-analyze blame | head -n 10         # Tempi di avvio per servizio
systemd-analyze verify /etc/systemd/system/webapp.service
systemd-analyze security webapp.service    # Audit di hardening (0.0 = max isolamento)
```

### `journalctl` — Analisi Log di `systemd-journald`
```bash
journalctl -u nginx.service --since "1 hour ago"
journalctl -u ssh -p err..emerg        # Solo priorità da error a emergency
journalctl -b -1                       # Log del boot precedente (richiede storage persistente)
journalctl -f -u webapp.service        # Follow in tempo reale
journalctl --disk-usage
```
**Rendere persistente il journal**: di default su alcune installazioni `/var/log/journal` potrebbe non esistere e i log vivono solo in `/run/log/journal` (RAM). Per renderlo persistente:
```bash
sudo mkdir -p /var/log/journal
sudo sed -i 's/^#Storage=.*/Storage=persistent/' /etc/systemd/journald.conf
sudo systemctl restart systemd-journald
```

---

## 4. Package Management: `apt`/`dpkg` (Ubuntu) vs `dnf`/`rpm` (RHEL)

| Operazione | Ubuntu / Debian (`apt` / `dpkg`) | RHEL / Rocky (`dnf` / `rpm`) |
| :--- | :--- | :--- |
| Aggiornare indice repository | `apt update` | `dnf check-update` / `dnf makecache` |
| Installare un pacchetto | `apt install -y nginx` | `dnf install -y nginx` |
| Rimuovere pacchetto + config | `apt purge -y nginx` | `dnf remove -y nginx` |
| Rimuovere dipendenze orfane | `apt autoremove -y` | `dnf autoremove -y` |
| Cercare pacchetto | `apt search htop` | `dnf search htop` |
| Info dettagliate pacchetto | `apt show nginx` | `dnf info nginx` |
| Installare pacchetto locale | `apt install ./pkg.deb` (o `dpkg -i`) | `dnf install ./pkg.rpm` (o `rpm -ivh`) |
| Elencare file di un pacchetto | `dpkg -L nginx` | `rpm -ql nginx` |
| Quale pacchetto fornisce un file? | `dpkg -S /usr/sbin/sshd` | `rpm -qf /usr/sbin/sshd` (o `dnf provides`) |
| Bloccare versione (hold) | `apt-mark hold nginx` | `dnf versionlock add nginx` |
| Elencare repository attivi | `/etc/apt/sources.list` e `sources.list.d/` | `dnf repolist` (`/etc/yum.repos.d/`) |

---

## 5. Pianificazione (`cron` e `at`) e Logging (`rsyslog` e `logrotate`)

### `cron` — Job Ricorrenti
Formato dei 5 campi temporali:
```text
┌───────────── minuto (0 - 59)
│ ┌───────────── ora (0 - 23)
│ │ ┌───────────── giorno del mese (1 - 31)
│ │ │ ┌───────────── mese (1 - 12)
│ │ │ │ ┌───────────── giorno della settimana (0 - 7, dove 0 e 7 = Domenica)
* * * * *  comando
```
- **Crontab utente**: `crontab -e` (per un altro utente: `sudo crontab -u alice -e`, lista: `crontab -l`). Salvati in `/var/spool/cron/crontabs/`.
- **Crontab di sistema**: `/etc/crontab` e `/etc/cron.d/*` — **ATTENZIONE**: includono un **6° campo `USER`** prima del comando!
  ```cron
  # /etc/cron.d/db_cleanup
  30 3 * * 0 root /usr/local/bin/cleanup.sh >> /var/log/cleanup.log 2>&1
  ```
- **Controllo accessi**: se `/etc/cron.allow` esiste, **solo** gli utenti elencati possono usare `cron`. Altrimenti tutti tranne quelli in `/etc/cron.deny`.

### `at` — Esecuzione Una Tantum
```bash
echo "/usr/local/bin/report.sh" | at 23:00
echo "systemctl restart nginx" | at now + 15 minutes
atq           # Elenca i job in coda
atrm 3        # Rimuove il job 3
```

### `rsyslog` e `logrotate`
- **`rsyslog`** (`/etc/rsyslog.conf`, `/etc/rsyslog.d/*.conf`) instrada i messaggi per `facility.severity` (es. `authpriv.*`, `local0.info`). Test con `logger -p local0.warn "Test LFCS"`.
- **`logrotate`** (`/etc/logrotate.conf`, `/etc/logrotate.d/*`) ruota, comprime ed elimina vecchi log:
```conf
# /etc/logrotate.d/webapp
/var/log/webapp/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0640 appuser adm
    postrotate
        systemctl reload webapp.service > /dev/null 2>&1 || true
    endscript
}
```
Verifica dry-run: `sudo logrotate -d /etc/logrotate.d/webapp` (debug) oppure `sudo logrotate -f /etc/logrotate.d/webapp` (forza rotazione).

---

## 6. Git Essenziale per Sysadmin

```bash
git config --global user.name "SysAdmin"
git config --global user.email "admin@example.com"

git clone https://repo.local/infra.git
git status
git checkout -b fix/nginx-timeout     # Crea e passa a un nuovo branch
git add nginx.conf
git commit -m "Increase proxy_read_timeout to 120s"
git log --oneline -n 5
git diff HEAD~1
git checkout main && git merge fix/nginx-timeout
```

---

## 7. Container (Docker / Podman) e Macchine Virtuali (KVM / `virsh`)

### Gestione Container (Docker e Podman sono CLI-compatibili)
```bash
# Eseguire un container Nginx in background, mappando porta host 8080 -> 80, volume persistente e restart policy
docker run -d --name web-lfcs \
  -p 8080:80 \
  -v /srv/www:/usr/share/nginx/html:ro \
  --restart unless-stopped \
  nginx:alpine

docker ps -a                      # Elenca container attivi e fermi
docker logs -f --tail 50 web-lfcs # Log del container
docker exec -it web-lfcs /bin/sh  # Shell interattiva dentro il container
docker inspect web-lfcs           # Metadati JSON (IP, mount, env)
docker stats --no-stream          # Uso CPU/RAM live
docker build -t myapp:1.0 .       # Costruire immagine da Dockerfile
docker stop web-lfcs && docker rm web-lfcs
```
*Nota su Podman*: è daemonless e supporta container rootless; i comandi (`podman run`, `podman ps`, `podman build`) sono identici a Docker.

### Virtualizzazione KVM / `libvirt` (`virsh`)
```bash
virsh list --all                  # Elenca tutte le VM (attive e spente)
virsh start vm-web01              # Avvia VM
virsh shutdown vm-web01           # Spegnimento pulito (ACPI)
virsh destroy vm-web01            # Spegnimento forzato (stacca la spina)
virsh autostart vm-web01          # Avvio automatico al boot dell'host
virsh dominfo vm-web01            # Risorse (vCPU, RAM, stato)
virsh setvcpus vm-web01 2 --config
virsh setmaxmem vm-web01 2G --config
virsh dumpxml vm-web01 > /tmp/vm-web01.xml
virsh define /tmp/vm-web01.xml    # Registra una VM da definizione XML
```

---

## 8. Trappole d'Esame LFCS (Capitolo 2)

1. **Dimenticare `systemctl daemon-reload`**: dopo aver creato una unit in `/etc/systemd/system/` (o modificata con `vim`), `systemctl start` potrebbe fallire o usare la vecchia definizione finché non lanci `daemon-reload`.
2. **Dimenticare `systemctl enable` (o `--now`)**: `systemctl start` avvia il servizio **solo ora**, non al reboot. Usa sempre `systemctl enable --now <unit>`.
3. **`/etc/cron.d/` senza campo utente**: dimenticare `root` tra i 5 campi temporali e il comando in `/etc/cron.d/miojob` fa fallire silenziosamente il cron job!
4. **Percentuali `%` in crontab**: il carattere `%` in `cron` è interpretato come newline! In un comando `date +%F` dentro crontab va sempre fatto l'escape: `date +\%F`.
5. **`sysctl -w` senza file in `/etc/sysctl.d/`**: modifica solo la RAM e viene perso al reboot. Verifica sempre con `sysctl --system`.
6. **Modificare `/boot/grub/grub.cfg` direttamente**: verrà sovrascritto al prossimo aggiornamento kernel. Edita `/etc/default/grub` e lancia `update-grub`.
