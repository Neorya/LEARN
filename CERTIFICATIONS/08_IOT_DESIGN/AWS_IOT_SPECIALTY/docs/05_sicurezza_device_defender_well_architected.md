# Dominio 5 — Sicurezza IoT con Device Defender & Well-Architected (18%)

## 1. AWS IoT Device Defender: Architettura Audit, Detect & Mitigate

**AWS IoT Device Defender** è il servizio di sicurezza continuo per flotte IoT articolato in tre pilastri: **Audit** (postura/configurazione), **Detect** (anomalie runtime) e **Mitigate** (risposta automatizzata).

```
                     +------------------------------------+
                     |       AWS IoT Device Defender      |
                     +---------+----------------+---------+
                               |                |
                +--------------+                +---------------+
                v                                               v
  +---------------------------+                   +---------------------------+
  |          AUDIT            |                   |          DETECT           |
  | (Check statici schedulati |                   | (Security Profiles:       |
  |  o on-demand su Account)  |                   |  Rule-Based & ML Detect)  |
  +-------------+-------------+                   +-------------+-------------+
                |                                               |
                | Finding (Non-compliant)                       | Alarm (Violation)
                v                                               v
  +---------------------------------------------------------------------------+
  |                    MITIGATION ACTIONS & ALERTING                          |
  |  - SNS / CloudWatch / Security Hub / EventBridge                          |
  |  - Add Things to Quarantine Thing Group (policy restrittiva)              |
  |  - Update Device Certificate -> REVOKED / INACTIVE                        |
  |  - Replace Default Policy Version (rimuove wildcard *)                    |
  |  - Enable IoT Logging / Publish Finding to SNS                            |
  +---------------------------------------------------------------------------+
```

---

## 2. Device Defender Audit (Postura e Compliance)

**Audit** esegue controlli automatici (giornalieri/settimanali o on-demand) sulle risorse AWS IoT per individuare misconfigurazioni di sicurezza.

### Principali Audit Checks da Conoscere per l'Esame

| Audit Check | Cosa Rileva | Rischio |
|---|---|---|
| `DEVICE_CERTIFICATE_SHARED_CHECK` | Lo stesso certificato X.509 è usato da più client/Thing contemporaneamente | Compromissione di un device compromette l'intera flotta; impossibile revocare selettivamente |
| `DEVICE_CERTIFICATE_EXPIRING_CHECK` | Certificati dispositivo in scadenza (default entro 30 gg) o già scaduti | Disconnessione massiva della flotta (outage) |
| `CA_CERTIFICATE_EXPIRING_CHECK` | CA privata in scadenza | Impossibilità di autenticare nuovi/esistenti dispositivi |
| `IOT_POLICY_OVERLY_PERMISSIVE_CHECK` | IoT Policies con wildcard `*` su `Action` o `Resource` (es. `iot:*` o `topic/*`) | Movimento laterale e spoofing tra dispositivi |
| `CONFLICTING_CLIENT_IDS_CHECK` | Due dispositivi connessi con lo stesso MQTT `clientId` (causano disconnessioni a vicenda) | DoS involontario o furto di identità |
| `REVOKED_DEVICE_CERTIFICATE_STILL_ACTIVE_CHECK` | Certificato marcato revocato ma ancora attivo in qualche stato | Accesso non autorizzato |
| `UNAUTHENTICATED_COGNITO_ROLE_OVERLY_PERMISSIVE_CHECK` | Ruoli Cognito unauthenticated con permessi IoT eccessivi | Esposizione pubblica del broker |
| `LOGGING_DISABLED_CHECK` | Logging AWS IoT Core disabilitato | Assenza di audit trail in caso di incidente |
| `INTERMEDIATE_CA_REVOKED_FOR_ACTIVE_DEVICE_CERTIFICATES_CHECK` | CA intermedia revocata ma cert figlio ancora attivo | Violazione catena di fiducia PKI |

```bash
# Abilitare la configurazione Audit account con notifica SNS
aws iot update-account-audit-configuration \
  --role-arn arn:aws:iam::123456789012:role/IoTDeviceDefenderAuditRole \
  --audit-notification-target-configurations '{
    "SNS": {
      "targetArn": "arn:aws:sns:eu-west-1:123456789012:iot-security-alerts",
      "roleArn": "arn:aws:iam::123456789012:role/IoTDeviceDefenderSNSRole",
      "enabled": true
    }
  }' \
  --audit-check-configurations '{
    "DEVICE_CERTIFICATE_SHARED_CHECK": {"enabled": true},
    "IOT_POLICY_OVERLY_PERMISSIVE_CHECK": {"enabled": true},
    "DEVICE_CERTIFICATE_EXPIRING_CHECK": {"enabled": true}
  }'

# Avviare un Audit on-demand
aws iot start-on-demand-audit-task \
  --target-check-names DEVICE_CERTIFICATE_SHARED_CHECK IOT_POLICY_OVERLY_PERMISSIVE_CHECK
```

---

## 3. Device Defender Detect: Rule-Based vs ML Detect

**Detect** monitora continuamente le metriche comportamentali della flotta confrontandole con un **Security Profile** applicato a un Thing Group (o a tutti i dispositivi registrati).

### Metriche Cloud-Side vs Device-Side

| Tipo Metrica | Come viene raccolta | Esempi |
|---|---|---|
| **Cloud-Side Metrics** | Raccolte automaticamente da AWS IoT Core (**zero modifiche al firmware!**) | `aws:num-authorization-failures`, `aws:num-messages-sent`, `aws:message-byte-size`, `aws:num-disconnects`, `aws:source-ip-address` |
| **Device-Side Metrics** | Richiede **Device Defender Agent** sul dispositivo che pubblica JSON su `$aws/things/<thingName>/defender/metrics/json` | `aws:listening-tcp-ports`, `aws:listening-udp-ports`, `aws:all-bytes-out`, `aws:num-packets-out`, `aws:destination-ip-addresses` |
| **Custom Metrics** | Metriche applicative inviate dal dispositivo (es. `cpu_temperature`, `failed_ssh_logins`) | Qualsiasi valore `number`, `string-list`, `ip-address-list` |

### Rule-Based Detect vs ML Detect ("Quando usare X vs Y")

| Caratteristica | Rule-Based Detect | ML Detect (Machine Learning) |
|---|---|---|
| **Configurazione** | Soglie statiche definite manualmente (es. `num-messages-sent > 100` in 5 min) | **Apprendimento automatico** della baseline comportamentale (richiede **14 giorni** di dati storici per il training iniziale, aggiornato quotidianamente) |
| **Sensibilità** | Regole esatte (es. porta TCP 22 aperta -> allarme immediato) | `confidenceLevel`: `LOW`, `MEDIUM`, `HIGH` |
| **Casi d'uso ideali** | Policy rigide/compliance (es. nessuna porta TCP in ascolto consentita, max payload 2 KB) | Flotte eterogenee o con pattern variabili (stagionalità, picchi diurni) per rilevare **botnet Mirai, data exfiltration, crypto-mining** senza dover calibrare soglie a mano |

```bash
# Creare un Security Profile con ML Detect + Rule-Based (porta TCP non autorizzata)
aws iot create-security-profile \
  --security-profile-name prod-ml-and-ports-profile \
  --security-profile-description "Rileva anomalie ML e porte TCP aperte" \
  --behaviors '[
    {
      "name": "NoListeningTCPPorts",
      "metric": "aws:listening-tcp-ports",
      "criteria": {
        "comparisonOperator": "in-port-set",
        "value": { "ports": [443] },
        "consecutiveDatapointsToAlarm": 1,
        "consecutiveDatapointsToClear": 1
      }
    },
    {
      "name": "MLBytesOutAnomaly",
      "metric": "aws:all-bytes-out",
      "criteria": {
        "mlDetectionConfig": { "confidenceLevel": "HIGH" },
        "consecutiveDatapointsToAlarm": 2,
        "consecutiveDatapointsToClear": 2
      }
    }
  ]' \
  --alert-targets '{
    "SNS": {
      "alertTargetArn": "arn:aws:sns:eu-west-1:123456789012:iot-detect-alerts",
      "roleArn": "arn:aws:iam::123456789012:role/IoTDeviceDefenderSNSRole"
    }
  }'
```

> **Trappola d'esame**:
> 1. Se un dispositivo mostra un picco improvviso di **connessioni outbound verso IP sconosciuti** o **porte TCP in ascolto**, servono le **Device-Side Metrics** (AWS IoT Core da solo non può vedere il traffico TCP/UDP del dispositivo verso altri host su Internet!).
> 2. **ML Detect** necessita di almeno **14 giorni** di dati per costruire il modello iniziale (e almeno 25.000 datapoint totali o 24h minime per alcuni profili). Se serve protezione dal Giorno 1, combina **Rule-Based** + **ML Detect**.

---

## 4. Mitigazione Certificati Compromessi & Quarantena

Quando Device Defender (o un SOC) rileva un dispositivo compromesso, la procedura standard di incident response su AWS IoT è:
1. **Quarantena (consigliata per forensics/ripristino)** tramite **Mitigation Action `ADD_THINGS_TO_THING_GROUP`**: sposta il Thing in un `quarantine-group` a cui è allegata una IoT Policy con `Effect: Deny` su tutti i topic di produzione (consentendo solo topic di diagnostica/OTA).
2. **Revoca immediata del certificato** tramite **`UPDATE_DEVICE_CERTIFICATE`** (`action: DEACTIVATE`) o `aws iot update-certificate --certificate-id <id> --new-status REVOKED`.
   - **Attenzione**: revocare il certificato impedisce *nuove* connessioni, ma **una connessione MQTT già stabilita resta aperta** finché non viene forzata la disconnessione (es. tramite policy `Deny` che invalida subito le azioni, o revocando e attendendo/forzando il drop della sessione, oppure usando `iot:Disconnect` / aggiornamento policy).
3. **Rotazione certificati via IoT Jobs**: prima della scadenza rilevata da `DEVICE_CERTIFICATE_EXPIRING_CHECK`, si invia un IoT Job che istruisce il device a generare una nuova coppia di chiavi / CSR, richiedere il nuovo certificato, testare la connessione e infine disattivare il vecchio certificato.

---

## 5. AWS Well-Architected Framework — IoT Lens

L'**IoT Lens** estende i 6 pilastri del Well-Architected Framework alle architetture IoT:

| Pilastro | Best Practice Specifiche IoT Lens |
|---|---|
| **Operational Excellence** | Fleet Indexing + Dynamic Thing Groups, canary OTA rollouts con `abortConfig`, logging strutturato CloudWatch v2 per Thing Group, CI/CD per componenti Greengrass v2 |
| **Security** | Identità X.509 univoca per dispositivo (mai cert condivisi), chiavi in Hardware Secure Element (TPM/PKCS#11), Policy Variables (`${iot:Connection.Thing.ThingName}`), TLS 1.2/1.3, Device Defender Audit + ML Detect, AWS Signer per firmware OTA |
| **Reliability** | **Reconnect con Exponential Backoff + Jitter** (evita *thundering herd* dopo un outage di rete), edge autonomy con Greengrass v2 / Stream Manager, Error Actions (DLQ SQS/S3) su tutte le IoT Rules, Dual-Bank A/B rollback su MCU |
| **Performance Efficiency** | Protocollo MQTT con Keep-Alive calibrato e payload binari/compressi (CBOR/Protobuf) o Topic Aliases MQTT 5.0; edge filtering & ML inference per ridurre latenza e banda |
| **Cost Optimization** | **Basic Ingest** (`$aws/rules/<ruleName>/...`) per bypassare il broker, Named Shadows per aggiornare solo sottoinsiemi piccoli, Data Firehose -> S3 Parquet + Lifecycle Glacier, FleetWise condition-based collection |
| **Sustainability** | Edge aggregation per ridurre trasmissioni radio/cellulari (risparmio batteria MCU), sleep mode profondi su FreeRTOS, right-sizing storage time-series (Timestream Memory -> Magnetic) |
