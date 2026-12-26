# Dominio 5: Security-by-Design, Provisioning & Ciclo di Vita Prodotto IoT (20%)

## 1. Threat Modeling IoT e OWASP IoT Top 10

A differenza dei server in data center, i dispositivi IoT operano in ambienti fisicamente non presidiati (*hostile physical environment*), dove l'attaccante può smontare il dispositivo, collegarsi a `UART`/`JTAG`/`SWD`, dumpare la memoria Flash esterna o intercettare il traffico RF.

### Superfici d'Attacco e Contromisure (OWASP IoT Top 10)
| Minaccia OWASP IoT | Esempio di Attacco Reale | Contromisura Security-by-Design |
| :--- | :--- | :--- |
| **I1: Weak/Hardcoded Passwords** | Botnet Mirai (`admin`/`admin` via Telnet) | Nessuna password di default; certificati X.509 univoci per dispositivo |
| **I2: Insecure Network Services** | Porte debug/SSH/Telnet aperte in produzione | Disabilitare servizi non necessari, firewall host-based, zero porte inbound |
| **I3: Insecure Ecosystem Interfaces** | API Cloud senza autorizzazione per device (IDOR) | RBAC/ACL stretti sul broker (il device `dev01` pubblica solo su `devices/dev01/#`) |
| **I4: Lack of Secure Update** | Firmware OTA scaricato via HTTP senza firma | OTA su TLS + firma digitale asimmetrica + anti-rollback counter |
| **I7: Insecure Data Transfer & Storage** | Credenziali Wi-Fi/chiavi in chiaro su Flash | **Flash Encryption (AES-XTS)** + TLS 1.3 / mTLS / DTLS in transito |
| **I10: Lack of Physical Hardening** | Dump firmware via JTAG/SWD o console UART | Disabilitare JTAG/SWD via eFuse/Option Bytes in produzione + Secure Boot |

---

## 2. Crittografia di Trasporto: TLS vs mTLS (Mutual TLS)

In un sistema IoT di produzione, **TLS monodirezionale** autentica solo il server (il broker Cloud), ma non prova l'identità del dispositivo (costringendo a usare username/password). **mTLS (Mutual TLS)** richiede l'autenticazione crittografica bidirezionale tramite certificati X.509:

```text
[IoT Device (Client)]                                   [IoT Broker / Cloud (Server)]
   |                                                                  |
   |--- 1. ClientHello (TLS 1.2/1.3, Cipher Suites) ----------------->|
   |<-- 2. ServerHello + Server Certificate + CertificateRequest -----|
   |    [Verifica Server Cert contro Root CA preinstallata]           |
   |--- 3. Client Certificate (Univoco per Device!) ----------------->|
   |--- 4. CertificateVerify (Firma sfida con Chiave Privata HSM) --->|
   |    [Verifica Client Cert contro Device CA + CRL/OCSP + CN=DevID] |
   |<== 5. Tunnel Cifrato (Session Key effimera ECDHE + AES-GCM) ====>|
```

### Perché Chiavi Univoche Per-Dispositivo (Per-Device Identity)?
- Se 100.000 dispositivi condividono la stessa chiave/certificato ("class key"), la compromissione fisica di **un solo** sensore permette di impersonare l'intera flotta e costringe a un costoso richiamo/re-keying globale.
- Con **chiavi asimmetriche ECDSA P-256 uniche per dispositivo** generate dentro un **Secure Element** (es. `ATECC608B`, `SE050`, TPM 2.0):
  1. La chiave privata **non lascia mai il silicio** (non leggibile nemmeno via JTAG o SPI sniffing).
  2. Se un dispositivo viene rubato, si **revoca solo il suo singolo certificato** (tramite CRL, OCSP o policy deny sul broker) senza impattare gli altri 99.999 dispositivi.

#### Comandi OpenSSL Reali per PKI IoT (CA + Certificato Dispositivo ECDSA)
```bash
# 1. Generare Root CA ECDSA P-256 (più veloce e leggera di RSA-2048 su MCU!)
openssl ecparam -name prime256v1 -genkey -noout -out rootCA.key
openssl req -x509 -new -nodes -key rootCA.key -sha256 -days 3650 \
  -subj "/CN=GTC-IoT-Root-CA" -out rootCA.crt

# 2. Generare chiave privata e CSR del singolo dispositivo (CN = Device ID univoco)
openssl ecparam -name prime256v1 -genkey -noout -out dev001.key
openssl req -new -key dev001.key -subj "/CN=dev001/O=FactoryFleet" -out dev001.csr

# 3. Firmare il certificato dispositivo con la Root CA
openssl x509 -req -in dev001.csr -CA rootCA.crt -CAkey rootCA.key -CAcreateserial \
  -out dev001.crt -days 730 -sha256

# 4. Verificare la catena di fiducia
openssl verify -CAfile rootCA.crt dev001.crt
```

> **Trappola d'esame**: Su microcontrollori con risorse limitate, si preferisce **ECC / ECDSA (`prime256v1` / P-256)** rispetto a **RSA-2048/3072**: una chiave ECC a 256 bit offre sicurezza equivalente a RSA-3072 ma con certificati molto più piccoli, handshake TLS più rapidi e minore consumo energetico della CPU.

---

## 3. Hardware Root of Trust, Secure Boot e Flash Encryption

La sicurezza software è inutile se un attaccante può modificare il firmware nella memoria Flash. Serve una **Chain of Trust** radicata nell'hardware (**RoT — Root of Trust**).

```text
[1. Immutable ROM Bootloader]  (Hardcoded nel silicio di fabbrica)
        |  Verifica firma del 2nd-stage bootloader usando Hash Chiave Pubblica in eFuse (OTP)
        v
[2. Signed 2nd-Stage Bootloader] (es. MCUboot / ESP-IDF Bootloader)
        |  Verifica firma digitale + Anti-Rollback Version Counter dell'App
        v
[3. Signed Application Firmware] (Esecuzione sicura + TLS/mTLS verso Cloud)
```

### Meccanismi Hardware Fondamentali
1. **OTP / eFuse (One-Time Programmable)**: bit fisici "bruciati" in fabbrica che memorizzano l'hash della chiave pubblica di Secure Boot, la chiave di Flash Encryption e i flag di blocco definitivo (`DIS_JTAG`, `DIS_DOWNLOAD_MODE`). Una volta bruciati non possono essere modificati.
2. **Secure Boot**: ad ogni accensione verifica crittograficamente la firma del bootloader e dell'applicazione. Se anche un solo bit è alterato, l'MCU rifiuta il boot.
3. **Anti-Rollback (Monotonic Counter)**: un contatore in eFuse impedisce il *downgrade attack* (un attaccante non può flashare una vecchia versione del firmware ufficialmente firmata ma affetta da una vulnerabilità nota).
4. **Flash Encryption**: cifra in modo trasparente la memoria Flash esterna (es. AES-256-XTS), impedendo la lettura del codice proprietario o delle chiavi tramite rimozione fisica del chip Flash (*chip-off attack*).
5. **ARM TrustZone-M (es. Cortex-M33 su STM32U5 / nRF9160)**: isola via hardware il *Secure World* (crypto, chiavi, boot) dal *Non-Secure World* (stack di rete, app applicativa).

---

## 4. Provisioning Sicuro su Scala Industriale

Come distribuire identità univoche a 50.000 dispositivi senza interventi manuali?

| Metodo di Provisioning | Come Funziona | Pro / Contro |
| :--- | :--- | :--- |
| **Factory Pre-Provisioning (HSM/SE)** | Il chipmaker (es. Microchip Trust&GO) inietta chiave/certificato in fabbrica in un Secure Element. | Massimo livello di sicurezza, zero esposizione in fabbrica terzista; costo unitario leggermente più alto. |
| **Just-in-Time Provisioning (JITP / Jitr)** | Al primo collegamento TLS con un certificato firmato dalla CA aziendale registrata nel Cloud, il Cloud auto-registra il device e gli assegna la policy. | Scalabilità altissima (AWS IoT / Azure DPS), richiede gestione sicura della Intermediate CA. |
| **Fleet Provisioning by Claim** | Il device nasce con un *Claim Certificate* temporaneo a permessi minimi; al primo boot richiede al Cloud un certificato permanente univoco e cancella il claim. | Ottimo quando la fabbrica non può generare PKI per-device; il claim cert va revocato dopo il batch. |
| **FIDO Device Onboard (FDO)** | Standard aperto zero-touch basato su *Ownership Voucher* crittografico legato al produttore fino all'acquirente finale. | Interoperabile multi-cloud, ideale per Edge Gateway industriali. |

---

## 5. Ciclo di Vita del Prodotto IoT (Lifecycle & Fleet Management)

Un prodotto IoT ha un ciclo di vita tipico di **5–15 anni** sul campo, gestito in 6 fasi formali:

1. **Design & Threat Modeling**: scelta MCU/SE, partizionamento A/B, conformità normativa (**EU Cyber Resilience Act - CRA**, **ETSI EN 303 645**, **NIST IR 8259**, **PSA Certified**).
2. **Manufacturing & Provisioning**: flashing firmware iniziale firmato, iniezione identità X.509, blocco debug (`JTAG/SWD`), bruciatura eFuse Secure Boot.
3. **Onboarding & Commissioning**: associazione sicura al tenant/utente (es. QR Code Matter/BLE con PIN monouso, JITP).
4. **Operation, Monitoring & Telemetry**: monitoraggio salute flotta (*heartbeat*, batteria, RSSI/SNR, errori di connessione), rotazione automatica dei certificati prima della scadenza (*Certificate Rotation*).
5. **Maintenance & OTA Management**: gestione vulnerabilità (**SBOM — Software Bill of Materials** per tracciare CVE in FreeRTOS/mbedTLS/OpenSSL), patch OTA firmate con rollout a ondate (Canary).
6. **Decommissioning & End-of-Life (EoL)**: revoca definitiva del certificato sul Cloud, cancellazione sicura (*crypto-shredding* / wipe NVS) dei dati utente e delle credenziali Wi-Fi prima dello smaltimento o rivendita.

### Esempio Policy Least-Privilege sul Broker (ACL Mosquitto / Concetto AWS IoT Policy)
```text
# ACL Mosquitto: ogni dispositivo autenticatosi via mTLS (CN = %c o %u)
# può pubblicare/sottoscrivere SOLO nel proprio namespace!
pattern readwrite devices/%u/telemetry
pattern read      devices/%u/commands
pattern readwrite devices/%u/shadow/#
```
Con questa regola, anche se `dev042` viene fisicamente violato, **non può** leggere i comandi o iniettare telemetria falsificata per `dev043` (*lateral movement prevention*).

> **Trappola d'esame**: La **rotazione dei certificati** (Certificate Rotation) deve essere progettata fin dal giorno 1: se i certificati dispositivo hanno validità 10 anni senza meccanismo di rinnovo OTA, o se scadono prima del rinnovo senza una finestra di *grace period* / dual-CA, l'intera flotta diventerà permanentemente irraggiungibile (*fleet bricking*).


---

## 6. Normative, Standard di Sicurezza IoT & Hardening Operativo

Nelle domande di livello *Expert* vengono spesso richiesti i riferimenti normativi internazionali per la conformità di un prodotto IoT sul mercato:

| Standard / Normativa | Ambito | Requisiti Chiave |
| :--- | :--- | :--- |
| **ETSI EN 303 645** | Consumer IoT (EU/Global) | Vietate password di default universali, canale vulnerabilità (CVD), aggiornamenti software sicuri, protezione dati personali |
| **EU Cyber Resilience Act (CRA)** | Tutti i prodotti con elementi digitali in UE | Security-by-design obbligatoria, **SBOM**, gestione vulnerabilità per tutto il ciclo di vita (min. 5 anni), notifica incidenti attivi entro 24 ore (ENISA) |
| **NIST IR 8259 / 8425** | Baseline federale USA IoT | Identità dispositivo, configurazione sicura, protezione dati, accesso logico, aggiornamenti software, logging cybersecurity |
| **PSA Certified (ARM)** | Certificazione hardware/firmware MCU | Livelli 1–3: Root of Trust hardware, isolamento Secure/Non-Secure (TrustZone-M), resistenza ad attacchi fisici side-channel |
| **IEC 62443** | Industrial IoT (OT / ICS / SCADA) | Segmentazione in **Zone e Conduits** (Purdue Model), hardening PLC/gateway industriali |

### Checklist di Hardening Prima del Rilascio in Produzione (Manufacturing Sign-Off)
1. **Debug & Interfacce Fisiche**: `JTAG`/`SWD` disabilitati permanentemente via eFuse/Option Bytes; console seriale UART di debug rimossa o solo read-only in produzione.
2. **Crittografia & Chiavi**: nessuna chiave privata, token API o password Wi-Fi hardcoded nel binario firmware; chiave privata generata e custodita dentro Secure Element/TPM/HSM.
3. **Boot & Storage**: Secure Boot v2 abilitato, Flash Encryption AES-XTS attiva, contatore Anti-Rollback inizializzato.
4. **Rete & Cloud**: zero porte TCP/UDP in ascolto sul dispositivo (solo connessioni outbound TLS 1.2/1.3 o DTLS); certificato server verificato con Root CA pinnata (o bundle CA aggiornabile via OTA); ACL broker *least-privilege* per Device ID (`%u`).
5. **OTA & SBOM**: partizioni A/B testate con rollback automatico forzato; SBOM in formato **CycloneDX** o **SPDX** generato automaticamente in pipeline CI/CD ad ogni release firmware.

### Comando Reale: Ispezione Certificato X.509 Dispositivo e Verifica Revoca (CRL)
```bash
# Ispezionare Common Name (Device ID), algoritmo ECDSA e date di scadenza
openssl x509 -in dev001.crt -noout -subject -dates -text | grep -E "Subject:|Not |Public Key Algorithm"

# Verificare che la chiave privata corrisponda esattamente al certificato
diff <(openssl x509 -in dev001.crt -pubkey -noout) <(openssl pkey -in dev001.key -pubout)

# Verificare un certificato contro Root CA + lista di revoca (CRL)
openssl verify -crl_check -CAfile rootCA.crt -CRLfile fleet.crl dev001.crt
```
