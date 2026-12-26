# Capitolo 2 — Device Provisioning Service (DPS) & Gestione del Ciclo di Vita

> **Peso d'esame AZ-220**: ~20–25% (Provision and Manage Devices)

**Azure IoT Hub Device Provisioning Service (DPS)** è un servizio helper per IoT Hub che abilita il **zero-touch, just-in-time provisioning** verso il giusto IoT Hub senza intervento umano, permettendo di distribuire milioni di dispositivi in modo sicuro e multi-region.

---

## 1. Flusso di Provisioning Zero-Touch

```
[1. Produzione]   Il produttore inserisce nel device: ID Scope + Credenziali (X.509 / TPM EK / SymKey)
       |
       v
[2. Avvio Campo]  Il device contatta Global Device Endpoint: global.azure-devices-provisioning.net
                  inviando: ID Scope + Registration ID + Prova crittografica (Attestation)
       |
       v
[3. DPS Verifica] DPS controlla Enrollment List (Individual o Group) e valida l'identità
       |
       v
[4. Allocazione]  DPS applica l'Allocation Policy -> sceglie IoT Hub di destinazione
                  Crea Device Identity + Initial Twin State nell'IoT Hub target
       |
       v
[5. Risposta]     DPS restituisce al device: Assigned IoT Hub Hostname + Device ID
       |
       v
[6. Connessione]  Il device si connette direttamente all'IoT Hub assegnato (TLS + auth nativa)
```

> **Trappola d'esame**: DPS **non** è un proxy di telemetria! Il dispositivo contatta DPS solo al primo avvio (o in caso di reprovisioning). Una volta ricevuto l'hostname dell'IoT Hub assegnato, il dispositivo dovrebbe **salvare localmente (cache)** la connessione dell'IoT Hub e connettersi direttamente ad esso per evitare throttling su DPS.

---

## 2. Meccanismi di Attestation (Autenticazione)

DPS supporta tre meccanismi di attestation per verificare l'identità del dispositivo. La scelta è un classico tema d'esame.

| Meccanismo | Livello Sicurezza | Hardware Richiesto | Enrollment Supportati | Caso d'Uso Tipico |
| :--- | :---: | :--- | :--- | :--- |
| **X.509 Certificates** | **Molto Alto** (Consigliato produzione) | HSM / Secure Element (consigliato) | Individual (leaf cert) e **Group** (CA Root/Intermediate) | Produzione di massa con catena PKI aziendale |
| **TPM 2.0 (Trusted Platform Module)** | **Molto Alto** | Chip hardware TPM 2.0 (Endorsement Key `EK`) | **Solo Individual Enrollment** | Hardware industriale con TPM integrato (es. gateway Windows/Linux IoT) |
| **Symmetric Key (SAS)** | Medio (sviluppo / legacy) | Nessuno | Individual e Group (chiave derivata via HMAC-SHA256) | Prototipazione, dispositivi legacy senza HSM/TPM |

> **Trappola d'esame**: **TPM 2.0 NON supporta Group Enrollment!** Ogni chip TPM possiede una Endorsement Key (EK) univoca generata in fabbrica, quindi i dispositivi TPM devono essere registrati **esclusivamente** tramite **Individual Enrollment**. Al contrario, i certificati **X.509** sono lo standard per **Group Enrollment** tramite certificato CA (Root o Intermediate) verificato.

### Verifica del Certificato CA su DPS (Proof-of-Possession — PoP)
Quando si carica un certificato Root o Intermediate CA su DPS per un **Group Enrollment X.509**, occorre dimostrare il possesso della chiave privata della CA:
1. Caricare il certificato pubblico CA (`.cer`/`.pem`) su DPS (`az iot dps certificate create`).
2. Generare un **Verification Code** univoco tramite DPS (`az iot dps certificate generate-verification-code`).
3. Creare un certificato di verifica il cui **Subject Common Name (`CN`)** sia esattamente uguale al Verification Code, firmato con la chiave privata della CA.
4. Caricare il certificato firmato su DPS (`az iot dps certificate verify`). Da quel momento la CA è **Verified** e qualsiasi dispositivo con un certificato leaf firmato da quella CA (dove il `CN` diventa il `registrationId` e `deviceId`) potrà fare provisioning automaticamente.

### Derivazione della Chiave per Symmetric Key Group Enrollment
In un **Group Enrollment** con Symmetric Key, il dispositivo **non** deve mai ricevere la Primary/Secondary Key del gruppo! Si calcola invece una **Device Derived Key** unica per ogni `registrationId`:

```
DerivedKey = Base64( HMAC-SHA256( key = Base64Decode(GroupPrimaryKey), message = UTF8(RegistrationId) ) )
```

```bash
# Calcolo della chiave derivata con Azure CLI (o openssl)
az iot dps enrollment-group compute-device-key \
  --dps-name dps-prod-global-01 \
  --resource-group rg-iot-prod \
  --enrollment-id grp-sensors-eu \
  --registration-id sensor-temp-042
```

---

## 3. Individual Enrollment vs Group Enrollment

| Aspetto | Individual Enrollment | Group Enrollment |
| :--- | :--- | :--- |
| **Scope** | Singolo dispositivo specifico | Intera flotta di dispositivi che condividono una CA X.509 o una Symmetric Key |
| **Attestation** | X.509 (leaf), **TPM 2.0**, Symmetric Key | **X.509 (CA)**, Symmetric Key |
| **Precedenza** | **Priorità più alta**: se un dispositivo corrisponde sia a un Individual che a un Group Enrollment, vince sempre l'Individual Enrollment! | Applicato se non esiste un Individual Enrollment per quel `registrationId` |
| **Revoca singolo device in un gruppo** | Disabilitare o eliminare l'Individual Enrollment | Creare un **Individual Enrollment disabilitato** (`--provisioning-status disabled`) per il certificato leaf/registrationId di quel singolo dispositivo! |

> **Trappola d'esame**: Come revocare l'accesso a un **singolo dispositivo compromesso** appartenente a un **Group Enrollment X.509** senza revocare l'intera CA? La risposta esatta è: **creare un Individual Enrollment per il certificato leaf del dispositivo e impostarlo su `Disabled`**, quindi disabilitare/rimuovere il dispositivo nell'IoT Hub. Poiché l'Individual Enrollment ha precedenza sul Group Enrollment, il dispositivo non potrà più fare provisioning.

---

## 4. Allocation Policies (Politiche di Allocazione)

Quando DPS è collegato a più IoT Hub (es. `ih-eu`, `ih-us`, `ih-asia`), l'**Allocation Policy** decide quale IoT Hub assegnare al dispositivo. Può essere definita a livello di servizio DPS oppure sovrascritta a livello di singolo Enrollment.

1. **Lowest Latency (Latenza minima — default)**: assegna il dispositivo all'IoT Hub collegato con la latenza di rete più bassa rispetto al dispositivo.
2. **Evenly Weighted Distribution (Distribuzione bilanciata)**: distribuisce i dispositivi in modo uniforme tra tutti gli IoT Hub collegati (ideale per load balancing nella stessa region o disaster recovery).
3. **Static Configuration (Configurazione statica)**: assegna tutti i dispositivi di quell'enrollment a uno specifico IoT Hub fisso (supportata a livello di enrollment).
4. **Custom Allocation Policy (Azure Function Webhook)**: DPS invoca una **Azure Function HTTP trigger** passando il payload del dispositivo (incluse eventuali `customPayload` inviate dal device durante la registrazione, come `{"model":"pump-v2","tenant":"acme"}`) e la Function restituisce l'IoT Hub scelto e l'Initial Device Twin dinamico!

### Esempio di Payload di Risposta di una Custom Allocation Policy (Azure Function)
```json
{
  "iotHubHostName": "ih-acme-eu-01.azure-devices.net",
  "initialTwin": {
    "tags": {
      "tenant": "acme",
      "deviceModel": "pump-v2"
    },
    "properties": {
      "desired": {
        "telemetryIntervalSec": 60
      }
    }
  }
}
```

```bash
# Creazione DPS e collegamento a un IoT Hub
az iot dps create \
  --name dps-prod-global-01 \
  --resource-group rg-iot-prod \
  --location westeurope

az iot dps linked-hub create \
  --dps-name dps-prod-global-01 \
  --resource-group rg-iot-prod \
  --connection-string "$IOTHUB_OWNER_CONN_STR" \
  --location westeurope \
  --allocation-weight 10

# Creazione Group Enrollment X.509 con Custom Allocation Policy (Webhook)
az iot dps enrollment-group create \
  --dps-name dps-prod-global-01 \
  --resource-group rg-iot-prod \
  --enrollment-id grp-industrial-pumps \
  --ca-name root-ca-prod \
  --allocation-policy custom \
  --webhook-url "https://func-dps-alloc.azurewebsites.net/api/AllocateDevice?code=SECRET" \
  --api-version "2021-06-01" \
  --reprovision-policy reprovisionandmigratedata
```

---

## 5. Reprovisioning Policies

Quando un dispositivo si sposta geograficamente, cambia tenant o richiede un ribilanciamento, può effettuare nuovamente la chiamata di registrazione a DPS. Il comportamento dipende dalla **Reprovisioning Policy** configurata sull'enrollment:

| Policy | Comportamento | Stato Device Twin |
| :--- | :--- | :--- |
| **`reprovisionandmigratedata`** (Default) | Riassegna il dispositivo a un nuovo IoT Hub se l'Allocation Policy lo decide | **Migra** `tags`, `desired` e `reported` properties dal vecchio IoT Hub al nuovo |
| **`reprovisionandresetdata`** | Riassegna il dispositivo a un nuovo IoT Hub | **Azzera** il Device Twin e applica l'`initialTwin` definito nell'enrollment (es. cambio cliente/proprietario) |
| **`never`** | Non riassegna mai il dispositivo a un IoT Hub diverso | Mantiene l'assegnazione originale nell'IoT Hub esistente |

> **Trappola d'esame**: Se un dispositivo viene **venduto o trasferito a un altro cliente (multi-tenant)** e non deve conservare configurazioni o dati del vecchio cliente, la policy corretta è **`reprovisionandresetdata`** (Re-provision and reset to initial config).

---

## 6. Automatic Device Management (ADM) su IoT Hub

Una volta che i dispositivi sono stati provisionati via DPS, IoT Hub permette di gestire configurazioni e aggiornamenti firmware su larga scala tramite **Automatic Device Configurations**:
- **Target Condition**: query sui `tags` o `reported` properties del Twin (es. `tags.location.plant = 'Milan-01' AND tags.os = 'linux'`).
- **Priority**: intero positivo; in caso di conflitto tra due configurazioni sullo stesso dispositivo, **vince il numero di priorità PIÙ ALTO** (es. Priority `20` sovrascrive Priority `10`).
- **Metrics**: query SQL per monitorare `targetedCount`, `appliedCount` e metriche custom (es. `SELECT deviceId FROM devices WHERE properties.reported.firmwareVersion = '3.0.0'`).

```bash
# Creazione configurazione ADM per aggiornare desired properties su tutti i device di Milan-01
az iot hub configuration create \
  --hub-name ih-prod-eu-01 \
  --config-id cfg-firmware-v3 \
  --target-condition "tags.location.plant = 'Milan-01'" \
  --priority 20 \
  --content '{"deviceContent":{"properties.desired.firmwareTarget":"3.0.0"}}'
```

---

## 7. Riepilogo Rapido per l'Esame

- **Global Device Endpoint DPS**: `global.azure-devices-provisioning.net` (porte: MQTT 8883, AMQP 5671, HTTPS 443).
- **TPM 2.0**: solo Individual Enrollment (mai Group Enrollment).
- **X.509 Group Enrollment**: richiede verifica PoP della CA (certificato firmato con `CN = Verification Code`).
- **Revoca singolo device in Group Enrollment**: Individual Enrollment con stato `Disabled`.
- **Custom Allocation Policy**: usa Azure Function HTTP; permette logica custom basata su `customPayload` e impostazione dinamica di `initialTwin`.
- **ADM Priority**: il valore numerico **più alto** ha precedenza maggiore.
