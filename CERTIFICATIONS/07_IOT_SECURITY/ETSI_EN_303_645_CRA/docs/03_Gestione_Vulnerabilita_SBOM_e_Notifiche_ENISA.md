# Dominio 3: Gestione Vulnerabilità, SBOM & Obblighi di Notifica ENISA/CSIRT

## 1. Obblighi di Notifica CRA (Articolo 14) — La Pipeline 24h / 72h / 14gg

L'Articolo 14 del Regolamento (UE) 2024/2847 impone ai fabbricanti un processo rigoroso e scadenzato per notificare **due categorie di eventi**:
1. **Vulnerabilità attivamente sfruttate** (*Actively Exploited Vulnerabilities*) contenute nel prodotto con elementi digitali;
2. **Incidenti gravi** (*Severe Incidents*) che impattano la sicurezza del prodotto (es. compromissione della pipeline di build/signing OTA).

Le notifiche vengono inviate tramite la **Single Reporting Platform (SRP)** gestita da **ENISA**, che inoltra simultaneamente la segnalazione al **CSIRT nazionale designato come coordinatore** (in Italia: **CSIRT Italia / ACN**) e a ENISA stessa.

### Timeline Obbligatoria di Notifica (Art. 14 CRA)

```
T = 0 (Consapevolezza del fabbricante / "Becoming aware")
  |
  +---> [ Entro 24 ORE ]   EARLY WARNING (Preallarme)
  |       - Stato membro in cui il prodotto è reso disponibile
  |       - Indicazione se la vulnerabilità è attivamente sfruttata
  |       - Informazioni preliminari su mitigazioni disponibili
  |
  +---> [ Entro 72 ORE ]   VULNERABILITY / INCIDENT NOTIFICATION
  |       - Informazioni generali sul prodotto e natura della vulnerabilità
  |       - Valutazione iniziale di gravità e impatto
  |       - Misure correttive o di mitigazione intraprese / pianificate
  |       - Informazioni per gli utenti (se applicabile)
  |
  +---> [ Entro 14 GIORNI ] FINAL REPORT (Relazione Finale)
          * Per Vulnerabilità: entro 14 gg dalla disponibilità di una
            misura correttiva/mitigativa (patch)
          * Per Incidenti Gravi: entro 1 mese dalla notifica delle 72h
          - Descrizione dettagliata + gravità/impatto + tipo di minaccia/root cause
          - Misure di mitigazione applicate e stato della patch
```

> **Trappola d'esame**: Fai estrema attenzione alla differenza per il **Final Report**:
> - Per una **vulnerabilità attivamente sfruttata**: entro **14 giorni** dal momento in cui diventa disponibile una **misura correttiva o mitigativa** (non 14 giorni da T=0!).
> - Per un **incidente grave**: entro **1 mese** dalla notifica delle 72 ore.
> Inoltre, il fabbricante deve **informare anche gli utenti impattati** senza indebito ritardo (Art. 14(8)), indicando le azioni correttive da intraprendere.

---

## 2. Software Bill of Materials (SBOM) nel CRA

L'Allegato I (Parte II, punto 1) e l'Allegato VII impongono al fabbricante di redigere e mantenere aggiornata una **SBOM** in formato **standardizzato e leggibile da macchina** (*machine-readable*), che includa almeno le **dipendenze di primo livello (top-level dependencies)** del prodotto.

### Confronto Formati SBOM Standard: CycloneDX vs SPDX

| Caratteristica | CycloneDX (OWASP / ECMA-424) | SPDX (Linux Foundation / ISO/IEC 5962) |
| :--- | :--- | :--- |
| **Focus primario** | Sicurezza applicativa, vulnerabilità, VEX integrato, supply chain IoT/firmware | Compliance licenze open-source, proprietà intellettuale e sicurezza (v3.0) |
| **Formati supportati** | JSON, XML, Protobuf | JSON, YAML, RDF/XML, Tag-Value |
| **Supporto VEX** | Nativo (`vulnerabilities` array in formato CycloneDX VEX/CDX) | Supportato via profilo Security/VEX (SPDX 3.0) o OpenVEX |
| **Supporto Hardware/Firmware** | Eccellente (`bom.components` con `type: "firmware"`, `"device"`, `"library"`) | Buono (esteso in SPDX 3.0 con profili Hardware/Build) |
| **Quando usarlo** | **Preferito per audit IoT/CRA** orientati a gestione CVE, VEX e pipeline CI/CD | **Preferito quando serve forte tracciabilità licenze OSS** + standard ISO |

### Esempio Reale di SBOM CycloneDX 1.5 (Estratto JSON)

```json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.5",
  "serialNumber": "urn:uuid:3e671687-395b-41f5-a30f-a58921a69b79",
  "version": 1,
  "metadata": {
    "timestamp": "2026-11-15T10:00:00Z",
    "component": {
      "type": "firmware",
      "name": "es-gw-400-firmware",
      "version": "3.4.2",
      "supplier": { "name": "EuroSmart IoT S.r.l." }
    }
  },
  "components": [
    {
      "type": "library",
      "name": "openssl",
      "version": "3.0.14",
      "purl": "pkg:generic/openssl@3.0.14",
      "hashes": [
        { "alg": "SHA-256", "content": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" }
      ],
      "licenses": [{ "license": { "id": "Apache-2.0" } }]
    },
    {
      "type": "operating-system",
      "name": "busybox",
      "version": "1.36.1",
      "purl": "pkg:generic/busybox@1.36.1",
      "licenses": [{ "license": { "id": "GPL-2.0-only" } }]
    }
  ]
}
```

### Comandi CLI Reali per Generazione SBOM e Scansione CVE (CI/CD)

```bash
# Generare una SBOM CycloneDX JSON da un rootfs firmware IoT con Syft
syft dir:/build/rootfs -o cyclonedx-json=sbom_es_gw_400_v3.4.2.cdx.json

# Generare una SBOM SPDX JSON per compliance licenze + ISO/IEC 5962
syft dir:/build/rootfs -o spdx-json=sbom_es_gw_400_v3.4.2.spdx.json

# Scansionare la SBOM per vulnerabilità note con Grype (gate CI/CD CRA Allegato I)
grype sbom:sbom_es_gw_400_v3.4.2.cdx.json --fail-on high -o json > cve_report.json

# Validare lo schema CycloneDX con cyclonedx-cli
cyclonedx validate --input-file sbom_es_gw_400_v3.4.2.cdx.json --input-version v1_5
```

> **Trappola d'esame**: Il CRA **NON obbliga** il fabbricante a rendere pubblica la SBOM al pubblico generale! La SBOM deve essere inserita nel **Fascicolo Tecnico** e messa a disposizione delle **Autorità di Vigilanza del Mercato (Market Surveillance Authorities)** su richiesta motivata (per proteggere la proprietà intellettuale e non esporre dettagli interni).

---

## 3. VEX (Vulnerability Exploitability eXchange) e Gestione Falsi Positivi

Quando una scansione SBOM rileva una CVE (es. in `openssl` o `busybox`), la libreria potrebbe essere compilata senza la funzione vulnerabile o non raggiungibile sul dispositivo IoT. Un documento **VEX** (es. OpenVEX o CycloneDX VEX) consente al fabbricante di attestare formalmente lo stato della vulnerabilità:
- `not_affected` (con giustificazione standard, es. `vulnerable_code_not_in_execute_path` o `component_not_present`);
- `affected` (patch in corso);
- `fixed` (risolta nella versione X.Y.Z);
- `under_investigation`.

---

## 4. Coordinated Vulnerability Disclosure (CVD) e RFC 9116

Sia **ETSI EN 303 645 (Provision 5.2-1)** sia il **CRA (Allegato I, Parte II)** sia **ISO/IEC 29147** richiedono una policy CVD chiara e un punto di contatto pubblico. Lo standard di fatto per il rilevamento automatico è **RFC 9116** (`/.well-known/security.txt`):

```text
Contact: mailto:psirt@eurosmart.example.eu
Contact: https://eurosmart.example.eu/security/report
Expires: 2027-12-31T23:59:59.000Z
Encryption: https://eurosmart.example.eu/.well-known/psirt-pgp-key.asc
Preferred-Languages: it, en
Canonical: https://eurosmart.example.eu/.well-known/security.txt
Policy: https://eurosmart.example.eu/security/cvd-policy
```

### Ciclo di Vita PSIRT (ISO/IEC 29147 + ISO/IEC 30111)
1. **Receipt & Acknowledgement**: conferma di ricezione al ricercatore (tipicamente entro 2–5 giorni lavorativi).
2. **Triage & Verification**: riproduzione interna, valutazione gravità e verifica se la vulnerabilità è *attivamente sfruttata* (in tal caso scatta il timer delle **24h ENISA/CSIRT**!).
3. **Remediation & Testing**: sviluppo della patch di sicurezza (separata da nuove feature ove possibile) e regression test.
4. **Coordinated Disclosure & Advisory**: rilascio OTA firmato + pubblicazione Security Advisory (CSAF — *Common Security Advisory Framework* 2.0) e assegnazione CVE tramite CNA.

---

## 5. Periodo di Supporto (Support Period — Art. 13(8) CRA)

Uno dei requisiti più impattanti del CRA riguarda la durata del supporto di sicurezza:
- Il fabbricante determina il **periodo di supporto** in base alla durata d'uso prevista del prodotto, ma tale periodo deve essere **almeno di 5 anni** dalla data di immissione sul mercato.
- **Eccezione unica**: se la durata d'uso prevista (*expected product lifetime*) è **inferiore a 5 anni** (es. un dispositivo usa-e-getta o a batteria sigillata non sostituibile da 2 anni), il periodo di supporto può corrispondere a tale durata prevista, ma deve essere giustificato e dichiarato chiaramente.
- La data di fine supporto (almeno **mese e anno**) deve essere indicata in modo chiaro e comprensibile all'utente al momento dell'acquisto (Allegato II).
- Gli aggiornamenti di sicurezza devono rimanere **disponibili gratuitamente** per almeno **10 anni** dalla data di immissione sul mercato o per il resto del periodo di supporto (il periodo più lungo) in termini di archiviazione/accesso alle patch rilasciate.
