# Modulo 02 — Cyber Threats, IoCs & Attack Methodology

Questo modulo analizza il panorama delle minacce informatiche, le categorie di attacco (rete, host, applicazioni), gli **Indicators of Compromise (IoC)** e i modelli concettuali per comprendere la progressione di un'intrusione.

---

## 1. Categorie di Minacce e Tipologie di Attori

Per un analista SOC, comprendere *chi* attacca e *perché* aiuta a valutare la priorità di un alert.

| Categoria Attore | Motivazione Tipica | Impatto Principale per il SOC |
| :--- | :--- | :--- |
| **Cybercriminals** | Profitto economico (ransomware, frodi) | Alta frequenza, campagne opportunistiche o mirate |
| **APT / Nation-State** | Spionaggio, sabotaggio strategico | Persistenza prolungata, movimenti lenti e silenziosi |
| **Hacktivists** | Cause politiche o ideologiche | Defacement, DDoS, esfiltrazione pubblica |
| **Insider Threats** | Rancore, guadagno personale o negligenza | Difficili da rilevare perché usano credenziali legittime |

---

## 2. Modelli di Progressione dell'Attacco

### A. Lockheed Martin Cyber Kill Chain
Modello sequenziale a 7 fasi utile per comprendere l'intrusion lifecycle dall'esterno verso l'interno:

```text
[1. Reconnaissance] -> [2. Weaponization] -> [3. Delivery] -> [4. Exploitation]
         -> [5. Installation] -> [6. Command & Control] -> [7. Actions on Objectives]
```

- **Valore per il SOC:** Interrompere la catena in una fase precoce (es. Delivery o Exploitation) impedisce il raggiungimento dell'obiettivo finale.
- **Limite:** È focalizzata soprattutto sul perimetro iniziale e meno dettagliata sui movimenti interni post-compromissione.

### B. MITRE ATT&CK Framework
Base di conoscenza globale dei comportamenti avversari organizzata per **Tattiche** (il *perché*, es. *Initial Access*, *Lateral Movement*, *Exfiltration*) e **Tecniche** (il *come*).

| Aspetto | Cyber Kill Chain | MITRE ATT&CK |
| :--- | :--- | :--- |
| **Struttura** | Lineare (7 fasi sequenziali) | Matrice non lineare (Tattiche × Tecniche) |
| **Focus** | Perimetro e consegna iniziale | Ciclo completo, soprattutto post-compromissione |
| **Uso nel SOC** | Comunicazione ad alto livello e difesa perimetrale | Gap analysis delle detection, threat hunting, mappatura use case |

> **Trappola d'esame**: All'esame CSA, quando uno scenario descrive la necessità di mappare la copertura delle regole SIEM rispetto a comportamenti post-compromissione (come movimenti laterali o persistenza), la scelta migliore è **MITRE ATT&CK**, non la Cyber Kill Chain.

---

## 3. Macro-Categorie di Attacchi (Rete, Host, Applicazioni)

### Attacchi a Livello di Rete
- **Ricognizione e Scansione:** Identificazione di host attivi e servizi esposti; rilevabile tramite picchi di connessioni fallite o traffico anomalo su firewall/IDS.
- **Denial of Service (DoS / DDoS):** Saturazione di banda, risorse di sistema o stato applicativo per degradare la disponibilità.
- **Intercettazione / Man-in-the-Middle (MitM):** Alterazione del percorso di rete o spoofing di protocolli locali per osservare o modificare il traffico.

### Attacchi a Livello di Host e Identità
- **Abuso di Credenziali:** Tentativi ripetuti di autenticazione (brute-force, password spraying) o riutilizzo di credenziali compromesse.
- **Malware e Ransomware:** Esecuzione di codice non autorizzato mirato a cifratura dati, furto di informazioni o stabilimento di canali di controllo remoto.
- **Privilege Escalation e Persistenza:** Elevazione dei permessi locali o di dominio e configurazione di meccanismi per sopravvivere ai riavvii.

### Attacchi a Livello Applicativo (Web)
- **Injection (es. SQL Injection, Command Injection):** Invio di input non sanificati interpretati dal backend applicativo; mitigazione tramite *parameterized queries* e validazione rigorosa.
- **Cross-Site Scripting (XSS):** Esecuzione di script non autorizzati nel browser della vittima; mitigazione tramite *output encoding* e Content Security Policy (CSP).
- **Broken Authentication / Session Hijacking:** Gestione debole di token o cookie di sessione; mitigazione tramite MFA, rotazione sessioni e flag sicuri (`HttpOnly`, `Secure`).

---

## 4. Indicators of Compromise (IoC) vs Indicators of Attack (IoA)

| Caratteristica | IoC (Indicator of Compromise) | IoA (Indicator of Attack) |
| :--- | :--- | :--- |
| **Natura** | Evidenza forense **reattiva** (artefatto statico) | Segnale **comportamentale** di intento malevolo in corso |
| **Esempi** | Hash di file, indirizzi IP malevoli, domini sospetti | Sequenze anomale di processi, connessioni periodiche atipiche |
| **Durata** | Breve (facili da cambiare per l'attaccante) | Lunga (cambiare comportamento/TTP è costoso) |
| **Rilevazione** | Matching su feed Threat Intelligence / blacklist | Regole di correlazione SIEM, EDR comportamentale, UEBA |

> **Trappola d'esame**: Un **hash file** o un **IP malevolo** è sempre un **IoC** (evidenza di qualcosa già avvenuto o artefatto noto). Rilevare una sequenza comportamentale anomala indipendentemente dall'hash del file è invece un approccio basato su **IoA / TTP**.

---

## 5. Esempio Concettuale di Analisi Difensiva (Triage Network vs Host)

Quando arriva un alert su traffico sospetto verso un dominio sconosciuto, l'analista SOC verifica:
1. **Origine e Asset:** Chi è l'host sorgente? È una workstation utente o un server critico?
2. **Contesto di Rete:** Il traffico è stato bloccato (`DENY`) o consentito (`ALLOW`) dal firewall/proxy?
3. **Contesto Host:** Quale processo ha generato la connessione e sotto quale account utente?

```bash
# Verifica difensiva locale (Linux) di socket attivi e processi associati durante triage host
ss -tunap

# Verifica cronologia recente di connessioni DNS/risoluzione o servizi attivi
systemctl list-units --type=service --state=running
```

---

## 6. Checklist Rapida Modulo 02
- [ ] Distinguo le 7 fasi della Cyber Kill Chain dal modello a matrice di MITRE ATT&CK.
- [ ] Conosco la differenza chiave tra IoC (artefatti statici) e IoA (comportamenti in corso).
- [ ] So classificare un incidente tra attacco di rete, host/identità o applicativo e indicarne la mitigazione difensiva.
- [ ] Comprendo perché le Insider Threats richiedono monitoraggio comportamentale (UEBA) oltre ai controlli perimetrali.
