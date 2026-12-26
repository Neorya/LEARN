# 04 — LPIC-2 (201/202-450): Networking Avanzato, DNS (BIND 9), Web Services e File Sharing

Questo capitolo copre integralmente il **Topic 205** (esame 201-450) e i **Topic 207, 208 e 209** (esame 202-450): networking Linux avanzato, server DNS autorevole e caching con BIND 9, Apache HTTP Server, Nginx reverse proxy/load balancer, Squid proxy, Samba 4 e NFSv3/NFSv4.

---

## 1. Networking Avanzato e Troubleshooting (Topic 205 — Peso 11)

### 1.1 Suite `iproute2`, VLAN (802.1Q), Bonding e Wireless
- **Indirizzi, Link, Routing e ARP/NDP**:
  ```bash
  ip -4 addr show dev eth0
  ip -6 addr add 2001:db8:1::10/64 dev eth0
  ip route add 10.20.0.0/16 via 192.168.1.254 dev eth0
  ip route get 8.8.8.8                  # Mostra rotta esatta, interfaccia e IP sorgente scelti
  ip neigh show                         # Tabella ARP (IPv4) e NDP (IPv6) — sostituisce arp -n
  ip neigh flush all
  ```
- **VLAN 802.1Q** (modulo kernel `8021q`):
  ```bash
  ip link add link eth0 name eth0.100 type vlan id 100
  ip addr add 10.100.0.10/24 dev eth0.100
  ip link set dev eth0.100 up
  ```
- **NIC Bonding / Teaming**: aggregazione di più interfacce fisiche (`bond0`) per ridondanza/throughput (modulo `bonding`; modalità comuni: `mode=0` balance-rr, `mode=1` active-backup, `mode=4` 802.3ad LACP).
- **Wireless**: `iw dev`, `iw dev wlan0 scan`, `iwconfig` (legacy), **`wpa_supplicant`** (`/etc/wpa_supplicant/wpa_supplicant.conf` per WPA2/WPA3).

### 1.2 Analisi Pacchetti e Diagnostica (`tcpdump`, `nmap`, `nc`, `ss`)
- **`tcpdump`** (cattura pacchetti con filtri BPF — *Berkeley Packet Filter*):
  ```bash
  # Cattura traffico DNS o HTTPS sull'interfaccia eth0 senza risolvere nomi (-n) e salva su file (-w)
  tcpdump -i eth0 -nn -w capture.pcap 'port 53 or (tcp and port 443 and host 192.168.1.50)'
  # Lettura file pcap con contenuto ASCII (-A) o hex+ASCII (-X)
  tcpdump -r capture.pcap -nn -A
  ```
- **`nmap`**:
  - `nmap -sS 192.168.1.0/24` (TCP SYN stealth scan — richiede root).
  - `nmap -sT` (TCP connect scan), `-sU` (UDP scan), `-sV` (service/version detection), `-O` (OS fingerprinting), `-sn` (ping sweep senza port scan).
- **Routing di pacchetti (IP Forwarding)**: per abilitare il forwarding tra interfacce Linux occorre impostare `net.ipv4.ip_forward = 1` (e `net.ipv6.conf.all.forwarding = 1` per IPv6) in `/etc/sysctl.d/99-forward.conf`.

---

## 2. Domain Name Server: BIND 9 (Topic 207 — Peso 8)

### 2.1 Architettura DNS e Tipi di Server BIND 9

```mermaid
flowchart LR
    C["Client Resolver (stub)"] -->|Query ricorsiva| R["Caching / Recursive Resolver"]
    R -->|Query iterativa| ROOT["Root Servers (.)"]
    R -->|Query iterativa| TLD["TLD Servers (.it / .com)"]
    R -->|Query iterativa| M["Authoritative Master (Primary)"]
    M -->|Zone Transfer AXFR/IXFR + TSIG| S["Authoritative Slave (Secondary)"]
```

- **Path di configurazione**:
  - Debian/Ubuntu: `/etc/bind/named.conf` (include `named.conf.options`, `named.conf.local`, `named.conf.default-zones`).
  - RHEL/CentOS/Fedora: `/etc/named.conf`, file di zona in `/var/named/`.

### 2.2 Configurazione Completa di `named.conf`

```text
// /etc/bind/named.conf.options (estratto)
acl "trusted" {
    127.0.0.0/8;
    192.168.10.0/24;
};

options {
    directory "/var/cache/bind";
    listen-on port 53 { 127.0.0.1; 192.168.10.10; };
    listen-on-v6 { ::1; };

    allow-query { any; };
    allow-recursion { trusted; };       // Mai aprire la ricorsione a "any" (attacchi DNS amplification!)
    allow-transfer { none; };           // Disabilita trasferimenti globali, consenti solo per zona

    forwarders { 1.1.1.1; 9.9.9.9; };
    forward first;                      // "first" prova i forwarder poi i root; "only" usa solo i forwarder
    dnssec-validation auto;
    version "not disclosed";            // Nasconde la versione di BIND (security through obscurity)
};
```

```text
// /etc/bind/named.conf.local
zone "esempio.lab" IN {
    type master;                        // "primary" nelle versioni più recenti
    file "/etc/bind/zones/db.esempio.lab";
    allow-transfer { 192.168.10.11; key "tsig-xfer-key"; };
    also-notify { 192.168.10.11; };
};

// Zona inversa per 192.168.10.0/24 (ottetti invertiti + .in-addr.arpa)
zone "10.168.192.in-addr.arpa" IN {
    type master;
    file "/etc/bind/zones/db.192.168.10";
    allow-transfer { 192.168.10.11; };
};
```

> Per un server **Slave** (`type slave;`), si specifica `masters { 192.168.10.10; };` e un percorso scrivibile dall'utente `bind`/`named` (es. `/var/cache/bind/db.esempio.lab`).

### 2.3 File di Zona Diretta e Inversa (Record SOA, NS, A, AAAA, MX, CNAME, PTR, TXT)

```dns
; /etc/bind/zones/db.esempio.lab
$TTL 86400
@       IN  SOA  ns1.esempio.lab. hostmaster.esempio.lab. (
                    2026113001 ; Serial (YYYYMMDDNN — DEVE crescere a ogni modifica!)
                    3600       ; Refresh (1h — frequenza controllo slave)
                    900        ; Retry (15m — ritentativo se master irraggiungibile)
                    1209600    ; Expire (14g — scadenza zona sullo slave)
                    3600 )     ; Negative Cache TTL (1h — cache NXDOMAIN)

; Name Servers
@       IN  NS      ns1.esempio.lab.
@       IN  NS      ns2.esempio.lab.

; Mail Exchanger (priorità più bassa = preferito!)
@       IN  MX  10  mail.esempio.lab.
@       IN  MX  20  mail2.esempio.lab.

; Record A / AAAA
ns1     IN  A       192.168.10.10
ns2     IN  A       192.168.10.11
mail    IN  A       192.168.10.20
web     IN  A       192.168.10.30
web     IN  AAAA    2001:db8:10::30

; CNAME (Alias — NON può coesistere con altri record sullo stesso nome!)
www     IN  CNAME   web.esempio.lab.

; TXT (SPF, DMARC, verifiche)
@       IN  TXT     "v=spf1 mx ip4:192.168.10.20 -all"
```

```dns
; /etc/bind/zones/db.192.168.10 (Zona inversa — record PTR)
$TTL 86400
@       IN  SOA  ns1.esempio.lab. hostmaster.esempio.lab. (
                    2026113001 3600 900 1209600 3600 )
@       IN  NS   ns1.esempio.lab.
10      IN  PTR  ns1.esempio.lab.
20      IN  PTR  mail.esempio.lab.
30      IN  PTR  web.esempio.lab.
```

> **Nota fondamentale sul punto finale (`.`)**: nei file di zona BIND, un FQDN senza punto finale viene concatenato automaticamente al `$ORIGIN` (es. `ns1.esempio.lab` diventerebbe `ns1.esempio.lab.esempio.lab.`). Inoltre nell'email SOA la `@` è sostituita da un punto (`hostmaster.esempio.lab.`).

### 2.4 Sicurezza DNS: TSIG, DNSSEC, Split-Horizon e Comandi `rndc`/`dig`
- **AXFR vs IXFR**: AXFR è il trasferimento completo di zona (TCP 53); IXFR è il trasferimento incrementale basato sul Serial.
- **TSIG** (*Transaction Signature*): autentica i trasferimenti di zona e gli aggiornamenti dinamici con chiave simmetrica HMAC generata da **`tsig-keygen`** (o `dnssec-keygen`).
- **DNSSEC**: garantisce autenticità e integrità delle risposte DNS tramite crittografia asimmetrica:
  - **ZSK** (*Zone Signing Key*): firma i record di zona (crea record **`RRSIG`** e **`NSEC`/`NSEC3`**).
  - **KSK** (*Key Signing Key*): firma il DNSKEY RRset; il suo hash (**`DS`** record) viene pubblicato nella zona padre (TLD).
  - Tool: `dnssec-keygen`, `dnssec-signzone`, `dnssec-dsfromkey`.
- **Validazione e controllo**:
  ```bash
  named-checkconf                              # Verifica sintassi named.conf
  named-checkzone esempio.lab /etc/bind/zones/db.esempio.lab
  rndc reload                                  # Ricarica configurazione e zone senza riavviare named
  rndc flush                                   # Svuota la cache del resolver
  dig @192.168.10.10 www.esempio.lab A +short
  dig @192.168.10.10 -x 192.168.10.30          # Query inversa (PTR)
  dig @192.168.10.10 esempio.lab AXFR          # Test trasferimento zona
  dig +dnssec +multiline esempio.lab DNSKEY
  ```

---

## 3. Web Services: Apache, Nginx e Squid (Topic 208 — Peso 11)

### 3.1 Apache HTTP Server (`httpd` / `apache2`)
- **Path principali**:
  - Debian/Ubuntu: `/etc/apache2/apache2.conf`, `sites-available/` + `sites-enabled/` (`a2ensite`, `a2dissite`, `a2enmod`, `a2dismod`).
  - RHEL/CentOS: `/etc/httpd/conf/httpd.conf`, `/etc/httpd/conf.d/*.conf`.
- **MPM (Multi-Processing Modules)**:
  - `prefork`: un processo per connessione, non thread-safe (legacy per vecchio `mod_php`).
  - `worker`: multi-processo + multi-thread.
  - `event` (default moderno): come `worker`, ma con gestione dedicata delle connessioni keep-alive (alte prestazioni).
- **VirtualHost HTTPS con `mod_ssl` e Redirect HTTP→HTTPS**:
  ```apache
  <VirtualHost *:80>
      ServerName app.esempio.lab
      Redirect permanent / https://app.esempio.lab/
  </VirtualHost>

  <VirtualHost *:443>
      ServerName app.esempio.lab
      DocumentRoot /var/www/app

      SSLEngine on
      SSLCertificateFile      /etc/ssl/certs/app.crt
      SSLCertificateKeyFile   /etc/ssl/private/app.key
      SSLProtocol             all -SSLv3 -TLSv1 -TLSv1.1

      <Directory /var/www/app>
          AllowOverride None
          Require all granted
      </Directory>

      ErrorLog  ${APACHE_LOG_DIR}/app_error.log
      CustomLog ${APACHE_LOG_DIR}/app_access.log combined
  </VirtualHost>
  ```
- **Verifica sintassi**: `apachectl configtest` (o `apache2ctl -t` / `httpd -t`), `apachectl -S` (mostra tutti i VirtualHost caricati).
- **Autenticazione HTTP Basic**: `htpasswd -c /etc/apache2/.htpasswd utente` con `AuthType Basic`, `AuthUserFile`, `Require valid-user`.

### 3.2 Nginx: Web Server, Reverse Proxy e Load Balancer (Topic 208.4)
Nginx usa un'architettura **event-driven asincrona non bloccante** (pochi worker process che gestiscono migliaia di connessioni simultanee). Configurazione: `/etc/nginx/nginx.conf`, `/etc/nginx/sites-available/` o `/etc/nginx/conf.d/*.conf`.

```nginx
upstream backend_pool {
    least_conn;                          # Algoritmi: round-robin (default), least_conn, ip_hash
    server 10.0.1.11:8080 weight=3;
    server 10.0.1.12:8080 max_fails=3 fail_timeout=30s;
    server 10.0.1.13:8080 backup;
}

server {
    listen 443 ssl http2;
    server_name api.esempio.lab;

    ssl_certificate     /etc/ssl/certs/api.crt;
    ssl_certificate_key /etc/ssl/private/api.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    location / {
        proxy_pass http://backend_pool;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
- Verifica e reload: **`nginx -t`** e **`nginx -s reload`** (o `systemctl reload nginx`).

### 3.3 Proxy Server con Squid (Topic 208.3)
Squid è un forward/caching proxy HTTP/HTTPS (porta default **TCP 3128**, file **`/etc/squid/squid.conf`**).
Le **ACL** definiscono condizioni; `http_access allow|deny` le applica in ordine top-down (la prima regola che matcha vince):

```text
http_port 3128
cache_dir ufs /var/spool/squid 2048 16 256

acl lan_ufficio src 192.168.10.0/24
acl orario_lavoro time MTWHF 08:30-18:30
acl siti_bloccati dstdomain .social.example .games.example

http_access deny siti_bloccati
http_access allow lan_ufficio orario_lavoro
http_access deny all
```
- Verifica configurazione: `squid -k parse`; inizializzazione directory cache: `squid -z`; reload: `squid -k reconfigure`.

---

## 4. File Sharing: Samba 4 e NFS (Topic 209 — Peso 8)

### 4.1 Samba 4 (SMB/CIFS — Peso 5!)
Samba implementa i protocolli SMB/CIFS (porte **TCP 445** e legacy NetBIOS 137-139) per la condivisione file/stampanti con client Windows e l'integrazione Active Directory.
- Demoni principali: **`smbd`** (file/print sharing e auth), **`nmbd`** (risoluzione nomi NetBIOS), **`winbindd`** (mappatura utenti/gruppi AD su Linux).
- Configurazione: **`/etc/samba/smb.conf`**.

```ini
[global]
    workgroup = CORP
    server string = Samba File Server
    security = user                     # Modalità standalone (o "ads" per membro Active Directory)
    map to guest = Bad User
    server min protocol = SMB2

[progetti]
    path = /srv/samba/progetti
    browseable = yes
    writable = yes
    valid users = @sviluppo
    create mask = 0660
    directory mask = 2770
    force group = sviluppo
```

- **Comandi Samba essenziali all'esame**:
  ```bash
  testparm                                     # Valida sintassi /etc/samba/smb.conf!
  smbpasswd -a mario                           # Aggiunge utente Linux al database password Samba
  pdbedit -L -v                                # Elenca account nel database Samba (tdbsam)
  smbclient -L //192.168.10.40 -U mario        # Elenca le share esposte dal server
  smbclient //192.168.10.40/progetti -U mario  # Client interattivo stile FTP
  smbstatus                                    # Mostra connessioni attive e file lock
  mount -t cifs //192.168.10.40/progetti /mnt/smb -o username=mario,uid=1000
  ```

### 4.2 NFS (Network File System — NFSv3 vs NFSv4)
- **NFSv3**: richiede **`rpcbind`** (porta 111) + `mountd`, `statd`, `lockd` su porte dinamiche (ostico per i firewall).
- **NFSv4**: usa una **singola porta TCP 2049** (niente `rpcbind` obbligatorio), supporta stateful locking, Kerberos (`sec=krb5p`) e una **pseudo-root** (`fsid=0`).
- Configurazione server: **`/etc/exports`** (ATTENZIONE: nessuno spazio tra client e parentesi `(`!):

```text
# /etc/exports
/srv/nfs/condivisa   192.168.10.0/24(rw,sync,no_subtree_check,root_squash)
/srv/nfs/backup      192.168.10.50(rw,sync,no_root_squash)
```

| Opzione `/etc/exports` | Significato |
| :--- | :--- |
| `ro` / `rw` | Sola lettura / lettura-scrittura |
| `sync` / `async` | `sync` risponde al client solo dopo scrittura su disco (sicuro, default); `async` prima (veloce ma rischioso) |
| `root_squash` (default) | Mappa UID 0 remoto (`root`) sull'utente anonimo (`nobody`/`nfsnobody`) per sicurezza |
| `no_root_squash` | Mantiene i privilegi di `root` remoto (pericoloso, usare solo su IP fidati) |
| `all_squash` | Mappa tutti gli utenti remoti su `nobody` (`anonuid`, `anongid`) |
| `no_subtree_check` | Disabilita la verifica dell'albero parent (migliora affidabilità e prestazioni) |

```bash
exportfs -ra                # Rilegge ed esporta tutte le voci in /etc/exports
exportfs -v                 # Mostra le esportazioni attive con tutte le opzioni
showmount -e 192.168.10.40  # Interroga le share esportate (NFSv3)
nfsstat -s / -c             # Statistiche RPC/NFS server e client
mount -t nfs4 192.168.10.40:/srv/nfs/condivisa /mnt/nfs
```

---

## 5. Trappole d'Esame LPI (205 & 207–209)

1. **Spazio prima delle parentesi in `/etc/exports`**: scrivere `/srv/data 192.168.1.0/24 (rw)` con uno spazio esporta `/srv/data` in **`ro` a `192.168.1.0/24`** E in **`rw` a TUTTO IL MONDO (`*`)**! Nessuno spazio tra rete e `(`!
2. **Punto finale nei file di zona BIND**: dimenticare il `.` finale in un `CNAME`, `NS`, `MX` o `PTR` causa la duplicazione del nome dominio (`www.esempio.lab.esempio.lab.`).
3. **Serial SOA non incrementato**: dopo aver modificato una zona BIND master, se non incrementi il **Serial** nel record SOA, gli server **slave** non scaricheranno mai l'aggiornamento!
4. **CNAME e altri record**: un record `CNAME` non può mai essere creato sull'apex della zona (`@`) né coesistere con altri record (`A`, `MX`, `TXT`) sullo stesso nome host.
5. **Ordine delle ACL in Squid**: mettere `http_access allow all` prima di una `deny` rende inefficaci tutte le regole successive; la prima regola che matcha termina la valutazione.
6. **Samba e utenti Linux**: un utente Samba (`smbpasswd -a mario`) **deve esistere anche come utente Linux** in `/etc/passwd` (anche con shell `/sbin/nologin`), e i permessi effettivi sono l'**intersezione più restrittiva** tra i permessi di `smb.conf` e i permessi del filesystem POSIX.
7. **Apache `Require` (2.4) vs `Order/Allow` (2.2)**: in Apache 2.4 la sintassi corretta è `Require all granted` / `Require ip 192.168.1.0/24` (non più `Order allow,deny`).
8. **Priorità MX**: nei record `MX`, il numero **più basso** indica la priorità **più alta** (`MX 10` viene provato prima di `MX 20`).
