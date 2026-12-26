# Capitolo 04 — Networking, Firewalld, SELinux e Gestione Pacchetti DNF

Questo capitolo affronta quattro pilastri interconnessi di RHEL 9: la configurazione di rete con **NetworkManager**, la sincronizzazione temporale con **chronyd**, il firewalling con **firewalld**, la sicurezza obbligatoria con **SELinux** e la gestione software con **DNF**.

---

## 1. Networking su RHEL 9 con NetworkManager

Su RHEL 9 i vecchi script `ifcfg-*` in `/etc/sysconfig/network-scripts/` sono stati **deprecati e sostituiti** dai **keyfile** in formato INI salvati in `/etc/NetworkManager/system-connections/<nome>.nmconnection` (permessi obbligatori `0600` di proprietà di `root:root`).

```mermaid
flowchart LR
    ADMIN["Amministratore (nmcli / nmtui)"] --> NM["NetworkManager Daemon"]
    KF["/etc/NetworkManager/system-connections/*.nmconnection"] <--> NM
    NM --> KERN["Stack Rete Kernel (ip addr / ip route / /etc/resolv.conf)"]
```

### 1.1 Comandi `nmcli` Essenziali (e `nmtui`)
```bash
# Stato dei dispositivi fisici e dei profili di connessione
nmcli device status
nmcli connection show
nmcli connection show eth0

# Configura IPv4 statico, gateway, DNS e dominio di ricerca su una connessione esistente
nmcli connection modify eth0 \
    ipv4.addresses 192.168.122.10/24 \
    ipv4.gateway 192.168.122.1 \
    ipv4.dns "192.168.122.1 8.8.8.8" \
    ipv4.dns-search example.com \
    ipv4.method manual \
    connection.autoconnect yes

# Aggiunge un secondo indirizzo IP (+ipv4.addresses) o una rotta statica (+ipv4.routes)
nmcli connection modify eth0 +ipv4.addresses 192.168.122.20/24
nmcli connection modify eth0 +ipv4.routes "10.20.0.0/16 192.168.122.254"

# APPLICA le modifiche (necessario dopo nmcli con mod!)
nmcli connection up eth0
```

> [!TIP]
> Se preferisci un'interfaccia testuale guidata a menu, `nmtui` è installato di default su RHEL 9 e genera esattamente gli stessi keyfile `.nmconnection` di `nmcli`. Dopo aver salvato in `nmtui`, esegui comunque `nmcli con up <nome>` (o "Activate a connection") per applicare le modifiche.

### 1.2 Esempio di Keyfile `/etc/NetworkManager/system-connections/eth0.nmconnection`
```ini
[connection]
id=eth0
type=ethernet
interface-name=eth0
autoconnect=true

[ipv4]
address1=192.168.122.10/24,192.168.122.1
dns=192.168.122.1;
dns-search=example.com;
method=manual

[ipv6]
method=auto
```
*(Se modifichi manualmente un keyfile, esegui `chmod 600 <file>`, `nmcli connection reload` e `nmcli connection up eth0`).*

### 1.3 Hostname, `/etc/hosts` e Diagnostica (`ip`, `ss`)
```bash
# Imposta hostname statico persistente (scrive in /etc/hostname)
hostnamectl set-hostname node1.example.com
hostnamectl status

# Verifica indirizzi IP e tabella di routing
ip -br addr show
ip route show

# Verifica porte TCP/UDP in ascolto e processi associati (sostituisce netstat)
ss -tulpn
# -t: TCP | -u: UDP | -l: listening | -p: processo/PID | -n: numerico (veloce)

# Verifica risoluzione DNS
getent hosts node1.example.com
dig +short node1.example.com
```

---

## 2. Sincronizzazione Oraria con `chronyd` (NTP)

Su RHEL 9 `chrony` è l'unica implementazione NTP supportata.

1. Modifica `/etc/chrony.conf` sostituendo o aggiungendo il server NTP richiesto dall'esame:
   ```text
   # /etc/chrony.conf
   server ntp.example.com iburst
   driftfile /var/lib/chrony/drift
   makestep 1.0 3
   rtcsync
   ```
   *(Nota: `iburst` accelera la sincronizzazione iniziale inviando una raffica di pacchetti al boot).*
2. Riavvia e verifica:
   ```bash
   systemctl enable --now chronyd
   systemctl restart chronyd

   # Verifica sorgenti NTP (* = sincronizzato con successo, ? = irraggiungibile)
   chronyc sources -v
   chronyc tracking
   timedatectl status
   ```

---

## 3. Firewalling con `firewalld`

`firewalld` è il frontend dinamico per `nftables` su RHEL 9. Organizza le regole in **zone** (es. `public` di default, `internal`, `dmz`, `trusted`, `drop`) e separa nettamente la configurazione **runtime** (immediata, persa al reboot) da quella **permanent** (salvata in `/etc/firewalld/zones/`, caricata al reload/reboot).

```bash
# Assicurati che firewalld sia attivo e abilitato
systemctl enable --now firewalld

# Ispeziona la zona attiva e tutte le regole
firewall-cmd --get-default-zone
firewall-cmd --get-active-zones
firewall-cmd --list-all

# Apri un servizio predefinito (es. http, https) o una porta custom (es. 82/tcp) in modo PERMANENTE
firewall-cmd --permanent --add-service=http
firewall-cmd --permanent --add-port=82/tcp

# Rich Rule: consenti SSH (22/tcp) solo dalla subnet 192.168.122.0/24, rifiuta altri IP
firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="192.168.122.0/24" service name="ssh" accept'

# Port forwarding: inoltra porta 8080/tcp locale verso 80/tcp
firewall-cmd --permanent --add-forward-port=port=8080:proto=tcp:toport=80

# OBBLIGATORIO: applica la configurazione permanente al runtime!
firewall-cmd --reload

# Trucco salvavita: se hai fatto modifiche a runtime (senza --permanent) e funzionano,
# puoi salvarle tutte su disco in un solo comando:
firewall-cmd --runtime-to-permanent

# Verifica finale
firewall-cmd --list-all
```

> [!WARNING]
> **Errore classico EX200**: eseguire `firewall-cmd --permanent --add-port=82/tcp` e dimenticare `firewall-cmd --reload` (la porta non è ancora aperta ora!), oppure omettere `--permanent` (la porta si chiude al reboot!). Esegui sempre `--permanent` seguito da `--reload`.

---

## 4. SELinux (Security-Enhanced Linux) Approfondito

SELinux è il sistema di **Mandatory Access Control (MAC)** integrato nel kernel Linux.

### 4.1 DAC vs MAC
- **DAC (Discretionary Access Control)**: sono i permessi tradizionali UGO e ACL. Se un servizio compromesso gira come `root` (o come utente proprietario), può leggere qualsiasi file consentito dai bit `rwx`.
- **MAC (Mandatory Access Control — SELinux)**: anche se DAC autorizza un'azione, il kernel consulta la policy SELinux (*targeted* su RHEL 9). Ogni processo ha un **domain** (es. `httpd_t`) e ogni risorsa (file, directory, porta TCP) ha un **type** (es. `httpd_sys_content_t`, `http_port_t`). **Tutto ciò che non è esplicitamente permesso dalla policy è negato (default deny).**

### 4.2 Anatomia di un Contesto SELinux (`u:r:t:l`)
Usa il flag **`-Z`** in `ls`, `ps`, `id`, `ss` per vedere i contesti SELinux:
```bash
ls -Z /var/www/html/index.html
# system_u:object_r:httpd_sys_content_t:s0 /var/www/html/index.html
```
| Campo | Esempio | Significato |
| :--- | :--- | :--- |
| **User** | `system_u`, `unconfined_u` | Utente SELinux (mappato dagli utenti Linux) |
| **Role** | `object_r`, `system_r` | Ruolo RBAC (per file è quasi sempre `object_r`) |
| **Type** | `httpd_sys_content_t`, `httpd_t` | **Campo più importante** nella policy *targeted* (Type Enforcement) |
| **Level** | `s0`, `s0:c123,c456` | Livello MCS/MLS (usato anche da Podman per isolare i container tra loro!) |

### 4.3 Modalità SELinux (`Enforcing`, `Permissive`, `Disabled`)
```bash
# Verifica stato attuale
getenforce
sestatus

# Cambia modalità a runtime (1 = Enforcing, 0 = Permissive; NON persistente)
setenforce 1

# Configurazione PERSISTENTE in /etc/selinux/config:
# SELINUX=enforcing
# SELINUXTYPE=targeted
```
*(Su RHEL 9 `SELINUX=disabled` in `/etc/selinux/config` è deprecato; all'esame SELinux deve essere **SEMPRE `enforcing`**).*

### 4.4 Gestione Contesti File: `semanage fcontext` + `restorecon` (Mai `chcon`!)
Il comando `chcon` cambia il contesto solo nell'inode corrente: **viene perso** al primo `restorecon` o relabel! Il metodo ufficiale e persistente usa `semanage fcontext` (pacchetto `policycoreutils-python-utils`):

**Scenario tipico EX200**: Apache (`httpd`) deve servire file dalla directory custom `/srv/myweb`:
```bash
# 1. Verifica che il pacchetto semanage sia installato
dnf install -y policycoreutils-python-utils

# 2. Aggiungi la regola regex persistente al database SELinux
# NOTA: '(/.*)?' applica il contesto sia alla directory stessa sia a tutto il suo contenuto ricorsivo!
semanage fcontext -a -t httpd_sys_content_t "/srv/myweb(/.*)?"

# 3. Applica effettivamente la regola sul filesystem (-R ricorsivo, -v verbose, -F force)
restorecon -Rv /srv/myweb

# 4. Verifica le personalizzazioni locali registrate
semanage fcontext -l -C

# 5. Alternativa potentissima — Regola di EQUIVALENZA (-e):
# Clona tutte le regole SELinux di /var/www (inclusi html, cgi-bin, ecc.) su /srv/myweb!
semanage fcontext -a -e /var/www /srv/myweb
restorecon -Rv /srv/myweb
```

### 4.5 Gestione Porte SELinux (`semanage port`)
**Scenario tipico EX200**: Apache (`httpd`) deve ascoltare sulla porta non standard **`82/tcp`**. Anche se `firewalld` la apre, `httpd` non si avvierà (`Permission denied: make_sock: could not bind to address [::]:82`) finché la porta non è etichettata `http_port_t`:
```bash
# Elenca le porte attualmente consentite per http_port_t
semanage port -l | grep -w http_port_t
# Output: http_port_t  tcp  80, 81, 443, 488, 8008, 8009, 8443, 9000

# Aggiungi la porta 82/tcp a http_port_t (-a add, -t type, -p protocol)
semanage port -a -t http_port_t -p tcp 82

# Se la porta è già assegnata a un altro tipo, usa -m (modify) al posto di -a!
```

### 4.6 Booleani SELinux (`getsebool` / `setsebool -P`)
I booleani sono interruttori on/off nella policy che abilitano funzionalità comuni senza scrivere moduli custom (es. consentire ad Apache di leggere le home directory o connettersi via rete a un DB):
```bash
# Cerca booleani relativi a httpd o nfs
getsebool -a | grep httpd
semanage boolean -l | grep httpd_enable_homedirs

# Abilita un booleano in modo PERSISTENTE (-P è OBBLIGATORIO!)
setsebool -P httpd_enable_homedirs on
setsebool -P use_nfs_home_dirs on
```

### 4.7 Troubleshooting SELinux (`ausearch`, `sealert`, `audit.log`)
Quando un servizio fallisce inspiegabilmente con `Permission denied` nonostante `chmod 755`:
```bash
# 1. Cerca gli ultimi denial AVC nel log di audit
ausearch -m AVC,USER_AVC -ts recent

# 2. Analisi leggibile in italiano/inglese con comando esatto suggerito (richiede setroubleshoot-server)
sealert -a /var/log/audit/audit.log

# 3. Oppure controlla journald per messaggi setroubleshoot
journalctl -t setroubleshoot --since "10 minutes ago"
```

---

## 5. Gestione Pacchetti e Repository DNF

All'esame EX200 **non c'è accesso a Internet**: i due repository locali **BaseOS** e **AppStream** vengono forniti tramite URL HTTP/FTP interno (es. `http://repo.example.com/BaseOS` e `http://repo.example.com/AppStream`). Configurarli correttamente nei primi 5 minuti è vitale.

### 5.1 Configurazione Repository DNF (`/etc/yum.repos.d/`)
Puoi crearli con `dnf config-manager` oppure scrivendo direttamente un file `.repo` in `/etc/yum.repos.d/`:

```ini
# /etc/yum.repos.d/local.repo
[BaseOS]
name=RHEL 9 BaseOS Local Repository
baseurl=http://content.example.com/rhel9.0/x86_64/dvd/BaseOS
enabled=1
gpgcheck=0

[AppStream]
name=RHEL 9 AppStream Local Repository
baseurl=http://content.example.com/rhel9.0/x86_64/dvd/AppStream
enabled=1
gpgcheck=0
```
*(Se l'esame specifica `gpgcheck=1`, devi indicare anche `gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-redhat-release` oppure l'URL della chiave GPG fornita).*

Oppure tramite CLI:
```bash
dnf config-manager --add-repo http://content.example.com/rhel9.0/x86_64/dvd/BaseOS
# Poi disabilita gpgcheck se richiesto:
dnf config-manager --save --setopt="*BaseOS*.gpgcheck=0"
```

### 5.2 Comandi DNF, Moduli e RPM Fondamentali
```bash
# Pulisci cache e verifica i repo attivi
dnf clean all
dnf repolist all

# Scopri quale pacchetto fornisce un comando mancante (es. semanage o dig)
dnf provides "*/semanage"
dnf provides "*/dig"

# Installazione pacchetti e gruppi
dnf install -y httpd policycoreutils-python-utils
dnf group list
dnf group install -y "Server with GUI"

# Moduli / AppStream (versioni multiple dello stesso runtime, es. nodejs, php, ruby)
dnf module list
dnf module list php
dnf module enable -y php:8.1
dnf module install -y php:8.1/common

# Query RPM locali (utilissime per trovare file di configurazione e documentazione di un pacchetto)
rpm -qc httpd          # Mostra SOLO i file di configurazione (-c) del pacchetto httpd
rpm -qd chrony         # Mostra SOLO la documentazione (-d) di chrony
rpm -qf /usr/bin/ss    # A quale pacchetto appartiene /usr/bin/ss?
```

### 5.3 Flatpak (Cenni RHEL 9)
Per applicazioni desktop isolate su RHEL 9, Flatpak permette di gestire repository remoti e installazioni per-utente o di sistema (`flatpak remote-add`, `flatpak search`, `flatpak install`, `flatpak list`).

---

## 6. Trappole d'Esame EX200

1. **Usare `chcon` invece di `semanage fcontext` + `restorecon`**: se il grader o un aggiornamento esegue `restorecon`, il contesto impostato con `chcon` viene sovrascritto e il servizio smette di funzionare.
2. **Dimenticare `(/.*)?` in `semanage fcontext`**: scrivere `"/srv/web"` etichetta **solo la directory**, non i file al suo interno! Usa sempre `"/srv/web(/.*)?"` e poi `restorecon -Rv /srv/web`.
3. **Dimenticare `-P` in `setsebool`**: `setsebool httpd_can_network_connect on` senza `-P` svanisce al reboot!
4. **Dimenticare `firewall-cmd --reload`** dopo `--permanent`, oppure omettere `--permanent`.
5. **Dimenticare `nmcli connection up <con>`** dopo `nmcli connection modify`: le modifiche vengono scritte nel keyfile ma non applicate subito (anche se si applicheranno al reboot, meglio testarle subito!).
6. **File `.nmconnection` modificato a mano con permessi errati**: NetworkManager **ignora completamente** i keyfile che non hanno permessi `0600` (`chmod 600`).
7. **Copiare file vs spostare file e contesti SELinux**: `cp` fa **ereditare** al file il contesto della directory di destinazione (corretto per `/var/www/html`); **`mv` mantiene il contesto originale** (es. `user_home_t` da `/root`!), causando un `403 Forbidden` su Apache! Se usi `mv`, esegui sempre `restorecon -Rv` sulla destinazione.
