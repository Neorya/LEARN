# Dominio 2.0 — Security (21% dell'Esame XK0-005)

Il Dominio 2.0 copre il **21%** dell'esame CompTIA Linux+ XK0-005. Valuta la capacità di applicare il principio del minimo privilegio, irrobustire i servizi di rete (SSH, TLS/PKI, PAM), configurare l'identità locale e centralizzata, governare il traffico di rete tramite firewall multi-distribuzione, gestire il Mandatory Access Control (**SELinux** e **AppArmor**), e proteggere dati a riposo e in transito (LUKS, GPG, ACL, `chattr`).

---

## 2.1 Best Practice di Sicurezza: PKI/TLS, PAM, SSH Hardening, `auditd`, AIDE e Chroot

### Public Key Infrastructure (PKI) e Certificati X.509 / TLS
Un certificato X.509 lega una chiave pubblica a un'identità (CN/SAN), firmata digitalmente da una Certificate Authority (CA).
- **Workflow OpenSSL (chiave privata -> CSR -> certificato)**:
  ```bash
  # 1. Generare chiave privata RSA 4096 bit (o ECDSA P-256)
  openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:4096 -out server.key
  chmod 600 server.key
  # 2. Creare Certificate Signing Request (CSR)
  openssl req -new -key server.key -out server.csr -subj "/CN=web01.corp.local/O=Corp"
  # 3. Creare certificato self-signed valido 365 giorni (per test/lab)
  openssl req -x509 -newkey rsa:4096 -nodes -keyout server.key -out server.crt -days 365
  # 4. Ispezionare un certificato locale o remoto
  openssl x509 -in server.crt -noout -text
  openssl s_client -connect web01.corp.local:443 -servername web01.corp.local
  ```
- **Trust Store di sistema**:
  - RHEL/Rocky: copiare la CA in `/etc/pki/ca-trust/source/anchors/` ed eseguire `update-ca-trust extract`.
  - Debian/Ubuntu: copiare la CA (`.crt`) in `/usr/local/share/ca-certificates/` ed eseguire `update-ca-certificates`.

### Pluggable Authentication Modules (PAM) e MFA
PAM (`/etc/pam.d/<servizio>`) disaccoppia i programmi (es. `sshd`, `login`, `sudo`) dai meccanismi di autenticazione.
Ogni riga ha 4 campi: `<module-type> <control-flag> <module-path> [arguments]`.
- **Tipi di modulo (`module-type`)**:
  1. `auth`: verifica identità (password, TOTP/MFA `pam_google_authenticator.so`, smartcard).
  2. `account`: verifica validità account (scadenza password, fascia oraria `pam_time.so`, restrizioni host `pam_access.so`).
  3. `password`: aggiornamento credenziali e complessità (`pam_pwquality.so`, `pam_unix.so`).
  4. `session`: setup/teardown della sessione (creazione home `pam_mkhomedir.so`, limiti risorse `pam_limits.so` da `/etc/security/limits.conf`).
- **Control Flags critici**:
  - `required`: deve avere successo; se fallisce continua comunque gli altri moduli per non rivelare quale controllo è fallito, poi nega l'accesso.
  - `requisite`: come `required`, ma interrompe **immediatamente** la catena al primo fallimento.
  - `sufficient`: se ha successo (e nessun `required` precedente è fallito), concede subito l'accesso; se fallisce viene ignorato.
  - `optional`: il risultato conta solo se è l'unico modulo per quel tipo.
- **Lockout dopo tentativi falliti**: modulo moderno **`pam_faillock.so`** (sostituisce il deprecato `pam_tally2`), gestito con `faillock --user alice --reset`.
- **Esempio di stack PAM (`/etc/pam.d/system-auth` estratto)**:
  ```text
  auth      required    pam_env.so
  auth      required    pam_faillock.so preauth silent deny=5 unlock_time=900
  auth      sufficient  pam_unix.so try_first_pass
  auth      [default=die] pam_faillock.so authfail deny=5 unlock_time=900
  auth      required    pam_deny.so
  account   required    pam_faillock.so
  account   required    pam_unix.so
  ```
  *(Nota d'esame: se un utente fallisce `pam_unix.so`, il controllo prosegue su `pam_faillock.so authfail` che registra il fallimento; dopo 5 errori, `preauth` blocca i tentativi successivi per 900s).*

### SSH Hardening (`/etc/ssh/sshd_config` e `/etc/ssh/sshd_config.d/*.conf`)
```text
# /etc/ssh/sshd_config.d/99-hardening.conf
Port 2222
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
PermitEmptyPasswords no
MaxAuthTries 3
LoginGraceTime 30
ClientAliveInterval 300
ClientAliveCountMax 2
X11Forwarding no
AllowGroups ssh-admins
```
- **Verifica sintassi PRIMA di riavviare** (fondamentale per non chiudersi fuori!): `sshd -t`.
- **Chiavi SSH**: `ssh-keygen -t ed25519 -C "admin@corp"`, distribuzione con `ssh-copy-id -i ~/.ssh/id_ed25519.pub user@host`.
- **Permessi obbligatori lato server**: `~/.ssh` deve essere `700`, `~/.ssh/authorized_keys` deve essere `600`, la chiave privata client `600` (se troppo permissivi, `sshd` ignora silenziosamente la chiave con `StrictModes yes`).
- **SSH Agent & Tunneling**:
  - Local Port Forwarding: `ssh -L 8080:10.0.0.5:80 user@bastion` (accedi a `localhost:8080` per raggiungere `10.0.0.5:80` tramite bastion).
  - Remote Port Forwarding: `ssh -R 9000:localhost:3000 user@bastion`.
  - Dynamic SOCKS5 Proxy: `ssh -D 1080 user@bastion`.

### Auditing (`auditd`), File Integrity Monitoring (AIDE) e Chroot Jail
- **`auditd`**: framework di auditing a livello kernel. Log in `/var/log/audit/audit.log`, regole persistenti in `/etc/audit/rules.d/*.rules`.
  ```bash
  # Monitorare ogni scrittura (-w) e modifica attributi (wa) su /etc/passwd con chiave (-k)
  auditctl -w /etc/passwd -p wa -k identity_changes
  # Ricerca eventi per chiave e generazione report
  ausearch -k identity_changes -i
  aureport --auth --failed
  ```
- **AIDE (Advanced Intrusion Detection Environment)**: calcola hash crittografici (SHA-256/512) dei file critici di sistema (`/etc/aide.conf`), crea un database baseline (`aide --init`), poi confronta lo stato corrente (`aide --check`) per rilevare manomissioni (rootkit/backdoor).
- **Chroot Jail**: isola un processo (es. SFTP-only users con `ChrootDirectory %h` in `sshd_config`) cambiando la sua directory root `/` apparente. Nota: `chroot` **non** è una sandbox di sicurezza completa per processi privilegiati (root può evadere).

---

## 2.2 Identity & Access Management (IAM)

### File di Autenticazione Locale
- `/etc/passwd` (`0644`): `username:x:UID:GID:GECOS:home:shell`. La `x` indica che l'hash della password è in `/etc/shadow`.
- `/etc/shadow` (`0000` o `0640` root:shadow):
  `alice:$6$salt$hash...:19800:0:90:7:14::`
  - Prefissi algoritmo hash: `$1$` MD5 (deprecato), `$5$` SHA-256, `$6$` SHA-512, `$y$` **yescrypt** (default moderno Debian/RHEL).
  - Account bloccato: `!` o `*` all'inizio del campo hash (`passwd -l` o `usermod -L`).
  - Campi aging (in giorni): `last_change : min_days : max_days : warn_days : inactive_days : expire_date`. Gestione: `chage -l alice`, `chage -M 90 -W 7 alice`, `chage -d 0 alice` (forza cambio password al prossimo login).
- `/etc/group` e `/etc/gshadow`: definizione gruppi e membri supplementari.
- **Gestione utenti**: `useradd -m -s /bin/bash -G wheel,docker alice`, `usermod -aG developers alice` (ATTENZIONE: **`-aG`**, mai `-G` da solo altrimenti rimuove l'utente da tutti gli altri gruppi supplementari!), `userdel -r alice`.
- **Shell di blocco**: `/sbin/nologin` o `/usr/sbin/nologin` (per account di servizio: impedisce login interattivo mostrando un messaggio educato).

### Privilegi Elevati: `su` vs `sudo`
- `su -` (o `su -l`): avvia una **login shell** completa caricando l'ambiente di `root` (`$PATH`, `$HOME`). Senza `-`, mantiene l'ambiente dell'utente chiamante.
- **`sudo`**: delega granulare con logging centralizzato. Si modifica **sempre** con `visudo` o `visudo -f /etc/sudoers.d/webadmins` (verifica la sintassi prima di salvare, evitando di rompere `sudo`).
  ```text
  # /etc/sudoers.d/webadmins
  # Sintassi: chi  host=(runas_user:runas_group)  [NOPASSWD:] comandi
  %webadmins ALL=(root) NOPASSWD: /usr/bin/systemctl restart nginx, /usr/bin/systemctl reload nginx
  ```

### Identità Centralizzata: LDAP, SSSD e Kerberos
- **LDAP (Lightweight Directory Access Protocol, TCP 389 / LDAPS 636)**: directory gerarchica per utenti/gruppi centralizzati (OpenLDAP, Active Directory, FreeIPA).
- **Kerberos (UDP/TCP 88)**: protocollo di autenticazione SSO basato su **ticket** crittografici emessi da un **KDC** (Key Distribution Center: AS + TGS) senza inviare password in chiaro in rete. Comandi client: `kinit user@CORP.LOCAL` (ottiene TGT), `klist` (elenca ticket), `kdestroy`. Richiede sincronizzazione NTP stretta (`chronyd`, skew max 5 minuti!).
- **SSSD (System Security Services Daemon)**: demone moderno (`/etc/sssd/sssd.conf`, permessi `0600`) che integra Linux con Active Directory, FreeIPA o LDAP+Kerberos, fornendo caching offline delle credenziali. Join a dominio AD: `realm discover corp.local` -> `realm join corp.local -U Administrator`.

---

## 2.3 Firewalling Linux: `firewalld`, `ufw`, `nftables`, `iptables` e NAT

Sotto il cofano, tutti i firewall Linux moderni operano tramite il framework **Netfilter** nel kernel. Il backend legacy è `iptables`, sostituito oggi da **`nftables`** (usato come backend sia da `firewalld` sia da `ufw` nelle distro recenti).

```mermaid
flowchart LR
    PKT["Pacchetto in Ingresso"] --> PRE["PREROUTING (DNAT)"]
    PRE --> ROUTE{"Decisione Routing"}
    ROUTE -->|"Destinato a questo host"| IN["INPUT"] --> LOCAL["Processo Locale"]
    LOCAL --> OUT["OUTPUT"] --> POST["POSTROUTING (SNAT/MASQUERADE)"]
    ROUTE -->|"Destinato ad altro host (ip_forward=1)"| FWD["FORWARD"] --> POST
    POST --> EXIT["Pacchetto in Uscita"]
```

### 1. `firewalld` (RHEL / Rocky / Fedora / SUSE)
Basato su **Zone** (`public`, `internal`, `dmz`, `trusted`, `drop`) e separazione tra configurazione **runtime** (immediata, persa al reload) e **permanent** (`--permanent`, applicata dopo `--reload`).
```bash
firewall-cmd --get-default-zone
firewall-cmd --get-active-zones
firewall-cmd --list-all --zone=public
# Aprire servizio o porta in modo permanente e ricaricare
firewall-cmd --zone=public --add-service=https --permanent
firewall-cmd --zone=public --add-port=8443/tcp --permanent
# Rich rule: consentire SSH solo da una subnet specifica
firewall-cmd --zone=public --add-rich-rule='rule family="ipv4" source address="10.0.10.0/24" service name="ssh" accept' --permanent
firewall-cmd --reload
# Rimuovere un servizio o verificare differenze runtime->permanent: firewall-cmd --runtime-to-permanent
```

### 2. `ufw` (Uncomplicated Firewall — Debian / Ubuntu)
```bash
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow from 10.0.10.0/24 to any port 5432 proto tcp
ufw deny 23/tcp
ufw enable
ufw status numbered
ufw delete 3
```

### 3. `iptables` e `nftables`
- **`iptables`** (catene `INPUT`, `OUTPUT`, `FORWARD`; tabelle `filter` default, `nat`, `mangle`):
  ```bash
  # Regole stateful + SSH + drop default
  iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
  iptables -A INPUT -p tcp --dport 22 -j ACCEPT
  iptables -P INPUT DROP
  # NAT Masquerade (router/gateway; richiede sysctl net.ipv4.ip_forward=1)
  iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
  ```
- **`nftables`** (`/etc/nftables.conf`, comando `nft`): sintassi unificata IPv4/IPv6 (`inet`), aggiornamenti atomici, tabelle e catene definite dall'utente:
  ```bash
  nft list ruleset
  nft add rule inet filter input tcp dport 443 accept
  ```

---

## 2.4 Mandatory Access Control (MAC): SELinux vs AppArmor

Il controllo classico UNIX (rwx + ACL) è **DAC (Discretionary Access Control)**: il proprietario di un file può decidere chi vi accede, e `root` può fare tutto. Il **MAC (Mandatory Access Control)** impone policy centralizzate dal kernel che **neppure `root` può violare** se un servizio compromesso tenta azioni fuori dal proprio dominio.

| Caratteristica | SELinux (RHEL / Rocky / Fedora) | AppArmor (Ubuntu / Debian / SUSE) |
| :--- | :--- | :--- |
| **Modello di identificazione** | **Inode / Label-based** (contesti memorizzati negli xattr del filesystem) | **Path-based** (regole basate sui percorsi dei file) |
| **Modalità operative** | `Enforcing`, `Permissive` (logga ma non blocca), `Disabled` | `enforce`, `complain` (logga ma non blocca), `unconfined` |
| **Comportamento su Hard Link / Move** | `mv` **preserva** il contesto sorgente (causa classica di denial!); `cp` eredita quello della destinazione | Dipende dal percorso finale; se un file viene spostato cambia la regola applicata |
| **File di configurazione** | `/etc/selinux/config` | `/etc/apparmor.d/<profilo>` |
| **Comandi di stato** | `getenforce`, `sestatus` | `aa-status` |
| **Cambio modalità** | `setenforce 0` (Permissive) / `setenforce 1` (Enforcing) | `aa-complain /usr/sbin/nginx` / `aa-enforce /usr/sbin/nginx` |

### SELinux in Profondità (Molto Testato su XK0-005!)
Ogni processo, file e porta possiede un **contesto di sicurezza** a 4 campi: `user:role:type:level` (es. `system_u:object_r:httpd_sys_content_t:s0`). Il campo più importante nella *Targeted Policy* è il **Type** (`*_t`).

```bash
# Visualizzare contesti di file, processi e porte
ls -Z /var/www/html
ps -eZ | grep httpd
semanage port -l | grep http_port_t

# 1. Caso tipico: Web root spostata in /srv/web -> etichettatura persistente!
semanage fcontext -a -t httpd_sys_content_t "/srv/web(/.*)?"
restorecon -Rv /srv/web
# (Nota: chcon -t ... cambia il contesto solo temporaneamente; un restorecon lo annulla!)

# 2. Caso tipico: Apache/Nginx su porta non standard 8081
semanage port -a -t http_port_t -p tcp 8081

# 3. Booleani SELinux (es. permettere a httpd di connettersi a un DB remoto)
getsebool -a | grep httpd
setsebool -P httpd_can_network_connect_db on   # -P = persistente!

# 4. Analisi denial (AVC) e generazione modulo custom
ausearch -m avc -ts recent
sealert -a /var/log/audit/audit.log
audit2allow -a -M my_custom_policy && semodule -i my_custom_policy.pp
```

### AppArmor in Profondità
```bash
aa-status                              # Mostra profili caricati in enforce/complain
aa-complain /usr/sbin/smbd             # Passa un profilo in modalità complain
aa-enforce /usr/sbin/smbd              # Riporta in modalità enforce
aa-logprof                             # Aggiorna interattivamente i profili leggendo i log
```

---

## 2.5 Permessi, Bit Speciali, ACL, Attributi Estesi e Cifratura (LUKS / GPG)

### Permessi Standard, `umask` e Bit Speciali
- **`umask`**: sottrae (maschera) bit dai permessi di default (`666` per file, `777` per directory). Con `umask 0022`: file creati come `644`, directory come `755`. Con `umask 0027`: file `640`, directory `750`.
- **Bit Speciali**:
  - **SUID (`4000`, `u+s`, `rwsr-xr-x`)**: eseguibile lanciato con i privilegi del **proprietario** del file (es. `/usr/bin/passwd`).
  - **SGID (`2000`, `g+s`, `rwxr-sr-x`)**: su eseguibile usa il gruppo del file; **su directory** fa sì che tutti i nuovi file creati ereditino il **gruppo della directory** (fondamentale per directory di team condivise!).
  - **Sticky Bit (`1000`, `+t`, `rwxrwxrwt`)**: su directory (es. `/tmp`) impedisce agli utenti di cancellare o rinominare file che non possiedono, anche se hanno permesso `w` sulla directory.
  - *(Se appare una `S` o `T` maiuscola significa che manca il sottostante bit `x`!).*

### Access Control Lists (ACL)
Permettono permessi granulari per più utenti/gruppi specifici (indicati da un `+` in `ls -l`):
```bash
setfacl -m u:alice:rw /srv/project/report.txt       # Permesso per utente alice
setfacl -m d:g:devs:rwx /srv/project/               # Default ACL ereditata dai nuovi file
getfacl /srv/project/report.txt                     # Ispezione ACL (controllare sempre 'mask::' e '#effective:')
setfacl -m m::rwx /srv/project/report.txt           # Aggiorna la ACL mask se limita i permessi effettivi
setfacl -x u:alice /srv/project/report.txt          # Rimozione singola entry
setfacl -b /srv/project/report.txt                  # Rimozione di tutte le ACL
```
*(Per file completi `nftables.conf`, `auditd` syscall rules e checklist 10 punti SSH, vedi [Deep Dive Tecnico](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)).*

### Attributi Estesi del Filesystem (`lsattr` / `chattr`)
Operano a livello di filesystem (ext4/XFS) e si applicano **anche a `root`**:
- `chattr +i /etc/resolv.conf` (**immutable**): nessuno (neppure `root`!) può modificare, rinominare o cancellare il file finché non si rimuove con `chattr -i`.
- `chattr +a /var/log/secure.log` (**append-only**): permette solo di accodare nuovi dati, impedendo sovrascrittura o cancellazione (ottimo anti-tampering per i log).
- Ispezione: `lsattr /etc/resolv.conf`.

### Cifratura Dischi (LUKS / `cryptsetup`) e File (GPG)
- **LUKS (Linux Unified Key Setup)** — cifratura a blocchi (data-at-rest):
  ```bash
  cryptsetup luksFormat /dev/sdb1                   # Formatta con header LUKS2 e passphrase
  cryptsetup open /dev/sdb1 secure_data             # Sblocca in /dev/mapper/secure_data
  mkfs.ext4 /dev/mapper/secure_data
  mount /dev/mapper/secure_data /mnt/secure
  # Chiusura: umount /mnt/secure && cryptsetup close secure_data
  # Mount automatico al boot: configurare /etc/crypttab + /etc/fstab
  ```
- **GPG (GNU Privacy Guard)** — cifratura asimmetrica/simmetrica e firma file:
  ```bash
  gpg --full-generate-key                           # Genera coppia chiavi pubblica/privata
  gpg --encrypt --recipient bob@corp.local doc.pdf  # Cifra con chiave PUBBLICA di Bob
  gpg --decrypt doc.pdf.gpg > doc.pdf               # Bob decifra con la sua chiave PRIVATA
  gpg --clearsign release.txt                       # Firma digitale (integrità + non ripudio)
  gpg --symmetric secret.txt                        # Cifratura simmetrica con passphrase
  ```

---

## 2.6 Trappole d'Esame XK0-005 (Dominio 2.0)

> [!WARNING]
> **Trappola 1 — `mv` vs `cp` con SELinux**:
> Se un file creato in `/tmp` (`tmp_t`) viene **spostato** (`mv`) in `/var/www/html`, **mantiene il contesto `tmp_t`** e Apache/Nginx restituirà `403 Forbidden`! La soluzione canonica è `restorecon -v /var/www/html/file.html` (non disabilitare SELinux!).

> [!WARNING]
> **Trappola 2 — `chcon` non è persistente**:
> `chcon` modifica solo gli xattr del file; al primo `restorecon` o relabel del filesystem la modifica sparisce. Per renderla persistente occorre `semanage fcontext -a -t ...` seguito da `restorecon -Rv`.

> [!WARNING]
> **Trappola 3 — `usermod -G` senza `-a`**:
> `usermod -G wheel alice` **rimuove** `alice` da tutti gli altri gruppi supplementari! Usa sempre `usermod -aG wheel alice`.

> [!WARNING]
> **Trappola 4 — `root` non riesce a modificare un file**:
> Se nemmeno `root` riesce a cancellare o modificare un file su un filesystem montato in `rw`, controlla **`lsattr`** per il bit **`i`** (immutable) o **`a`** (append-only), e rimuovilo con `chattr -i`.

> [!WARNING]
> **Trappola 5 — `firewall-cmd` senza `--reload`**:
> Aggiungere una regola con `--permanent` **non** la attiva subito nella configurazione runtime! Bisogna sempre eseguire `firewall-cmd --reload` (oppure applicarla sia senza sia con `--permanent`).
