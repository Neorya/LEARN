# 06 — Automazione, Scripting & Reportistica Executive/Tecnica CPENT

## 1. Obiettivi del Dominio CPENT

Il sesto dominio CPENT valuta la capacità di automatizzare le attività ripetitive di raccolta, normalizzazione e analisi delle evidenze (tramite Bash e Python) e di produrre una **reportistica professionale Executive e Tecnica** chiara, riproducibile e azionabile, elemento determinante per il superamento dell'esame pratico da 24 ore.

---

## 2. Automazione dell'Assessment e Gestione delle Evidenze

Durante un esame o un ingaggio multi-rete da 24 ore, la disorganizzazione degli appunti è una delle cause principali di perdita di punteggio. L'automazione consente di mantenere coerenza e velocità.

### Struttura Raccomandata della Workspace di Ingaggio

```text
cpent_engagement/
├── 00_scope_roe/          # Scope, subnet autorizzate, regole di ingaggio
├── 01_network_maps/       # Diagrammi topologici, rotte, pivot attivi
├── 02_raw_outputs/        # Output grezzi salvati con timestamp
├── 03_screenshots/        # Evidenze visive nominate per zona e host
├── 04_scripts/            # Script Python/Bash di parsing e verifica
└── 05_report/             # Bozza Markdown/LaTeX e PDF finale
```

### Esempio di Script Bash per Inizializzazione Workspace e Logging

```bash
#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="${1:-/tmp/cpent_workspace}"
mkdir -p "$BASE_DIR"/{00_scope_roe,01_network_maps,02_raw_outputs,03_screenshots,04_scripts,05_report}

echo "[+] Workspace creata in: $BASE_DIR"
date -u +"%Y-%m-%dT%H:%M:%SZ" > "$BASE_DIR/00_scope_roe/session_start.txt"
```

### Esempio di Script Python per Aggregazione Evidenze in Markdown

Uno script leggero può aggregare i finding salvati in formato JSON e generare automaticamente la tabella riassuntiva per il report:

```python
#!/usr/bin/env python3
import json
from pathlib import Path

def generate_summary_table(findings_path: Path) -> str:
    findings = json.loads(findings_path.read_text(encoding="utf-8"))
    lines = [
        "| ID | Titolo | Zona | Severità | Stato Remediation |",
        "| :---: | :--- | :--- | :---: | :--- |",
    ]
    for item in findings:
        lines.append(
            f"| {item['id']} | {item['title']} | {item['zone']} | "
            f"{item['severity']} | {item['status']} |"
        )
    return "\n".join(lines)

if __name__ == "__main__":
    sample = Path("/tmp/findings.json")
    if sample.exists():
        print(generate_summary_table(sample))
```

---

## 3. Struttura del Report Professionale CPENT

Un report CPENT completo si rivolge a due pubblici distinti e deve separare nettamente la visione strategica da quella operativa.

| Sezione | Pubblico Destinatario | Contenuto Chiave |
| :--- | :--- | :--- |
| **Executive Summary** | CISO, Management, Board | Obiettivi dell'ingaggio, postura di rischio complessiva, grafici di sintesi, priorità strategiche di investimento (senza gergo tecnico eccessivo) |
| **Scope & Metodologia** | Management & Team Tecnico | Perimetro testato, esclusioni, finestra temporale, fasi svolte e limitazioni incontrate |
| **Attack Path / Zone Narrative** | Architetti & Team Sicurezza | Descrizione ad alto livello di come le criticità individuate si collegano tra zone segmentate (es. DMZ -> Rete Interna -> AD/OT) |
| **Technical Findings** | Sistemisti & Sviluppatori | Dettaglio di ogni criticità: descrizione, asset coinvolti, evidenze riproducibili, impatto sul business e remediation specifica |
| **Remediation Roadmap** | Team IT & Management | Piano di rientro suddiviso in *Quick Wins* (0-30 giorni), Medio Termine (30-90 giorni) e Lungo Termine (90+ giorni) |

---

## 4. Prioritizzazione del Rischio e Qualità delle Remediation

Nel valutare la gravità di una criticità non bisogna limitarsi al punteggio tecnico isolato, ma contestualizzarlo rispetto al business:
- **Esposizione**: il servizio è raggiungibile da Internet, dalla rete interna o solo da una VLAN segregata?
- **Criticità dell'Asset**: un difetto di configurazione su un Domain Controller o su un PLC di processo ha un impatto ben diverso rispetto a un server di sviluppo isolato.
- **Compensating Controls**: presenza di segmentazione, MFA, monitoraggio EDR/IDS o data diode.

### Caratteristiche di una Remediation Efficace
1. **Specifica**: indica esattamente cosa modificare (es. "Abilitare IMDSv2 con `HttpTokens=required`" invece di "Mettere in sicurezza il cloud").
2. **Verificabile**: definisce un criterio oggettivo per confermare la risoluzione durante il retest.
3. **Sostenibile**: tiene conto dei vincoli operativi (particolarmente critico in ambienti OT/IoT dove il patching immediato può non essere applicabile e richiede controlli compensativi di rete).

> **Trappola d'esame**: Un errore comune nella stesura del report CPENT è inserire screenshot non contestualizzati o omettere le **remediation azionabili** per mancanza di tempo nelle ultime ore. È buona pratica scrivere il nucleo di ogni finding (titolo, asset, evidenza chiave, raccomandazione) **subito dopo** averlo validato, anziché rimandare tutta la documentazione al termine delle 24 ore.

---

## 5. Checklist Pre-Consegna del Report CPENT

- [ ] Tutte le evidenze (host, IP, timestamp, output chiave) sono coerenti con lo scope autorizzato.
- [ ] L'Executive Summary è comprensibile a un lettore non tecnico e riflette accuratamente i dati tecnici.
- [ ] Ogni finding include severità motivata, impatto e remediation concreta/verificabile.
- [ ] Nessun dato sensibile non necessario o credenziale in chiaro non redatta è esposto indebitamente nel documento finale.
