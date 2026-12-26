# Lab 01 — Threat Modeling STRIDE, Risk Math (SLE/ARO/ALE) e Analisi ROI Controlli

**Obiettivo del Laboratorio**: Applicare metodicamente il **Threat Modeling STRIDE** a un'architettura cloud di pagamenti (*FinTech API*), calcolare il rischio quantitativo (**AV, EF, SLE, ARO, ALE**) e produrre una **raccomandazione manageriale (Think Like a Manager)** basata sul ROI netto dei controlli di sicurezza.

**Domini CISSP coperti**: Dominio 1 (Risk Management & Threat Modeling), Dominio 3 (Architecture), Dominio 8 (Software Development Security).

---

## Step 1 — Architettura Target (Data Flow Diagram)

Analizza la seguente architettura di un servizio pagamenti *PayFast API*:

```
[App Mobile Cliente]
        |  (1) HTTPS / JWT
        v
[API Gateway / WAF]  ---- Trust Boundary Esterno ----
        |  (2) gRPC interno
        v
[Payment Microservice] ---> [Token Vault / HSM]
        |  (3) SQL
        v
[PostgreSQL DB (Dati PII + Transazioni)]
```

---

## Step 2 — Esecuzione del Threat Modeling STRIDE

Compila e analizza la matrice STRIDE per ogni componente attraversato da un *Trust Boundary*:

| Categoria STRIDE | Proprietà Violata | Scenario di Minaccia su *PayFast API* | Contromisura Architetturale CISSP |
| :--- | :--- | :--- | :--- |
| **S — Spoofing** | Authentication | Un attaccante forgia o ruba un JWT utente per impersonare un cliente | OIDC con JWT firmati (RS256/ES256), scadenza breve, **FIDO2/MFA**, mTLS interno |
| **T — Tampering** | Integrity | Modifica dell'importo di pagamento in transito tra Gateway e Microservice | **TLS 1.3 / mTLS** end-to-end, validazione schema JSON e **Parameterized Queries** |
| **R — Repudiation** | Non-Repudiation | Un cliente nega di aver autorizzato un bonifico da €10.000 | Firma transazione/OTP forte + audit log centralizzati su storage **WORM immutabile** sincronizzati via **NTP** |
| **I — Information Disclosure** | Confidentiality | Esposizione di numeri carta (PAN) o PII tramite SQLi o backup non cifrato | **Tokenization** (riduce scope PCI-DSS), TDE **AES-256-GCM** con chiavi in **HSM/KMS**, Least Privilege |
| **D — Denial of Service** | Availability | Flood HTTP L7 sull'endpoint `/pay` che esaurisce le connessioni DB | Rate Limiting sull'API Gateway, WAF/CDN anti-DDoS, Autoscaling, Circuit Breaker |
| **E — Elevation of Privilege** | Authorization | Un utente standard invoca `/api/v1/admin/refund` (IDOR / BOLA) | Controllo autorizzativo **RBAC/ABAC** lato server su ogni risorsa (*Complete Mediation*) |

---

## Step 3 — Analisi Quantitativa del Rischio e Decisione ROI (Board Memo)

Crea uno script di verifica in Python o calcola a mano il business case per il CFO in `/tmp/cissp_lab01`:

```bash
mkdir -p /tmp/cissp_lab01
cat <<'EOF' > /tmp/cissp_lab01/risk_roi_calc.py
av = 1_200_000        # Asset Value (Piattaforma + impatto reputazionale/GDPR)
ef = 0.35             # Exposure Factor (35% di perdita per singolo data breach)
aro_before = 0.25     # 1 evento atteso ogni 4 anni

sle = av * ef
ale_before = sle * aro_before

options = [
    ("Opzione A: Tokenization + WAF + PAM", 0.04, 55_000),
    ("Opzione B: Suite Enterprise Sovradimensionata", 0.02, 110_000),
]

print(f"SLE: €{sle:,.0f} | ALE Prima: €{ale_before:,.0f}/anno\n")
for name, aro_after, acs in options:
    ale_after = sle * aro_after
    benefit = ale_before - ale_after
    net_value = benefit - acs
    verdict = "APPROVARE" if net_value > 0 else "SCARTARE (Costo > Beneficio)"
    print(f"{name}")
    print(f"  ALE Dopo: €{ale_after:,.0f} | Riduzione ALE: €{benefit:,.0f} | ACS: €{acs:,.0f}")
    print(f"  Valore Netto Annuo: €{net_value:,.0f} -> {verdict}\n")
EOF

python3 /tmp/cissp_lab01/risk_roi_calc.py
```

### Risultati Attesi e Raccomandazione Manageriale
- $\text{SLE} = €1.200.000 \times 0.35 = \mathbf{€420.000}$
- $\text{ALE}_{\text{prima}} = €420.000 \times 0.25 = \mathbf{€105.000/\text{anno}}$
- **Opzione A**: $\text{ALE}_{\text{dopo}} = €16.800 \rightarrow$ Beneficio $€88.200 - €55.000\text{ (ACS)} = \mathbf{+€33.200/\text{anno}}$ (**APPROVARE**).
- **Opzione B**: $\text{ALE}_{\text{dopo}} = €8.400 \rightarrow$ Beneficio $€96.600 - €110.000\text{ (ACS)} = \mathbf{-€13.400/\text{anno}}$ (**SCARTARE**: riduce il rischio di soli €8.400 in più rispetto all'Opzione A ma costa €55.000 in più!).

---

## Pulizia Finale

```bash
rm -rf /tmp/cissp_lab01
```
