# Capitolo 4 — Data Processing, Azure Digital Twins & Analytics

> **Peso d'esame AZ-220**: ~15–20% (Implement Business Integration, Data Processing & Digital Twins)

Una volta che la telemetria entra in Azure IoT Hub, va elaborata in **real-time** (hot path), storicizzata per analisi temporali (warm path) o archiviata a basso costo (cold path), spesso alimentando un grafo digitale degli asset fisici con **Azure Digital Twins**.

---

## 1. Architettura Lambda IoT: Hot, Warm e Cold Path

| Percorso | Latenza | Servizi Azure Tipici | Caso d'Uso |
| :--- | :---: | :--- | :--- |
| **Hot Path** (Real-Time) | Millisecondi – Secondi | **Azure Stream Analytics (ASA)**, Azure Functions, Logic Apps, **Azure Digital Twins** | Rilevamento anomalie live, allarmi immediati, aggiornamento stato gemelli digitali |
| **Warm Path** (Near Real-Time / Interactive) | Secondi – Minuti | **Azure Data Explorer (ADX)**, **Microsoft Fabric Real-Time Intelligence** (Eventhouse/KQL), Cosmos DB | Analisi interattiva serie storiche (mesi/anni), dashboard Grafana/Power BI, root cause analysis |
| **Cold Path** (Batch / Archive) | Ore – Giorni | Azure Data Lake Storage Gen2 (Avro/Parquet/JSON), Azure Synapse / Databricks | Training modelli ML storici, compliance e audit normativo a lungo termine |

---

## 2. Azure Stream Analytics (ASA) — Query SQL e Windowing

**Azure Stream Analytics** è un motore di Complex Event Processing (CEP) serverless che legge direttamente da IoT Hub (o Event Hubs) e scrive verso multiple destinazioni (Blob Storage, ADX, Cosmos DB, Power BI, Service Bus, Azure Functions, SQL DB). Può anche essere eseguito localmente come **modulo su Azure IoT Edge**!

### Le 4 Finestre Temporali (Windowing Functions) — Fondamentali all'Esame!

```
1. TUMBLING WINDOW (10s) — Fisse, contigue, NON sovrapposte
   |--- 0..10s ---|--- 10..20s ---|--- 20..30s ---|

2. HOPPING WINDOW (size 10s, hop 5s) — Sovrapposte a intervalli fissi
   |--- 0..10s ---|
        |--- 5..15s ---|
             |--- 10..20s ---|

3. SLIDING WINDOW (10s) — Emette output SOLO quando un evento entra o esce dalla finestra
   [evento t=2] -> finestra [0..10] -> [evento t=12 esce] -> ricalcola

4. SESSION WINDOW (timeout 5m, maxDuration 10m) — Raggruppa eventi vicini nel tempo, chiude dopo inattività
   |--[e][e][e]--(gap > 5m)--|--[e][e]--|
```

| Finestra | Sovrapposizione | Quando emette un risultato | Sintassi SQL ASA |
| :--- | :---: | :--- | :--- |
| **Tumbling** | No | Alla fine di ogni intervallo fisso | `GROUP BY TumblingWindow(second, 10)` |
| **Hopping** | Sì | Ogni `hopsize` secondi su una finestra di `windowsize` | `GROUP BY HoppingWindow(second, 10, 5)` |
| **Sliding** | Sì | **Solo quando cambia il contenuto** della finestra (evento entra/esce) | `GROUP BY SlidingWindow(second, 10)` |
| **Session** | No | Dopo un periodo di inattività (`timeout`) o al raggiungimento di `maxDuration` | `GROUP BY SessionWindow(minute, 5, 10)` |

### Esempio di Query ASA Completa (con `TIMESTAMP BY`, Reference Data Join e Multi-Output)
```sql
-- 1. Arricchimento stream IoT Hub con Reference Data statici (es. soglie per device da Blob/SQL)
WITH EnrichedTelemetry AS (
    SELECT
        i.IoTHub.ConnectionDeviceId AS DeviceId,
        i.temperature,
        i.humidity,
        r.maxTempThreshold,
        r.plantName,
        CAST(i.eventTime AS datetime) AS EventTime
    FROM
        [IoTHubInput] i TIMESTAMP BY eventTime
    JOIN
        [DeviceThresholdsRef] r
        ON i.IoTHub.ConnectionDeviceId = r.deviceId
)

-- 2. Calcolo media mobile (Hopping Window: finestra 60s, hop ogni 10s) verso Power BI / ADX
SELECT
    DeviceId,
    plantName,
    System.Timestamp() AS WindowEnd,
    AVG(temperature) AS AvgTemp,
    MAX(temperature) AS MaxTemp
INTO
    [AdxOutput]
FROM
    EnrichedTelemetry
GROUP BY
    DeviceId, plantName, HoppingWindow(second, 60, 10)

-- 3. Allarme critico: temperatura sopra soglia per almeno 3 eventi in 30s (Sliding Window)
SELECT
    DeviceId,
    System.Timestamp() AS AlertTime,
    COUNT(*) AS ViolationCount
INTO
    [ServiceBusAlerts]
FROM
    EnrichedTelemetry
WHERE
    temperature > maxTempThreshold
GROUP BY
    DeviceId, SlidingWindow(second, 30)
HAVING
    COUNT(*) >= 3
```

> **Trappola d'esame**:
> 1. **`TIMESTAMP BY`**: se omesso, ASA usa il tempo di arrivo in IoT Hub (**Arrival Time** = `EventEnqueuedUtcTime`). Per usare il timestamp generato dal sensore (es. per dispositivi offline che inviano dati in ritardo), occorre specificare **`TIMESTAMP BY <campo_tempo>`** e configurare la policy **Late Arrival Tolerance** (fino a 20 giorni).
> 2. **Streaming Units (SU)**: la capacità di ASA si misura in SU (1, 3, 6, 12...). Per scalare oltre 6 SU e parallelizzare la query su più partizioni IoT Hub, la query deve essere **partizionata** usando **`PARTITION BY PartitionId`**!

---

## 3. Azure Digital Twins (ADT) & DTDL

**Azure Digital Twins** è una piattaforma PaaS che consente di creare un **grafo di conoscenza (Knowledge Graph)** live di ambienti fisici (fabbriche, edifici, reti elettriche, flotte). I modelli degli oggetti sono descritti in **DTDL (Digital Twins Definition Language)**, basato su **JSON-LD**.

### I 5 Elementi Fondamentali di un Modello DTDL (v2 / v3)
1. **`@type: "Interface"`**: definisce il tipo di gemello (es. `dtmi:com:acme:FactoryFloor;1`). L'ID segue lo schema **DTMI** (`dtmi:<domain>:<path>;<version>`).
2. **`Property`**: stato persistente del gemello salvato nel grafo ADT (es. `temperature`, `isOperational`). Supporta `writable: true`.
3. **`Telemetry`**: flussi di eventi transienti che **non** vengono salvati come stato nel twin ma propagati via **Event Routes**.
4. **`Relationship`**: archi diretti che collegano un twin a un altro twin (es. `Floor` —`contains`→ `Machine`), potenzialmente con proprietà proprie sull'arco.
5. **`Component`**: sotto-interfacce incluse direttamente nel twin (composizione stretta, non hanno un twin separato nel grafo; es. `Thermostat` dentro `Room`).

### Esempio di Modello DTDL (`dtmi:com:acme:Pump;1`)
```json
{
  "@context": "dtmi:dtdl:context;3",
  "@id": "dtmi:com:acme:Pump;1",
  "@type": "Interface",
  "displayName": "Industrial Pump",
  "contents": [
    {
      "@type": "Property",
      "name": "status",
      "schema": "string",
      "writable": true
    },
    {
      "@type": "Property",
      "name": "currentTemperature",
      "schema": "double"
    },
    {
      "@type": "Telemetry",
      "name": "vibrationAlert",
      "schema": "double"
    },
    {
      "@type": "Relationship",
      "name": "locatedIn",
      "target": "dtmi:com:acme:PlantZone;1",
      "maxMultiplicity": 1
    }
  ]
}
```

### Integrazione IoT Hub → Azure Digital Twins → Downstream
```
[IoT Hub] --(Event Grid: Device Telemetry)--> [Azure Function] --(PATCH Twin API)--> [Azure Digital Twins]
                                                                                              |
                                                                                   (Event Route / Data History)
                                                                                              v
                                                                               [Azure Data Explorer (ADX) / Event Hubs]
```

```bash
# Caricare un modello DTDL su Azure Digital Twins
az dt model create --dt-name adt-factory-eu --models ./pump.json

# Creare un'istanza di Digital Twin
az dt twin create \
  --dt-name adt-factory-eu \
  --dtmi "dtmi:com:acme:Pump;1" \
  --twin-id "pump-001" \
  --properties '{"status":"running","currentTemperature":42.5}'

# Creare una relazione tra pump-001 e zone-A
az dt twin relationship create \
  --dt-name adt-factory-eu \
  --twin-id "pump-001" \
  --relationship-id "rel-pump001-zoneA" \
  --relationship "locatedIn" \
  --target "zone-A"

# Query sul grafo ADT (SQL-like)
az dt twin query \
  --dt-name adt-factory-eu \
  --query-command "SELECT pump FROM DIGITALTWINS pump JOIN zone RELATED pump.locatedIn WHERE zone.\$dtId = 'zone-A' AND pump.currentTemperature > 70"
```

> **Trappola d'esame**: Azure Digital Twins **NON** riceve telemetria direttamente da IoT Hub senza intermediari: il pattern ufficiale prevede **Event Grid** (sottoscritto agli eventi `Microsoft.Devices.DeviceTelemetry` di IoT Hub) che innesca una **Azure Function** la quale chiama le API ADT (`UpdateDigitalTwinAsync` con JSON Patch). Per salvare automaticamente lo storico delle modifiche dei twin su serie temporali, ADT dispone della funzionalità nativa **Data History** collegata ad **Azure Data Explorer (ADX)**.

---

## 4. Azure Data Explorer (ADX), Time Series Insights & Fabric Real-Time Intelligence

- **Azure Time Series Insights (TSI Gen2)**: servizio storico presente in alcune domande legacy AZ-220 (Warm Store + Cold Store Parquet + Time Series Model basato su Time Series ID). **Ritirato ufficialmente a marzo 2025**; Microsoft raccomanda la migrazione verso **Azure Data Explorer (ADX)** o **Microsoft Fabric Real-Time Intelligence**.
- **Azure Data Explorer (ADX)**: database colonnare ad altissime prestazioni per miliardi di record di telemetria IoT, interrogabile con **KQL (Kusto Query Language)** e collegabile nativamente a IoT Hub (Data Connection) e ad Azure Digital Twins (Data History + plugin `azure_digital_twins_query_request` in KQL!).
- **Microsoft Fabric Real-Time Intelligence**: evoluzione SaaS di ADX + Eventstream (Eventhouse, KQL Queryset, Real-Time Dashboards, Data Activator per alert no-code).

### Esempio di Query KQL in ADX / Fabric Eventhouse
```kql
PumpTelemetry
| where Timestamp > ago(24h)
| summarize AvgTemp = avg(Temperature), P95Temp = percentile(Temperature, 95) by DeviceId, bin(Timestamp, 15m)
| where P95Temp > 85.0
| order by Timestamp desc
```

---

## 5. Riepilogo Rapido per l'Esame

- **ASA Tumbling**: non sovrapposta; **Hopping**: sovrapposta fissa; **Sliding**: emette solo al cambio contenuto; **Session**: basata su gap di inattività.
- **ASA `PARTITION BY PartitionId`**: necessario per scalare la query in parallelo oltre 6 SU.
- **DTDL**: `Property` (stato persistito), `Telemetry` (non persistito), `Relationship` (arco tra twin), `Component` (sotto-modello inline).
- **ADT Data Ingestion**: IoT Hub → Event Grid → Azure Function → ADT API.
- **ADT Storico**: ADT Data History → Azure Data Explorer (ADX) / KQL.
