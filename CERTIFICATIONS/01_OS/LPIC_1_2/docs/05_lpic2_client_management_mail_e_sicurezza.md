# 05 — LPIC-2 (202-450): Network Client Management, E-Mail Services e System Security

Questo capitolo copre integralmente i **Topic 210, 211 e 212** dell'esame **LPIC-2 202-450**: configurazione server DHCP/IPv6 (`dhcpd`, `radvd`), autenticazione **PAM**, directory **OpenLDAP** e client SSSD, servizi **E-Mail** (Postfix, Dovecot, Sieve), firewall/routing (`iptables`/`nftables`), **OpenVPN**, **Fail2ban**, OpenSSH avanzato e PKI/OpenSSL.

---

## 1. DHCP e IPv6 Router Advertisement (Topic 210.1)

### 1.1 ISC DHCP Server (`dhcpd`)
Flusso **DORA** (UDP 67 server / UDP 68 client): **D**iscover (broadcast) → **O**ffer → **R**equest → **A**cknowledge.
- Configurazione principale: **`/etc/dhcp/dhcpd.conf`**; database dei lease attivi: **`/var/lib/dhcp/dhcpd.leases`** (o `/var/lib/dhcpd/dhcpd.leases`).

```text
# /etc/dhcp/dhcpd.conf
default-lease-time 3600;
max-lease-time 86400;
authoritative;

option domain-name "esempio.lab";
option domain-name-servers 192.168.10.10, 192.168.10.11;

subnet 192.168.10.0 netmask 255.255.255.0 {
    range 192.168.10.100 192.168.10.200;
    option routers 192.168.10.1;
    option broadcast-address 192.168.10.255;
}

# Assegnazione statica (reservation) tramite MAC address
host stampante-ufficio {
    hardware ethernet 00:1a:2b:3c:4d:5e;
    fixed-address 192.168.10.50;
}
```

- **DHCP Relay (`dhcrelay`)**: inoltra le richieste DHCP broadcast attraverso router verso un server DHCP situato in un'altra subnet (`dhcrelay -i eth0 10.0.0.10`).
- **IPv6 (`radvd` & SLAAC / DHCPv6)**: **`radvd`** (`/etc/radvd.conf`) invia messaggi *Router Advertisement (RA)* ICMPv6 per l'autoconfigurazione **SLAAC** (e flag `AdvManagedFlag on` per delegare a DHCPv6 stateful `dhcpd -6`).

---

## 2. PAM — Pluggable Authentication Modules (Topic 210.2 — Peso 3)

PAM disaccoppia le applicazioni (`sshd`, `login`, `sudo`, `su`, `passwd`) dai meccanismi reali di autenticazione (`pam_unix.so`, `pam_sss.so`, `pam_ldap.so`, `pam_faillock.so`). I file di configurazione per singolo servizio sono in **`/etc/pam.d/<servizio>`** (es. `/etc/pam.d/sshd`, `/etc/pam.d/system-auth`, `/etc/pam.d/common-auth`).

### 2.1 Sintassi di una Riga PAM: `type  control  module-path  [module-arguments]`

#### 1. I 4 `module-type` (Management Groups)
| Type | Funzione |
| :--- | :--- |
| **`auth`** | Verifica l'identità dell'utente (password, token, chiavi) e imposta credenziali/gruppi |
| **`account`** | Verifica se l'account è autorizzato in questo momento (scadenza, orari, accesso host, lock) |
| **`password`** | Gestisce il cambio password e i requisiti di complessità (`pam_pwquality.so`) |
| **`session`** | Azioni di setup/teardown prima e dopo la sessione (creazione home `pam_mkhomedir.so`, limiti `pam_limits.so`, mount) |

#### 2. I 4 `control` flag fondamentali (CRITICI ALL'ESAME!)
| Control | Comportamento in caso di **SUCCESSO** | Comportamento in caso di **FALLIMENTO** |
| :--- | :--- | :--- |
| **`required`** | Continua a valutare i moduli successivi | Segna lo stack come fallito, ma **continua** a valutare gli altri moduli (per non rivelare quale controllo è fallito) |
| **`requisite`** | Continua a valutare i moduli successivi | **Interrompe immediatamente** lo stack e restituisce fallimento |
| **`sufficient`** | Se nessun modulo `required` precedente è fallito, **termina subito con successo** | Ignorato (non fa fallire lo stack), continua |
| **`optional`** | Risultato considerato solo se è l'unico modulo del gruppo | Ignorato (usato spesso per `pam_motd.so` o logging) |
| **`include` / `@include`** | Include regole da un altro file PAM (es. `common-auth`) | — |

```text
# Esempio /etc/pam.d/sshd (estratto)
auth      required     pam_env.so
auth      required     pam_faillock.so preauth silent deny=5 unlock_time=600
auth      sufficient   pam_unix.so nullok try_first_pass
auth      required     pam_deny.so

account   required     pam_nologin.so
account   required     pam_unix.so

password  requisite    pam_pwquality.so retry=3 minlen=12 dcredit=-1 ucredit=-1
password  sufficient   pam_unix.so sha512 shadow use_authtok

session   required     pam_limits.so
session   optional     pam_mkhomedir.so skel=/etc/skel umask=0027
```

- Altri moduli chiave: `pam_listfile.so` (whitelist/blacklist da file), `pam_time.so` (`/etc/security/time.conf`), `pam_access.so` (`/etc/security/access.conf`), `pam_wheel.so` (limita `su` ai membri del gruppo `wheel`).
- **Sintassi estesa PAM (`[value1=action1 value2=action2 ...]`)**: nelle distro moderne (es. Debian `/etc/pam.d/common-auth`) si incontra spesso la sintassi a parentesi quadre per saltare un numero esatto di righe:
  ```text
  auth  [success=1 default=ignore]  pam_unix.so nullok
  auth  requisite                   pam_deny.so
  auth  required                    pam_permit.so
  ```
  Significato: se `pam_unix.so` ha successo, **salta 1 riga** (scavalcando `pam_deny.so` e arrivando a `pam_permit.so`); in caso contrario (`default=ignore`) prosegue alla riga successiva (`pam_deny.so`) che termina immediatamente lo stack con fallimento.

---

## 3. OpenLDAP e Client di Directory (Topic 210.3 & 210.4 — Peso 6)

LDAP (*Lightweight Directory Access Protocol*, porta **TCP 389** / STARTTLS, **TCP 636** LDAPS) organizza gli oggetti in un albero gerarchico detto **DIT** (*Directory Information Tree*). Ogni voce ha un identificatore univoco detto **DN** (*Distinguished Name*), composto da attributi **RDN** (es. `uid=mario,ou=People,dc=esempio,dc=lab`).

### 3.1 Architettura `slapd` e Formato LDIF
- Demone server: **`slapd`**.
- Configurazione moderna dinamica (**OLC / `cn=config`**): memorizzata come directory LDAP stessa in **`/etc/ldap/slapd.d/`** (o `/etc/openldap/slapd.d/`), modificabile a caldo con `ldapmodify -Y EXTERNAL -H ldapi:/// -f modifica.ldif` (configurazione legacy: `/etc/openldap/slapd.conf`).
- **Esempio file LDIF (`utente.ldif`)**:
  ```ldif
  dn: uid=mario,ou=People,dc=esempio,dc=lab
  objectClass: inetOrgPerson
  objectClass: posixAccount
  objectClass: shadowAccount
  uid: mario
  cn: Mario Rossi
  sn: Rossi
  uidNumber: 10001
  gidNumber: 10001
  homeDirectory: /home/mario
  loginShell: /bin/bash
  userPassword: {SSHA}aBcDeFgHiJkLmNoPqRsTuVwXyZ123456
  ```

### 3.2 Comandi OpenLDAP (Client e Manutenzione Offline)
```bash
# Ricerca nella directory (client online)
ldapsearch -x -LLL -H ldap://ldap.esempio.lab -b "dc=esempio,dc=lab" "(uid=mario)" cn mail

# Aggiunta, modifica, cancellazione e cambio password (online)
ldapadd -x -D "cn=admin,dc=esempio,dc=lab" -W -f utente.ldif
ldapmodify -x -D "cn=admin,dc=esempio,dc=lab" -W -f modifica.ldif
ldapdelete -x -D "cn=admin,dc=esempio,dc=lab" -W "uid=mario,ou=People,dc=esempio,dc=lab"
ldappasswd -x -D "cn=admin,dc=esempio,dc=lab" -W -S "uid=mario,ou=People,dc=esempio,dc=lab"
slappasswd -h {SSHA}                  # Genera hash password per LDIF

# Backup/Restore OFFLINE del database LDAP (con slapd fermo o tramite MDB)
slapcat -n 1 -l backup_dati.ldif      # Esporta il database 1 (DIT) in LDIF
slapadd -n 1 -l backup_dati.ldif      # Importa offline
```

- **Integrazione Client Linux**: **`SSSD`** (`/etc/sssd/sssd.conf`, permessi `600`, con caching offline delle credenziali) o `nslcd` + `nss-pam-ldapd`, configurando `/etc/nsswitch.conf` (`passwd: files sss`, `group: files sss`) e lo stack PAM (`pam_sss.so`).

---

## 4. E-Mail Services: Postfix, Dovecot e Sieve (Topic 211 — Peso 8)

### 4.1 Architettura del Flusso Email

```mermaid
flowchart LR
    MUA1["MUA Mittente (Thunderbird)"] -->|SMTP Submission TCP 587| MTA1["MTA Postfix (main.cf / master.cf)"]
    MTA1 -->|SMTP Relay TCP 25| MTA2["MTA Destinatario (Postfix)"]
    MTA2 -->|LMTP / LDA + Filtri Sieve| MDA["Dovecot LDA / LMTP"]
    MDA --> MB["Mailbox (Maildir / mbox)"]
    MB -->|IMAPS TCP 993 / POP3S TCP 995| MUA2["MUA Destinatario"]
```

### 4.2 Postfix (MTA)
- **`/etc/postfix/main.cf`**: parametri globali principali.
- **`/etc/postfix/master.cf`**: definisce i demoni Postfix e le porte in ascolto (`smtp` porta 25, `submission` porta 587 con STARTTLS e SASL auth, `smtps` porta 465).

```ini
# /etc/postfix/main.cf (estratto essenziale)
myhostname = mail.esempio.lab
mydomain = esempio.lab
myorigin = $mydomain
inet_interfaces = all
mydestination = $myhostname, localhost.$mydomain, localhost, $mydomain
mynetworks = 127.0.0.0/8, 192.168.10.0/24
home_mailbox = Maildir/

# Protezione anti-open-relay
smtpd_relay_restrictions = permit_mynetworks, permit_sasl_authenticated, reject_unauth_destination

# TLS
smtpd_tls_cert_file = /etc/ssl/certs/mail.crt
smtpd_tls_key_file = /etc/ssl/private/mail.key
smtpd_tls_security_level = may
```

- **Tabelle Lookup & Comandi Postfix**:
  - Dopo ogni modifica a mappe hash (`/etc/postfix/virtual`, `transport`, `access`) eseguire **`postmap /etc/postfix/virtual`** (e `newaliases` / `postalias` per `/etc/aliases`).
  - `postconf -n`: stampa solo i parametri modificati rispetto al default (ottimo per debug!).
  - `postqueue -p` (o `mailq`): elenca la coda email.
  - `postqueue -f`: forza il flush immediato della coda.
  - `postcat -q <QUEUE_ID>`: ispeziona header e corpo di un messaggio in coda.
  - `postsuper -d <QUEUE_ID>` (`-d ALL` cancella tutto; `-h` mette in hold; `-r` riaccoda).

### 4.3 Dovecot (IMAP/POP3) e Sieve (Delivery Filtering)
- **Formati Mailbox**:
  - **`mbox`**: singolo file monolitico (`/var/mail/utente`), soggetto a problemi di locking.
  - **`Maildir`**: directory (`~/Maildir/` con sottodirectory `cur/`, `new/`, `tmp/`), un file per ogni email — lock-free, ideale su NFS e sistemi concorrenti.
- **Dovecot** (`/etc/dovecot/dovecot.conf` e `/etc/dovecot/conf.d/`):
  - `10-mail.conf`: `mail_location = maildir:~/Maildir`
  - `10-auth.conf`: `disable_plaintext_auth = yes`, `auth_mechanisms = plain login`
  - `10-ssl.conf`: `ssl = required`, `ssl_cert = </etc/ssl/certs/mail.crt`, `ssl_key = </etc/ssl/private/mail.key`
  - Diagnostica: `doveconf -n`, `doveadm user mario`.
- **Sieve (RFC 5228)**: linguaggio standard server-side (integrato in Dovecot con Pigeonhole/ManageSieve porta 4190) per filtrare email in arrivo (sostituisce il legacy `procmail` `~/.procmailrc`):
  ```sieve
  require ["fileinto"];
  if header :contains "X-Spam-Flag" "YES" {
      fileinto "Junk";
      stop;
  }
  ```

---

## 5. System Security: Firewall, VPN, OpenSSH, PKI e Audit (Topic 212 — Peso 14!)

### 5.1 Firewall Linux: `iptables` / `ip6tables` e `nftables` (Topic 212.1)

#### Architettura `iptables` (Netfilter)
Tabelle principali: **`filter`** (default: `INPUT`, `FORWARD`, `OUTPUT`), **`nat`** (`PREROUTING`, `OUTPUT`, `POSTROUTING`), **`mangle`**, **`raw`**.

```bash
# Policy restrittiva di default (impostare prima la regola SSH su server remoti!)
iptables -P INPUT DROP
iptables -P FORWARD DROP
iptables -P OUTPUT ACCEPT

# Consenti loopback e connessioni già stabilite/correlate (Stateful Firewall)
iptables -A INPUT -i lo -j ACCEPT
iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT

# Consenti SSH dalla LAN e HTTP/HTTPS da chiunque
iptables -A INPUT -p tcp -s 192.168.10.0/24 --dport 22 -j ACCEPT
iptables -A INPUT -p tcp -m multiport --dports 80,443 -j ACCEPT

# NAT / Masquerading (Router LAN -> WAN)
iptables -t nat -A POSTROUTING -s 192.168.10.0/24 -o eth0 -j MASQUERADE

# Port Forwarding (DNAT: TCP 8080 esterno -> 192.168.10.30:80 interno)
iptables -t nat -A PREROUTING -i eth0 -p tcp --dport 8080 -j DNAT --to-destination 192.168.10.30:80

# Ispezione, salvataggio e ripristino
iptables -L -n -v --line-numbers
iptables-save > /etc/iptables/rules.v4
iptables-restore < /etc/iptables/rules.v4
```

#### `nftables` (Sostituto moderno unificato IPv4+IPv6)
Configurazione in `/etc/nftables.conf`, gestione con `nft list ruleset`:
```nft
table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;
        iifname "lo" accept
        ct state established,related accept
        tcp dport { 22, 80, 443 } accept
    }
}
```

### 5.2 FTP Sicuro, OpenSSH Avanzato, OpenVPN, Fail2ban e PKI
- **FTP (`vsftpd` — `/etc/vsftpd.conf`)**:
  - *Active mode*: client apre porta random, server si connette dalla porta dati 20.
  - *Passive mode* (`pasv_enable=YES`, `pasv_min_port`, `pasv_max_port`): client apre entrambe le connessioni (compatibile con NAT/firewall).
  - Hardening: `anonymous_enable=NO`, `chroot_local_user=YES`, `ssl_enable=YES` (FTPS).
- **OpenSSH Avanzato (Topic 212.3 — Peso 4)**:
  - Autenticazione basata su certificati CA SSH (`TrustedUserCAKeys`), `Match Group sftpusers` + `ChrootDirectory %h` + `ForceCommand internal-sftp`, restrizioni in `~/.ssh/authorized_keys` (`from="192.168.10.0/24",no-port-forwarding,command="/usr/local/bin/backup" ssh-ed25519 ...`).
- **OpenVPN (Topic 212.5)**:
  - Porta default **UDP 1194**; interfaccia **`tun`** (Layer 3 routing IP, consigliata e leggera) vs **`tap`** (Layer 2 bridging Ethernet, trasporta broadcast).
  - Configurazione: `/etc/openvpn/server.conf` (`dev tun`, `proto udp`, `server 10.8.0.0 255.255.255.0`, `ca`, `cert`, `key`, `dh`, `tls-auth`/`tls-crypt`).
- **Fail2ban (Topic 212.4)**:
  - Monitora i log (`/var/log/auth.log`, `/var/log/nginx/error.log`) tramite regex (`filter.d/`) e banna dinamicamente IP abusivi tramite `iptables`/`nftables` (`action.d/`).
  - **Regola d'oro**: non modificare mai `/etc/fail2ban/jail.conf` (sovrascritto dagli aggiornamenti); creare sempre **`/etc/fail2ban/jail.local`** (`bantime`, `findtime`, `maxretry`). Controllo: `fail2ban-client status sshd`.
- **PKI e OpenSSL**:
  ```bash
  # Generare chiave privata RSA 4096 + CSR (Certificate Signing Request)
  openssl req -newkey rsa:4096 -nodes -keyout server.key -out server.csr -subj "/CN=web.esempio.lab"

  # Generare certificato self-signed X.509 valido 365 giorni
  openssl req -x509 -newkey rsa:2048 -nodes -keyout self.key -out self.crt -days 365 -subj "/CN=web.esempio.lab"

  # Ispezionare scadenza e Subject/SAN di un certificato
  openssl x509 -in server.crt -noout -text
  openssl s_client -connect web.esempio.lab:443 -servername web.esempio.lab
  ```

---

## 6. Trappole d'Esame LPI (210–212)

1. **`required` vs `requisite` in PAM**: entrambi fanno fallire lo stack in caso di errore, ma `required` **continua** a eseguire i moduli rimanenti (evitando di rivelare all'attaccante quale controllo ha respinto il login), mentre `requisite` **esce subito**.
2. **`sufficient` dopo un `required` fallito**: se un modulo `required` precedente è fallito, un successivo `sufficient` che riesce **NON** salva lo stack — l'autenticazione fallirà comunque!
3. **`postmap` vs `newaliases` in Postfix**: modificare `/etc/postfix/virtual` o `/etc/postfix/transport` non ha effetto finché non esegui `postmap <file>` (crea il `.db`). Per `/etc/aliases` si usa `newaliases` (o `postalias /etc/aliases`).
4. **Open Relay in Postfix**: impostare `mynetworks = 0.0.0.0/0` o omettere `reject_unauth_destination` in `smtpd_relay_restrictions` trasforma il server in un open relay (blacklist immediata).
5. **`iptables` tabella `nat` vs `filter`**: `MASQUERADE` e `DNAT`/`SNAT` funzionano **solo** nella tabella `-t nat` (`POSTROUTING` per SNAT/MASQUERADE, `PREROUTING` per DNAT), mai nella tabella `filter`! Inoltre per il routing tra interfacce va abilitato `net.ipv4.ip_forward=1`.
6. **Fail2ban `jail.conf` vs `jail.local`**: personalizzare sempre `jail.local` (o `jail.d/*.local`), mai `jail.conf`.
7. **OpenVPN `tun` vs `tap`**: `tun` = Layer 3 (pacchetti IP, routing); `tap` = Layer 2 (frame Ethernet, bridging).
8. **Permessi `sssd.conf`**: `sssd` rifiuta categoricamente di avviarsi se `/etc/sssd/sssd.conf` non ha permessi **`0600`** di proprietà `root:root`.
