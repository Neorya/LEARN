# 02 — LPIC-1 (102-500): Shell, Scripting, SQL, Servizi di Sistema, Rete e Sicurezza

Questo capitolo copre integralmente i **Topic 105, 106, 107, 108, 109 e 110** dell'esame **LPIC-1 102-500**, con particolare attenzione agli script Bash, SQL base, gestione utenti/scheduling, servizi essenziali (`chrony`, `rsyslog`/`journald`, MTA, CUPS), subnetting IPv4/IPv6 e sicurezza host/crittografia.

---

## 1. Ambiente Shell, Bash Scripting e SQL (Topic 105)

### 1.1 File di Avvio della Shell Bash (Login vs Non-Login)

Capire **esattamente** quali file vengono caricati all'avvio di una shell è una delle domande più frequenti dell'esame 102-500:

```mermaid
flowchart LR
    A["Avvio Bash"] --> B{"Login Shell? (es. SSH, tty, bash -l)"}
    B -->|Si| C["1. /etc/profile"]
    C --> D["2. Primo trovato tra: ~/.bash_profile -> ~/.bash_login -> ~/.profile"]
    D --> E["(Spesso richiama ~/.bashrc)"]
    E --> F["Alla chiusura: ~/.bash_logout"]
    B -->|No: Non-Login Interattiva (terminale GUI)| G["1. /etc/bash.bashrc (Debian) o /etc/bashrc (RHEL)"]
    G --> H["2. ~/.bashrc"]
```

- **`/etc/skel/`**: directory modello i cui file (`.bashrc`, `.profile`, `.bash_logout`) vengono copiati nella home di ogni nuovo utente creato con `useradd -m`.
- **`source file`** (o **`. file`**): esegue i comandi di un file nel contesto della **shell corrente** (a differenza di `./file` che apre una subshell), rendendo subito effettive variabili e alias.
- **Alias e Funzioni**: `alias ll='ls -laF'`, `unalias ll`. Le funzioni accettano parametri posizionali (`$1`, `$2`, `$@`), gli alias no.

### 1.2 Bash Scripting Completo (Topic 105.2)

- **Shebang**: `#!/bin/bash` (o `#!/usr/bin/env bash`) nella prima riga; lo script deve avere il bit `x` (`chmod +x script.sh`).
- **Parametri Speciali**:
  - `$0`: nome dello script.
  - `$1`..`$9`, `${10}`: argomenti posizionali.
  - `$#`: numero totale di argomenti.
  - `$@` (preferito tra doppi apici `"$@"`, preserva gli spazi di ciascun argomento) vs `$*` (unisce in una singola stringa).
  - `$?`: **exit status** dell'ultimo comando (`0` = successo, `1–255` = errore).
  - `$$`: PID della shell corrente; `$!`: PID dell'ultimo processo avviato in background.
- **Test e Condizioni (`test` / `[ ... ]` / `[[ ... ]]`)**:
  - File: `-e` (esiste), `-f` (file regolare), `-d` (directory), `-r`/`-w`/`-x` (permessi), `-s` (dimensione > 0), `-L` (symlink).
  - Stringhe: `=`, `!=`, `-z` (vuota), `-n` (non vuota).
  - Numeri interi: `-eq`, `-ne`, `-lt`, `-le`, `-gt`, `-ge`.
  - Liste condizionali: `cmd1 && cmd2` (esegue `cmd2` solo se `cmd1` ritorna 0), `cmd1 || cmd2` (esegue `cmd2` solo se `cmd1` fallisce).

```bash
#!/bin/bash
set -euo pipefail

BACKUP_DIR="${1:-/var/backups}"

if [ ! -d "$BACKUP_DIR" ]; then
    echo "Directory $BACKUP_DIR non trovata." >&2
    exit 1
fi

for f in "$BACKUP_DIR"/*.conf; do
    [ -e "$f" ] || continue
    case "$f" in
        *.bak.conf) echo "Salto backup: $f" ;;
        *)          echo "Elaboro: $f" ;;
    esac
done

count=0
while read -r line; do
    count=$((count + 1))
done < /etc/hosts
echo "Righe in /etc/hosts: $count"
```

### 1.3 Fondamenti di SQL (Topic 105.3)

LPI verifica la conoscenza dei comandi SQL standard (ANSI SQL, compatibile con MariaDB/MySQL, PostgreSQL, SQLite):

| Categoria | Comandi e Clausole Chiave |
| :--- | :--- |
| **Interrogazione (DQL)** | `SELECT`, `DISTINCT`, `FROM`, `WHERE`, `AND`/`OR`, `LIKE`, `ORDER BY ... ASC/DESC`, `GROUP BY`, `HAVING`, `LIMIT` |
| **Join** | `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN` su chiave (`ON a.id = b.user_id`) |
| **Manipolazione (DML)** | `INSERT INTO tabella (col1, col2) VALUES (v1, v2);`, `UPDATE tabella SET col1=v1 WHERE id=5;`, `DELETE FROM tabella WHERE id=5;` |
| **Aggregazione** | `COUNT(*)`, `SUM()`, `AVG()`, `MIN()`, `MAX()` |

```sql
-- Esempio classico d'esame: conteggio ordini per dipartimento filtrando il gruppo
SELECT d.nome, COUNT(o.id) AS totale_ordini
FROM dipartimenti d
INNER JOIN ordini o ON d.id = o.dip_id
WHERE o.stato = 'COMPLETATO'
GROUP BY d.nome
HAVING COUNT(o.id) > 5
ORDER BY totale_ordini DESC;
```

> **Regola chiave:** `WHERE` filtra le **righe prima** del raggruppamento; `HAVING` filtra i **gruppi dopo** `GROUP BY`.

---

## 2. Interfacce Grafiche e Accessibilità (Topic 106)

- **Architettura X11**: modello client-server **invertito** rispetto all'intuizione comune: l'**X Server** (`Xorg`) gira sulla macchina locale che possiede monitor, tastiera e mouse; gli **X Client** sono le applicazioni grafiche (anche remote via `ssh -X`).
  - Variabile **`DISPLAY`**: formato `hostname:displaynumber.screennumber` (es. `:0.0` per locale).
  - Configurazione Xorg: `/etc/X11/xorg.conf` e frammenti modulari in `/etc/X11/xorg.conf.d/*.conf`.
  - Utility: `xdpyinfo` (info display), `xwininfo` (info finestra), `xrandr` (risoluzioni e multi-monitor), `xhost +` (controllo accessi legacy).
- **Wayland**: protocollo moderno che sostituisce X11 eliminando il server centrale intermedio; il **compositor** gestisce direttamente input e rendering con maggiore isolamento di sicurezza. Le app X11 legacy girano tramite **XWayland**.
- **Display Manager**: gestisce il login grafico (`GDM` per GNOME, `SDDM` per KDE Plasma, `LightDM`).
- **Accessibilità (Topic 106.3)**:
  - Screen reader: **Orca** (GNOME), **Emacspeak**, **BrlTTY** (display Braille).
  - Tastiera: *Sticky Keys* (pressione sequenziale di Ctrl/Alt/Shift), *Slow Keys*, *Bounce Keys*, tastiera su schermo (`Onboard`).
  - Protocolli remoti: **VNC** (RFB, porta 5900+), **RDP** (`xrdp`, porta 3389), **SPICE** (KVM).

---

## 3. Compiti Amministrativi: Utenti, Scheduling e Localizzazione (Topic 107)

### 3.1 Gestione Utenti, Gruppi e File di Sistema (Topic 107.1 — Peso 5!)

#### I 4 file fondamentali degli account
1. **`/etc/passwd`** (leggibile da tutti, `644`): 7 campi separati da `:`:
   `username:x:UID:GID:GECOS(commento):home_dir:login_shell`
   - UID `0` = `root`; `1–999` = account di sistema (distro moderne, `1–499` legacy); `>= 1000` = utenti normali (`/etc/login.defs`).
   - Shell `/sbin/nologin` o `/bin/false` impedisce il login interattivo.
2. **`/etc/shadow`** (protetto, `640` o `600`, `root:shadow`): 9 campi:
   `username:hash_password:lastchg:min:max:warn:inactive:expire:reserved`
   - Prefissi hash: `$1$` (MD5), `$5$` (SHA-256), **`$6$` (SHA-512)**, **`$y$` (yescrypt)**.
   - Account bloccato: `!` o `*` all'inizio del campo password.
3. **`/etc/group`**: `groupname:x:GID:user1,user2` (elenca i membri dei gruppi **supplementari**).
4. **`/etc/gshadow`**: password criptate e amministratori dei gruppi.

#### Comandi essenziali
```bash
# Creare utente con home (-m), shell (-s) e gruppi supplementari (-G)
useradd -m -s /bin/bash -G sudo,docker mario

# Aggiungere un utente a un gruppo supplementare SENZA rimuovere gli altri (-aG!)
usermod -aG wheel mario

# Bloccare / sbloccare un account
usermod -L mario   # oppure passwd -l mario
usermod -U mario   # oppure passwd -u mario

# Gestione scadenza password (chage)
chage -l mario                     # Visualizza policy corrente
chage -M 90 -W 7 -I 14 mario       # Max 90 gg, avviso 7 gg prima, inattivo dopo 14 gg
chage -d 0 mario                   # Forza cambio password al prossimo login

# Eliminare utente e relativa home/mail spool
userdel -r mario

# Gestione gruppi
groupadd devops
groupmod -n platform devops
gpasswd -a mario platform
```

### 3.2 Automazione Task: `cron`, `anacron`, `at` e `systemd.timer` (Topic 107.2)

#### `cron`
Formato di una riga crontab (5 campi temporali + comando; nei file di sistema `/etc/crontab` e `/etc/cron.d/*` c'è un **6º campo `utente`** prima del comando!):

```text
# min(0-59)  ora(0-23)  giorno_mese(1-31)  mese(1-12)  giorno_sett(0-7, 0 e 7=Dom)  comando
  30         2          *                  *           1-5                           /usr/local/bin/backup.sh
  */15       *          *                  *           *                             /usr/local/bin/check.sh
```

- Comandi utente: `crontab -e` (modifica), `crontab -l` (elenca), `crontab -r` (elimina), `crontab -u mario -l` (root ispeziona mario). Le crontab utente sono salvate in `/var/spool/cron/crontabs/` (Debian) o `/var/spool/cron/` (RHEL).
- Directory di sistema: `/etc/cron.hourly/`, `/etc/cron.daily/`, `/etc/cron.weekly/`, `/etc/cron.monthly/`, `/etc/cron.d/`.
- **Controllo accessi (`/etc/cron.allow` e `/etc/cron.deny`)**:
  - Se esiste **`/etc/cron.allow`**, solo gli utenti elencati lì possono usare cron (`/etc/cron.deny` viene ignorato).
  - Se `/etc/cron.allow` non esiste ma esiste `/etc/cron.deny`, tutti tranne quelli elencati possono usarlo.
  - Se non esiste nessuno dei due, di default solo `root` (o tutti a seconda della distro).
- **`anacron`**: esegue job periodici mancati se la macchina era spenta (`/etc/anacrontab`: `period_days delay_min job-id command`).
- **`at`**: esecuzione **una tantum** (`at 14:30 tomorrow`, `atq` elenca la coda, `atrm 3` rimuove; controllo accessi con `/etc/at.allow` e `/etc/at.deny`).

#### `systemd.timer`
Alternativa moderna a `cron` che attiva una corrispondente unit `.service`:
```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Backup giornaliero

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
```
- `systemctl list-timers --all`: elenca tutti i timer attivi e la prossima esecuzione.

### 3.3 Localizzazione e Internazionalizzazione (Topic 107.3)

- **Timezone**: configurato tramite symlink **`/etc/localtime`** → `/usr/share/zoneinfo/Europe/Rome`, oppure tramite `timedatectl set-timezone Europe/Rome`, o per singolo processo con variabile `TZ="UTC" date`. Su Debian esiste anche `/etc/timezone`.
- **Variabili `LC_*` e `LANG`** (ordine di precedenza decrescente):
  1. **`LC_ALL`**: sovrascrive **tutte** le altre variabili `LC_*` e `LANG`.
  2. Variabili specifiche: `LC_CTYPE`, `LC_NUMERIC`, `LC_TIME`, `LC_COLLATE` (ordinamento), `LC_MONETARY`, `LC_MESSAGES`.
  3. **`LANG`**: fallback predefinito se la specifica `LC_*` non è impostata.
- `LC_ALL=C` (o `POSIX`): forza output standard ASCII/inglese non localizzato (fondamentale negli script!).
- **Conversione codifiche caratteri (`iconv`)**:
  ```bash
  iconv -f ISO-8859-1 -t UTF-8 input.txt -o output_utf8.txt
  ```

---

## 4. Servizi Essenziali di Sistema (Topic 108)

### 4.1 Sincronizzazione dell'Ora (`NTP`, `chrony`, `systemd-timesyncd`)
- **Hardware Clock (RTC)** vs **System Clock (Kernel)**:
  - `hwclock --show`, `hwclock --systohc` (copia ora di sistema su RTC), `hwclock --hctosys`.
  - Best practice Linux: tenere l'RTC in **UTC**.
- **NTP (porta UDP 123)**:
  - `ntpd`: `/etc/ntp.conf` (`server`, `pool`, `driftfile`), verifica con **`ntpq -p`** (`*` indica il peer sincronizzato).
  - `chronyd` (moderno, veloce anche su connessioni intermittenti): `/etc/chrony/chrony.conf` o `/etc/chrony.conf`, verifica con **`chronyc tracking`** e **`chronyc sources -v`**.
  - `systemd-timesyncd`: client SNTP leggero (`/etc/systemd/timesyncd.conf`), verifica con `timedatectl status`.

### 4.2 System Logging (`rsyslog`, `logrotate`, `systemd-journald`)
- **Syslog** usa coppie **`facility.severity`**:
  - *Facilities*: `auth`, `authpriv`, `cron`, `daemon`, `kern`, `mail`, `syslog`, `user`, `local0`–`local7`.
  - *Severities* (dalla più grave 0 alla meno grave 7): `emerg` (0), `alert` (1), `crit` (2), `err` (3), `warning` (4), `notice` (5), `info` (6), `debug` (7).
  - Configurazione `/etc/rsyslog.conf` e `/etc/rsyslog.d/*.conf`:
    ```text
    authpriv.*                  /var/log/secure
    mail.err                    /var/log/mail.err
    *.info;mail.none;authpriv.none  /var/log/messages
    *.*                         @@192.168.1.10:514   # @@ = TCP, @ = UDP
    ```
  - `logger -p local0.err "Messaggio di test"`: invia un log manuale a syslog.
- **`logrotate`**: `/etc/logrotate.conf` e `/etc/logrotate.d/*` (direttive: `daily`/`weekly`, `rotate 4`, `compress`, `delaycompress`, `missingok`, `notifempty`, `create 640 root adm`, `postrotate ... endscript`).
- **`systemd-journald`**: log binari indicizzati configurati in **`/etc/systemd/journald.conf`** (`Storage=persistent` salva in `/var/log/journal/`; `volatile` salva in `/run/log/journal/`).
  ```bash
  journalctl -u nginx.service -p err --since "2 hours ago"
  journalctl -f                      # Follow in tempo reale
  journalctl --disk-usage            # Spazio occupato
  journalctl --vacuum-size=200M      # Pulisce vecchi log fino a 200 MB
  ```

### 4.3 Mail Transfer Agent (MTA) Base e Stampa CUPS
- **MTA principali**: Postfix (default moderno), Exim, Sendmail.
- Comandi compatibili su tutti gli MTA:
  - `/etc/aliases`: mappa alias locali (es. `root: admin@esempio.it`); dopo ogni modifica **eseguire obbligatoriamente `newaliases`**!
  - `~/.forward`: inoltro personale per singolo utente.
  - **`mailq`** (o `postqueue -p`): mostra la coda delle email in attesa di consegna.
  - `mail` / `mailx`: invio e lettura email da CLI.
- **CUPS** (*Common Unix Printing System*, porta **TCP 631**, interfaccia web `http://localhost:631`):
  - Configurazione: `/etc/cups/cupsd.conf` e `/etc/cups/printers.conf`.
  - Comandi stile System V: `lp -d stampante file.pdf`, `lpstat -p`, `cancel job_id`.
  - Comandi stile BSD: `lpr -P stampante file.pdf`, `lpq`, `lprm job_id`.
  - Abilitazione/disabilitazione: `cupsenable`, `cupsdisable`, `cupsaccept`, `cupsreject`.

---

## 5. Fondamenti di Rete TCP/IP (Topic 109 — Peso 14!)

### 5.1 Indirizzamento IPv4, CIDR e Subnetting
- **Classi RFC 1918 (indirizzi privati non instradabili su Internet)**:
  - `10.0.0.0/8` (`10.0.0.0 – 10.255.255.255`)
  - `172.16.0.0/12` (`172.16.0.0 – 172.31.255.255`)
  - `192.168.0.0/16` (`192.168.0.0 – 192.168.255.255`)
- **Formula host utilizzabili**: $2^{(32 - \text{prefisso})} - 2$ (meno indirizzo di rete e broadcast).
  - `/24` (`255.255.255.0`): 254 host.
  - `/25` (`255.255.255.128`): 126 host (blocchi da 128).
  - `/26` (`255.255.255.192`): 62 host (blocchi da 64).
  - `/27` (`255.255.255.224`): 30 host (blocchi da 32).
  - `/28` (`255.255.255.240`): 14 host (blocchi da 16).
  - `/30` (`255.255.255.252`): 2 host (link punto-punto).
- **IPv6 (128 bit, 8 gruppi da 4 cifre esadecimali)**:
  - Regole di compressione: rimuovere gli zeri iniziali di ogni gruppo; `::` sostituisce **una sola volta** una sequenza di gruppi tutti a `0`.
  - `::1/128` = loopback; `fe80::/10` = link-local (obbligatorio su ogni interfaccia IPv6); `fc00::/7` (`fd00::/8`) = Unique Local Address (ULA, equivalente IPv6 di RFC 1918); `2000::/3` = Global Unicast; `ff00::/8` = Multicast (in IPv6 non esiste il broadcast!).

### 5.2 Porte Well-Known da Conoscere a Memoria (`/etc/services`)
| Porta | Protocollo | Servizio | Porta | Protocollo | Servizio |
| :---: | :---: | :--- | :---: | :---: | :--- |
| **20/21** | TCP | FTP (data/control) | **123** | UDP | NTP |
| **22** | TCP | SSH / SCP / SFTP | **143 / 993** | TCP | IMAP / IMAPS |
| **23** | TCP | Telnet | **161 / 162** | UDP | SNMP / SNMP Trap |
| **25** | TCP | SMTP | **389 / 636** | TCP | LDAP / LDAPS |
| **53** | UDP/TCP | DNS (query / zone transfer) | **443** | TCP | HTTPS |
| **67/68** | UDP | DHCP (server/client) | **445** | TCP | SMB / CIFS |
| **80** | TCP | HTTP | **514** | UDP/TCP | Syslog |
| **110 / 995** | TCP | POP3 / POP3S | **631** | TCP/UDP | CUPS (IPP) |

### 5.3 Configurazione di Rete, Troubleshooting e DNS Client
- **iproute2 (moderno, sostituisce `ifconfig`/`route`/`netstat`)**:
  ```bash
  ip addr show                         # o: ip a
  ip addr add 192.168.10.20/24 dev eth0
  ip link set eth0 up
  ip route show                        # o: ip r
  ip route add default via 192.168.10.1
  ss -tulnp                            # Socket TCP/UDP in ascolto, numerici, con PID/processo
  ```
- **NetworkManager**: `nmcli device status`, `nmcli con show`, `nmcli con mod eth0 ipv4.addresses 192.168.1.50/24`. Su Ubuntu moderno si usa **Netplan** (`/etc/netplan/*.yaml`, applicato con `netplan apply`). Su systemd puro: **`systemd-networkd`** (`/etc/systemd/network/*.network`).
- **Risoluzione nomi client**:
  - `/etc/hosts`: mappatura statica `IP hostname alias`.
  - **`/etc/nsswitch.conf`**: definisce l'ordine di risoluzione (es. `hosts: files dns`).
  - **`/etc/resolv.conf`**: `nameserver 8.8.8.8`, `search corp.local`.
  - Tool diagnostici: `ping` / `ping6`, `traceroute` / `tracepath`, `mtr`, `dig`, `host`, `getent hosts esempio.it` (rispetta `nsswitch.conf`, a differenza di `dig` che interroga solo il DNS!), `nc` (`netcat`).

---

## 6. Sicurezza Host, SSH e GPG (Topic 110)

### 6.1 Audit e Hardening Locale (Topic 110.1 & 110.2)
- Trovare tutti i file SUID/SGID sul sistema (vettori di privilege escalation):
  ```bash
  find / -type f \( -perm -4000 -o -perm -2000 \) 2>/dev/null
  ```
- **Limiti risorse utente (`/etc/security/limits.conf`)**: gestiti da `pam_limits.so` (es. `@developers hard nproc 200`, `* soft nofile 4096`). Verifica in shell con `ulimit -a`.
- **`sudo` e `/etc/sudoers`**: modificare **SEMPRE** con **`visudo`** (controlla la sintassi prima di salvare!). Sintassi: `utente HOST=(RUNAS_USER:RUNAS_GROUP) COMMANDS`.
- **`/etc/nologin`**: se questo file esiste, impedisce il login a tutti gli utenti **tranne `root`** e ne mostra il contenuto come messaggio.
- **TCP Wrappers** (servizi linkati a `libwrap`):
  - Ordine di valutazione: prima **`/etc/hosts.allow`** (se matcha → consenti e fermati), poi **`/etc/hosts.deny`** (se matcha → nega), altrimenti consenti di default.
  - Esempio `/etc/hosts.allow`: `sshd: 192.168.1.0/24, 10.0.0.5`
  - Esempio `/etc/hosts.deny`: `ALL: ALL`
- **Super-server**: `inetd` (`/etc/inetd.conf`), `xinetd` (`/etc/xinetd.conf` e `/etc/xinetd.d/`), e il sostituto moderno **`systemd.socket`** (socket activation).

### 6.2 OpenSSH (Topic 110.3)
- Configurazione server: **`/etc/ssh/sshd_config`** (client: `/etc/ssh/ssh_config` e `~/.ssh/config`).
- Direttive di hardening critiche in `/etc/ssh/sshd_config`:
  ```text
  Port 22
  PermitRootLogin no
  PasswordAuthentication no
  PubkeyAuthentication yes
  AllowUsers admin deploy
  X11Forwarding no
  ```
- **Autenticazione a chiave pubblica**:
  ```bash
  ssh-keygen -t ed25519 -C "admin@workstation"
  ssh-copy-id -i ~/.ssh/id_ed25519.pub admin@192.168.1.50
  # Permessi OBBLIGATORI (altrimenti sshd rifiuta la chiave!):
  # ~/.ssh -> 700, ~/.ssh/authorized_keys -> 600, chiave privata -> 600
  ```
- **`ssh-agent`** e **`ssh-add`**: mantengono in memoria la chiave privata decifrata per evitare di reinserire la passphrase (`eval $(ssh-agent -s) && ssh-add ~/.ssh/id_ed25519`).
- **Port Forwarding (Tunneling SSH)**:
  - *Local forwarding* (`-L`): `ssh -L 8080:127.0.0.1:80 user@server` (espone la porta 80 del server sulla porta locale 8080).
  - *Remote forwarding* (`-R`): `ssh -R 9000:127.0.0.1:3000 user@server` (espone la porta locale 3000 sulla porta 9000 del server remoto).
  - *Dynamic SOCKS proxy* (`-D`): `ssh -D 1080 user@server`.

### 6.3 Crittografia con GnuPG (`gpg`)
- Crittografia asimmetrica (cifri con la **chiave pubblica** del destinatario; il destinatario decifra con la propria **chiave privata**; firmi con la tua **chiave privata**).
```bash
gpg --full-generate-key                        # Genera coppia di chiavi
gpg --list-keys                                # Elenca chiavi pubbliche nel keyring (~/.gnupg/)
gpg --armor --export alice@esempio.it > pub.asc
gpg --import bob_pub.asc
gpg --encrypt --recipient bob@esempio.it doc.txt       # Crea doc.txt.gpg
gpg --decrypt doc.txt.gpg > doc.txt
gpg --clearsign messaggio.txt                  # Firma leggibile inline
gpg --detach-sign --armor file.tar.gz          # Firma separata (.asc)
gpg --verify file.tar.gz.asc file.tar.gz
```

---

## 7. Trappole d'Esame LPI (102-500)

1. **`usermod -G` senza `-a`**: eseguire `usermod -G docker mario` **rimuove** `mario` da tutti gli altri gruppi supplementari! Usare sempre **`usermod -aG`**.
2. **`/etc/cron.allow` vs `/etc/cron.deny`**: se `/etc/cron.allow` esiste (anche vuoto!), `/etc/cron.deny` viene completamente ignorato.
3. **`/etc/hosts.allow` ha precedenza su `/etc/hosts.deny`**: la prima regola che fa match vince; `ALL: ALL` in `hosts.deny` non blocca ciò che è stato autorizzato in `hosts.allow`.
4. **`newaliases` dimenticato**: modificare `/etc/aliases` non ha effetto finché non si ricostruisce il database `/etc/aliases.db` con `newaliases`.
5. **Permessi di `~/.ssh` e `authorized_keys`**: se `~/.ssh` è `755` o `authorized_keys` è `644` (scrivibile/leggibile dal gruppo o altri in `StrictModes yes`), `sshd` rifiuta silenziosamente il login a chiave.
6. **`dig` vs `/etc/hosts`**: `dig` e `nslookup` interrogano **solo** i server DNS in `/etc/resolv.conf` e ignorano `/etc/hosts`. Per testare la risoluzione completa secondo `/etc/nsswitch.conf` si usa `getent hosts`.
7. **`WHERE` vs `HAVING` in SQL**: non si possono usare funzioni di aggregazione (`COUNT`, `SUM`, `AVG`) nella clausola `WHERE`; vanno messe in `HAVING`.
8. **`LC_ALL` sovrascrive tutto**: se `LANG=it_IT.UTF-8` ma `LC_ALL=C`, vince `C` su tutte le categorie.
