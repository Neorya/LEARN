# Lab 03 — Binary Hardening Check & Automated CPENT Reporting

## Obiettivo del Laboratorio
Compilare un semplice programma C di diagnostica in `/tmp/cpent_lab03` con due profili differenti (base vs hardened), verificare le protezioni binarie ELF (`NX`, `PIE`, `Stack Canary`, `Full RELRO`) con strumenti standard Linux e generare automaticamente un report tecnico/executive in Markdown tramite Python.

## Domini CPENT Coperti
- **Dominio 04**: Binary Analysis & Compiler Mitigations
- **Dominio 06**: Automazione, Scripting & Reportistica Executive/Tecnica CPENT

## Prerequisiti
- Ambiente Linux con `gcc`, `readelf`, `nm`, `file`, `python3`.

---

## Step Operativi

### Step 1 — Preparazione del Sorgente di Test Sicuro
Creare la directory di lavoro e un programma C minimale che utilizza funzioni sicure (`snprintf`, `fgets`):
```bash
mkdir -p /tmp/cpent_lab03
cd /tmp/cpent_lab03

cat <<'EOF' > sensor_cli.c
#include <stdio.h>
#include <string.h>

int main(void) {
    char buf[64];
    snprintf(buf, sizeof(buf), "CPENT-Sensor-Status: OK");
    printf("%s\n", buf);
    return 0;
}
EOF
```

### Step 2 — Compilazione Comparativa (Profilo Non Hardened vs Hardened)
Compilare due versioni del binario per osservare le differenze negli header ELF:
```bash
# Versione 1: protezioni ridotte (a scopo di confronto didattico)
gcc -fno-stack-protector -no-pie -z execstack sensor_cli.c -o sensor_weak

# Versione 2: profilo hardened raccomandato in produzione
gcc -O2 -D_FORTIFY_SOURCE=2 -fstack-protector-strong -fPIE -pie \
    -Wl,-z,relro,-z,now,-z,noexecstack sensor_cli.c -o sensor_hardened
```

### Step 3 — Verifica delle Protezioni ELF (`readelf` e `nm`)
Confrontare `GNU_STACK`, tipo ELF (`EXEC` vs `DYN` per PIE), `BIND_NOW` (Full RELRO) e presenza del canary:
```bash
for bin in sensor_weak sensor_hardened; do
    echo "=== Analisi: $bin ==="
    readelf -h "$bin" | grep "Type:"
    readelf -l "$bin" | grep -E "GNU_STACK|GNU_RELRO"
    readelf -d "$bin" | grep -E "BIND_NOW|FLAGS" || echo "  (No BIND_NOW)"
done
```
**Output atteso**:
- `sensor_weak`: `Type: EXEC` (no PIE), `GNU_STACK` con flag `RWE` (stack eseguibile).
- `sensor_hardened`: `Type: DYN` (PIE attivo), `GNU_STACK` con flag `RW` (NX attivo), `GNU_RELRO` + `BIND_NOW` (Full RELRO attivo).

### Step 4 — Script Python di Verifica Automatica e Generazione Report CPENT
Creare uno script che analizza entrambi i binari e produce un mini-report Markdown formattato:
```bash
cat <<'EOF' > generate_cpent_report.py
#!/usr/bin/env python3
import subprocess
from pathlib import Path

def check_binary(path: str) -> dict:
    hdr = subprocess.check_output(["readelf", "-h", path], text=True)
    seg = subprocess.check_output(["readelf", "-l", path], text=True)
    dyn = subprocess.check_output(["readelf", "-d", path], text=True)

    pie = "DYN" in hdr
    nx = "RWE" not in seg
    full_relro = ("GNU_RELRO" in seg) and ("BIND_NOW" in dyn)
    return {"binary": path, "PIE": pie, "NX": nx, "Full_RELRO": full_relro}

results = [check_binary("sensor_weak"), check_binary("sensor_hardened")]

lines = [
    "# Mini-Report Tecnico CPENT — Binary Hardening Audit",
    "",
    "## Riepilogo Protezioni ELF",
    "",
    "| Binario | PIE | NX | Full RELRO | Giudizio |",
    "| :--- | :---: | :---: | :---: | :--- |",
]
for r in results:
    ok = r["PIE"] and r["NX"] and r["Full_RELRO"]
    verdict = "CONFORME" if ok else "RICHIEDE HARDENING"
    lines.append(f"| `{r['binary']}` | {r['PIE']} | {r['NX']} | {r['Full_RELRO']} | {verdict} |")

Path("cpent_binary_audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("Report generato: /tmp/cpent_lab03/cpent_binary_audit.md")
EOF

python3 generate_cpent_report.py
```

---

## Verifica Finale
Controllare il contenuto del report generato ed eseguire il binario hardened:
```bash
./sensor_hardened
cat /tmp/cpent_lab03/cpent_binary_audit.md
```
**Output atteso**: `CPENT-Sensor-Status: OK` seguito dalla tabella Markdown con `sensor_weak` marcato `RICHIEDE HARDENING` e `sensor_hardened` marcato `CONFORME`.
