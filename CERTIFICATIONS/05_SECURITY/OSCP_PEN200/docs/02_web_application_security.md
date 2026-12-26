# 02 — Web Application Security

## Obiettivi del Modulo
- Analizzare le principali classi di vulnerabilità web a livello architetturale.
- Distinguere le cause radice legate a validazione dell'input, gestione dei file, motori di template e serializzazione.
- Definire contromisure strutturali conformi alle best practice OWASP.

## 1. Modello Architetturale delle Vulnerabilità Web

La maggior parte delle vulnerabilità web nasce dalla mancata separazione tra **dati forniti dall'utente** e **istruzioni interpretate dal backend** (database, filesystem, interprete OS, motore di template o deserializzatore).

```
[Client / Browser]
        |  HTTP Request (Parametri, Header, Cookie, Body)
        v
[Web Server / Reverse Proxy] --> Controlli TLS, Routing, Virtual Host
        |
        v
[Application Layer] -----------> Parsing, Autenticazione, Autorizzazione
   |       |        |
   v       v        v
 [DB]  [Template] [OS/FS] -----> Punti critici di interpretazione dati
```

## 2. Classi Principali di Vulnerabilità e Mitigazioni

| Classe | Meccanismo Architetturale | Impatto Tipico | Contromisura Primaria |
| :--- | :--- | :--- | :--- |
| **SQL Injection (SQLi)** | Concatenazione diretta di input utente nelle query SQL | Accesso non autorizzato ai dati, bypass autenticazione | Prepared statements / query parametrizzate e ORM sicuri |
| **LFI / RFI** | Inclusione dinamica di percorsi file controllati dall'utente | Lettura file di configurazione sensibili o esecuzione codice | Allowlist statica degli identificatori, disabilitare `allow_url_include` |
| **SSTI** | Inserimento di input non filtrato nella struttura del template | Esecuzione di espressioni lato server | Separare dati e template, usare engine logic-less o sandbox |
| **Insecure Deserialization** | Ricostruzione di oggetti da flussi binari/testuali non fidati | Manipolazione stato applicativo o esecuzione di gadget | Evitare deserializzazione nativa su input non fidati; usare JSON con schema |
| **Command Injection** | Passaggio di input utente a shell di sistema (`sh -c`) | Esecuzione di comandi nel contesto del processo web | Usare API native senza shell (`execve` con array argomenti) e validazione stretta |

## 3. Confronto Difensivo: Pattern Vulnerabile vs Pattern Sicuro

### Query SQL (Python / DB-API)
- **Pattern a rischio**: Costruzione di stringhe SQL tramite concatenazione o f-string con variabili provenienti dalla richiesta HTTP.
- **Pattern sicuro**: Separazione netta tra struttura della query e parametri:

```python
# Esempio sicuro con query parametrizzata
cursor.execute("SELECT id, username FROM users WHERE username = %s", (user_input,))
```

### Invocazione di Processi di Sistema
- **Pattern a rischio**: Invocazione tramite shell intermediaria (`shell=True`) con argomenti concatenati.
- **Pattern sicuro**: Lista esplicita di argomenti con validazione allowlist:

```python
import subprocess

ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
if target in ALLOWED_HOSTS:
    subprocess.run(["/bin/ping", "-c", "1", target], check=True, shell=False)
```

## 4. Analisi dell'Autenticazione e Controllo Accessi

| Controllo | Verifica Architetturale | Errore Comune |
| :--- | :--- | :--- |
| **Autenticazione** | Gestione sessioni, token JWT, hashing password (Argon2/bcrypt) | Algoritmo debole, segreti hardcoded, cookie senza flag `HttpOnly`/`Secure` |
| **Autorizzazione (IDOR/BOLA)** | Controllo server-side di proprietà su ogni risorsa richiesta | Affidarsi a controlli solo lato client o a ID sequenziali non verificati |
| **Upload File** | Validazione MIME/magic bytes, rinomina file, storage isolato | Salvare file caricati dentro la webroot eseguibile |

> **Trappola d'esame**: Concentrarsi solo su form di login visibili trascurando endpoint API secondari, parametri negli header HTTP, cookie serializzati o virtual host configurati sullo stesso IP. Analizzare sempre l'intera superficie applicativa e i codici di risposta HTTP (301/302, 403, 500).

## 5. Checklist di Hardening Applicativo
1. Applicare **input validation** basata su allowlist e **output encoding** contestuale.
2. Impostare header di sicurezza (`Content-Security-Policy`, `X-Content-Type-Options`, `Strict-Transport-Security`).
3. Eseguire i processi applicativi con utenti dedicati privi di privilegi amministrativi e con filesystem in sola lettura ove possibile.
4. Centralizzare il logging degli errori lato server senza esporre stack trace dettagliati al client.
