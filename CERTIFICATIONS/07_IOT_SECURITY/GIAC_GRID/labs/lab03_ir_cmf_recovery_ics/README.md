# Lab 03 — ICS Incident Response, CMF e Recovery Sicuro

## Obiettivo
Costruire un **Collection Management Framework (CMF)** in formato CSV/JSON, correlare log multi-livello (Firewall IDMZ, NSM Level 2, Historian) di un incidente OT simulato e validare il ripristino crittografico di un file di configurazione/firmware PLC prima del rientro in servizio.

## Domini Coperti
- **Dominio 5**: ICS Incident Response, Containment & Recovery (CMF, containment sicuro, recovery verificato).
- **Dominio 2**: ICS Cyber Kill Chain (correlazione tra Stage 1 in IDMZ e Stage 2 verso Level 1).

## Prerequisiti
- Linux con `bash`, `python3`, `sha256sum`.

---

## Procedura Passo-Passo

### Step 1 — Creare il workspace e il Collection Management Framework (CMF)
```bash
mkdir -p /tmp/grid_lab03/{cmf,logs,recovery}

cat << 'EOF' > /tmp/grid_lab03/cmf/plant_cmf.csv
PurdueLevel,Asset,DataSource,RetentionDays,CollectionMethod,GapStatus
3.5,IDMZ-FW-01,Firewall_Session_Logs,90,Syslog_ReadOnly,OK
3,EWS-01,Project_Files_And_Auth,30,Live_Triage_ReadOnly,OK
2,NSM-Sensor-01,Modbus_DNP3_Metadata,30,Zeek_Log_Query,OK
2,HMI-01,Alarm_And_Operator_Logs,14,Local_Export,GAP_LowRetention
1,PLC-Line1,Diagnostic_Buffer_Logic,0,Vendor_Upload_With_Ops,OK
EOF

column -t -s, /tmp/grid_lab03/cmf/plant_cmf.csv
```

### Step 2 — Simulare e correlare i log di incidente (Stage 1 → Stage 2)
```bash
cat << 'EOF' > /tmp/grid_lab03/logs/incident_timeline.log
2026-12-03T02:10:00Z [L3.5 IDMZ-FW] ALLOW TCP 192.168.50.14 -> 10.20.3.15:3389 (RDP fuori finestra manutenzione)
2026-12-03T02:14:22Z [L3 EWS-01]    EVENT User=vendor_maint modified /projects/line1_plc.bin
2026-12-03T02:16:05Z [L2 NSM-01]    ALERT TCP 10.20.3.15 -> 10.20.1.50:102 (S7comm Download Attempt)
2026-12-03T02:16:10Z [L1 PLC-Line1] INFO  KeySwitch=RUN — Download rejected by hardware protection
EOF

grep -E "ALLOW|ALERT|KeySwitch" /tmp/grid_lab03/logs/incident_timeline.log
```

### Step 3 — Applicare Containment e Validare il Recovery Sicuro
1. **Containment immediato**: isolare la regola RDP su `IDMZ-FW-01` (Level 3.5) e disabilitare l'account `vendor_maint` senza spegnere `PLC-Line1` (che è rimasto protetto dal selettore fisico in `RUN`).
2. **Validazione Golden Backup per Recovery di EWS-01**:
```bash
echo "CERTIFIED_PLC_LOGIC_V2.4" > /tmp/grid_lab03/recovery/golden_line1_plc.bin
sha256sum /tmp/grid_lab03/recovery/golden_line1_plc.bin > /tmp/grid_lab03/recovery/golden.sha256

# Simulare il ripristino dal Golden Backup e verificarne l'integrità
cp /tmp/grid_lab03/recovery/golden_line1_plc.bin /tmp/grid_lab03/recovery/restored_line1_plc.bin
ORIG_HASH=$(awk '{print $1}' /tmp/grid_lab03/recovery/golden.sha256)
REST_HASH=$(sha256sum /tmp/grid_lab03/recovery/restored_line1_plc.bin | awk '{print $1}')

if [ "$ORIG_HASH" = "$REST_HASH" ]; then
  echo "RECOVERY VERIFICATO: integrita confermata (SHA-256: $REST_HASH)"
else
  echo "ERRORE: hash non corrispondente, NON procedere al Download sul PLC!"
fi
```

---

## Output Atteso
- La tabella CMF evidenzia il gap di retention su `HMI-01` (`GAP_LowRetention`, 14 giorni) da colmare in fase di *Lessons Learned*.
- La timeline dimostra come il selettore fisico del PLC in posizione `RUN` abbia bloccato l'impatto fisico dello Stage 2.
- Il controllo finale stampa `RECOVERY VERIFICATO: integrita confermata`.

## Verifica Finale
- Confermare che il contenimento abbia preservato la continuità di `PLC-Line1`.
- Documentare nel CMF l'estensione della retention dei log di `HMI-01` e la rimozione di RDP diretto in IDMZ a favore di un Jump Host con MFA.
- Pulizia opzionale: `rm -rf /tmp/grid_lab03`.
