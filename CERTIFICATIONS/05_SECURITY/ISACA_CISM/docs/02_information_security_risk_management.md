# Dominio 2 — Information Security Risk Management (20%)

Il Dominio 2 vale il **20%** dell'esame CISM e rappresenta il motore decisionale della sicurezza. Nella filosofia ISACA, **non si implementa mai un controllo "perché è best practice"**: ogni controllo deve essere giustificato da un rischio identificato, valutato rispetto al *risk appetite* e sostenibile economicamente (cost-benefit).

---

## 1. Processo di Risk Management (Ciclo Continuo)

```
  +-------------------------+
  | 1. Establish Context    | <-- Business objectives, Risk Appetite & Tolerance, Legal/Reg
  +-----------+-------------+
              v
  +-------------------------+
  | 2. Risk Identification  | <-- Asset Inventory, Classification, Threats, Vulnerabilities
  +-----------+-------------+
              v
  +-------------------------+
  | 3. Risk Analysis & Eval | <-- Qualitative vs Quantitative (SLE, ARO, ALE), Risk Register
  +-----------+-------------+
              v
  +-------------------------+
  | 4. Risk Treatment       | <-- Avoid, Mitigate, Transfer/Share, Accept (Residual Risk)
  +-----------+-------------+
              v
  +-------------------------+
  | 5. Monitor & Review     | <-- KRI, Continuous Monitoring, Re-assessment on Major Change
  +-------------------------+
```

> **Trappola d'esame**: Qual è il **PRIMO** passo di qualsiasi Risk Management Program? **Identificare e classificare gli asset informativi** (*Asset Inventory & Classification*) e comprenderne il valore di business. Non puoi proteggere ciò che non sai di avere, né decidere quanto spendere senza conoscere il valore dell'asset.

---

## 2. Asset Valuation & Data Classification

La classificazione determina il livello di protezione richiesto (principio di proporzionalità):
- **Chi classifica i dati?** Il **Data Owner** (un manager di business, MAI l'IT o il CISO). Il CISO definisce lo schema/policy di classificazione; il Data Owner assegna l'etichetta; il **Custodian** applica i controlli tecnici.
- **Livelli tipici (Settore Privato)**: *Public* $\rightarrow$ *Internal Use Only* $\rightarrow$ *Confidential* $\rightarrow$ *Restricted / Strictly Confidential*.
- **Livelli tipici (Settore Governativo/Militare)**: *Unclassified* $\rightarrow$ *Sensitive But Unclassified* $\rightarrow$ *Confidential* $\rightarrow$ *Secret* $\rightarrow$ *Top Secret*.
- **Aggregazione dei dati (Data Aggregation)**: più dataset a bassa classificazione, se combinati, possono generare un'informazione a classificazione superiore (es. elenco nomi + elenco codici fiscali + elenco cartelle cliniche).

---

## 3. Terminologia Critica del Rischio

| Termine | Definizione ISACA | Esempio Concreto |
| :--- | :--- | :--- |
| **Asset** | Qualsiasi risorsa con valore per l'organizzazione (dati, sistemi, persone, reputazione) | Database CRM con 500k clienti |
| **Threat** | Qualsiasi circostanza o evento con potenziale di causare danno | Gruppo ransomware, incendio, errore umano |
| **Vulnerability** | Debolezza in un asset o controllo che può essere sfruttata da una minaccia | Server VPN non patchato (CVE critica) |
| **Likelihood / Probability** | Probabilità che una minaccia sfrutti una vulnerabilità in un dato periodo | 0,25 (una volta ogni 4 anni) |
| **Impact** | Magnitudine del danno di business se l'evento si verifica | Perdita di €400.000 + sanzione GDPR |
| **Inherent Risk** | Livello di rischio **prima** di applicare qualsiasi controllo | Rischio grezzo di un'app esposta su Internet |
| **Residual Risk** | Rischio che **rimane dopo** l'implementazione dei controlli | Rischio residuo dopo WAF, MFA e patching |
| **Secondary Risk** | Nuovo rischio introdotto **dalla** misura di trattamento stessa | La cifratura del disco introduce il rischio di perdita chiavi |
| **Risk Appetite** | Quantità complessiva di rischio che l'organizzazione è disposta ad assumere per perseguire i propri obiettivi (strategico, fissato dal Board) | *"Accettiamo bassa esposizione a downtime dei pagamenti"* |
| **Risk Tolerance** | Deviazione accettabile rispetto al *risk appetite* per specifici obiettivi (tattico/misurabile) | *"Downtime massimo tollerato: 2 ore/anno"* |
| **Risk Capacity** | Limite massimo assoluto di rischio che l'organizzazione può sopportare prima del fallimento/insolvenza | Riserve di capitale massime assorbibili (€5M) |

---

## 4. Analisi Qualitativa vs Quantitativa

### Formule Quantitative Fondamentali (da sapere a memoria!)

$$
\text{SLE} = \text{AV} \times \text{EF}
$$
$$
\text{ALE} = \text{SLE} \times \text{ARO}
$$
$$
\text{Beneficio Annuale del Controllo} = \text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}}
$$
$$
\text{Valore Netto / ROI del Controllo} = (\text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}}) - \text{ACS}
$$

Dove:
- **AV (Asset Value)**: valore monetario dell'asset (inclusi costi di ripristino, perdita ricavi, reputazione).
- **EF (Exposure Factor)**: percentuale di perdita dell'asset per singolo evento (da `0.0` a `1.0`).
- **SLE (Single Loss Expectancy)**: perdita monetaria attesa per **singolo** incidente.
- **ARO (Annualized Rate of Occurrence)**: frequenza attesa dell'evento in un anno (es. 1 volta ogni 5 anni $\rightarrow$ `ARO = 0.2`; 3 volte l'anno $\rightarrow$ `ARO = 3.0`).
- **ALE (Annualized Loss Expectancy)**: perdita monetaria annua attesa.
- **ACS (Annualized Cost of Safeguard)**: costo annuo totale (TCO) del controllo (licenze + gestione + manutenzione).

#### Esempio Numerico d'Esame
Un server e-commerce ha `AV = €500.000`. Un attacco DDoS causa un danno del `30%` (`EF = 0.30`) e si prevede che accada una volta ogni 2 anni (`ARO = 0.5`).
- `SLE = €500.000 × 0.30 = €150.000`
- `ALE_prima = €150.000 × 0.5 = €75.000/anno`
Un servizio anti-DDoS costa `ACS = €40.000/anno` e riduce l'ARO a `0.1`:
- `ALE_dopo = €150.000 × 0.1 = €15.000/anno`
- `Risparmio = €75.000 - €15.000 = €60.000/anno`
- `Valore Netto = €60.000 - €40.000 = +€20.000/anno` $\rightarrow$ **Controllo giustificato economicamente!**

### Tabella Comparativa: Qualitativa vs Quantitativa

| Criterio | Analisi Qualitativa | Analisi Quantitativa |
| :--- | :--- | :--- |
| **Output** | Scale descrittive (Alto/Medio/Basso, 1–5, Heatmap) | Valori monetari oggettivi (€ / $, SLE, ALE) |
| **Velocità & Costo** | Rapida, economica, richiede meno dati storici | Lenta, complessa, richiede dati statistici affidabili |
| **Cost-Benefit Analysis** | Difficile giustificare budget precisi | Ideale per ROI, Business Case e decisioni CFO/Board |
| **Soggettività** | Alta (dipende dal giudizio degli esperti) | Bassa (ma dipende dalla qualità delle stime AV/EF/ARO) |
| **Best Practice ISACA** | **Approccio Ibrido (Semi-Quantitativo)**: screening qualitativo iniziale per filtrare i rischi critici, seguito da analisi quantitativa mirata sui top risk. |

---

## 5. Le 4 Opzioni di Trattamento del Rischio (Risk Treatment)

| Opzione | Significato | Quando usarla | Nota CISM |
| :--- | :--- | :--- | :--- |
| **Mitigate (Reduce)** | Implementare controlli per ridurre *likelihood* e/o *impact* | Rischio sopra tolerance, controllo cost-effective | Soluzione più comune; lascia sempre un *residual risk* |
| **Transfer (Share)** | Trasferire l'impatto finanziario a terzi (cyber insurance, outsourcing, SLA con penali) | Impatto alto, bassa probabilità (eventi catastrofici) | **NON trasferisce mai l'accountability né il danno reputazionale!** |
| **Avoid (Terminate)** | Eliminare l'attività, il processo o la tecnologia che genera il rischio | Rischio inaccettabile e costo di mitigazione superiore al beneficio del business | Decisione estrema, spetta al Senior Management |
| **Accept (Tolerate)** | Non applicare ulteriori controlli, accettando formalmente il rischio | Rischio residuo $\le$ *risk appetite/tolerance*, o costo del controllo > ALE | Richiede **approvazione formale scritta** del Risk/Business Owner |

> **Trappola d'esame**: Un'azienda stipula una polizza di **Cyber Insurance** da €10M. Cosa ha trasferito? Solo una parte dell'**impatto finanziario**. La responsabilità legale/normativa (*accountability*) e il danno d'immagine restano **interamente in capo all'organizzazione**.

---

## 6. Tipologie di Controlli & Third-Party Risk Management (TPRM)

### Classificazione dei Controlli (Funzione × Natura)
- **Preventive**: impediscono l'evento (MFA, firewall, separazione dei compiti/SoD, background check).
- **Detective**: individuano eventi in corso o avvenuti (SIEM, IDS, log audit, CCTV).
- **Corrective**: ripristinano la normalità dopo l'evento (backup restore, patching, quarantena EDR).
- **Deterrent**: scoraggiano l'attaccante (banner legali, cartelli videosorveglianza, sanzioni disciplinari).
- **Compensating**: controllo alternativo quando il controllo primario non è tecnicamente/economicamente attuabile (es. segmentazione rete + IPS davanti a un macchinario legacy non patchabile).

### Third-Party & Supply Chain Risk Management (TPRM)
Quando si esternalizza un servizio (SaaS, IaaS, MSSP, fornitore paghe):
1. **Pre-contratto (Due Diligence)**: questionari SIG/CAIQ, revisione report **SOC 2 Type II** (attenzione: **Type II** verifica l'efficacia operativa nel tempo; Type I solo il design a una data precisa!) o certificazione ISO 27001.
2. **Contrattualistica**: inserire clausole di **Right-to-Audit**, **SLA** con metriche di sicurezza e tempi di notifica breach (es. < 24h), requisiti di cifratura, gestione sub-fornitori (*fourth-party risk*) e **Exit Strategy** (restituzione e distruzione certificata dei dati).
3. **Monitoraggio continuo**: revisione annuale dei report di audit, monitoraggio KRI del fornitore e verifica della compliance continua.

### Artefatto Reale: Schema JSON di un Risk Register CISM

```json
{
  "risk_id": "RSK-2026-014",
  "title": "Ransomware su ERP Legacy di produzione",
  "asset": "ERP-PROD-01",
  "data_owner": "VP Supply Chain",
  "inherent_risk": { "av_eur": 800000, "ef": 0.40, "aro": 0.30, "ale_eur": 96000 },
  "treatment": "Mitigate",
  "controls": ["Immutable Offsite Backups", "Network Micro-segmentation", "EDR + SOC 24/7"],
  "control_acs_eur": 35000,
  "residual_risk": { "ef": 0.15, "aro": 0.10, "ale_eur": 12000 },
  "net_annual_benefit_eur": 49000,
  "status": "In Remediation",
  "kri": "Percentuale endpoint ERP senza patch critiche > 15gg (soglia: 0%)",
  "next_review_date": "2026-06-30"
}
```

> **Trappola d'esame**: **Quando va ripetuto un Risk Assessment?** Non solo una volta l'anno: va rieseguito **ogni volta che avviene un cambiamento significativo** (*major change*) nell'ambiente di business, tecnologico, normativo o nel panorama delle minacce (es. migrazione al cloud, fusione/acquisizione, nuovo prodotto, nuova legge).
