# Lab 03 — Hardening Workstation Linux ICS, Allowlisting & Backup Verificato PLC

## Obiettivo
Applicare i controlli difensivi di **hardening host**, verifica dell'integrità dei file di progetto PLC (`sha256sum`) e rilevamento di modifiche non autorizzate (*File Integrity Monitoring* + backup offline verificato) in un ambiente simulato in `/tmp/gicsp_lab03`.

## Domini GICSP Coperti
- **Dominio 03**: Hardening sistemi Linux ICS, Application Allowlisting, integrità configurazioni PLC.
- **Dominio 05**: Backup offline 3-2-1-1, Change Management (MOC) e verifica integrità pre-ripristino.

## Prerequisiti
- Linux con `bash`, `sha256sum`, `tar`, `python3`.

---

## Step 1 — Creazione Ambiente Simulato di Engineering Workstation (EWS) e Progetti PLC

```bash
mkdir -p /tmp/gicsp_lab03/{ews_projects/PLC_LINE01,offline_vault,audit_logs}
cd /tmp/gicsp_lab03

# Simuliamo i file di progetto di un PLC (logica ladder esportata, mappa I/O e config rete)
cat << 'EOF' > /tmp/gicsp_lab03/ews_projects/PLC_LINE01/main_logic.st
PROGRAM PressureControl
VAR
    TankPressure : REAL;
    MaxSetpoint  : REAL := 15.0; (* Bar - Limite operativo approvato MOC-2026-04 *)
    ReliefValve  : BOOL;
END_VAR
IF TankPressure > MaxSetpoint THEN
    ReliefValve := TRUE;
END_IF;
END_PROGRAM
EOF

cat << 'EOF' > /tmp/gicsp_lab03/ews_projects/PLC_LINE01/network_config.json
{
  "plc_id": "PLC-LINE01-01",
  "ip": "10.20.1.50",
  "key_switch_expected": "RUN",
  "services": {"http": false, "telnet": false, "ftp": false, "modbus_tcp": true}
}
EOF
```

---

## Step 2 — Generazione della Golden Baseline Crittografica e Backup Offline

Creiamo l'archivio compresso del progetto PLC approvato, salviamolo nel vault offline simulato (`/tmp/gicsp_lab03/offline_vault`) e generiamo il manifesto `SHA-256`.

```bash
# 1. Imposta permessi restrittivi sui file di progetto (principio Least Privilege)
chmod 640 /tmp/gicsp_lab03/ews_projects/PLC_LINE01/*

# 2. Crea archivio Golden Backup offline
tar -czf /tmp/gicsp_lab03/offline_vault/PLC_LINE01_golden.tar.gz \
    -C /tmp/gicsp_lab03/ews_projects PLC_LINE01

# 3. Genera impronte SHA-256 dei singoli file (Golden Baseline) e dell'archivio
sha256sum /tmp/gicsp_lab03/ews_projects/PLC_LINE01/* > /tmp/gicsp_lab03/offline_vault/golden_files.sha256
sha256sum /tmp/gicsp_lab03/offline_vault/PLC_LINE01_golden.tar.gz > /tmp/gicsp_lab03/offline_vault/golden_archive.sha256

# 4. Verifica immediata
sha256sum -c /tmp/gicsp_lab03/offline_vault/golden_files.sha256
```

**Output atteso**:
```text
/tmp/gicsp_lab03/ews_projects/PLC_LINE01/main_logic.st: OK
/tmp/gicsp_lab03/ews_projects/PLC_LINE01/network_config.json: OK
```

---

## Step 3 — Simulazione di Modifica Non Autorizzata (Drift) e Rilevamento FIM

Simuliamo un'alterazione non autorizzata (senza ticket MOC) del parametro `MaxSetpoint` da `15.0` a `25.0` Bar (rischio fisico di sovrappressione!) e verifichiamo il rilevamento tramite controllo di integrità.

```bash
# Modifica non autorizzata della logica sul filesystem EWS
sed -i 's/15.0/25.0/' /tmp/gicsp_lab03/ews_projects/PLC_LINE01/main_logic.st

# Esecuzione controllo di integrità rispetto alla Golden Baseline
echo "=== Verifica File Integrity Monitoring (FIM) ==="
sha256sum -c /tmp/gicsp_lab03/offline_vault/golden_files.sha256 || echo "[ALERT] Rilevata alterazione non autorizzata nella logica PLC!"
```

**Output atteso**:
```text
=== Verifica File Integrity Monitoring (FIM) ===
/tmp/gicsp_lab03/ews_projects/PLC_LINE01/main_logic.st: FAILED
/tmp/gicsp_lab03/ews_projects/PLC_LINE01/network_config.json: OK
sha256sum: WARNING: 1 computed checksum did NOT match
[ALERT] Rilevata alterazione non autorizzata nella logica PLC!
```

---

## Step 4 — Ripristino Controllato dal Backup Offline Verificato

Prima di ripristinare il progetto PLC, verifichiamo l'integrità dell'archivio offline e procediamo al restore.

```bash
# 1. Verifica integrità dell'archivio nel vault offline
sha256sum -c /tmp/gicsp_lab03/offline_vault/golden_archive.sha256

# 2. Ripristino del progetto PLC dalla copia Golden verificata
rm -rf /tmp/gicsp_lab03/ews_projects/PLC_LINE01
tar -xzf /tmp/gicsp_lab03/offline_vault/PLC_LINE01_golden.tar.gz -C /tmp/gicsp_lab03/ews_projects

# 3. Conferma post-ripristino
sha256sum -c /tmp/gicsp_lab03/offline_vault/golden_files.sha256
```

**Output atteso**:
```text
/tmp/gicsp_lab03/offline_vault/PLC_LINE01_golden.tar.gz: OK
/tmp/gicsp_lab03/ews_projects/PLC_LINE01/main_logic.st: OK
/tmp/gicsp_lab03/ews_projects/PLC_LINE01/network_config.json: OK
```

---

## Step 5 — Audit Automatico di Hardening Configurazione Linux OT

Eseguiamo uno script di audit non invasivo (read-only) che controlla i parametri di hardening principali di un host Linux OT (es. `sshd_config`, parametri `sysctl` e porte in ascolto).

```bash
cat << 'EOF' > /tmp/gicsp_lab03/ot_linux_audit.py
import subprocess, os

def read_sysctl(key):
    path = f"/proc/sys/{key.replace('.', '/')}"
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return "N/A"

checks = [
    ("net.ipv4.ip_forward", "0", "Disabilitare IP forwarding su host non-router"),
    ("net.ipv4.conf.all.accept_redirects", "0", "Ignorare ICMP redirects"),
    ("net.ipv4.tcp_syncookies", "1", "Protezione SYN Flood attiva"),
    ("kernel.randomize_va_space", "2", "ASLR completo attivo"),
]

print("=== AUDIT HARDENING KERNEL LINUX OT (READ-ONLY) ===")
for key, expected, desc in checks:
    val = read_sysctl(key)
    status = "PASS" if val == expected else f"CHECK (atteso={expected}, attuale={val})"
    print(f"[{status:28s}] {key} — {desc}")
EOF

python3 /tmp/gicsp_lab03/ot_linux_audit.py
```

---

## Verifica Finale
1. Hai creato una Golden Baseline crittografica (`sha256sum`) e un backup offline del progetto PLC.
2. Hai rilevato una modifica non autorizzata alla logica di sicurezza (`MaxSetpoint`) e ripristinato la configurazione verificata.
3. Hai eseguito un audit read-only dei parametri kernel di hardening senza impattare servizi in esecuzione.
