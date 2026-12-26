# Deep Dive Tecnico, Configurazioni Reali, Matrici Decisionali e Scenari d'Esame — CompTIA Security+ (SY0-701)

Questo documento integra i 5 capitoli del manuale con riferimenti operativi ad alta densità tecnica pensati specificamente per superare le domande situazionali e le **PBQ (*Performance-Based Questions*)** dell'esame **SY0-701**: sintassi CLI reale con flag verificati, file di configurazione completi, internals dei protocolli con diagrammi ASCII, matrici decisionali, trappole d'esame ricorrenti e playbook di troubleshooting passo-passo.

---

## 1. Sintassi CLI Essenziale per Audit, Diagnostica e Triage (SY0-701)

All'esame CompTIA Security+ (SY0-701) compaiono frequentemente output di terminale da interpretare in domande a scelta multipla e PBQ. Di seguito i comandi reali più rilevanti con i flag esatti.

### 1.1 OpenSSL — Verifica PKI, TLS, Catene di Certificati e Integrità

```bash
# Ispezionare protocollo negoziato, cipher suite, catena certificati e stato OCSP stapling
openssl s_client -connect app.esempio.it:443 -servername app.esempio.it -status -showcerts </dev/null

# Forzare la verifica del supporto TLS 1.3 (fallisce se il server non lo supporta)
openssl s_client -connect app.esempio.it:443 -servername app.esempio.it -tls1_3 </dev/null

# Verificare se un server accetta ancora protocolli deprecati (es. TLS 1.1)
openssl s_client -connect app.esempio.it:443 -tls1_1 </dev/null

# Estrarre Subject, Issuer, date di validità, numero di serie e SAN da un certificato PEM
openssl x509 -in server.crt -noout -subject -issuer -dates -serial -ext subjectAltName

# Verificare la catena di fiducia (Root + Intermediate -> Leaf)
openssl verify -CAfile root_ca.crt -untrusted intermediate_ca.crt server.crt

# Controllare che chiave privata e certificato abbiano lo stesso modulo/chiave pubblica
openssl x509 -in server.crt -pubkey -noout | openssl sha256
openssl pkey -in server.key -pubout | openssl sha256

# Calcolare un HMAC-SHA256 (Integrità + Autenticità con chiave condivisa)
openssl dgst -sha256 -hmac "ChiaveSegretaCondivisa" documento.pdf
```

### 1.2 DNS & Email Authentication (`dig`)

```bash
# Verificare record SPF (TXT sul dominio radice)
dig +short TXT esempio.it | grep "v=spf1"

# Verificare chiave pubblica DKIM (sostituire <selector> con il selettore nell'header DKIM-Signature)
dig +short TXT selector1._domainkey.esempio.it

# Verificare policy DMARC
dig +short TXT _dmarc.esempio.it

# Verificare presenza di record DNSSEC (DS, DNSKEY, RRSIG) e flag 'ad' (Authenticated Data)
dig +dnssec +multi esempio.it A
```

### 1.3 Rete, Socket, Packet Capture e Firewall Linux

```bash
# Elencare tutti i socket TCP/UDP in ascolto con PID e processo proprietario (triage live)
ss -tulnp

# Catturare traffico DNS (porta 53) e salvarlo in formato PCAP per analisi Wireshark
tcpdump -i eth0 -nn -s 0 -w /tmp/dns_capture.pcap port 53

# Catturare pacchetti SYN puri (utile per identificare anomalie di connessione o SYN flood)
tcpdump -i eth0 -nn 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'

# Ispezionare le regole attive di nftables con handle numerici
nft -a list ruleset

# Ispezionare le regole iptables con contatori pacchetti/byte e numeri di riga
iptables -L -n -v --line-numbers
```

### 1.4 Logging, FIM, Forensics e Vulnerability Discovery

```bash
# Consultare log systemd filtrati per servizio SSH nelle ultime 2 ore
journalctl -u sshd --since "2 hours ago" --no-pager

# Cercare eventi di audit Linux (auditd) relativi a modifiche su /etc/passwd o /etc/shadow
ausearch -k identity_changes -i

# Creare una baseline crittografica (FIM manuale) e verificarla successivamente
sha256sum /etc/passwd /etc/shadow /etc/ssh/sshd_config > /root/fim_baseline.sha256
sha256sum -c /root/fim_baseline.sha256

# Acquisizione forense bit-a-bit di una partizione (su supporto write-blocked) con calcolo hash
dd if=/dev/sdb1 of=/mnt/forensics/disk_image.raw bs=4M conv=noerror,sync status=progress
sha256sum /mnt/forensics/disk_image.raw > /mnt/forensics/disk_image.sha256

# Discovery autorizzata di porte e versioni servizi durante un audit interno (Asset Inventory)
nmap -sV -sC -p 22,80,443,445,3389 -oA audit_subnet 10.10.20.0/24
```

---

## 2. File di Configurazione Completi (Hardening & Architettura)

### 2.1 Nginx Reverse Proxy Hardened (TLS 1.3, OCSP Stapling, HSTS, CSP)

```nginx
# /etc/nginx/conf.d/app_hardened.conf
server {
    listen 80;
    server_name app.azienda.it;
    # Redirect permanente HTTP -> HTTPS
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name app.azienda.it;

    # Certificato leaf + catena intermedia (fullchain) e chiave privata protetta (chmod 600)
    ssl_certificate     /etc/ssl/certs/app.azienda.it.fullchain.pem;
    ssl_certificate_key /etc/ssl/private/app.azienda.it.key;

    # Solo protocolli moderni (disabilitati SSLv3, TLS 1.0, TLS 1.1)
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_prefer_server_ciphers on;
    ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305';

    # OCSP Stapling (riduce latenza e tutela la privacy dei client)
    ssl_stapling on;
    ssl_stapling_verify on;
    ssl_trusted_certificate /etc/ssl/certs/ca_chain.pem;
    resolver 9.9.9.9 1.1.1.1 valid=300s;
    resolver_timeout 5s;

    # Nascondere versione server (riduzione information disclosure)
    server_tokens off;

    # HTTP Security Headers (mitigazione XSS, Clickjacking, Downgrade, MIME Sniffing)
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none';" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    location / {
        proxy_pass http://10.20.30.15:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        # Forza flag sicuri sui cookie applicativi
        proxy_cookie_flags ~ secure httponly samesite=strict;
    }
}
```

### 2.2 Record DNS Completi per Email Security (SPF, DKIM, DMARC)

```dns
; 1. SPF: autorizza solo gli IP del mail gateway aziendale e Google Workspace; rifiuta tutto il resto (-all = Hard Fail)
azienda.it.                  3600 IN TXT "v=spf1 ip4:198.51.100.10/32 include:_spf.google.com -all"

; 2. DKIM: chiave pubblica RSA 2048-bit associata al selettore 's2026'
s2026._domainkey.azienda.it. 3600 IN TXT "v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA..."

; 3. DMARC: policy rigida 'reject' al 100%, allineamento stretto su DKIM (adkim=s) e SPF (aspf=s),
;           report aggregati (rua) e forensi (ruf) inviati al team SOC
_dmarc.azienda.it.           3600 IN TXT "v=DMARC1; p=reject; sp=reject; adkim=s; aspf=s; pct=100; rua=mailto:dmarc-agg@azienda.it; ruf=mailto:dmarc-forensic@azienda.it"
```

> **Dettaglio d'esame DMARC**: `p=` controlla il dominio principale, `sp=` controlla i sottodomini, `pct=` indica la percentuale di email a cui applicare la policy (utile durante il rollout graduale da `p=none` -> `p=quarantine` -> `p=reject`).

### 2.3 Regole Firewall Stateful (`nftables`) per Segmentazione DMZ & Implicit Deny

```nft
#!/usr/sbin/nft -f
# Policy Default-Deny (Implicit Deny) su traffico in ingresso e in transito

table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;
        iifname "lo" accept
        ct state established,related accept
        ct state invalid drop
        # SSH consentito solo dalla subnet Management / Bastion Host (VLAN 30)
        iifname "eth_mgmt" ip saddr 10.30.0.10/32 tcp dport 22 ct state new accept
        # Logging controllato prima del drop implicito
        limit rate 5/minute log prefix "NFT-INPUT-DROP: " flags all
    }

    chain forward {
        type filter hook forward priority 0; policy drop;
        ct state established,related accept
        ct state invalid drop
        # Internet -> DMZ Web Server (solo HTTPS 443)
        iifname "eth_wan" oifname "eth_dmz" ip daddr 172.16.10.20 tcp dport 443 ct state new accept
        # DMZ Web Server -> Internal DB (solo PostgreSQL 5432 verso singolo IP DB)
        iifname "eth_dmz" oifname "eth_lan" ip saddr 172.16.10.20 ip daddr 10.20.30.50 tcp dport 5432 ct state new accept
        # Divieto esplicito di traffico diretto WAN -> LAN DB (coperto comunque da policy drop)
        limit rate 5/minute log prefix "NFT-FWD-DROP: " flags all
    }
}
```

### 2.4 Forwarding Sicuro Log verso SIEM (`rsyslog` su TLS porta 6514)

```conf
# /etc/rsyslog.d/90-siem-tls.conf
global(
    DefaultNetstreamDriver="gtls"
    DefaultNetstreamDriverCAFile="/etc/ssl/certs/corp_ca.crt"
    DefaultNetstreamDriverCertFile="/etc/ssl/certs/host_client.crt"
    DefaultNetstreamDriverKeyFile="/etc/ssl/private/host_client.key"
)

# Inoltro affidabile TCP+TLS (porta 6514) con coda locale su disco in caso di down del SIEM
*.* action(
    type="omfwd"
    target="siem.azienda.local"
    port="6514"
    protocol="tcp"
    StreamDriver="gtls"
    StreamDriverMode="1"
    StreamDriverAuthMode="x509/name"
    StreamDriverPermittedPeers="siem.azienda.local"
    queue.type="LinkedList"
    queue.filename="siem_fwd_queue"
    queue.saveOnShutdown="on"
)
```

---

## 3. Internals, Protocolli e Architetture (Diagrammi ASCII)

### 3.1 Handshake TLS 1.3 (1-RTT) e Perfect Forward Secrecy (PFS)

TLS 1.3 rimuove gli algoritmi obsoleti (RSA key transport, CBC, SHA-1, RC4) e impone sempre lo scambio chiavi effimero (**ECDHE**), garantendo **Perfect Forward Secrecy** (la compromissione futura della chiave privata del server non consente di decifrare sessioni registrate in passato) e riducendo la latenza a **1 solo Round-Trip Time (1-RTT)**.

```
Client                                                              Server
  |                                                                   |
  | 1. ClientHello                                                    |
  |    (TLS 1.3, Cipher Suites AEAD, Key Share ECDHE pub_C, SNI)      |
  | ----------------------------------------------------------------> |
  |                                                                   |
  |                                       [Genera Key Share pub_S,    |
  |                                        deriva Handshake Keys]     |
  |                                                                   |
  | 2. ServerHello (Key Share pub_S, Cipher scelta)                   |
  |    {EncryptedExtensions}                                          |
  |    {Certificate + OCSP Stapling}                                  |
  |    {CertificateVerify (firma con priv_S)}                         |
  |    {Finished (HMAC handshake)}                                    |
  | <---------------------------------------------------------------- |
  |                                                                   |
  | [Verifica catena X.509, SAN, OCSP, firma;                         |
  |  deriva Application Traffic Keys AES-256-GCM]                     |
  |                                                                   |
  | 3. {Finished} + [Application Data cifrati]                        |
  | ----------------------------------------------------------------> |
  |                                                                   |
  | <================= Traffico Bidirezionale AEAD =================> |
```

### 3.2 Federazione: SAML 2.0 (SP-Initiated) vs OIDC su OAuth 2.0

```
=== SAML 2.0 (XML, Enterprise Web SSO) ===
[User Browser] --(1) GET /app--> [Service Provider (SP)]
[User Browser] <-(2) 302 Redirect con SAMLRequest-- [SP]
[User Browser] --(3) Login + MFA--> [Identity Provider (IdP)]
[User Browser] <-(4) HTML Form con SAMLResponse (XML firmato)-- [IdP]
[User Browser] --(5) POST SAMLResponse (Assertion)--> [SP]
[SP] verifica firma digitale IdP con certificato pubblico -> apre sessione!

=== OpenID Connect (OIDC) su OAuth 2.0 (JSON/JWT, Mobile/API/Web) ===
[Client App] --(1) Auth Request (scope=openid profile, PKCE challenge)--> [Authorization Server]
[User]       --(2) Autenticazione + Consenso---------------------------> [Authorization Server]
[Client App] <-(3) Authorization Code----------------------------------- [Authorization Server]
[Client App] --(4) Code + PKCE verifier (back-channel TLS)-------------> [Token Endpoint]
[Client App] <-(5) ID Token (JWT: chi è l'utente) + Access Token-------- [Token Endpoint]
[Client App] --(6) Bearer Access Token---------------------------------> [Resource Server / API]
```

### 3.3 Kerberos 5 (Active Directory — Porta TCP/UDP 88)

```
[Client]                                            [KDC: Key Distribution Center]
   |                                                (AS = Auth Service | TGS = Ticket Granting)
   | 1. AS-REQ (User ID + Timestamp cifrato con hash password)
   | ------------------------------------------------------> [AS]
   | 2. AS-REP (TGT cifrato con chiave krbtgt + Session Key TGS)
   | <------------------------------------------------------ [AS]
   |
   | 3. TGS-REQ (TGT + Authenticator + SPN del servizio richiesto)
   | ------------------------------------------------------> [TGS]
   | 4. TGS-REP (Service Ticket cifrato con chiave del Server)
   | <------------------------------------------------------ [TGS]
   |
   | 5. AP-REQ (Service Ticket + Authenticator) ----------> [Application / File Server]
   | 6. AP-REP (Accesso concesso; no contatto col KDC!) <--- [Application / File Server]
```

> **Nota SY0-701**: Kerberos richiede sincronizzazione oraria rigorosa (**NTP**, tolleranza di default **5 minuti**) per prevenire **Replay Attack** tramite timestamp.

### 3.4 IPsec (Tunnel vs Transport) e 802.1X NAC

```
=== IPsec Modes ===
Transport Mode (Host-to-Host):  [IP Header Orig] [ESP Header] [Payload TCP/UDP cifrato] [ESP Auth]
Tunnel Mode (Site-to-Site VPN): [Nuovo IP Header] [ESP Header] [IP Header Orig + Payload cifrati] [ESP Auth]
  * AH  (Protocol 51): solo Integrità e Autenticità (NO cifratura; incompatibile con NAT).
  * ESP (Protocol 50): Confidenzialità + Integrità + Autenticità (standard per VPN IPsec).
  * IKEv2 (UDP 500 / 4500 NAT-T): negozia le Security Associations (SA).

=== 802.1X Network Access Control (NAC) ===
[Supplicant] <--- EAPoL (L2) ---> [Authenticator] <--- RADIUS / EAP-TLS ---> [Authentication Server]
 (Endpoint)                        (Switch / AP)                               (RADIUS / ISE / NPS)
  * Finché l'autenticazione non riesce, la porta resta bloccata (o instradata in VLAN di quarantena).
```

---

## 4. Matrici Decisionali ("Quando usare X vs Y")

### 4.1 Autenticazione, Federazione e AAA

| Protocollo | Formato / Trasporto | Caso d'Uso Ideale (Parole Chiave d'Esame) | Differenza Chiave |
| :--- | :--- | :--- | :--- |
| **SAML 2.0** | XML su HTTPS | SSO Enterprise browser-based tra aziende/SaaS | Usa Assertion XML tra IdP e SP |
| **OAuth 2.0** | JSON / REST | **Autorizzazione delegata** ad API senza condividere password | Rilascia *Access Token*; **non** fa autenticazione da solo |
| **OIDC** | JSON / **JWT** | **Autenticazione** moderna per app mobile, SPA e cloud | Costruito sopra OAuth 2.0; aggiunge **ID Token (JWT)** |
| **Kerberos** | Ticket (TCP/UDP 88) | SSO interno in ambienti Windows Active Directory | Basato su KDC (TGT + Service Ticket) e NTP |
| **RADIUS** | UDP 1812 / 1813 | Accesso rete: Wi-Fi 802.1X, VPN, NAC | Cifra **solo la password**; combina Authentication+Authorization |
| **TACACS+** | TCP 49 | Amministrazione apparati di rete (router/switch Cisco) | Cifra l'**intero pacchetto**; separa **A-A-A** (controllo per comando) |

### 4.2 Dispositivi di Sicurezza di Rete

| Dispositivo | Direzione / Livello | Quando sceglierlo all'esame |
| :--- | :--- | :--- |
| **IDS** | Out-of-band (SPAN/TAP) | Serve visibilità e alert **senza** rischio di latenza o blocco traffico critico (es. OT/SCADA) |
| **IPS** | Inline (L3–L7) | Serve **bloccare attivamente** exploit e traffico malevolo in tempo reale |
| **WAF** | Inline (L7 HTTP/S) | Proteggere web app/API da **SQLi, XSS, CSRF, bot** e applicare *virtual patching* |
| **Forward Proxy / SWG** | Uscita (Client -> Internet) | Filtraggio URL dipendenti, blocco download malevoli, **TLS inspection in uscita** |
| **Reverse Proxy** | Ingresso (Internet -> Server) | Proteggere/nascondere server interni, **TLS offloading**, load balancing |
| **CASB** | Cloud / SaaS | Scoprire **Shadow IT**, applicare DLP e policy su applicazioni SaaS (M365, Box, Salesforce) |
| **Jump Server / Bastion** | Management | Unico punto hardened e auditable per amministrare server in DMZ o subnet isolate |

### 4.3 Controllo Accessi (Access Control Models)

| Modello | Chi decide i permessi? | Scenario Tipico d'Esame |
| :--- | :--- | :--- |
| **MAC** | Sistema / Policy centrale (etichette: Secret, Top Secret) | Militare, governativo, **SELinux**; nemmeno il proprietario può cambiare la classificazione |
| **DAC** | Proprietario dell'oggetto (*Owner*) | File system NTFS / Unix standard (`chmod`/`chown`) |
| **RBAC** | Ruolo lavorativo (*Job Function*) | Azienda con alto turnover: "assegna permessi al ruolo *Contabile*" |
| **ABAC** | Regole dinamiche multi-attributo | "Accesso consentito solo se `Reparto=Finance` AND `Orario=08-18` AND `Device=Managed`" |
| **Rule-Based** | Lista fissa di regole condizionali | ACL su router/firewall (`permit tcp ...`, `deny ip any any`) |

### 4.4 Sanitizzazione Supporti (NIST SP 800-88)

| Metodo | Tecnica | Supporto Target | Riutilizzabile? |
| :--- | :--- | :--- | :---: |
| **Clear** | Sovrascrittura logica (es. `shred`, `dd` con zeri) | HDD riutilizzati internamente | Sì |
| **Purge** | **Degaussing** (solo magnetici!) / **Cryptographic Erasure (Crypto-Shredding)** | HDD magnetici (degauss) / **SSD e Cloud** (crypto-shredding) | Dipende (degauss distrugge HDD) |
| **Destroy** | Triturazione (*shredding*), incenerimento, polverizzazione | Supporti dismessi con dati altamente classificati + *Certificate of Destruction* | No |

---

## 5. Edge-Case e Trappole d'Esame SY0-701 (High-Frequency Traps)

1. **Degaussing sugli SSD**: Il *degaussing* usa un campo magnetico e **NON funziona sugli SSD** (che usano memoria flash NAND). Per gli SSD usare **Cryptographic Erasure (Crypto-Shredding)** o distruzione fisica (*shredding/pulverizing*).
2. **RAID non è un Backup**: RAID (1, 5, 6, 10) protegge dalla **rottura hardware del disco** (Availability), **NON** protegge da ransomware, cancellazione accidentale o corruzione logica.
3. **OAuth 2.0 vs OIDC**: Se la domanda chiede **autenticazione** (identità utente, `ID Token` JWT), la risposta è **OIDC** (o OIDC su OAuth 2.0). Se chiede solo **autorizzazione delegata** ad API, la risposta è **OAuth 2.0**.
4. **Encrypting with Private vs Public Key**:
   - **Confidenzialità**: si cifra con la **chiave pubblica del destinatario** (solo il destinatario decifra con la propria privata).
   - **Firma Digitale (Integrità + Autenticità + Non-Ripudio)**: si firma l'hash con la **chiave privata del mittente** (chiunque verifica con la pubblica del mittente).
5. **Password Spraying vs Credential Stuffing**:
   - *Password Spraying*: 1–2 password comuni provate su **molti account** per evitare il lockout.
   - *Credential Stuffing*: coppie `email:password` rubate da **un altro data breach** e riutilizzate automaticamente.
6. **Containment prima di Eradication/Reimage**: Se una workstation è infetta e comunica con un C2, **non formattarla subito** e **non spegnerla** se servono prove forensi: prima **isola dalla rete (Containment)** e acquisisci i dati volatili (RAM, processi, connessioni).
7. **Full + Differential vs Full + Incremental**:
   - Ripristino più veloce tra i due: **Differential** (serve solo l'ultimo Full + l'ultimo Differential).
   - Backup quotidiano più veloce/leggero: **Incremental** (ma il ripristino richiede l'ultimo Full + *tutti* gli incrementali in sequenza).
8. **Salting vs Hashing vs Key Stretching**:
   - L'hash puro garantisce integrità, ma **SHA-256 non basta per le password** (è troppo veloce). Servono **Salting** (anti-rainbow table) + **Key Stretching** (`Argon2`, `bcrypt`, `scrypt`).
9. **Forward Proxy vs Reverse Proxy**:
   - Client interni -> Internet = **Forward Proxy** (o SWG).
   - Utenti Internet -> Web Server aziendali = **Reverse Proxy**.
10. **RTO vs RPO vs MTD**:
    - **RPO** guarda **indietro nel tempo** (quanti dati puoi permetterti di perdere -> frequenza backup).
    - **RTO** guarda **avanti nel tempo** (in quanto tempo devi tornare online; deve sempre essere $\text{RTO} \le \text{MTD}$).
11. **Data Owner vs Data Custodian**:
    - *Data Owner*: manager di business che classifica i dati e decide **chi** ha diritto di accesso.
    - *Data Custodian*: sistemista/DBA che implementa tecnicamente permessi, cifratura e backup.
12. **Risk Transfer ≠ Eliminazione Responsabilità**: Stipulare una *Cyber Insurance* trasferisce l'impatto **economico**, ma l'organizzazione resta comunque legalmente e reputazionalmente responsabile (es. sanzioni GDPR).

---

## 6. Playbook Operativi di Troubleshooting e Incident Response

### Playbook 1 — Troubleshooting Errore Certificato TLS / Handshake Fallito

1. **Identificare l'errore esatto** tramite `openssl s_client -connect host:443 -servername host -showcerts`.
2. **Controllare `Verify return code`**:
   - `10 (certificate has expired)`: certificato scaduto -> rinnovare via CSR/ACME e verificare automazione.
   - `20 (unable to get local issuer certificate)` o `21`: manca il certificato **Intermediate CA** nella catena inviata dal server -> configurare il file `fullchain.pem`.
   - `18 (self-signed certificate)`: certificato autofirmato in produzione -> sostituire con certificato emesso da CA fidata.
   - Errore *Hostname Mismatch* sul browser: il dominio richiesto non è presente nell'estensione **SAN (`subjectAltName`)** -> riemettere il certificato includendo tutti i FQDN nel SAN.
3. **Verificare protocollo e cipher**: se il client fallisce l'handshake, controllare che non stia richiedendo TLS 1.0/1.1 disabilitati o che il server non offra solo cipher deprecate.
4. **Verificare stato revoca**: controllare `-status` (OCSP Stapling) e sincronizzazione oraria NTP del server (un orologio sfasato fa apparire certificati validi come "not yet valid" o scaduti).

### Playbook 2 — Troubleshooting Email Spoofing & Allineamento DMARC

1. **Acquisire gli header completi dell'email sospetta** (`Authentication-Results`, `Received-SPF`, `DKIM-Signature`, `Return-Path`, `From`).
2. **Controllare SPF**: l'IP dell'ultimo server mittente (`Received:`) è incluso nel record TXT `v=spf1` del dominio indicato in `Return-Path` (Envelope From)? Verificare che non superi il limite di **10 DNS lookup** SPF (altrimenti `permerror`).
3. **Controllare DKIM**: la firma nell'header `DKIM-Signature` (`d=` dominio, `s=` selettore) supera la verifica con la chiave pubblica in `s._domainkey.d`?
4. **Controllare Allineamento DMARC**: affinché DMARC passi, almeno **uno** tra SPF o DKIM deve non solo superare la verifica tecnica, ma anche essere **allineato** con il dominio visibile nell'header `From:`.
5. **Rimedio progressivo**: partire con `p=none` per raccogliere report `rua` e identificare mittenti legittimi mancanti (es. CRM/newsletter), passare a `p=quarantine`, infine consolidare su `p=reject`.

### Playbook 3 — Triage & Containment di un Sospetto Ransomware (PICERL)

1. **Detection & Validation**: confermare gli IoC (alert EDR su cifratura massiva file, eliminazione Volume Shadow Copies `vssadmin`, note di riscatto, connessioni anomale verso IP esterni).
2. **Containment Immediato (Senza Spegnere!)**:
   - Isolare l'host dalla rete tramite **EDR Network Isolation** o disabilitazione porta switch/VLAN.
   - Revocare i token di sessione e disabilitare gli account coinvolti (inclusi eventuali account privilegiati compromessi).
   - Bloccare gli IoC di rete (IP/domini/hash) su NGFW, DNS resolver e EDR per prevenire la propagazione laterale (SMB 445, RDP 3389, WinRM 5985/5986).
3. **Acquisizione Forense (Order of Volatility)**:
   - Catturare memoria RAM, processi attivi, connessioni di rete e log di sicurezza; generare hash SHA-256 e compilare la **Chain of Custody**.
4. **Eradication**:
   - Identificare il vettore di accesso iniziale (es. VPN senza MFA, allegato phishing, server esposto non patchato) e chiuderlo.
   - Non fidarsi di una semplice "pulizia" antivirus su sistemi compromessi a livello amministratore: **reimage completo** da immagine golden verificata.
5. **Recovery & Lessons Learned**:
   - Ripristinare i dati da **backup offline/immutabili** verificati (precedenti al *dwell time* dell'attaccante), riattivare gradualmente con monitoraggio intensivo SIEM/EDR e svolgere il post-mortem.

### Playbook 4 — Triage Alert SIEM: *Impossible Travel* & Compromissione Cloud/IAM

1. **Correlare gli eventi**: verificare IP sorgente, geolocalizzazione, ASN, User-Agent, stato MFA e applicazioni accedute (es. login da Milano alle 10:00 e da un VPS estero alle 10:12).
2. **Escludere falsi positivi**: verificare se l'utente usa VPN aziendale, proxy ZTNA/SASE, iCloud Private Relay o roaming mobile.
3. **Verificare segnali di abuso**: controllare log di **MFA Fatigue** (decine di push rifiutate seguite da una accettata), registrazione di nuovi dispositivi MFA, creazione di regole di inoltro email nascoste o consenso ad app **OAuth malevole**.
4. **Containment IAM**:
   - Revocare **tutti i Refresh Token e le sessioni attive** nell'IdP (cambiare solo la password spesso non chiude le sessioni già autenticate!).
   - Forzare reset password, rimuovere metodi MFA e app OAuth non autorizzate, verificare regole di inbox forwarding.
5. **Hardening Preventivo**: migrare da MFA push/SMS a **MFA phishing-resistant (FIDO2 / WebAuthn / Passkey)** e abilitare policy **Conditional Access** (blocco geolocalizzazioni anomale e dispositivi non conformi).
