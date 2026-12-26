# 05 — Web Application, API, Wireless & Mobile Security (Moduli 13–17)

Questo capitolo copre uno dei blocchi più pesanti sia dell'esame `312-50` sia del `CEH Practical`: sicurezza di **Web Server**, **Web Application** (OWASP Top 10, SQLi, XSS, SSRF, API Security), **Reti Wireless (WEP/WPA2/WPA3)** e **Piattaforme Mobile**.

---

## 1. Web Server & Web Application Security (Moduli 13–14)

### 1.1 Architettura HTTP e Header di Sicurezza Fondamentali
Un Web Server ben configurato riduce drasticamente la superficie d'attacco applicativa mediante header HTTP difensivi:

| Header HTTP Difensivo | Scopo Principale | Esempio Raccomandato |
| :--- | :--- | :--- |
| `Strict-Transport-Security` (HSTS) | Forza il browser a usare sempre HTTPS (anti SSL-stripping) | `max-age=31536000; includeSubDomains` |
| `Content-Security-Policy` (CSP) | Controlla le sorgenti consentite per script, immagini e frame (difesa primaria contro **XSS**) | `default-src 'self'; script-src 'self'` |
| `X-Frame-Options` / `frame-ancestors` | Impedisce il caricamento in `<iframe>` esterni (anti **Clickjacking**) | `DENY` o `SAMEORIGIN` |
| `X-Content-Type-Options` | Impedisce il MIME-sniffing del browser | `nosniff` |
| `Referrer-Policy` | Evita il leak di URL sensibili nell'header `Referer` | `strict-origin-when-cross-origin` |

### 1.2 OWASP Top 10 & Vulnerabilità Web Critiche (Concetti e Mitigazioni)
| Vulnerabilità | Meccanismo Concettuale | Mitigazione Primaria |
| :--- | :--- | :--- |
| **Broken Access Control (IDOR)** | L'app non verifica che l'utente autenticato sia autorizzato ad accedere a una risorsa (es. modifica di `?invoice_id=1042` in `1043`). | Controllo di autorizzazione **lato server** per ogni richiesta (RBAC/ABAC) e uso di UUID non prevedibili. |
| **Cross-Site Scripting (XSS)** | Iniezione di codice client-side (JavaScript) non sanitizzato in pagine viste da altri utenti. Tre tipi: **Reflected** (via URL), **Stored/Persistent** (salvato su DB), **DOM-based** (lato client JS). | **Output Encoding** contestuale (HTML/JS/URL), **Content Security Policy (CSP)**, cookie `HttpOnly`. |
| **SSRF (Server-Side Request Forgery)** | L'applicazione effettua richieste HTTP verso URL forniti dall'utente, permettendo di raggiungere servizi interni non esposti (es. endpoint metadati cloud `169.254.169.254`). | **Allowlist** rigorosa di domini/IP consentiti, blocco di indirizzi privati/loopback/link-local, **IMDSv2** su AWS. |
| **Directory / Path Traversal** | Manipolazione di percorsi file (es. `../`) per leggere file fuori dalla web root. | Non passare input utente direttamente a funzioni filesystem; usare mappature indirect ID e canonicalizzazione dei percorsi. |
| **XXE (XML External Entity)** | Parser XML configurati per risolvere entità esterne (`DOCTYPE`/`ENTITY`) che consentono lettura file locali o SSRF. | Disabilitare DTD ed External Entities nel parser XML; preferire **JSON**. |
| **Insecure Deserialization** | Deserializzazione di oggetti non fidati che altera la logica applicativa o innesca esecuzione di codice. | Evitare formati binari nativi su input non fidati; usare JSON con validazione schema e firma integrità (HMAC). |
| **Command Injection** | Concatenazione di input utente in chiamate di sistema (`system()`, `exec()`). | Evitare la shell di sistema; usare API native del linguaggio e passare argomenti come array separati con validazione stretta. |

> **Trappola d'esame**: Non confondere **XSS** e **CSRF**. Nell'**XSS** l'attaccante sfrutta la *fiducia che il browser dell'utente ripone nel sito* (eseguendo script nel contesto del sito); nel **CSRF** l'attaccante sfrutta la *fiducia che il sito ripone nel browser autenticato dell'utente* (inviando azioni non volute tramite cookie inviati automaticamente). Difesa CSRF: **Anti-CSRF Token** + **`SameSite` cookie**.

---

## 2. SQL Injection — SQLi (Modulo 15)

La **SQL Injection** si verifica quando input non fidati vengono concatenati direttamente nella costruzione di query SQL, permettendo di alterare la logica della query stessa.

### 2.1 Classificazione delle Tipologie di SQLi
```text
                         +-------------------+
                         |   SQL Injection   |
                         +---------+---------+
                                   |
          +------------------------+------------------------+
          |                        |                        |
   +------v-------+        +-------v--------+       +-------v--------+
   |   In-Band    |        |  Inferential   |       |  Out-of-Band   |
   |  (Classica)  |        |    (Blind)     |       |     (OOB)      |
   +------+-------+        +-------+--------+       +----------------+
          |                        |                (Canale DNS/HTTP
   - Error-Based            - Boolean-Based          separato)
   - UNION-Based            - Time-Based
```

- **In-Band (Error-Based & UNION-Based)**: Il risultato o il messaggio di errore del DBMS viene restituito direttamente nella stessa risposta HTTP.
- **Inferential (Blind — Boolean-Based & Time-Based)**: L'applicazione non restituisce errori né dati diretti; la condizione viene dedotta dal cambiamento nella risposta della pagina (vero/falso) oppure dal ritardo temporale della risposta.
- **Out-of-Band (OOB)**: I dati o la conferma vengono inviati su un canale alternativo (es. risoluzione DNS o richiesta HTTP iniziata dal database server).

### 2.2 Codice Vulnerabile vs Codice Sicuro (Remediation Definitiva)
L'unica difesa strutturale e definitiva contro la SQL Injection è la separazione netta tra codice SQL e dati tramite **Parameterized Queries (Prepared Statements)** o **Stored Procedures parametrizzate**:

```python
# VULNERABILE: concatenazione diretta di input utente nella stringa SQL
# query = f"SELECT id, username FROM users WHERE username = '{user_input}'"

# SICURO: Prepared Statement / Parameterized Query (il driver tratta l'input come puro dato)
cursor.execute(
    "SELECT id, username FROM users WHERE username = %s",
    (user_input,)
)
```

Altre difese in profondità: *Least Privilege* sull'account DB dell'applicazione (mai usare `sa` o `root`), disabilitare messaggi di errore SQL dettagliati in produzione, validazione input *allowlist*, WAF come controllo compensativo.

---

## 3. API Security (OWASP API Top 10)

Le applicazioni moderne (SPA, Mobile, Microservizi) espongono API **REST**, **GraphQL** e **gRPC**:
- **BOLA (Broken Object Level Authorization)**: Equivalente API dell'IDOR (`GET /api/v1/orders/5512` accessibile da altro utente). È stabilmente al #1 della OWASP API Top 10.
- **BFLA (Broken Function Level Authorization)**: Utente standard che invoca endpoint amministrativi (`DELETE /api/v1/admin/users/10`).
- **JWT (JSON Web Token) Security**: Un JWT ha 3 parti Base64URL (`Header.Payload.Signature`).
  - Rischi comuni: accettazione dell'algoritmo `"alg": "none"`, confusione tra algoritmo asimmetrico (`RS256`) e simmetrico (`HS256`), segreti HMAC deboli, mancata verifica della scadenza (`exp`).
  - **Difesa**: Imporre lato server l'algoritmo atteso, usare chiavi robuste o RS256/ES256, validare `iss`, `aud`, `exp`, e non salvare dati segreti nel payload (è solo codificato in Base64, non cifrato!).
- **Rate Limiting & Schema Validation**: Proteggono da *Unrestricted Resource Consumption* e *Mass Assignment* (filtrare sempre i campi aggiornabili tramite DTO espliciti).

---

## 4. Wireless Networks Security (Modulo 16)

### 4.1 Confronto Protocolli di Sicurezza Wi-Fi (Domanda Garantita all'Esame)
| Standard | Crittografia | Integrità | Scambio Chiavi / Auth | Stato di Sicurezza |
| :--- | :--- | :--- | :--- | :--- |
| **WEP** | RC4 (IV 24-bit corto) | CRC-32 (non crittografico) | Chiave statica | **Completamente insicuro** (riuso IV) |
| **WPA** | TKIP (basato su RC4) | Michael (MIC) | 4-Way Handshake / PSK | **Deprecato / Insicuro** |
| **WPA2** | **AES-CCMP** | CBC-MAC | 4-Way Handshake (PSK o 802.1X) | Sicuro con 802.1X; WPA2-PSK esposto ad analisi offline dell'handshake e KRACK su client non patchati |
| **WPA3** | **AES-CCMP / GCMP-256** | GMAC | **SAE (Simultaneous Authentication of Equals / Dragonfly)** | **Standard Raccomandato**: **Forward Secrecy**, resistenza a dizionario offline, **PMF (802.11w)** obbligatorio |

> **Trappola d'esame**: **WPA3-Personal** sostituisce il classico 4-Way Handshake PSK con **SAE (Simultaneous Authentication of Equals)** basato sull'algoritmo **Dragonfly**, impedendo l'analisi offline delle password anche se l'handshake viene catturato e introducendo la **Perfect Forward Secrecy (PFS)**. Inoltre rende obbligatorio **PMF (Protected Management Frames — 802.11w)** contro i frame di deautenticazione falsificati.

### 4.2 Minacce Wireless e Contromisure
- **Rogue Access Point & Evil Twin**: Un AP non autorizzato (o che clona l'SSID aziendale con segnale più forte) per intercettare credenziali tramite *Captive Portal* fasullo.
  - **Difesa**: **WIPS/WIDS** (Wireless Intrusion Prevention), autenticazione mutua basata su certificati (**WPA3-Enterprise / 802.1X EAP-TLS**) e NAC (802.1X su porte switch cablate).
- **WPS (Wi-Fi Protected Setup)**: Il PIN a 8 cifre viene validato in due metà separate, riducendo drasticamente lo spazio di ricerca. *Difesa*: **Disabilitare WPS**.
- **Bluetooth**: **Bluejacking** (invio messaggi non richiesti — fastidio), **Bluesnarfing** (furto dati/rubrica senza consenso), **Bluebugging** (controllo completo del dispositivo). *Difesa*: Disabilitare Bluetooth quando non in uso, modalità non rilevabile, aggiornare firmware.

---

## 5. Mobile Platform Security (Modulo 17)

- **Architettura Android vs iOS**:
  - **Android**: Basato su Linux kernel, applicazioni in formato `.apk`/`.aab` isolate tramite UID univoco (*Application Sandbox*), permessi in `AndroidManifest.xml`. Rischi tipici: sideloading di APK non fidati, **Rooting** (rimozione sandbox), archiviazione dati in chiaro (`SharedPreferences`/SQLite non cifrati).
  - **iOS**: Architettura chiusa, firma obbligatoria del codice, **Secure Enclave** per chiavi crittografiche e biometria. Rischio principale: **Jailbreaking** (aggiramento della firma e della sandbox).
- **OWASP Mobile Top 10 & Difese**:
  - **Certificate Pinning**: Impedisce l'intercettazione TLS da parte di proxy non fidati.
  - **MDM / UEM (Mobile Device Management)**: Gestione centralizzata di policy BYOD/COPE, cifratura dispositivo, containerizzazione dati aziendali e **Remote Wipe** in caso di smarrimento.
