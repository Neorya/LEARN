# Dominio 8 — Software Development Security (10%)

Il Dominio 8 integra la sicurezza nell'intero ciclo di vita dello sviluppo software (SDLC/DevSecOps), copre i modelli di maturità, la sicurezza dei database, le vulnerabilità applicative (OWASP), il Threat Modeling e la valutazione del software acquisito da terze parti.

---

## 8.1 Sicurezza nell'SDLC e Modelli di Sviluppo

### Modelli SDLC
- **Waterfall**: fasi sequenziali rigide; difficile gestire requisiti che cambiano, sicurezza spesso relegata alla fine (molto costoso correggere bug tardivi!).
- **Agile / Scrum**: iterazioni brevi (*sprint*), collaborazione continua; la sicurezza deve essere integrata come *Security User Stories* e *Definition of Done*.
- **DevSecOps ("Shift Left")**: automazione continua della sicurezza nella pipeline **CI/CD** (SAST, SCA, secrets scanning, container scanning, IaC scanning, DAST automatizzato).

### Modelli di Maturità del Software
- **CMMI (Capability Maturity Model Integration)** — 5 livelli:
  1. *Initial* (ad hoc, caotico)
  2. *Managed* (processi pianificati a livello di progetto)
  3. *Defined* (processi standardizzati a livello aziendale)
  4. *Quantitatively Managed* (controllo tramite metriche statistiche)
  5. *Optimizing* (miglioramento continuo e innovazione)
- **OWASP SAMM** (*Software Assurance Maturity Model*) e **BSIMM** (*Building Security In Maturity Model*): framework specifici per misurare la maturità della sicurezza applicativa.

### Separazione degli Ambienti e Gestione Configurazioni
- Separazione rigorosa tra **Development**, **Testing/QA**, **Staging** e **Production** (con **Separation of Duties**: gli sviluppatori non devono avere accesso diretto in scrittura alla produzione!).
- **Change & Version Control (Git)**: branch protetti, peer code review obbligatoria, firma dei commit, gestione centralizzata dei segreti (**Secret Vault**, mai password o API key nel codice sorgente!).

---

## 8.2 Sicurezza dei Database (Classico CISSP!)

### Proprietà ACID delle Transazioni
- **Atomicity**: "tutto o niente" (se una parte fallisce, l'intera transazione fa rollback).
- **Consistency**: la transazione porta il DB da uno stato valido a un altro stato valido rispettando tutti i vincoli (*referential integrity*).
- **Isolation**: transazioni concorrenti non interferiscono tra loro.
- **Durability**: una volta confermata (*commit*), la transazione persiste anche in caso di crash.

### Minacce Specifiche ai Database e Contromisure
- **Aggregation**: combinare più dati di classificazione bassa (ciascuno lecito) per ottenere un'informazione complessiva di classificazione superiore (es. elenco di tutti i contratti militari).
- **Inference**: dedurre informazioni riservate in modo indiretto analizzando dati non riservati (es. dedurre lo stipendio del direttore sottraendo tutti gli altri stipendi dalla media di reparto).
  - *Contromisure contro Aggregation e Inference*: **Polyinstantiation**, limitazione delle query, aggiunta di rumore statistico (*perturbation*), cell suppression, Views dedicate.
- **Polyinstantiation**: permette l'esistenza simultanea di due righe con la stessa chiave primaria ma con livelli di classificazione diversi (es. un utente *Secret* vede il vero destino di una nave militare, mentre un utente *Unclassified* vede una destinazione fittizia, impedendo così di dedurre l'esistenza della riga segreta!).
- **Integrità Referenziale**: garantisce che ogni *Foreign Key* punti a una *Primary Key* valida.

---

## 8.3 Vulnerabilità Applicative (OWASP Top 10) e Threat Modeling

### OWASP Top 10 & API Security — Difese Architetturali
- **Injection (SQLi, NoSQLi, OS Command Injection, LDAPi)**: **Parameterized Queries / Prepared Statements**, ORM sicuri, validazione rigorosa lato server tramite **Allow List** (mai affidarsi solo alla validazione lato client o a Deny List!).
- **Broken Access Control (IDOR / BOLA — Broken Object Level Authorization)**: verificare l'autorizzazione per *ogni singolo oggetto* lato server ad ogni chiamata API.
- **XSS (Stored, Reflected, DOM)**: **Context-Aware Output Encoding**, **Content Security Policy (CSP)**, cookie `HttpOnly` e `Secure`.
- **CSRF**: Anti-CSRF token crittografico + cookie `SameSite=Strict/Lax`.
- **SSRF (Server-Side Request Forgery)**: allow list di domini/IP consentiti lato server e blocco degli indirizzi interni/metadata cloud.
- **Race Conditions (TOC/TOU)**: mutua esclusione (mutex/lock), transazioni atomiche DB.
- **Memory Safety (Buffer Overflow, Use-After-Free)**: linguaggi memory-safe (Rust, Go, Java), ASLR, DEP/NX, stack canaries, bounds checking.
- **Improper Error Handling**: messaggi generici all'utente finale, dettagli completi solo nei log protetti lato server (*Fail Secure*).

### Threat Modeling nell'SDLC (STRIDE)
Applicato sui **Data Flow Diagram (DFD)** prima di scrivere codice:
- **S**poofing $\rightarrow$ Autenticazione forte (MFA, mTLS, OIDC)
- **T**ampering $\rightarrow$ Integrità (TLS, firme digitali, HMAC, validazione input)
- **R**epudiation $\rightarrow$ Non-Ripudio (audit log immutabili, firme digitali)
- **I**nformation Disclosure $\rightarrow$ Confidenzialità (AES-256-GCM, TLS 1.3, Least Privilege)
- **D**enial of Service $\rightarrow$ Disponibilità (rate limiting, autoscaling, CDN, timeout)
- **E**levation of Privilege $\rightarrow$ Autorizzazione (RBAC/ABAC, input validation, sandboxing)

---

## 8.4 Sicurezza del Software Acquisito e Supply Chain

Quando l'organizzazione acquista software commerciale (**COTS**), SaaS o integra librerie open-source:
- **SBOM (Software Bill of Materials)**: inventario standardizzato (SPDX / CycloneDX) di tutti i componenti e librerie di terze parti inclusi nel software.
- **SCA (Software Composition Analysis)**: monitoraggio continuo delle CVE nelle dipendenze.
- **Code Signing**: verifica crittografica dell'origine e dell'integrità di binari, container e aggiornamenti.
- **Valutazione Vendor**: richiedere report di pentest indipendenti, certificazioni (**SOC 2 Type 2**, ISO 27001), **SLA** per tempi massimi di rilascio patch critiche e clausole di **Software Escrow** (deposito del codice sorgente presso terzi nel caso il fornitore fallisca).
