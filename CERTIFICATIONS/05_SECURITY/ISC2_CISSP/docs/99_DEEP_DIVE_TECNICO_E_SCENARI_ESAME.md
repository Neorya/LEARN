# Deep Dive Tecnico, Internals, Matrici Decisionali e Scenari d'Esame (ISC2 CISSP)

Questo capitolo avanzato integra gli 8 domini ufficiali CISSP con **architetture interne (diagrammi ASCII)**, **sintassi CLI reale con flag di verifica e audit**, **file di configurazione completi hardened**, **matrici decisionali ("Quando usare X vs Y")**, **trappole d'esame CAT** e **playbook di troubleshooting passo-passo**.

---

## 1. Internals e Architetture Critiche (Diagrammi ASCII)

### 1.1 Kerberos v5 — Flusso Crittografico Completo (Dominio 5)

Kerberos v5 (RFC 4120, **TCP/UDP 88**) utilizza esclusivamente crittografia **simmetrica** (AES-256-CTS-HMAC-SHA1-96 consigliato; evitare RC4/DES) e si basa su una terza parte fidata chiamata **KDC** (*Key Distribution Center*), composta da **AS** (*Authentication Server*) e **TGS** (*Ticket Granting Server*).

```
+--------+                      +---------------------------+                      +---------------+
| Client |                      |     KDC (Domain Ctrl)     |                      |  App Server   |
| (User) |                      |  [ AS ]           [ TGS ] |                      | (File/Web/DB) |
+---+----+                      +----+-----------------+----+                      +-------+-------+
    |                                |                 |                                   |
    | 1. AS-REQ (UserID + Timestamp  |                 |                                   |
    |    cifrato con hash pwd utente)|                 |                                   |
    +------------------------------->|                 |                                   |
    |                                |                 |                                   |
    | 2. AS-REP:                     |                 |                                   |
    |    a) SessionKey_TGS (cifrata con chiave utente) |                                   |
    |    b) TGT = {User, PAC, SessionKey_TGS, Exp}     |                                   |
    |       cifrato con chiave segreta KRBTGT          |                                   |
    |<-------------------------------+                 |                                   |
    |                                                  |                                   |
    | 3. TGS-REQ: TGT + SPN richiesto +                |                                   |
    |    Authenticator {User, TS} cifrato con SessKey_TGS                                  |
    +------------------------------------------------->|                                   |
    |                                                  |                                   |
    | 4. TGS-REP:                                      |                                   |
    |    a) SessionKey_Svc (cifrata con SessKey_TGS)   |                                   |
    |    b) Service Ticket (ST) cifrato con chiave App |                                   |
    |<-------------------------------------------------+                                   |
    |                                                                                      |
    | 5. AP-REQ: Service Ticket (ST) + Authenticator {User, TS} cifrato con SessionKey_Svc |
    +------------------------------------------------------------------------------------->|
    |                                                                                      |
    | 6. AP-REP (opzionale per Mutual Auth): Timestamp cifrato con SessionKey_Svc          |
    |<-------------------------------------------------------------------------------------+
```

- **Perché il doppio reset di `krbtgt` è obbligatorio dopo compromissione (Golden Ticket)?** Active Directory conserva la chiave corrente (`kvno N`) e la chiave precedente (`kvno N-1`) per evitare interruzioni durante la replicazione. Un singolo reset sposta la chiave compromessa in `N-1`, lasciando validi i Golden Ticket già emessi! Bisogna resettare `krbtgt`, attendere la replicazione completa (tipicamente > 10 ore / durata massima TGT), ed eseguire il **secondo reset**.
- **Clock Skew massimo**: **5 minuti (300 secondi)** di default. L'Authenticator contiene il timestamp per prevenire attacchi *Replay*: se NTP è fuori sincronia, l'autenticazione fallisce con `KRB_AP_ERR_SKEW`.

---

### 1.2 IPsec (AH vs ESP, Transport vs Tunnel) e IKEv2 (Dominio 4)

```
=== PACCHETTO IP ORIGINALE ===
+------------+-----------+---------+
| IP Header  | TCP/UDP   | Payload |
+------------+-----------+---------+

=== ESP TRANSPORT MODE (Host-to-Host: header IP originale visibile) ===
+------------+------------+-----------+---------+-------------+----------+
| IP Header  | ESP Header | TCP/UDP   | Payload | ESP Trailer | ESP Auth |
+------------+------------+-----------+---------+-------------+----------+
                          |<------- CIFRATO ------->|
             |<------------- AUTENTICATO -------------->|

=== ESP TUNNEL MODE (Site-to-Site VPN: intero pacchetto IP originale cifrato) ===
+---------------+------------+------------+-----------+---------+-------------+----------+
| Nuovo IP Hdr  | ESP Header | Orig IP Hdr| TCP/UDP   | Payload | ESP Trailer | ESP Auth |
+---------------+------------+------------+-----------+---------+-------------+----------+
                             |<----------- CIFRATO ------------->|
                |<---------------- AUTENTICATO -------------------->|
```

**Negoziazione IKEv2 (RFC 7296 — UDP 500, oppure UDP 4500 con NAT-T)**:
1. **`IKE_SA_INIT`** (2 messaggi): negozia algoritmi crittografici, esegue scambio **Diffie-Hellman** (PFS) e scambia nonce per creare il canale sicuro IKE SA.
2. **`IKE_AUTH`** (2 messaggi): autentica i peer (certificati X.509 o PSK) e crea la prima **Child SA (IPsec SA)** con il relativo **SPI** (*Security Parameter Index*).
- **Perché AH fallisce con il NAT?** *Authentication Header* (IP proto 51) calcola l'ICV includendo anche gli indirizzi IP dell'header esterno. Quando un router NAT modifica l'IP sorgente/destinazione, l'hash AH risulta invalido e il pacchetto viene scartato. **Soluzione**: usare **ESP (IP proto 50) + NAT-T (UDP 4500)**.

---

### 1.3 OIDC (Authorization Code + PKCE) vs SAML 2.0 (Dominio 5)

```
[App Mobile / SPA]           [Authorization Server / IdP]           [Resource API]
        |                                  |                               |
        | 1. /authorize + code_challenge   |                               |
        |    (SHA256 di code_verifier)     |                               |
        +--------------------------------->|                               |
        | 2. Login + MFA (FIDO2)           |                               |
        |<-------------------------------->|                               |
        | 3. Redirect con Authorization Code                               |
        |<---------------------------------+                               |
        | 4. POST /token (code + code_verifier)                            |
        +--------------------------------->|                               |
        | 5. ID Token (JWT, identità) +    |                               |
        |    Access Token (autorizzazione) |                               |
        |<---------------------------------+                               |
        | 6. GET /api/v1/orders (Authorization: Bearer <Access Token>)     |
        +----------------------------------------------------------------->|
```

- **PKCE (RFC 7636)**: protegge il flusso Authorization Code contro l'intercettazione del codice sui client pubblici (app mobile/SPA) senza richiedere un `client_secret` statico.
- **SAML 2.0 (XML)** usa il browser come tramite (*Front-Channel* HTTP POST Binding) per consegnare una **SAML Assertion** firmata dall'IdP al Service Provider (SP): eccellente per SSO web enterprise, poco adatto ad app mobile native e microservizi API.

---

### 1.4 Zero Trust Architecture (NIST SP 800-207) & TLS 1.3 (Dominio 3 & 4)

```
                    +-------------------------------------------+
                    |               CONTROL PLANE               |
                    |  +-------------------+  +--------------+  |
                    |  | Policy Engine (PE)|->| Policy Admin |  |
                    |  | (Trust Algorithm) |  |     (PA)     |  |
                    |  +---------+---------+  +------+-------+  |
                    +------------|-------------------|----------+
                                 | (Threat Intel,    | (Abilita/Revoca
                                 |  IAM, CDM, SIEM)  |  sessione)
+-----------+                    v                   v                 +----------------+
|  Subject  |  =======>  [ Policy Enforcement Point (PEP) ]  =======>  |   Enterprise   |
| (User+Dev)|   mTLS/    (Gateway / Micro-agent / ZTNA Proxy)          |    Resource    |
+-----------+   TLS 1.3                DATA PLANE                      +----------------+
```

**TLS 1.3 (RFC 8446 — 1-RTT Handshake)**:
- Rimuove tutti gli algoritmi non-PFS (RSA key transport statico) e non-AEAD (CBC, RC4, 3DES, SHA-1, MD5).
- Cipher suite obbligatoriamente AEAD: `TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256`, `TLS_AES_128_GCM_SHA256`.
- Il client invia già nel `ClientHello` la propria `key_share` ECDHE (es. `X25519`), consentendo al server di rispondere con `ServerHello` + certificato cifrato + `Finished` in **un solo Round-Trip (1-RTT)**.

---

## 2. Sintassi CLI Esatta con Flag Reali (Audit, Verifica e Hardening)

### 2.1 Crittografia, PKI e Verifica TLS 1.3 (`openssl`)

```bash
# 1. Verificare negoziazione TLS 1.3, cipher suite AEAD, PFS e OCSP Stapling su un endpoint
openssl s_client -connect portal.enterprise.local:443 \
  -servername portal.enterprise.local \
  -tls1_3 -status -brief

# 2. Ispezionare estensioni critiche X.509 v3 (Basic Constraints, Key Usage, SAN, Scadenza)
openssl x509 -in server.crt -noout -subject -issuer -dates \
  -ext basicConstraints,keyUsage,extendedKeyUsage,subjectAltName

# 3. Verificare la catena PKI completa (Root -> Intermediate -> Leaf) con controllo CRL
openssl verify -CAfile root_ca.crt -untrusted intermediate_ca.crt \
  -crl_check -CRLfile intermediate.crl server.crt

# 4. Calcolare digest SHA-256 e HMAC-SHA256 per integrità e autenticità
openssl dgst -sha256 evidence_image.raw
openssl dgst -sha256 -hmac "chiave_segreta_condivisa" transaction.json

# 5. Cifratura autenticata AES-256-CBC con PBKDF2 (100.000 iterazioni) e salt casuale
openssl enc -aes-256-cbc -pbkdf2 -iter 100000 -salt -in sensitive.tar -out sensitive.tar.enc
```

### 2.2 IAM, Kerberos, LDAP e Mandatory Access Control (MAC)

```bash
# 1. Ottenere TGT Kerberos v5 e ispezionare ticket, cifrari (enctype) e flag (F=Forwardable)
kinit -V auditor@CORP.LOCAL
klist -ef

# 2. Richiedere Service Ticket (ST) per un servizio specifico (verifica SPN)
kvno HTTP/erp.corp.local@CORP.LOCAL

# 3. Query sicura su directory LDAP con StartTLS obbligatorio (-ZZ) e certificato CA
ldapsearch -H ldap://dc01.corp.local:389 -ZZ -x \
  -D "cn=readonly,ou=ServiceAccounts,dc=corp,dc=local" -W \
  -b "dc=corp,dc=local" "(memberOf=cn=Domain Admins,cn=Users,dc=corp,dc=local)" cn sAMAccountName

# 4. Verificare controlli MAC (SELinux) e ACL granulari POSIX
sestatus
getenforce
ls -Z /var/www/html
getfacl /srv/finance/ledger.db
```

### 2.3 Rete, IPsec, DNSSEC e Sincronizzazione NTP

```bash
# 1. Verificare stato Security Associations (SA) e Policy IPsec sul kernel Linux
ip xfrm state
ip xfrm policy
swanctl --list-sas

# 2. Catturare traffico IPsec ESP (proto 50) e IKEv2/NAT-T (UDP 500/4500)
tcpdump -i eth0 -nn -v 'esp or udp port 500 or udp port 4500'

# 3. Verificare validazione crittografica DNSSEC (flag 'ad' = Authenticated Data)
dig +dnssec +multi isc2.org A
delv @9.9.9.9 isc2.org A

# 4. Verificare record SPF, DKIM e DMARC (anti-spoofing email)
dig +short TXT enterprise.com
dig +short TXT _dmarc.enterprise.com

# 5. Verificare sincronizzazione NTP (critica per Kerberos e correlazione SIEM)
chronyc tracking
chronyc sources -v
```

### 2.4 Sanitizzazione (NIST SP 800-88), Forensics e DevSecOps Supply Chain

```bash
# 1. Sanitizzazione SSD NVMe tramite Cryptographic Erase (NIST SP 800-88 Purge)
nvme format /dev/nvme1n1 --ses=2 --force

# 2. Acquisizione forense bit-a-bit con preservazione errori e calcolo hash immediato
dd if=/dev/sdb of=/mnt/evidence/disk_sdb.raw bs=4M conv=noerror,sync status=progress
sha256sum /mnt/evidence/disk_sdb.raw > /mnt/evidence/disk_sdb.raw.sha256

# 3. Verifica regole Linux Auditd (monitoraggio file critici e chiamate privilegiate)
auditctl -l
ausearch -k identity_changes -ts today | aureport -f -i

# 4. Generazione SBOM (CycloneDX), scansione SCA e verifica firma artefatti
syft dir:/opt/payfast-api -o cyclonedx-json=sbom.cdx.json
grype sbom:sbom.cdx.json --fail-on high
cosign verify --key cosign.pub registry.corp.local/payfast-api:v2.4.1
```

---

## 3. File di Configurazione Completi (Hardened & Compliance-Ready)

### 3.1 IPsec Site-to-Site IKEv2 Hardened (`/etc/swanctl/swanctl.conf`)

```ini
connections {
    hq-to-milan-branch {
        version = 2
        local_addrs  = 198.51.100.10
        remote_addrs = 203.0.113.20
        proposals = aes256gcm16-prfsha384-ecp384
        dpd_delay = 30s
        rekey_time = 3600s

        local {
            auth = pubkey
            certs = hq-vpn.crt
            id = "CN=hq-vpn.enterprise.local"
        }
        remote {
            auth = pubkey
            id = "CN=milan-vpn.enterprise.local"
        }
        children {
            net-to-net {
                local_ts  = 10.10.0.0/16
                remote_ts = 10.20.0.0/16
                mode = tunnel
                esp_proposals = aes256gcm16-ecp384
                rekey_time = 1800s
                dpd_action = restart
            }
        }
    }
}
```
> **Note CISSP**: `version = 2` (IKEv2), `auth = pubkey` (PKI X.509, superiore a PSK), `aes256gcm16` (AEAD), `ecp384` (PFS con curva ellittica), `mode = tunnel` (cifra l'intero pacchetto IP originale).

### 3.2 Kerberos v5 Client Hardened (`/etc/krb5.conf`)

```ini
[libdefaults]
    default_realm = CORP.LOCAL
    dns_lookup_realm = false
    dns_lookup_kdc = true
    ticket_lifetime = 8h
    renew_lifetime = 7d
    forwardable = true
    rdns = false
    clockskew = 300
    default_tgs_enctypes = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96
    default_tkt_enctypes = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96
    permitted_enctypes   = aes256-cts-hmac-sha1-96 aes128-cts-hmac-sha1-96

[realms]
    CORP.LOCAL = {
        kdc = dc01.corp.local:88
        kdc = dc02.corp.local:88
        admin_server = dc01.corp.local:749
    }
```
> **Note CISSP**: Disabilita completamente RC4/DES (mitiga *Kerberoasting* debole), configura KDC ridondati (elimina SPOF) e impone `clockskew = 300` (5 min).

### 3.3 Reverse Proxy TLS 1.3 + Security Headers (`/etc/nginx/conf.d/portal-tls.conf`)

```nginx
server {
    listen 443 ssl http2;
    server_name portal.enterprise.local;

    ssl_certificate     /etc/ssl/certs/portal-fullchain.crt;
    ssl_certificate_key /etc/ssl/private/portal.key;

    # Solo TLS 1.3 (PFS + AEAD nativi)
    ssl_protocols TLSv1.3;
    ssl_prefer_server_ciphers off;

    # OCSP Stapling (evita leak privacy verso CA e migliora latenza)
    ssl_stapling on;
    ssl_stapling_verify on;
    ssl_trusted_certificate /etc/ssl/certs/ca-chain.crt;

    # Defense-in-Depth HTTP Security Headers (Dominio 8)
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    add_header Content-Security-Policy "default-src 'self'; frame-ancestors 'none'; object-src 'none'" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    location / {
        proxy_pass https://backend_upstream;
        proxy_cookie_flags ~ secure httponly samesite=strict;
    }
}
```

### 3.4 Audit Logging per Accountability e Non-Repudiation (`/etc/audit/rules.d/cissp.rules`)

```text
# Monitoraggio modifiche a identità e credenziali (Dominio 5 & 7)
-w /etc/passwd -p wa -k identity_changes
-w /etc/shadow -p wa -k identity_changes
-w /etc/group -p wa -k identity_changes
-w /etc/sudoers -p wa -k privilege_escalation
-w /etc/sudoers.d/ -p wa -k privilege_escalation

# Monitoraggio modifiche a configurazione SSH e Auditd stesso
-w /etc/ssh/sshd_config -p wa -k sshd_hardening
-w /etc/audit/ -p wa -k audit_tampering

# Rende immutabili le regole fino al riavvio (previene disabilitazione da parte di attaccanti)
-e 2
```

---

## 4. Matrici Decisionali ("Quando usare X vs Y")

### 4.1 Modelli Formali di Sicurezza (Dominio 3)

| Esigenza / Scenario d'Esame | Modello Corretto | Regola / Meccanismo Chiave |
| :--- | :--- | :--- |
| Impedire fuga di segreti militari (**Confidentiality**) | **Bell-LaPadula (BLP)** | *No Read Up* + *No Write Down* ($\ast$-Property) |
| Proteggere l'integrità gerarchica dei dati (**Integrity**) | **Biba** | *No Read Down* + *No Write Up* ($\ast$-Integrity) |
| Integrità transazioni finanziarie/commerciali + SoD | **Clark-Wilson** | *Well-Formed Transactions*, *TP* su *CDI*, *Separation of Duties* |
| Evitare conflitti di interesse tra clienti concorrenti | **Brewer-Nash (Chinese Wall)** | Accesso dinamico basato sulla storia degli accessi |
| Bloccare canali nascosti (*Covert Channels*) tra livelli | **Non-Interference** | Azioni ad alto livello non osservabili da basso livello |

### 4.2 Sanitizzazione Supporti NIST SP 800-88 (Dominio 2)

| Tipo di Supporto | Riutilizzo Interno | Cessione / Leasing Esterno | Dati Top Secret / Supporto Guasto |
| :--- | :--- | :--- | :--- |
| **HDD Magnetico / Nastri** | Clear (sovrascrittura) | **Purge** (Degaussing o `ATA Secure Erase`) | **Destroy** (Triturazione/Incenerimento) |
| **SSD / NVMe / Flash** | Clear / Secure Erase | **Purge** (**Crypto-Shredding** + `NVMe Format`) — *MAI Degaussing!* | **Destroy** (Polverizzazione/Disintegrazione) |
| **Cloud Storage (S3 / EBS)** | Cancellazione + cifratura | **Purge** (**Crypto-Shredding** chiave KMS/HSM) | Crypto-Shredding + SLA distruzione fisica del CSP |

### 4.3 Protocolli IAM e Federazione (Dominio 5)

| Caso d'Uso | Protocollo Migliore | Motivazione Tecnica |
| :--- | :--- | :--- |
| SSO interno Active Directory su LAN | **Kerberos v5** | Ticket simmetrici, no password in chiaro in rete, mutua autenticazione |
| Accesso Wi-Fi 802.1X / VPN utenti remoti | **RADIUS** (+ RadSec/TLS) | Standard universale NAC/VPN, UDP 1812/1813 |
| Amministrazione CLI router/switch con audit per comando | **TACACS+** | TCP 49, cifra l'intero pacchetto, separa Authentication/Authorization/Accounting |
| SSO Enterprise tra Azienda e SaaS Web (es. Workday, Salesforce) | **SAML 2.0** | Assertion XML firmate tra IdP e SP |
| Delegare a un'app l'accesso a un'API senza dare la password | **OAuth 2.0** | Solo **autorizzazione** tramite Access Token |
| Autenticare utenti su App Mobile / SPA moderne | **OpenID Connect (OIDC)** | Layer di **autenticazione** (ID Token JWT) sopra OAuth 2.0 + PKCE |

### 4.4 Report di Attestazione e Test del Software (Dominio 6)

| Requisito | Scelta Corretta | Perché NON le alternative |
| :--- | :--- | :--- |
| Valutare efficacia controlli di sicurezza di un SaaS negli ultimi 12 mesi | **SOC 2 Type 2** | Type 1 è *point-in-time*; SOC 1 è solo finanziario; SOC 3 è sintesi pubblica |
| Trovare bug di sicurezza nel codice prima del build (Shift Left) | **SAST** | DAST richiede app in esecuzione; pentest è troppo tardivo/manuale |
| Trovare vulnerabilità runtime con bassissimi falsi positivi in QA | **IAST** | Combina agenti interni (codice) + traffico dinamico reale |
| Tracciare CVE e licenze nelle librerie open-source | **SCA + SBOM** | SAST/DAST analizzano il codice proprietario, non l'albero dipendenze |

### 4.5 Siti di Disaster Recovery e Strategie di Backup (Dominio 7)

| RTO Richiesto | Sito DR Consigliato | Strategia Replica Dati | Trade-off Costo / Rischio |
| :--- | :--- | :--- | :--- |
| **Minuti – Poche Ore** | **Hot Site** (o Cloud Active-Active) | **Database Shadowing** / Replica sincrona | Costo altissimo, RPO vicino a zero |
| **Ore – 1/2 Giorni** | **Warm Site** (o Cloud Pilot Light) | **Remote Journaling** / Electronic Vaulting | Miglior compromesso costo/velocità |
| **Settimane** | **Cold Site** | Backup offsite 3-2-1 immutabili | Costo minimo, lungo provisioning hardware |
| **Budget molto limitato** | **Reciprocal Agreement** | Backup offsite | Alto rischio: difficile da testare, conflitti di capacità/privacy |

---

## 5. Edge-Case e Top 12 Trappole d'Esame CISSP (Mentalità CAT)

1. **Il Tecnico vs il Risk Advisor**: Se una domanda chiede *"Qual è la PRIMA cosa che il CISO dovrebbe fare?"*, diffida delle azioni tecniche impulsive ("riconfigurare subito il firewall", "spegnere il server"). Valuta prima **Life Safety**, poi **Policy/Governance/Analisi del Rischio/Coinvolgimento Management-Legal**.
2. **Due Care vs Due Diligence**: Scrivere una policy o installare un controllo è **Due Care**; fare audit, penetration test o monitorare se il controllo funziona è **Due Diligence**.
3. **Fail Open vs Fail Closed**: Un firewall o un controllo d'accesso logico deve essere **Fail Closed (Fail Secure)**; una porta di emergenza antincendio di un data center deve essere **Fail Open (Fail Safe)** per **Life Safety**!
4. **CO₂ in Sala Server Presidiata**: Anche se la CO₂ è un estinguente di Classe C (elettrico), in un data center con personale presente è **vietata/pericolosa** perché sottrae ossigeno (viola Life Safety). Scegli **Clean Agents (FM-200 / Novec 1230)** o **Sprinkler Pre-Action**.
5. **Degaussing su SSD**: Il Degaussing funziona **solo** su supporti magnetici (HDD, nastri). Su SSD/NVMe non ha effetto: usa **Crypto-Shredding** (Purge) o **Distruzione fisica**.
6. **OAuth 2.0 per Autenticazione**: OAuth 2.0 gestisce **solo autorizzazione**. Se lo scenario richiede di autenticare l'utente, la risposta corretta è **OIDC** (o SAML 2.0 per SSO web enterprise).
7. **MPLS e IPsec AH per Confidenzialità**: Né MPLS né IPsec AH cifrano i dati! Per confidenzialità end-to-end serve **IPsec ESP (Tunnel Mode)** o TLS 1.3.
8. **Data Owner vs Custodian vs Controller**: Il **Data Owner** (business) decide classificazione e accessi; il **Custodian** (IT/DBA) applica tecnicamente le ACL; nel GDPR il **Data Controller** mantiene sempre l'*accountability* anche quando delega al **Data Processor**.
9. **Formula MTD**: Ricorda sempre $\text{RTO} + \text{WRT} \le \text{MTD}$. Se $\text{MTD} = 8\text{h}$ e $\text{WRT} = 2\text{h}$, l'RTO massimo consentito è **6 ore**, non 8!
10. **Order of Volatility (Spegnimento Server Compromesso)**: Spegnere subito un server compromesso distrugge la **RAM**, le connessioni di rete e le chiavi in memoria. Isola prima a livello di rete (Containment) e acquisisci la memoria volatile.
11. **Dati di Produzione in Dev/Test**: Mai copiare dati reali PII/PCI in ambienti di sviluppo o QA. Usa dati sintetici, anonimizzazione o static data masking.
12. **Risk Acceptance e Costo dei Controlli**: Un controllo il cui costo annuo (`ACS`) supera il beneficio annuo ($\text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}}$) va **scartato** (salvo obblighi normativi o Life Safety). L'accettazione formale del rischio residuo spetta al **Senior Management**, non al CISO.

---

## 6. Playbook di Troubleshooting e Decision-Making Passo-Passo

### Playbook 1 — Fallimento Autenticazione Kerberos v5 (`KRB_AP_ERR_SKEW` / `KDC_ERR_S_PRINCIPAL_UNKNOWN`)
1. **Verificare sincronizzazione oraria (NTP)**: eseguire `chronyc tracking` sul client e sul KDC. Se lo scarto supera **300 secondi (5 min)**, risincronizzare NTP.
2. **Ispezionare ticket e cifrari**: eseguire `klist -ef` per verificare scadenza del TGT e compatibilità degli `enctype` (es. client che richiede RC4 disabilitato sul KDC $\rightarrow$ allineare su `aes256-cts-hmac-sha1-96`).
3. **Verificare SPN e DNS**: testare `kvno HTTP/app.corp.local` e verificare assenza di SPN duplicati e risoluzione DNS diretta/inversa coerente.
4. **Verificare connettività porta 88 (TCP/UDP)**: i ticket con molti gruppi AD (PAC grande) superano il limite MTU UDP e richiedono **TCP 88** aperto sul firewall.

### Playbook 2 — Tunnel VPN IPsec Site-to-Site non si stabilisce dietro NAT
1. **Verificare protocolli e porte sul firewall**: consentire **UDP 500** (IKEv2), **UDP 4500** (NAT-T) e **IP Protocol 50 (ESP)**.
2. **Controllare che NON sia configurato AH**: in presenza di NAT, AH fallisce sempre la verifica di integrità sull'header IP esterno $\rightarrow$ migrare a **ESP Tunnel Mode**.
3. **Confrontare proposte IKE/ESP**: eseguire `swanctl --list-sas` e controllare i log per mismatch su algoritmo di cifratura, gruppo DH (PFS) o Traffic Selectors (`local_ts`/`remote_ts`).
4. **Verificare certificati e MTU**: controllare scadenza/catena X.509 (`openssl verify`) e ridurre il TCP MSS (es. `1360` byte) per evitare frammentazione ESP.

### Playbook 3 — Risposta a Compromissione / Data Breach (PICERL + Governance)
1. **Life Safety & Triage (0–15 min)**: escludere impatti fisici; validare l'alert sul SIEM e determinare lo scope (asset coinvolti, classificazione dati).
2. **Containment & Preservazione Prove (15–60 min)**: isolare VLAN/host via EDR **senza spegnere** i sistemi critici; acquisire RAM/connessioni (*Order of Volatility*); avviare **Chain of Custody** con hash SHA-256.
3. **Escalation Governance & Legal (entro 1–2 ore)**: attivare Crisis Management Team (CISO, Legal, DPO, Senior Management, PR); emettere **Legal Hold**; avviare timer **72 ore GDPR** se coinvolti dati personali UE.
4. **Eradication & Recovery**: chiudere il vettore iniziale (patch, revoca credenziali, doppio reset `krbtgt` se AD compromesso); ripristinare su ambiente pulito da backup immutabili verificando **RPO** e **RTO + WRT $\le$ MTD**.
5. **Lessons Learned (entro 5–10 giorni)**: post-mortem formale *blameless*, aggiornamento IR Plan, DRP, controlli preventivi e KRI per il Board.

### Playbook 4 — Gestione Vulnerabilità Critica (Zero-Day) in Produzione
1. **Identificazione Asset (SBOM + CMDB)**: interrogare gli **SBOM** aziendali e l'inventario asset per individuare istantaneamente i sistemi esposti.
2. **Valutazione Rischio Contestuale**: combinare gravità tecnica (**CVSS**), probabilità di sfruttamento (**EPSS / KEV**) e criticità di business dell'asset (esposto a Internet? dati *Restricted*?).
3. **Compensating Control Immediato**: se la patch non è disponibile o richiede test, applicare controlli compensativi (virtual patching su WAF, microsegmentazione, disabilitazione feature vulnerabile).
4. **Emergency Change Management (ECAB)**: testare la patch in staging, ottenere approvazione **ECAB**, applicare con piano di rollback documentato e verificare con scansione autenticata post-remediation.
