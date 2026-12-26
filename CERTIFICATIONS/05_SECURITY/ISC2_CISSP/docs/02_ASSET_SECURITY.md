# Dominio 2 — Asset Security (10%)

Il Dominio 2 riguarda la protezione delle informazioni e degli asset fisici/digitali durante l'intero ciclo di vita: classificazione, ruoli di responsabilità, privacy, conservazione, sanitizzazione sicura (*data remanence*) e gestione dei supporti.

---

## 2.1 Classificazione delle Informazioni e degli Asset

Classificare i dati permette di applicare controlli **proporzionati al valore e al rischio**, evitando sia la sotto-protezione di segreti critici sia la spesa eccessiva su dati pubblici.

| Ambito Governativo / Militare | Ambito Commerciale / Aziendale | Impatto della Divulgazione |
| :--- | :--- | :--- |
| **Top Secret** | **Restricted / Critical / Proprietary** | Danno eccezionalmente grave alla sicurezza nazionale o alla sopravvivenza aziendale |
| **Secret** | **Confidential** | Danno grave al business, perdita vantaggio competitivo, sanzioni |
| **Confidential** | **Private / Internal Use Only** | Danno limitato; uso riservato ai dipendenti |
| **Unclassified** | **Public** | Nessun danno; destinato alla divulgazione esterna |

> **Regola CISSP sulla Classificazione**: I sistemi e i supporti che elaborano o archiviano dati di più livelli devono essere protetti secondo il **livello di classificazione più alto** presente su di essi (*High-Water Mark*).

---

## 2.2 Ruoli e Responsabilità sui Dati (Data Roles)

Distinguere esattamente questi ruoli è fondamentale per l'esame CISSP:

| Ruolo | Responsabilità Principale |
| :--- | :--- |
| **Data Owner** | Dirigente/Business Manager con responsabilità finale (*accountability*) sul set di dati: **decide la classificazione**, i criteri di accesso, la retention e l'approvazione delle eccezioni |
| **Data Custodian** | Personale IT/DBA/SysAdmin che esegue le direttive del Data Owner: implementa tecnicamente backup, cifratura, permessi ACL e patching |
| **Data Steward** | Responsabile della **qualità, accuratezza, coerenza e conformità** dei dati nel quotidiano (ponte tra Data Owner e utenti) |
| **Data Controller** *(GDPR)* | L'organizzazione che determina **finalità e mezzi** del trattamento dei dati personali |
| **Data Processor** *(GDPR)* | Terza parte (es. provider cloud, società paghe) che elabora i dati **per conto e su istruzione** del Data Controller |
| **Data Subject** *(GDPR)* | La persona fisica a cui appartengono i dati personali |
| **User** | Dipendente o soggetto autorizzato che utilizza i dati nel rispetto della AUP |

---

## 2.3 Ciclo di Vita dei Dati (Data Security Lifecycle)

```
[1. Create] -> [2. Store] -> [3. Use] -> [4. Share] -> [5. Archive] -> [6. Destroy]
```

1. **Create**: classificazione immediata e tagging/labeling alla nascita del dato.
2. **Store**: protezione *at rest* (AES-256, TDE, controlli fisici, storage ridondato).
3. **Use**: protezione *in use* (RBAC/ABAC, endpoint hardening, Confidential Computing/TEE, schermo privacy).
4. **Share**: protezione *in transit* (TLS 1.3, S/MIME, DLP, DRM/IRM).
5. **Archive**: conservazione a lungo termine secondo **Data Retention Policy** (requisiti legali/fiscali vs minimizzazione GDPR: *non conservare mai i dati più a lungo del necessario!*).
6. **Destroy**: eliminazione irreversibile alla fine della retention per eliminare la **Data Remanence**.

---

## 2.4 Data Remanence e Sanitizzazione (NIST SP 800-88)

La **Data Remanence** è la traccia residua di dati che rimane su un supporto di memorizzazione anche dopo una normale cancellazione (`rm`, `delete` o formattazione rapida), perché vengono rimossi solo i puntatori del filesystem.

### I 3 Livelli di Sanitizzazione (NIST SP 800-88 Rev. 1)

| Livello | Tecniche | Efficacia e Supporti |
| :--- | :--- | :--- |
| **1. Clear** | Sovrascrittura logica con zeri o dati casuali tramite comandi standard di lettura/scrittura | Protegge contro tecniche di recupero non invasive; **non** affidabile al 100% su SSD (wear leveling / over-provisioning) |
| **2. Purge** | **Degaussing** (campo magnetico intenso per HDD/nastri), **Cryptographic Erasure (Crypto-Shredding)** (distruzione della chiave crittografica), comandi firmware `ATA Secure Erase` / `NVMe Format` | Rende il recupero irrealizzabile anche con tecniche di laboratorio avanzate. **Attenzione**: il Degaussing **NON funziona su SSD/Flash**! Per gli SSD usare **Crypto-Shredding** o **Destroy** |
| **3. Destroy** | Distruzione fisica irreversibile: triturazione (*shredding*), incenerimento (*incineration*), polverizzazione (*pulverizing*), fusione, disintegrazione chimica | Unico metodo accettabile per dati Top Secret / altamente sensibili o supporti guasti non sanitizzabili. Richiede sempre un **Certificate of Destruction** |

> **Trappola d'esame CISSP**: Se un'azienda usa **SSD cifrati** in cloud (multi-tenant) o dismette dischi a stato solido, il metodo di sanitizzazione corretto è **Cryptographic Erasure (Crypto-Shredding)** (distruzione sicura della chiave di cifratura) o **Distruzione fisica** — **mai** il Degaussing!

---

## 2.5 Protezione della Privacy e Tecniche di Tutela dei Dati

- **Data Masking**: oscura parzialmente i dati reali (es. `****-****-****-1234`), statico (su DB di test) o dinamico (in tempo reale in base al ruolo utente).
- **Tokenization**: sostituisce un dato sensibile (es. numero carta di credito PAN) con un **token casuale privo di valore matematico**, conservando la mappatura in un *Token Vault* isolato. Fondamentale per ridurre lo **scope PCI-DSS**!
- **Anonymization**: rimozione irreversibile di tutti gli identificatori diretti e indiretti affinché il dato non sia più riconducibile a una persona (esce dallo scope GDPR se davvero irreversibile).
- **Pseudonymization**: sostituzione degli identificatori con uno pseudonimo reversibile tramite una chiave/tabella separata (resta comunque dato personale sotto GDPR, ma riduce il rischio).
- **DLP (Data Loss Prevention)**:
  - *Network DLP*: analizza traffico email/web in uscita al perimetro.
  - *Endpoint DLP*: blocca copia su USB, stampa, screenshot o upload browser direttamente sul PC.
  - *Storage / Cloud DLP*: scansiona repository, file server e SaaS per trovare dati classificati archiviati in posizioni non autorizzate.
- **DRM / IRM (Digital / Information Rights Management)**: applica protezioni persistenti (cifratura + divieto di stampa, copia, inoltro o scadenza temporale) direttamente al singolo documento, anche dopo che lascia il perimetro aziendale.
