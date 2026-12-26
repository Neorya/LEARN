# Dominio 1 — AWS IoT Core, Connettività & Provisioning (24%)

## 1. Architettura di AWS IoT Core e Protocolli Supportati

**AWS IoT Core** è il servizio gestito e serverless che funge da **Device Gateway** e **Message Broker** scalabile a milioni di dispositivi e miliardi di messaggi.

```
+-------------------+        mTLS (X.509) / SigV4 / Custom Auth        +------------------------+
|  Dispositivi IoT  | -----------------------------------------------> |   AWS IoT Core         |
| (MCU, Linux, GW)  |   MQTT 3.1.1 / MQTT 5.0 / HTTPS / WSS (443/8883) |  +------------------+  |
+-------------------+                                                  |  |  Device Gateway  |  |
                                                                       |  +--------+---------+  |
                                                                       |           v            |
                                                                       |  +------------------+  |
                                                                       |  |  Message Broker  |  |
                                                                       |  | (Pub/Sub Topics) |  |
                                                                       |  +---+----------+---+  |
                                                                       |      |          |      |
                                                                       |      v          v      |
                                                                       |  [Shadows]  [Rules Eng]|
                                                                       +------------------------+
```

### Matrice Protocolli, Porte e Autenticazione

| Protocollo | Porta | Autenticazione Supportata | QoS / Semantica | Caso d'Uso Tipico |
|---|---|---|---|---|
| **MQTT 3.1.1 / MQTT 5.0 over TLS** | `8883` | X.509 mTLS, Custom Authorizer (via ALPN) | QoS 0 (at most once), QoS 1 (at least once). **QoS 2 NON supportato** | Comunicazione bidirezionale persistente a basso overhead |
| **MQTT over TLS + ALPN** | `443` | X.509 mTLS (`ALPN: x-amzn-mqtt-ca`), Custom Auth (`ALPN: mqtt`) | QoS 0, QoS 1 | Reti aziendali/firewall che bloccano la porta 8883 |
| **MQTT over WebSockets (WSS)** | `443` | IAM SigV4, Amazon Cognito, Custom Authorizer | QoS 0, QoS 1 | Browser web, mobile app, client senza stack X.509 |
| **HTTPS (Publish-only)** | `443` | X.509 mTLS (porta 8443), IAM SigV4 (porta 443), Custom Auth | Solo `POST /topics/<topic>` (QoS 0/1) | Dispositivi ultra-semplici che inviano telemetria sporadica senza subscribe |

> **Trappola d'esame**: AWS IoT Core **non supporta MQTT QoS 2** (exactly once) né **Retained Messages** illimitati (i retained messages sono supportati con limiti precisi; in passato non lo erano, oggi sì, ma **QoS 2 causa disconnessione immediata del client**). Inoltre, con **HTTPS** un dispositivo può solo fare *publish*, **mai** *subscribe* (non può ricevere comandi push via HTTPS).

### Novità e Funzionalità Chiave MQTT 5.0 su AWS IoT Core
- **Session Expiry Interval** e **Message Expiry Interval** (TTL nativo sui messaggi).
- **Topic Aliases** (riduzione bandwidth sostituendo topic lunghi con interi a 2 byte).
- **User Properties** (metadati chiave-valore nell'header MQTT, accessibili nelle Rules Engine tramite `get_user_properties()`).
- **Request/Response Pattern** (`Response Topic` + `Correlation Data`).
- **Shared Subscriptions** (`$share/<GroupName>/<topicFilter>`): distribuisce i messaggi in load-balancing tra più consumer di uno stesso gruppo (utile per microservizi/gateway di ingestione).

### Endpoint Types & Custom Domains
- Endpoint dati gestito: `<prefix>-ats.iot.<region>.amazonaws.com` (usa certificati root **Amazon Trust Services - ATS**, obbligatori per nuovi deployment).
- **Domain Configurations (Custom Domains)**: permettono di usare un dominio proprietario (es. `iot.azienda.com`) con certificato ACM (server cert) e configurare **TLS Security Policy** (es. `IoTSecurityPolicy_TLS13_1_3_2022_10`), **Authorizer Config** e **Client Certificate Config** (es. validazione OCSP via Lambda per revoca certificati).

```bash
# Recuperare l'endpoint dati ATS dell'account
aws iot describe-endpoint --endpoint-type iot:Data-ATS

# Creare una Domain Configuration con Custom Domain e TLS 1.3
aws iot create-domain-configuration \
  --domain-configuration-name prod-iot-domain \
  --domain-name iot.example.com \
  --server-certificate-arns arn:aws:acm:eu-west-1:123456789012:certificate/abcd-1234 \
  --service-type DATA \
  --tls-config securityPolicy=IoTSecurityPolicy_TLS13_1_2_2022_10
```

---

## 2. Identità X.509, Custom Authorizers e Provisioning su Larga Scala

Ogni dispositivo autenticato con X.509 utilizza **Mutual TLS (mTLS)**: il dispositivo verifica il server AWS tramite Amazon Root CA 1, e AWS IoT Core verifica il certificato client (emesso da AWS IoT CA o da una **CA privata/aziendale** registrata).

### Confronto dei Metodi di Provisioning ("Quando usare X vs Y")

| Metodo | Requisito sul Dispositivo | CA Richiesta | Logica Custom (es. verifica ERP/DB) | Caso d'Uso Ideale |
|---|---|---|---|---|
| **Single Thing / Bulk Registration** (`StartThingRegistrationTask`) | Certificato pre-installato in fabbrica | AWS IoT CA o CA privata | Pre-generazione batch da S3 | Migrazione flotta esistente o piccoli lotti già dotati di cert |
| **JITP (Just-in-Time Provisioning)** | Certificato firmato dalla CA aziendale registrata | CA privata registrata con `autoRegistrationStatus=ENABLE` | **No** (solo Provisioning Template JSON dichiarativo) | Onboarding automatico a zero-codice quando il dispositivo si connette la prima volta |
| **JITR (Just-in-Time Registration)** | Certificato firmato dalla CA aziendale registrata | CA privata registrata (`autoRegistrationStatus=ENABLE`) | **Sì** (IoT Rule su `$aws/events/certificates/registered/<caCertId>` -> Lambda) | Quando serve validare seriale su DB esterno, chiamare API ERP o assegnare gruppi dinamici |
| **Fleet Provisioning by Claim** | **Claim Certificate** condiviso (limitato ai soli topic di provisioning) | AWS IoT CA (emette cert univoco al volo) | Sì, tramite **Pre-provisioning Hook (Lambda)** | Dispositivi fabbricati identici con immagine firmware unica; cert univoco generato al primo avvio |
| **Fleet Provisioning by Trusted User** | Nessun cert; l'utente autentica via mobile app (Cognito/IAM) e passa token temporaneo | AWS IoT CA | Sì, tramite Pre-provisioning Hook | Consumer IoT (smart home, elettrodomestici) configurati via app mobile |
| **Multi-Account Registration** | Certificato firmato da CA privata **senza** registrare la CA (SNI + `register-certificate-without-ca`) | CA privata (non necessariamente registrata su IoT Core) | Gestita esternamente | Flotte multi-account o con CA condivisa tra più account AWS |

### Flusso dettagliato: Fleet Provisioning by Claim
1. Il dispositivo si connette con il **Claim Certificate** (che ha una policy ristretta **solo** ai topic `$aws/certificates/create/...` e `$aws/provisioning-templates/<templateName>/provision/...`).
2. Il dispositivo pubblica su `$aws/certificates/create/json` (o `create-from-csr/json` se la chiave privata resta nell'HSM/TPM del dispositivo — **best practice sicurezza!**).
3. AWS IoT Core risponde su `.../accepted` con `certificatePem`, `privateKey` (se non CSR) e `certificateOwnershipToken`.
4. Il dispositivo pubblica su `$aws/provisioning-templates/<templateName>/provision/json` passando `certificateOwnershipToken` e `parameters` (es. `SerialNumber`).
5. (Opzionale) AWS IoT Core invoca la **Pre-provisioning Hook Lambda** (`allowProvisioning: true/false`, può arricchire `parameterOverrides`).
6. Il Provisioning Template crea il `Thing`, associa la IoT Policy di produzione e attiva il nuovo certificato.
7. Il dispositivo si disconnette e si riconnette usando il **nuovo certificato univoco**.

> **Trappola d'esame**: Se la domanda specifica che la **chiave privata non deve mai lasciare il dispositivo** (es. presenza di chip **TPM / Secure Element ATECC608A**), scegli **Fleet Provisioning con `CreateCertificateFromCsr`** (`$aws/certificates/create-from-csr/json`), **NON** `CreateKeysAndCertificate`.

### Flusso JITP vs JITR — Dettaglio Critico
Al primo tentativo di connessione TLS con un certificato firmato da una CA registrata:
- AWS IoT Core registra il certificato in stato `PENDING_ACTIVATION` e **chiude la prima connessione** (comportamento atteso: il client deve implementare retry con exponential backoff!).
- Con **JITP**, AWS esegue automaticamente il `provisioningTemplate` collegato alla CA, attiva il certificato (`ACTIVE`), crea Thing e attach Policy.
- Con **JITR**, AWS pubblica un evento sul topic `$aws/events/certificates/registered/<caCertificateId>`. Una IoT Rule attiva una **Lambda** che verifica il dispositivo, chiama `UpdateCertificate(ACTIVE)`, `CreateThing`, `AttachThingPrincipal`, `AttachPolicy`.

```bash
# Registrare una CA privata con JITP abilitato
aws iot register-ca-certificate \
  --ca-certificate file://rootCA.pem \
  --verification-certificate file://verificationCert.pem \
  --set-as-active \
  --allow-auto-registration \
  --registration-config file://jitp-template.json

# Creare un Fleet Provisioning Template con Pre-provisioning Hook Lambda
aws iot create-provisioning-template \
  --template-name prod-fleet-template \
  --provisioning-role-arn arn:aws:iam::123456789012:role/IoTFleetProvisioningRole \
  --template-body file://fleet-template.json \
  --pre-provisioning-hook targetArn=arn:aws:lambda:eu-west-1:123456789012:function:ValidateSerial \
  --enabled
```

### Custom Authorizers
Usati quando i dispositivi hanno meccanismi di autenticazione legacy (JWT custom, token proprietari, username/password MQTT):
- Una **Lambda Authorizer** riceve token/credenziali e restituisce un documento con `isAuthenticated`, `principalId`, `policyDocuments` (IoT Policy dinamica) e `refreshAfterInSeconds` / `disconnectAfterInSeconds`.
- Supportano la **verifica della firma digitale** del token (evitando di invocare la Lambda per token non firmati e riducendo costi DDoS).

---

## 3. IoT Policies, Policy Variables, Thing Types e Thing Groups

### Least-Privilege IoT Policy con Policy Variables
Le IoT Policies governano le azioni sul data plane (`iot:Connect`, `iot:Publish`, `iot:Subscribe`, `iot:Receive`, `iot:RetainPublish`, `iot:UpdateThingShadow`, `iot:GetThingShadow`).
Un errore gravissimo in produzione (e segnalato da Device Defender Audit) è usare wildcard `"Resource": "*"`. Si usano invece le **IoT Policy Variables**:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "iot:Connect",
      "Resource": "arn:aws:iot:eu-west-1:123456789012:client/${iot:Connection.Thing.ThingName}",
      "Condition": {
        "Bool": {
          "iot:Connection.Thing.IsAttached": "true"
        }
      }
    },
    {
      "Effect": "Allow",
      "Action": "iot:Publish",
      "Resource": "arn:aws:iot:eu-west-1:123456789012:topic/telemetry/${iot:Connection.Thing.ThingName}/*"
    },
    {
      "Effect": "Allow",
      "Action": "iot:Subscribe",
      "Resource": "arn:aws:iot:eu-west-1:123456789012:topicfilter/commands/${iot:Connection.Thing.ThingName}/#"
    },
    {
      "Effect": "Allow",
      "Action": "iot:Receive",
      "Resource": "arn:aws:iot:eu-west-1:123456789012:topic/commands/${iot:Connection.Thing.ThingName}/*"
    }
  ]
}
```

> **Trappola d'esame**: Nota la differenza tra i prefissi ARN nelle IoT Policies:
> - `iot:Connect` usa `...:client/<clientId>`
> - `iot:Subscribe` usa **`...:topicfilter/<filter>`** (può contenere `+` e `#`)
> - `iot:Publish` e `iot:Receive` usano **`...:topic/<topic>`**
> - Inoltre, **`iot:Subscribe` richiede sempre anche `iot:Receive`** sullo stesso topic per consegnare effettivamente i messaggi al client!

### Thing Types, Static Thing Groups, Dynamic Thing Groups e Billing Groups
- **Thing Type**: definisce uno schema di attributi ricercabili (max 3 `searchableAttributes` per Thing Type) e descrizione comune. Un Thing può avere **al massimo 1 Thing Type**.
- **Static Thing Group**: gerarchia fino a 7 livelli (parent -> child). Le IoT Policy allegate a un Thing Group vengono ereditate da tutti i Thing e sottogruppi. Un Thing può appartenere a più Static Thing Groups.
- **Dynamic Thing Group**: gestito automaticamente da **Fleet Indexing** tramite query (es. `attributes.firmwareVersion:1.2.* AND connectivity.connected:true`). **Non supporta gerarchie né allegare IoT Policies direttamente**, ma è ideale come target di **AWS IoT Jobs** (es. OTA rollout automatico a tutti i device con firmware vecchio).
- **Billing Group**: raggruppa Thing per cost allocation su AWS Cost Explorer (un Thing può appartenere a **1 solo Billing Group**).

```bash
# Creare un Dynamic Thing Group per dispositivi con batteria bassa o firmware obsoleto
aws iot create-dynamic-thing-group \
  --thing-group-name outdated-firmware-v1 \
  --query-string "attributes.fwVersion:1.0.* AND connectivity.connected:true"
```

### Credential Provider (Role Aliases)
Per consentire a un dispositivo IoT dotato di certificato X.509 di chiamare direttamente servizi AWS (es. caricare log o video su **Amazon S3** senza credenziali IAM statiche):
1. Si crea un **IAM Role** con policy `s3:PutObject` e trust policy verso `credentials.iot.amazonaws.com`.
2. Si crea un **IoT Role Alias** collegato a quel ruolo.
3. La IoT Policy del certificato concede `iot:AssumeRoleWithCertificate` sull'ARN del Role Alias.
4. Il dispositivo chiama l'endpoint `iot:CredentialProvider` via HTTPS mTLS e ottiene credenziali STS temporanee (`AccessKeyId`, `SecretAccessKey`, `SessionToken`).
