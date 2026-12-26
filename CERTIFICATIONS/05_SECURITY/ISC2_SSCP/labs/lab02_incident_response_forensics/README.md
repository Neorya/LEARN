# Lab 02 — Incident Response Live Triage, Order of Volatility, Chain of Custody e BCP/DRP

**Obiettivo del Laboratorio**: Eseguire un **Live Triage** non distruttivo su un host Linux rispettando l'**Order of Volatility (RFC 3227)**, generare hash crittografici e un modulo formale di **Chain of Custody**, e risolvere un caso pratico di dimensionamento **BCP/DRP (MTD, RTO, RPO, WRT)**.

**Domini SSCP coperti**: Dominio 3 (Monitoring & Analysis) e Dominio 4 (Incident Response and Recovery).

---

## Step 1 — Preparazione del Pacchetto Forense (Triage Directory)

Crea una directory dedicata per raccogliere gli artefatti volatili e tracciare l'orario UTC:

```bash
mkdir -p /tmp/sscp_ir_lab/evidence
cd /tmp/sscp_ir_lab/evidence

# Registra timestamp UTC di inizio acquisizione
date -u +"%Y-%m-%dT%H:%M:%SZ" > 00_acquisition_start_utc.txt
uname -a > 01_system_info.txt
```

---

## Step 2 — Raccolta secondo l'Order of Volatility (RFC 3227)

Esegui la raccolta ordinata dai dati più volatili (stato rete, connessioni attive, processi in RAM) verso quelli meno volatili:

```bash
# 1. Connessioni di rete attive e socket in ascolto (volatilissimo!)
ss -tulnap > 02_network_connections.txt 2>/dev/null || netstat -tulnap > 02_network_connections.txt 2>/dev/null || true

# 2. Tabella di routing e cache ARP
ip route > 03_routing_table.txt 2>/dev/null || true
ip neigh > 04_arp_cache.txt 2>/dev/null || true

# 3. Processi attivi in memoria
ps auxf > 05_running_processes.txt

# 4. Utenti attualmente connessi e ultimi login
who -a > 06_logged_in_users.txt
last -n 10 > 07_last_logins.txt 2>/dev/null || true

# 5. Controllo persistenza locale (crontab dell'utente corrente)
crontab -l > 08_user_crontab.txt 2>/dev/null || echo "Nessun crontab utente" > 08_user_crontab.txt
```

---

## Step 3 — Integrità Crittografica e Modulo Chain of Custody

Calcola immediatamente l'hash **SHA-256** di ogni artefatto raccolto e genera il registro della **Chain of Custody**:

```bash
# Genera il manifest crittografico di tutte le prove
sha256sum 0*.txt > EVIDENCE_SHA256_MANIFEST.txt
cat EVIDENCE_SHA256_MANIFEST.txt

# Verifica subito l'integrità del manifest
sha256sum -c EVIDENCE_SHA256_MANIFEST.txt
```

Crea il documento di **Chain of Custody**:
```bash
cat <<EOF > ../CHAIN_OF_CUSTODY.md
# Modulo Chain of Custody
- **Case ID**: IR-2026-0042
- **Host Analizzato**: $(hostname)
- **Data/Ora Acquisizione (UTC)**: $(cat 00_acquisition_start_utc.txt)
- **Operatore**: Security Practitioner (SSCP)
- **Hash Manifest SHA-256**: $(sha256sum EVIDENCE_SHA256_MANIFEST.txt | awk '{print $1}')

| Data/Ora UTC | Da | A | Azione | Firma / Verifica Hash |
| :--- | :--- | :--- | :--- | :--- |
| $(date -u +"%Y-%m-%dT%H:%M:%SZ") | Host Live | Storage WORM Forense | Acquisizione triage volatile | SHA-256 Verificato OK |
EOF

cat ../CHAIN_OF_CUSTODY.md
```

---

## Step 4 — Esercitazione Pratica BCP / DRP (Calcolo Metriche e Scelta Sito)

**Scenario**: Sei il practitioner SSCP di un'azienda di logistica. La BIA per il portale di spedizioni critico definisce:
- **MTD** = 6 ore
- **WRT** (verifica integrità dati + riallineamento ordini) = 2 ore
- **RPO** = 15 minuti
- **Budget**: medio-alto (non consente un Active-Active multi-regione sincrono 24/7, ma permette replica asincrona cloud).

### Calcolo e Decisione Tecnica
1. **Qual è il massimo RTO accettabile?**
   - $\text{RTO}_{\max} = \text{MTD} - \text{WRT} = 6\text{ ore} - 2\text{ ore} = \mathbf{4\text{ ore}}$.
2. **Quale strategia di backup/replica soddisfa l'RPO di 15 minuti?**
   - Backup giornalieri non bastano! Serve **replica continua/asincrona** del database (o shipping dei transaction log) ogni 5–10 minuti verso una regione cloud secondaria, affiancata da snapshot giornalieri immutabili (regola 3-2-1).
3. **Quale Recovery Site scegliere?**
   - Un **Cold Site** (settimane) è totalmente inadeguato. Un **Warm Site / Cloud DR (Pilot Light o Warm Standby)** con infrastruttura IaC (Terraform) permette di avviare gli app server in 1–2 ore (ben entro l'RTO di 4 ore) contenendo i costi rispetto a un Hot Site fisico dedicato.

---

## Pulizia Finale

```bash
rm -rf /tmp/sscp_ir_lab
```
