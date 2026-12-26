# Capitolo 5 — ISACA Mindset & Trappole d'Esame

Molti candidati con 10–15 anni di esperienza tecnica (SysAdmin, Network Engineer, Pentester, SOC Lead) falliscono il CISM al primo tentativo **non per mancanza di conoscenze**, ma perché rispondono con un **Tech-First Mindset** invece dell'**ISACA Management-First Mindset**. Questo capitolo codifica le regole decisionali che trasformano un buon tecnico in un CISM certificato.

---

## 1. Management-First vs Tech-First Mindset

| Situazione d'Esame | Risposta Tech-First (SBAGLIATA al CISM) | Risposta ISACA Management-First (CORRETTA) |
| :--- | :--- | :--- |
| Nuova vulnerabilità critica annunciata | *"Patcha subito tutti i server in produzione"* | *"Valuta esposizione/rischio sugli asset critici e applica il processo di Change/Risk Management"* |
| Dipendenti usano SaaS non autorizzato (Shadow IT) | *"Blocca subito il dominio sul proxy/firewall"* | *"Comprendi l'esigenza di business, valuta il rischio e offri un'alternativa approvata con policy"* |
| Scoperta anomalia di sicurezza | *"Spegni la macchina e formatta il disco"* | *"Segui l'IRP: valida, isola preservando le prove e valuta l'impatto sul business"* |
| Audit rileva mancata conformità a una policy | *"Scrivi uno script per forzare la configurazione"* | *"Identifica la root cause, valuta il rischio residuo e collabora con il Business Owner per remediation o eccezione formale"* |
| Richiesta budget per nuovo strumento EDR/XDR | *"Mostra i dettagli tecnici delle firme malware"* | *"Presenta un Business Case con Cost-Benefit Analysis (CBA/ROI) allineato agli obiettivi di business"* |
| Esternalizzazione payroll in Cloud SaaS | *"Fai un pentest immediato sull'infrastruttura del vendor"* | *"Esegui Due Diligence (SOC 2 Type II), definisci requisiti di sicurezza, SLA e Right-to-Audit nel contratto"* |

---

## 2. La Gerarchia Decisionale ISACA (Piramide delle Priorità)

Quando tutte e 4 le risposte sembrano "ragionevoli", applica questa gerarchia dall'alto verso il basso:

```
                 /\
                /  \       1. LIFE SAFETY & LEGAL/REGULATORY COMPLIANCE
               /----\         (Sicurezza delle persone prima di tutto!)
              /      \     2. BUSINESS OBJECTIVES & STRATEGIC ALIGNMENT
             /--------\       (La sicurezza esiste per abilitare il business)
            /          \   3. GOVERNANCE & EXECUTIVE SPONSORSHIP
           /------------\     (Board accountability, Steering Committee, Policy)
          /              \ 4. RISK-BASED & COST-EFFECTIVE DECISIONS
         /----------------\   (Risk Assessment, CBA/ROI, Risk Appetite)
        /                  \ 5. PROCESS, PEOPLE & TECHNOLOGY (ultimo!)
       /____________________\ (Controlli tecnici solo come implementazione)
```

---

## 3. Decodifica delle Parole Chiave nelle Domande ISACA

Ogni domanda CISM contiene una parola chiave (spesso in MAIUSCOLO) che cambia radicalmente la risposta corretta:

| Parola Chiave | Come interpretarla | Strategia di selezione |
| :--- | :--- | :--- |
| **FIRST** | Ordine cronologico / prerequisito logico | Cerca l'azione **propedeutica**: *Assess / Understand / Identify / Classify / Review Policy / Obtain Sponsorship* prima di *Implement / Fix / Block*. |
| **BEST** / **MOST effective** | Soluzione più completa, strategica o sostenibile | Preferisci la risposta **ombrello** (es. *Security Governance / Steering Committee / Risk Assessment*) rispetto a un singolo controllo puntuale. |
| **PRIMARY** / **MAIN** | Scopo fondamentale / ragion d'essere | Chiediti *"Perché esiste questo processo?"* (es. scopo primario della BIA = identificare processi critici e impatto downtime; scopo primario del programma = supportare gli obiettivi di business). |
| **GREATEST** (concern / risk) | Rischio più grave per l'organizzazione | Cerca ciò che minaccia **accountability, governance, continuità del business o dati critici**, non un dettaglio tecnico isolato. |
| **LEAST** / **NOT** | Eccezione o opzione peggiore | Rileggi 2 volte la domanda per non cadere nell'inversione mentale! |

---

## 4. Le 15 Trappole Classiche dell'Esame CISM

1. **Confondere Accountability con Responsibility**: il CISO può delegare la *responsibility* operativa, ma l'*ultimate accountability* della sicurezza appartiene sempre al **Board / Senior Management** (e per i dati al **Data Owner**).
2. **Scegliere il CISO per accettare il rischio**: il CISO **non accetta mai** rischi di business; consiglia, valuta e documenta. Solo il **Business/Risk Owner** o il **Senior Management** possono firmare una *Risk Acceptance*.
3. **Scegliere il CISO per classificare i dati**: la classificazione spetta al **Data Owner**.
4. **Scegliere l'IT per definire RTO/RPO**: li definisce il **Business** tramite la **BIA**; l'IT progetta la soluzione per rispettarli.
5. **Pensare che la Cyber Insurance o l'Outsourcing trasferiscano la responsabilità**: trasferiscono solo parte del rischio finanziario/operativo; **accountability legale e reputazionale restano al cliente**.
6. **Usare SOC 2 Type I invece di Type II**: Type I valuta il *design* dei controlli in un singolo giorno; **Type II** valuta l'*efficacia operativa nel tempo* (quasi sempre la risposta corretta per vendor assurance).
7. **Scegliere Full Interruption Test come primo o miglior test**: è il più rischioso! Per sicurezza + validazione tecnica scegli **Parallel Test**; per testare ruoli/comunicazione senza impatti scegli **Tabletop**.
8. **Misurare la Security Awareness col tasso di completamento**: misura l'output amministrativo, non l'efficacia. La risposta corretta misura il **cambio comportamentale** (es. meno click phishing, più segnalazioni).
9. **Spendere più dell'ALE per un controllo**: viola il principio di **cost-effectiveness** (unica eccezione: obbligo di legge/normativo o **Life Safety**).
10. **Riportare il CISO al CIO**: genera **conflitto di interessi** (disponibilità/velocità IT vs sicurezza/rischio). Meglio riporto a **CEO, CRO, COO o Board/Audit Committee**.
11. **Implementare un controllo prima del Risk Assessment**: nell'universo ISACA, **assess before you act** (salvo emergenze di vita o contenimento immediato previsto dall'IRP).
12. **Eliminare tutto il rischio**: impossibile e antieconomico. L'obiettivo è portare il **rischio residuo** a un livello accettabile (entro il *risk appetite*).
13. **Confondere Policy con Standard o Procedure**: la *Policy* è ad alto livello e raramente cambia; lo *Standard* contiene parametri tecnici obbligatori (es. AES-256); la *Guideline* è facoltativa.
14. **Saltare il Legal Counsel in caso di breach o sospetto reato**: prima di contattare le forze dell'ordine o fare annunci pubblici, coinvolgere sempre **Legal Counsel** e **Senior Management**.
15. **Confondere KRI con KPI/KGI**:
    - *KGI* = obiettivo raggiunto (*lagging*)
    - *KPI* = performance del processo (*operational*)
    - *KRI* = allarme anticipato di aumento rischio (*leading*)

---

## 5. Checklist Rapida per Eliminare i Distrattori in 15 Secondi

Quando analizzi le 4 opzioni (`A`, `B`, `C`, `D`), poni queste 4 domande rapide:

```
[1] L'opzione risolve solo un sintomo tecnico ignorando il business/rischio?  --> SCARTA
[2] L'opzione scavalca Data Owner, Senior Management o Legal Counsel?         --> SCARTA
[3] L'opzione agisce (implement/block/buy) prima di valutare (assess/align)?  --> SCARTA (se domanda chiede FIRST)
[4] L'opzione contiene parole assolute ("always", "eliminate all risk")?      --> SOSPETTA / SCARTA
```

> **Regola d'oro finale ISACA**: *"Il CISM non è il tecnico più bravo in azienda: è il consulente strategico di fiducia che consente al business di assumere rischi informati in modo sicuro, conforme e misurabile."*
