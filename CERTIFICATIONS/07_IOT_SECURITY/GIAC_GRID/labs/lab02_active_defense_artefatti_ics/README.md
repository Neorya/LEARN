# Lab 02 — Active Defense e Raccolta Artefatti ICS Non Invasiva

## Obiettivo
Simulare una **Engineering Workstation (EWS)** di Level 3 in `/tmp/grid_lab02`, verificare l'integrità dei file di progetto PLC rispetto al **Golden Backup** offline e raccogliere artefatti live in modalità rigorosamente read-only senza interrompere i processi simulati.

## Domini Coperti
- **Dominio 4**: Active Defense & Threat Hunting in Ambienti ICS (raccolta artefatti HMI/EWS/PLC senza fermare l'impianto).
- **Dominio 1**: Ruolo della Engineering Workstation e Management of Change (MoC).

## Prerequisiti
- Ambiente Linux con `bash`, `sha256sum`, `diff`, `ps`, `ss` (o `netstat`).

---

## Procedura Passo-Passo

### Step 1 — Creare la simulazione di EWS e Golden Backup offline
```bash
mkdir -p /tmp/grid_lab02/{ews_projects,offline_golden_backup,triage_bundle}

cat << 'EOF' > /tmp/grid_lab02/offline_golden_backup/plc_pump_station.st
PROGRAM PumpControl
VAR
  PressureMax : INT := 85;
  ValveOpen   : BOOL := FALSE;
END_VAR
IF Pressure > PressureMax THEN
  ValveOpen := TRUE;
END_IF;
END_PROGRAM
EOF

# Creare l'impronta SHA-256 certificata del Golden Backup
(cd /tmp/grid_lab02/offline_golden_backup && sha256sum plc_pump_station.st > golden.sha256)

# Simulare una modifica non autorizzata sulla EWS (soglia di pressione alzata a 150)
sed 's/85/150/' /tmp/grid_lab02/offline_golden_backup/plc_pump_station.st > /tmp/grid_lab02/ews_projects/plc_pump_station.st
```

### Step 2 — Eseguire la raccolta triage non invasiva (Read-Only)
Raccogliamo solo i metadati essenziali in `/tmp/grid_lab02/triage_bundle` senza modificare file di progetto o riavviare servizi.

```bash
OUT="/tmp/grid_lab02/triage_bundle"
date -u > "$OUT/collection_timestamp_utc.txt"
ps -eo pid,ppid,user,lstart,cmd | head -n 30 > "$OUT/running_processes.txt"
ss -tunap 2>/dev/null | head -n 30 > "$OUT/network_connections.txt"
sha256sum /tmp/grid_lab02/ews_projects/plc_pump_station.st > "$OUT/ews_project.sha256"
```

### Step 3 — Verificare l'integrità del progetto PLC rispetto al Golden Backup
```bash
echo "=== Confronto Hash ==="
cat /tmp/grid_lab02/offline_golden_backup/golden.sha256
cat /tmp/grid_lab02/triage_bundle/ews_project.sha256

echo "=== Diff Logica di Controllo ==="
diff -u /tmp/grid_lab02/offline_golden_backup/plc_pump_station.st \
        /tmp/grid_lab02/ews_projects/plc_pump_station.st || true
```

---

## Output Atteso
- Gli hash SHA-256 tra `offline_golden_backup` ed `ews_projects` **non coincidono**.
- Il comando `diff -u` evidenzia la modifica della variabile di sicurezza operativa:
```diff
-  PressureMax : INT := 85;
+  PressureMax : INT := 150;
```

## Verifica Finale
1. Confermare che la raccolta in `/tmp/grid_lab02/triage_bundle` contenga `collection_timestamp_utc.txt`, `running_processes.txt`, `network_connections.txt` ed `ews_project.sha256`.
2. Verificare con l'ingegnere di processo se esiste un ticket di **Management of Change (MoC)** per la variazione di `PressureMax`. In assenza di MoC, escalare immediatamente come sospetta attività di Stage 2 e pianificare un **Upload** (lettura) dal PLC per verificare se la modifica è stata scaricata (*Download*) sul controller.
3. Pulizia opzionale: `rm -rf /tmp/grid_lab02`.
