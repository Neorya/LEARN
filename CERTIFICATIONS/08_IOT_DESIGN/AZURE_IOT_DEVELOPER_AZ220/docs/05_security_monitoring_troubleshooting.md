# Capitolo 5 — Sicurezza, Monitoraggio & Troubleshooting IoT

> **Peso d'esame AZ-220**: ~15–20% (Implement Security, Monitoring & Troubleshooting)

La sicurezza nelle soluzioni IoT copre l'intero ciclo di vita: hardware del dispositivo, trasporto TLS, autenticazione e controllo accessi sul cloud, isolamento di rete, rilevamento minacce OT/IoT e diagnostica rapida degli errori di connessione.

---

## 1. Autenticazione e Autorizzazione su IoT Hub (SAS vs X.509 vs RBAC)

### A. Autenticazione dei Dispositivi (Data Plane)
1. **Symmetric Key (SAS Token)**: chiave condivisa (Primary/Secondary per rotazione zero-downtime). Il dispositivo genera un token SAS temporaneo (`SharedAccessSignature sr=...&sig=...&se=<expiry>`). Semplice, ma rischioso se la chiave viene estratta.
2. **X.509 Self-Signed (Thumbprint)**: il certificato del dispositivo è firmato autonomamente e il suo SHA-256 thumbprint è registrato in IoT Hub. Adatto a piccoli lotti/test.
3. **X.509 CA-Signed (Consigliato in produzione)**: il certificato leaf del dispositivo è firmato da una CA caricata e verificata (PoP) su IoT Hub/DPS. Permette la rotazione dei certificati senza aggiornare IoT Hub.

### B. Autorizzazione del Backend Cloud (Service Plane): Shared Access Policies vs Microsoft Entra ID (RBAC)
IoT Hub definisce 5 permessi granulari:
- `RegistryRead` / `RegistryWrite`: lettura/scrittura sull'Identity Registry e Device Twins.
- `ServiceConnect`: invio C2D, invocazione Direct Methods, ricezione telemetria D2C.
- `DeviceConnect`: connessione come dispositivo.

| Policy Predefinita IoT Hub | Permessi Inclusi | Uso Consigliato |
| :--- | :--- | :--- |
| **`iothubowner`** | Tutti (`RegistryRead`, `RegistryWrite`, `ServiceConnect`, `DeviceConnect`) | Solo amministrazione / setup iniziale |
| **`service`** | `ServiceConnect` | Backend che invia C2D / Direct Methods |
| **`device`** | `DeviceConnect` | Solo connessioni device (raramente usata; preferire credenziali per-device) |
| **`registryRead`** | `RegistryRead` | Dashboard / audit in sola lettura |
| **`registryReadWrite`** | `RegistryRead`, `RegistryWrite` | Servizi di provisioning/gestione flotta |

> **Trappola d'esame**: Per applicare il principio del **Least Privilege** eliminando del tutto le chiavi condivise (Shared Access Policies) per servizi cloud (es. Azure Functions, Stream Analytics, Web App), si usa **Microsoft Entra ID (Azure AD) RBAC** con **Managed Identity** (ruoli: `IoT Hub Data Contributor`, `IoT Hub Data Reader`, `IoT Hub Registry Contributor`) e si disabilita `disableLocalAuth = true` sull'IoT Hub!

---

## 2. Isolamento di Rete: Private Endpoints, IP Filter & VNet Integration

Per ambienti regolamentati dove il traffico IoT **non deve transitare su Internet pubblico**:
- **Azure Private Link / Private Endpoint**: assegna un **IP privato** della propria Azure VNet all'IoT Hub (e a DPS). Il traffico da on-premises (via ExpressRoute o VPN Site-to-Site) raggiunge IoT Hub interamente sul backbone privato Microsoft.
  - Richiede **Private DNS Zone** `privatelink.azure-devices.net` (e `privatelink.servicebus.windows.net` per il built-in Event Hubs endpoint!).
  - Impostare `publicNetworkAccess = Disabled` per bloccare l'endpoint pubblico.
- **IP Filter Rules**: whitelist/blacklist di range CIDR IPv4 (max 100 regole) sul firewall pubblico di IoT Hub (utile quando non si usa Private Link).
- **Trusted Microsoft Services**: quando si blocca l'accesso pubblico su Storage Account o Event Hubs di destinazione del Message Routing, abilitare **Managed Identity** su IoT Hub + flag **"Allow trusted Microsoft services"** per consentire al routing di scrivere senza esporre lo Storage.

```bash
# Disabilitare l'accesso pubblico e abilitare Private Endpoint su IoT Hub
az iot hub update \
  --name ih-prod-eu-01 \
  --resource-group rg-iot-prod \
  --set properties.publicNetworkAccess=Disabled

az network private-endpoint create \
  --name pe-iothub-prod \
  --resource-group rg-iot-prod \
  --vnet-name vnet-ot-eu \
  --subnet snet-private-endpoints \
  --private-connection-resource-id "$IOTHUB_RESOURCE_ID" \
  --group-id iotHub \
  --connection-name conn-pe-iothub
```

---

## 3. Microsoft Defender for IoT

**Microsoft Defender for IoT** offre protezione unificata sia per dispositivi **Enterprise IoT / OT** (impianti industriali, PLC, SCADA) sia per **IoT Device Builders** (dispositivi Linux/RTOS connessi a IoT Hub).

| Modalità | Come funziona | Target |
| :--- | :--- | :--- |
| **Agentless (OT Network Sensor)** | Appliance fisica/virtuale collegata a una porta **SPAN / Mirror / TAP** dello switch industriale. Analisi **passiva** (zero impatto su PLC legacy) con Deep Packet Inspection (Modbus, DNP3, S7comm, BACnet, OPC-UA). | Impianti industriali brownfield / reti OT (Purdue Level 0–3) |
| **Agent-Based (Micro Agent)** | Micro-agent leggero (`defender-iot-micro-agent` su Linux/RTOS o modulo Edge) che invia eventi di sicurezza tramite IoT Hub (login SSH falliti, porte aperte, processi anomali, baseline CIS). | Nuovi dispositivi IoT/Edge gestiti su Azure IoT Hub |

- **Custom Security Alerts**: configurabili nel **Device Twin** del modulo/agent (es. soglia massima di connessioni outbound, lista processi consentiti, fallimenti di login SSH).
- **Integrazione SIEM**: connettore nativo verso **Microsoft Sentinel** per correlare incidenti IT + OT.

---

## 4. Azure Monitor, Diagnostic Settings & Distributed Tracing

### Metriche Chiave di IoT Hub da Monitorare
- `d2c.telemetry.ingress.success` vs `d2c.telemetry.ingress.allProtocol` (messaggi ricevuti).
- `d2c.telemetry.egress.dropped` / `d2c.telemetry.egress.orphaned` (messaggi persi nel routing o senza rotta valida!).
- `Total number of messages used` (monitorare rispetto alla quota giornaliera del tier S1/S2/S3 per prevenire `403002 IoTHubQuotaExceeded`).
- `Connected devices` e `Total devices`.
- `c2d.commands.egress.expired` (comandi C2D scaduti prima che il device tornasse online).

### Diagnostic Settings (Resource Logs)
Di default i log dettagliati di IoT Hub sono **disabilitati**. Per fare troubleshooting serio vanno abilitati tramite **Diagnostic Settings** verso **Log Analytics Workspace**, **Storage Account** o **Event Hubs**:
- `Connections`: log di connessione/disconnessione dei dispositivi (fondamentale per errori `401003` / TLS).
- `DeviceTelemetry`: errori di ingestion telemetria.
- `Routes`: errori di valutazione query di routing o endpoint irraggiungibili.
- `C2DCommands`, `DeviceStreams`, `FileUploadOperations`.

```bash
# Abilitare Diagnostic Logs di IoT Hub verso Log Analytics Workspace
az monitor diagnostic-settings create \
  --name diag-iothub-prod \
  --resource "$IOTHUB_RESOURCE_ID" \
  --workspace "$LOG_ANALYTICS_WS_ID" \
  --logs '[
    {"category":"Connections","enabled":true},
    {"category":"DeviceTelemetry","enabled":true},
    {"category":"Routes","enabled":true}
  ]' \
  --metrics '[{"category":"AllMetrics","enabled":true}]'
```

### Query KQL in Log Analytics per Analizzare Disconnessioni Dispositivi
```kql
AzureDiagnostics
| where ResourceProvider == "MICROSOFT.DEVICES" and Category == "Connections"
| where Level == "Error"
| summarize ErrorCount = count() by ResultType, ResultDescription, OperationName, bin(TimeGenerated, 15m)
| order by ErrorCount desc
```

---

## 5. Azure IoT Hub Device Streams (Preview)

**Device Streams** crea un **tunnel TCP sicuro e bidirezionale** (su porta `443` WebSockets in uscita sia dal device che dal servizio client) attraverso IoT Hub, senza aprire alcuna porta inbound sul firewall del sito remoto!
- **Caso d'uso**: accesso remoto **SSH (porta 22)** o **RDP (porta 3389)** su un dispositivo Edge/IoT dietro NAT/firewall aziendale per manutenzione e troubleshooting.
- **Requisito**: disponibile solo su **IoT Hub Standard Tier** (no Basic).

---

## 6. Tabella di Troubleshooting: Codici Errore MQTT / AMQP / IoT Hub

Questa tabella è oro puro per le domande di troubleshooting di AZ-220:

| Codice Errore | Nome Ufficiale | Causa Principale | Risoluzione |
| :---: | :--- | :--- | :--- |
| **`401003`** | `IoTHubUnauthorized` | SAS token scaduto, clock skew > 15 min sul device, chiave/certificato errato o device disabilitato | Sincronizzare **NTP** sul device, rigenerare SAS token, verificare stato `enabled` nell'Identity Registry |
| **`403002`** | `IoTHubQuotaExceeded` | Superata la quota giornaliera di messaggi del tier (es. > 400.000/giorno su S1 1 unità) | Aumentare il numero di **unità** (`--unit`) o fare upgrade del tier (S1→S2); verificare loop di telemetria anomali |
| **`404001`** | `DeviceNotFound` | Il `deviceId` non esiste nell'Identity Registry di questo IoT Hub | Registrare il dispositivo o verificare l'hostname IoT Hub assegnato da DPS |
| **`404103`** | `DeviceNotOnline` | Invocato un **Direct Method** su un dispositivo offline o connesso solo via HTTPS | Verificare che il device sia connesso via **MQTT/AMQP** e abbia sottoscritto `$iothub/methods/POST/#` |
| **`409001`** | `DeviceAlreadyExists` | Tentativo di creare un deviceId già presente | Usare update/upsert o verificare collisione `registrationId` |
| **`412001`** | `PreconditionFailed` | Conflitto di **ETag** (concorrenza ottimistica) durante aggiornamento Device Twin | Rileggere il Twin aggiornato e riprovare l'update con il nuovo `etag` (o usare `*` per forzare) |
| **`429001`** | `ThrottlingException` | Superati i limiti di throttling al secondo (operazioni/sec su Registry, Twin o D2C) | Implementare **Exponential Backoff with Jitter** nei retry SDK; scalare le unità IoT Hub |
| **`504101`** | `GatewayTimeout` | Il dispositivo ha ricevuto il Direct Method ma non ha risposto entro il timeout (5–300s) | Ottimizzare l'handler del metodo sul device (operazioni lunghe vanno fatte asincrone + reported properties) |

> **Trappola d'esame**: Se un gruppo di dispositivi embedded in campo inizia improvvisamente a ricevere **`401003 IoTHubUnauthorized`** dopo un riavvio senza batteria RTC, la causa più probabile è il **Clock Skew** (orologio locale disallineato che rende i SAS token immediatamente scaduti). Soluzione: configurare **NTP** sul dispositivo.

---

## 7. Riepilogo Rapido per l'Esame

- **Sicurezza produzione**: X.509 CA-Signed per i device; **Managed Identity + RBAC** (con `disableLocalAuth=true`) per i backend cloud.
- **Traffico privato**: Private Endpoint + Private DNS Zone (`privatelink.azure-devices.net`) + `publicNetworkAccess=Disabled`.
- **Defender for IoT**: **Agentless (SPAN/TAP)** per reti OT/PLC; **Micro Agent** per device Linux/Edge gestiti.
- **SSH/RDP dietro NAT senza porte inbound**: **IoT Hub Device Streams** (porta 443 in uscita).
- **Errori top**: `401003` (auth/NTP), `403002` (quota giornaliera), `404103` (Direct Method offline), `429001` (throttling → exponential backoff).
