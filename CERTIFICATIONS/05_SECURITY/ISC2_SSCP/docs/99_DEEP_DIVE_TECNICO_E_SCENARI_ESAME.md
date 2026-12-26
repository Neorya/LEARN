# Deep Dive Tecnico, Configurazioni Reali, Matrici Decisionali e Trappole d'Esame (ISC2 SSCP)

Questo capitolo raccoglie il **riferimento operativo avanzato** per il *Security Practitioner* ISC2 SSCP: internals dei protocolli critici con diagrammi ASCII, comandi CLI reali con flag esatti, file di configurazione completi, matrici decisionali (*Quando usare X vs Y*), **Trappole d'Esame** ad alta frequenza nel test CAT e playbook di troubleshooting passo-passo.

---

## 1. Internals dei Protocolli e Architetture (Diagrammi ASCII)

### 1.1 Kerberos v5 — Flusso Completo di Autenticazione (TCP/UDP 88)

```text
+--------+                     +----------------------------------+                     +----------------+
| Client |                     |  KDC (Key Distribution Center)   |                     | App / File     |
| (User) |                     |  [AS: Auth Svc] [TGS: Ticket Svc]|                     | Server (SPN)   |
+---+----+                     +--------+----------------+--------+                     +--------+-------+
    |                                   |                |                                       |
    | 1. AS-REQ (User + Timestamp       |                |                                       |
    |    cifrato con hash pwd client)   |                |                                       |
    +---------------------------------->|                |                                       |
    |                                   | Verifica DB AD |                                       |
    | 2. AS-REP (Session Key TGS +      | & Clock <=5min |                                       |
    |    TGT cifrato con krbtgt)        |                |                                       |
    |<----------------------------------+                |                                       |
    |                                                    |                                       |
    | 3. TGS-REQ (TGT + Authenticator + SPN richiesto)   |                                       |
    +--------------------------------------------------->|                                       |
    |                                                    | Decifra TGT                           |
    | 4. TGS-REP (Service Session Key +                  | Genera Service Ticket                 |
    |    Service Ticket cifrato con chiave del Server)   |                                       |
    |<---------------------------------------------------+                                       |
    |                                                                                            |
    | 5. AP-REQ (Service Ticket + Authenticator con timestamp cifrato con Service Session Key)   |
    +------------------------------------------------------------------------------------------->|
    |                                                                                            |
    | 6. AP-REP (Opzionale: Mutual Authentication del server verso il client)                    |
    |<-------------------------------------------------------------------------------------------+
```

- **Attacchi Kerberos da conoscere per SSCP**:
  - **Kerberoasting**: l'attaccante richiede Service Ticket per SPN di account di servizio e tenta il cracking offline del ticket cifrato con la password dell'account (mitigazione: *gMSA* o passphrase > 25 caratteri + AES256).
  - **Pass-the-Ticket (PtT) / Golden Ticket**: compromissione dell'hash `krbtgt` permette di forgiare TGT arbitrari (mitigazione: doppia rotazione della password `krbtgt` a distanza di almeno 10 ore + Tiering Model AD).
  - **Clock Skew (`KRB_AP_ERR_SKEW`)**: se lo scarto temporale supera i **5 minuti**, l'autenticazione fallisce per proteggere da **Replay Attacks**.

---

### 1.2 IEEE 802.1X NAC con EAP-TLS (Layer 2 Access Control)

```text
+-------------------+          EAPOL (L2)          +--------------------+       RADIUS (UDP 1812)      +---------------------+
|    Supplicant     | <--------------------------> |   Authenticator    | <--------------------------> | Authentication Srv  |
|  (Laptop/Client)  |  Porta "Uncontrolled" solo   | (Switch / Wi-Fi AP)|   o RadSec (TCP 2083 TLS)    |  (RADIUS / ISE/NPS) |
+-------------------+  per traffico EAPOL          +--------------------+                              +---------------------+
                                                             |
                                           [Access-Accept]   |   [Access-Reject]
                                                             v
                                       +---------------------+---------------------+
                                       |                                           |
                           Apre porta "Controlled"                     Mantiene porta bloccata
                           + assegna VLAN aziendale                    o assegna VLAN di Quarantena
```

- **EAP-TLS** richiede certificati X.509 sia sul server RADIUS sia sul client (mutua autenticazione, resistente a Evil Twin e credential theft; standard per **WPA3-Enterprise**).
- **PEAP / EAP-TTLS** usano un certificato solo lato server per creare un tunnel TLS dentro cui viaggiano le credenziali client (MSCHAPv2/PAP).

---

### 1.3 IPsec — Anatomia del Pacchetto ESP in Modalità Tunnel vs Transport

```text
Pacchetto IP Originale:
+--------------+--------------+---------+
| Orig IP Hdr  | TCP/UDP Hdr  | Payload |
+--------------+--------------+---------+

ESP - Modalità TRANSPORT (Host-to-Host, l'header IP originale resta visibile):
+--------------+---------+--------------+---------+-------------+----------+
| Orig IP Hdr  | ESP Hdr | TCP/UDP Hdr  | Payload | ESP Trailer | ESP Auth |
+--------------+---------+--------------+---------+-------------+----------+
                         |<----------- Cifrato ---------->|
               |<------------- Autenticato (Integrità) ------------->|

ESP - Modalità TUNNEL (VPN Site-to-Site, l'intero pacchetto IP originale è cifrato):
+--------------+---------+--------------+--------------+---------+-------------+----------+
|  New IP Hdr  | ESP Hdr | Orig IP Hdr  | TCP/UDP Hdr  | Payload | ESP Trailer | ESP Auth |
+--------------+---------+--------------+--------------+---------+-------------+----------+
                         |<---------------- Cifrato ------------------->|
               |<------------------ Autenticato (Integrità) ------------------->|
```

- **Porte e Protocolli IPsec**:
  - **IKE / IKEv2**: `UDP 500` (negoziazione SA Phase 1 / Phase 2).
  - **NAT-T (NAT Traversal)**: `UDP 4500` (incapsula ESP in UDP per attraversare dispositivi NAT).
  - **ESP**: IP Protocol `50` (cifratura + integrità).
  - **AH**: IP Protocol `51` (solo integrità/autenticità, **incompatibile con NAT** perché firma anche l'header IP esterno!).

---

### 1.4 Architettura di Logging Sicuro (Syslog-TLS + SIEM + Storage WORM)

```text
[Endpoint / Server / Firewall]
   |-- auditd / rsyslog / WinEventLog
   |-- NTP Stratum 1/2 (UTC obbligatorio!)
   v
(Syslog over TLS - TCP 6514, Mutua Autenticazione mTLS)
   v
[Log Collector / Forwarder] ---> [SIEM Engine: Normalizzazione, Correlazione, UEBA] ---> [SOC / SOAR]
   |
   +---> [Archivio WORM / S3 Object Lock (Compliance Mode)]  <-- Immutabile per Forensics & Audit
```

---

### 1.5 Purdue Model per Segmentazione OT / ICS / SCADA (Dominio 7)

```text
+-------------------------------------------------------------------+
| Livello 5: Enterprise Network (Internet, Email, ERP)              |
| Livello 4: Enterprise IT (AD Corporate, Workstation Ufficio)      |
+============================= FIREWALL ============================+
| Livello 3.5: IDMZ (Industrial DMZ) - Jump Host, Patch/AV Proxy,   |
|              Historian Mirror (NO traffico diretto L4 <-> L3!)    |
+============================= FIREWALL ============================+
| Livello 3: Site Operations (SCADA Server, Historian, Eng. WS)     |
| Livello 2: Area Supervisory Control (HMI, Control Room)           |
| Livello 1: Basic Control (PLC, RTU, IED - protocolli Modbus/DNP3) |
| Livello 0: Physical Process (Sensori, Valvole, Attuatori)         |
+-------------------------------------------------------------------+
```

---

## 2. Matrici Decisionali ("Quando usare X vs Y")

### 2.1 Protocolli AAA: RADIUS vs TACACS+ vs Diameter

| Criterio | RADIUS | TACACS+ | Diameter |
| :--- | :--- | :--- | :--- |
| **Trasporto / Porta** | UDP 1812 (Auth), 1813 (Acct) | TCP 49 | TCP / SCTP 3868 |
| **Cifratura** | Solo attributo password (salvo RadSec/TLS 2083) | **Intero payload** cifrato | TLS / IPsec nativi |
| **Granularità AAA** | Combina Authentication + Authorization | **Separa** AuthN, AuthZ e Acct | Estensibile (AVP) |
| **Quando sceglierlo** | Wi-Fi 802.1X, VPN dial-in, NAC utenti | **Amministrazione CLI** di router/switch/firewall per singolo comando | Reti mobili 4G/5G/IMS, roaming carrier |

### 2.2 Federazione & Identity: SAML 2.0 vs OAuth 2.0 vs OIDC

| Criterio | SAML 2.0 | OAuth 2.0 | OpenID Connect (OIDC) |
| :--- | :--- | :--- | :--- |
| **Scopo Primario** | **SSO Web Enterprise** (AuthN + AuthZ) | **Autorizzazione Delegata** (accesso API) | **Autenticazione moderna** sopra OAuth 2.0 |
| **Formato Token** | XML firmato/cifrato (Assertion) | Access Token / Refresh Token (opaco o JWT) | **ID Token (JWT)** + Access Token |
| **Uso Tipico** | Portali B2B/Enterprise (Okta/Entra $\rightarrow$ SaaS) | App di terze parti che legge Google Drive/API | App Mobile, SPA, microservizi moderni |
| **Trappola d'Esame** | Richiede sincronizzazione NTP tra IdP e SP | **NON è un protocollo di autenticazione!** | Aggiunge `/userinfo` e `id_token` a OAuth 2.0 |

### 2.3 Modelli di Controllo Accessi: DAC vs MAC vs RBAC vs ABAC vs RuBAC

| Modello | Decisione Permessi | Pro | Contro / Limiti | Esempio Reale |
| :--- | :--- | :--- | :--- | :--- |
| **DAC** | Proprietario dell'oggetto | Flessibile, semplice | Rischio condivisione involontaria / Trojan eredita permessi | NTFS, `chmod`/`setfacl` |
| **MAC** | Sistema (Labels + Clearances) | Massima sicurezza, anti-leak | Rigido, alto overhead amministrativo | **SELinux**, AppArmor, sistemi classificati |
| **RBAC** | Ruoli aziendali (Admin) | Scalabile, ideale per turnover | *Role Explosion* in scenari complessi | Gruppi AD, AWS IAM Roles, `sudoers` |
| **ABAC** | Policy su attributi dinamici | Contestuale, ideale per **Zero Trust** | Policy più complesse da progettare/auditare | Conditional Access (ruolo + Paese + EDR ok + ora) |
| **RuBAC** | Regole fisse (if-then) | Veloce, deterministico | Non considera l'identità utente | ACL Firewall/Router, blocchi orari |

### 2.4 Application Security Testing: SAST vs DAST vs IAST vs SCA

| Strumento | Tipo Analisi | Fase SDLC | Cosa Trova Meglio | Limite Principale |
| :--- | :--- | :--- | :--- | :--- |
| **SAST** | White-box (codice sorgente fermo) | IDE / Commit / Build | SQLi, hardcoded secrets, buffer overflow | Alti falsi positivi; non vede config runtime |
| **SCA** | Analisi dipendenze / **SBOM** | Build / CI | Librerie open-source con CVE note (es. Log4j) | Non analizza il codice proprietario custom |
| **DAST** | Black-box (app in esecuzione) | Test / Staging | XSS riflesso, misconfigurazioni HTTP, auth bypass | Non indica la riga di codice; richiede app attiva |
| **IAST** | Gray-box (agente interno a runtime) | QA / Test automatici | Flussi taint end-to-end con pochissimi falsi positivi | Leggero overhead runtime; dipendente dal linguaggio |

### 2.5 Backup & Recovery Sites (Dominio 4)

| Strategia Backup | Cosa Copia | Tempo di Backup | Tempo di Ripristino | Cosa Serve per il Restore |
| :--- | :--- | :--- | :--- | :--- |
| **Full** | Tutto | Lento | **Veloce** | Solo l'ultimo Full |
| **Incremental** | Solo modifiche dall'ultimo backup (qualsiasi) | **Velocissimo** | **Lento** (catena) | Ultimo Full + **tutti** gli Incremental successivi |
| **Differential** | Tutte le modifiche dall'ultimo Full | Medio (cresce) | **Medio-Veloce** | Ultimo Full + **solo l'ultimo** Differential |

| Recovery Site | Tempo Avvio (RTO) | Costo | Dati Presenti |
| :--- | :--- | :--- | :--- |
| **Hot Site** | Minuti / Poche ore | Massimo | Replica continua / quasi real-time |
| **Warm Site** | Ore / 1–2 giorni | Medio | Hardware pronto; dati da ripristinare da backup |
| **Cold Site** | Settimane | Minimo | Solo edificio, corrente, HVAC (no server) |
| **Cloud DR (Pilot Light / Warm Standby)** | Minuti – Ore | Flessibile (Pay-per-use) | DB replicato, compute scalato via IaC al failover |

---

## 3. Riferimento CLI Esatto e File di Configurazione Reali

### 3.1 Hardening Access Control, PAM e Auditd su Linux

**Configurazione PAM Account Lockout (`/etc/security/faillock.conf`)**:
```ini
# Blocca l'account dopo 5 tentativi falliti in 15 minuti (900s) per 15 minuti
deny = 5
fail_interval = 900
unlock_time = 900
even_deny_root
root_unlock_time = 60
audit
```

**Regole `auditd` per File Integrity e Accountability (`/etc/audit/rules.d/sscp.rules`)**:
```bash
# Monitora modifiche a utenti, gruppi, password e sudoers (watch + key)
-w /etc/passwd -p wa -k identity_changes
-w /etc/shadow -p wa -k identity_changes
-w /etc/sudoers -p wa -k priv_esc_config
-w /etc/sudoers.d/ -p wa -k priv_esc_config
-w /etc/ssh/sshd_config -p wa -k sshd_hardening

# Monitora esecuzione di comandi privilegiati (execve come root)
-a always,exit -F arch=b64 -S execve -F euid=0 -k root_commands

# Rendi le regole immutabili fino al prossimo riavvio (-e 2)
-e 2
```

**Comandi CLI essenziali per Access Control, SELinux e Audit**:
```bash
# Verifica ACL estese (DAC granulare) e applica accesso in sola lettura a un auditor
setfacl -m u:auditor:r-- /var/log/app/finance.log
getfacl /var/log/app/finance.log

# Verifica modalità MAC (SELinux) e contesti di sicurezza
getenforce
ls -Z /var/www/html/
semanage port -l | grep http_port_t

# Interroga auditd per modifiche identità delle ultime 24h
ausearch -k identity_changes -ts today -i
aureport --auth --failed
```

### 3.2 Hardening Switch Layer 2 e TACACS+ (Cisco IOS)

```cisco
! --- 1. Disabilita DTP e isola la Native VLAN (Anti VLAN Hopping) ---
interface range GigabitEthernet0/1 - 24
 switchport mode access
 switchport access vlan 20
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable

interface GigabitEthernet0/48
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,20,30
 switchport nonegotiate

! --- 2. Port Security (Anti MAC Flooding) ---
interface range GigabitEthernet0/1 - 24
 switchport port-security
 switchport port-security maximum 2
 switchport port-security mac-address sticky
 switchport port-security violation restrict

! --- 3. DHCP Snooping + Dynamic ARP Inspection (Anti Rogue DHCP & ARP Spoofing) ---
ip dhcp snooping
ip dhcp snooping vlan 10,20,30
ip arp inspection vlan 10,20,30

interface GigabitEthernet0/48
 description Uplink verso DHCP Server legittimo
 ip dhcp snooping trust
 ip arp inspection trust

! --- 4. AAA con TACACS+ (TCP 49) ---
aaa new-model
tacacs server TACACS_CORE
 address ipv4 10.10.99.50
 key 7 <CHIAVE_SEGRETA_FORTE>
aaa authentication login default group tacacs+ local
aaa authorization commands 15 default group tacacs+ local
aaa accounting commands 15 default start-stop group tacacs+
```

### 3.3 Crittografia, PKI e TLS 1.3 (OpenSSL & Nginx)

**Comandi CLI OpenSSL per verifica TLS, PKI e Hash**:
```bash
# Verifica handshake TLS 1.3, catena certificati e OCSP Stapling di un server
openssl s_client -connect example.com:443 -tls1_3 -status -servername example.com

# Ispeziona dettagli X.509 (SAN, scadenza, Key Usage, algoritmo firma)
openssl x509 -in server.crt -noout -text | grep -E "Subject:|Issuer:|Not After|Signature Algorithm|DNS:"

# Verifica validità di un certificato rispetto alla catena CA
openssl verify -CAfile ca_chain.pem server.crt

# Cifratura AEAD autenticata / verifica integrità file con SHA-256
openssl dgst -sha256 -hmac "chiave_segreta" documento.pdf
```

**Configurazione Nginx TLS 1.3 + OCSP Stapling + Security Headers**:
```nginx
ssl_protocols TLSv1.3;
ssl_prefer_server_ciphers off;
ssl_stapling on;
ssl_stapling_verify on;
ssl_trusted_certificate /etc/ssl/certs/ca_chain.pem;
resolver 10.10.99.53 valid=300s;

add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self'; object-src 'none'" always;
```

### 3.4 Syslog Sicuro over TLS (rsyslog — TCP 6514)

```text
# /etc/rsyslog.d/99-siem-tls.conf
global(
    DefaultNetstreamDriver="gtls"
    DefaultNetstreamDriverCAFile="/etc/ssl/certs/siem-ca.pem"
    DefaultNetstreamDriverCertFile="/etc/ssl/certs/host-client.pem"
    DefaultNetstreamDriverKeyFile="/etc/ssl/private/host-client.key"
)
*.* action(
    type="omfwd"
    target="siem.corp.internal"
    port="6514"
    protocol="tcp"
    StreamDriverMode="1"
    StreamDriverAuthMode="x509/name"
    StreamDriverPermittedPeers="siem.corp.internal"
    queue.type="LinkedList"
    queue.filename="siem_fwd_queue"
    action.resumeRetryCount="-1"
)
```

---

## 4. Trappole d'Esame ISC2 SSCP (Top 15 High-Yield Traps)

1. **Mentalità SSCP vs CISSP**: allo SSCP ti chiedono *quale controllo implementare/configurare operativamente* (es. abilitare DAI + DHCP Snooping, configurare NTP, applicare parameterized queries), ma **sempre** nel rispetto di Change Management, autorizzazioni scritte e Code of Ethics.
2. **ISC2 Code of Ethics**: l'ordine dei 4 canoni è **assoluto**. *Protect society / human life* (Canone 1) batte *Act legally* (Canone 2), che batte *Service to principals/employer* (Canone 3), che batte *Advance the profession* (Canone 4).
3. **DNSSEC vs DoH/DoT**: **DNSSEC** garantisce *Integrity & Authenticity* (firme crittografiche), **NON** *Confidentiality*. Per cifrare le query DNS servono **DoH (443)** o **DoT (853)**.
4. **HMAC vs Firma Digitale**: entrambi garantiscono *Integrity* e *Authenticity*, ma **solo la Firma Digitale** fornisce **Non-Repudiation** (con HMAC entrambe le parti possiedono la stessa chiave segreta).
5. **OAuth 2.0 vs OIDC**: OAuth 2.0 è **Autorizzazione** delegata; **OIDC** aggiunge l'**Autenticazione** tramite ID Token (JWT).
6. **FAR vs FRR vs CER**: alzare la soglia di sensibilità biometrica **riduce il FAR** (più sicuro) ma **aumenta il FRR** (più falsi rifiuti). Un **CER più basso** indica un sensore più accurato.
7. **False Negative vs False Positive**: un *False Negative* (attacco reale non rilevato) è **sempre più pericoloso** per la sicurezza di un *False Positive* (falso allarme).
8. **Order of Volatility — Mai spegnere l'host compromesso!**: staccare la spina distrugge la RAM (chiavi di cifratura, fileless malware, socket attivi). **Isola dalla rete** (Containment) e acquisisci prima gli artefatti volatili.
9. **Formula BCP/DRP**: $\text{RTO} + \text{WRT} \le \text{MTD}$. Se $\text{MTD} = 8\text{h}$ e $\text{WRT} = 2\text{h}$, il tuo RTO massimo è $6\text{h}$, **non** $8\text{h}$!
10. **RPO determina la frequenza di backup/replica**, non la velocità di ripristino (che è l'RTO).
11. **IPS Fail-Open vs Fail-Closed**: *Fail-Open* lascia passare il traffico se l'IPS si guasta (privilegia **Availability**); *Fail-Closed* blocca tutto (privilegia **Security/Confidentiality**).
12. **AH vs ESP con NAT**: **AH** non funziona attraverso NAT perché autentica anche l'header IP esterno che il NAT modifica; usare **ESP + NAT-T (UDP 4500)**.
13. **AES-GCM Nonce Reuse**: riutilizzare lo stesso Nonce/IV con la stessa chiave in **AES-GCM** (o CTR) è **catastrofico** e permette di recuperare il plaintext e falsificare il tag di autenticazione.
14. **Credentialed vs Non-Credentialed Scan**: per avere meno falsi positivi/negativi e vedere patch mancanti a livello OS, serve una **Credentialed Scan** (con account dedicado *least privilege*).
15. **OT / ICS / SCADA**: **mai** lanciare scansioni attive aggressive o patch automatiche non testate su PLC in produzione; la priorità #1 è la **Safety** (sicurezza fisica), seguita da **Availability**.

---

## 5. Playbook di Troubleshooting Passo-Passo

### Playbook A — Fallimento Autenticazione Kerberos su Linux/AD
1. **Verifica errore**: `kinit user@CORP.LOCAL` restituisce `Clock skew too great` (`KRB_AP_ERR_SKEW`) o `Server not found in Kerberos database`.
2. **Controllo NTP/Orario**: esegui `chronyc tracking` e `timedatectl status`; verifica che lo scarto rispetto al Domain Controller sia $< 300$ secondi (5 minuti).
3. **Controllo DNS/SRV**: `dig _kerberos._tcp.corp.local SRV` e verifica risoluzione inversa PTR dell'host.
4. **Controllo Ticket & SPN**: esegui `klist -e` per verificare tipo di cifratura (AES256 vs RC4 deprecato) e scadenza TGT; lato AD verifica assenza di SPN duplicati (`setspn -X`).

### Playbook B — Errore Certificato TLS / Catena PKI Incompleta
1. **Ispezione handshake live**: `openssl s_client -connect app.corp.local:443 -servername app.corp.local -showcerts`.
2. **Verifica errori comuni**:
   - `unable to verify the first certificate`: manca il certificato della **Intermediate CA** nel bundle del server (`fullchain.pem`).
   - `certificate has expired`: rinnovo scaduto (implementare automazione ACME/PKI).
   - `Hostname mismatch`: il FQDN richiesto manca nell'estensione **SAN (Subject Alternative Name)** (il campo CN da solo è deprecato nei browser moderni).
3. **Verifica revoca**: controlla risposta OCSP con `-status` e raggiungibilità del CRL Distribution Point (CDP).

### Playbook C — Porta Switch in `err-disabled` per DAI / Port Security
1. **Identifica causa**: `show interfaces status err-disabled` e `show logging | include ARP|SECURITY`.
2. **Analisi sicurezza (NON riabilitare alla cieca!)**:
   - Se `psecure-violation`: verifica `show port-security interface Gi0/12` — un utente ha collegato uno switch non autorizzato o un attaccante sta facendo MAC Flooding.
   - Se `arp-inspection`: verifica `show ip dhcp snooping binding` — host con IP statico non registrato in DHCP (creare ARP ACL statica se legittimo) oppure attacco **ARP Spoofing** attivo.
3. **Remediation**: rimuovi il dispositivo non autorizzato / applica ARP ACL approvata, poi ripristina con `shutdown` seguito da `no shutdown`.

### Playbook D — Host Linux Sospetto Compromesso (IR Containment & Triage)
1. **Containment di rete (NO power-off!)**: isola l'host tramite console EDR o ACL firewall/VLAN di quarantena lasciando solo la sessione di management forense.
2. **Acquisizione volatile (RFC 3227)**: cattura `ss -tulnap`, `ps auxf`, `lsof -nP`, `/proc/<PID>/exe`, dump memoria RAM (es. LiME / AVML).
3. **Integrità e Chain of Custody**: calcola `sha256sum` di ogni artefatto, trasferisci su storage WORM e compila il modulo Chain of Custody.
4. **Analisi e Eradication**: identifica persistenza (`crontab`, `/etc/systemd/system`, `~/.ssh/authorized_keys`, `LD_PRELOAD`), revoca credenziali/chiavi compromesse, patcha il vettore d'ingresso.
5. **Recovery**: ricostruisci da golden image pulita (evita di "pulire" a mano un server con rootkit!), ripristina dati da backup verificato e attiva monitoraggio SIEM intensivo.
