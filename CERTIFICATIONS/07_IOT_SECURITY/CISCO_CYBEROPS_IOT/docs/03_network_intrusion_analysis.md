# Modulo 03 — Network Intrusion Analysis (25% CBROPS)

Questo modulo copre il dominio **Network Intrusion Analysis (25%)** dell'esame `200-201 CBROPS`. È uno dei moduli più pratici dell'esame: richiede di leggere e scrivere regole **Snort/Suricata**, applicare **Regular Expressions (PCRE)**, estrarre artefatti da **PCAP**, mappare intrusioni con **Cyber Kill Chain** e **Diamond Model**, e valutare l'affidabilità degli alert (TP/FP/TN/FN).

---

## 1. Anatomia delle Regole Snort & Suricata

Snort (motore IDS/IPS di Cisco Secure Firewall / Firepower) e Suricata condividono una sintassi di base quasi identica composta da **Rule Header** e **Rule Options**:

```text
[Action] [Protocol] [Src IP] [Src Port] [Dir] [Dst IP] [Dst Port] ( [Rule Options] )
```

Esempio reale di regola Snort 2/3 per rilevare un download sospetto su HTTP:
```snort
alert tcp $HOME_NET any -> $EXTERNAL_NET $HTTP_PORTS ( \
    msg:"MALWARE-CNC Suspicious User-Agent and Binary Download"; \
    flow:to_server,established; \
    content:"GET "; depth:4; \
    content:"/gate.php"; http_uri; nocase; \
    pcre:"/User-Agent\x3a\s+Mozilla\/4\.0\s+\(compatible;\s+MSIE\s+6\.0\)/iH"; \
    classtype:trojan-activity; \
    sid:1000042; rev:2; \
)
```

### 1.1 Rule Header — Componenti Principali
- **Action**:
  - `alert`: genera alert e logga il pacchetto (modalità IDS).
  - `log`: logga il pacchetto senza generare alert.
  - `pass`: ignora il pacchetto.
  - `drop` / `reject` / `sdrop`: modalità **IPS inline** (`drop` scarta silenziosamente; `reject` scarta e invia TCP RST o ICMP Unreachable; `sdrop` scarta senza loggare).
- **Protocol**: `tcp`, `udp`, `icmp`, `ip` (in Snort 3 / Suricata anche protocolli applicativi: `http`, `dns`, `tls`, `smb`).
- **IP & Porte**: supportano variabili (`$HOME_NET`, `$EXTERNAL_NET`, `$HTTP_PORTS`), CIDR (`10.0.0.0/8`), negazione (`!10.0.0.1`), liste (`[80,443,8080]`), intervalli (`1024:65535`).
- **Direction**: `->` (unidirezionale, la più comune) oppure `<>` (bidirezionale). **Non esiste `<-`!**

### 1.2 Rule Options & Modificatori di Payload Critici
| Opzione | Funzione Esatta |
|---|---|
| `msg:"..."` | Descrizione leggibile che appare nell'alert SIEM/IDS |
| `flow:to_server,established` | Verifica che la sessione TCP abbia completato il 3-way handshake e sia diretta al server (riduce drasticamente i False Positive) |
| `content:"..."` | Cerca una stringa ASCII o byte esadecimali tra pipe (`\|0d 0a\|` = CRLF) |
| `nocase` | Rende il precedente `content` case-insensitive |
| `offset:N` | Inizia a cercare `content` saltando i primi `N` byte dall'inizio del payload |
| `depth:N` | Cerca `content` solo entro i primi `N` byte a partire da `offset` |
| `distance:N` | Relativo al **precedente** `content`: salta `N` byte dalla fine del match precedente |
| `within:N` | Relativo al **precedente** `content`: il match deve terminare entro `N` byte dopo `distance` |
| `fast_pattern` | Indica al motore multi-pattern (Aho-Corasick) quale `content` usare per il pre-filtraggio veloce |
| `pcre:"/regex/flags"` | Perl Compatible Regular Expression (eseguita solo se i `content` precedenti fanno match) |
| `sid` & `rev` | Snort ID (`>= 1000000` per regole custom locali) e numero di revisione |

> **Trappola d'esame**: `offset`/`depth` sono **assoluti** (rispetto all'inizio del payload o del buffer), mentre `distance`/`within` sono **relativi** (rispetto alla fine del `content` precedente). Inoltre, i byte hex in Snort vanno racchiusi tra pipe `|4d 5a|` (header `MZ` di un eseguibile Windows PE).

---

## 2. Regular Expressions (PCRE) per Analisti SOC

Le regex sono essenziali sia per le regole Snort/Suricata che per `grep -E` e query SIEM:

| Metacarattere | Significato | Esempio |
|---|---|---|
| `.` | Qualsiasi carattere tranne newline | `c.t` -> `cat`, `cut`, `c9t` |
| `^` / `$` | Inizio / Fine riga (o stringa) | `^GET ` -> inizia con `GET ` |
| `*` / `+` / `?` | 0 o più / 1 o più / 0 o 1 occorrenza | `a+` -> `a`, `aaa` |
| `{n,m}` | Da `n` a `m` ripetizioni | `[0-9]{1,3}` -> ottetto numerico |
| `\d` / `\w` / `\s` | Cifra (`[0-9]`) / Alfanumerico+`_` / Spazio | `\d{4}-\d{2}-\d{2}` -> data ISO |
| `[a-f0-9]` / `[^0-9]` | Classe di caratteri / Classe negata | `[0-9a-f]{64}` -> hash SHA-256 |
| `(a\|b)` | Alternanza con gruppo | `(cmd\|powershell)\.exe` |
| `\` | Escape di caratteri speciali (`.`, `?`, `/`, `\`) | `\.exe$` -> termina esattamente con `.exe` |

Flag PCRE in Snort: `/i` (case-insensitive), `/m` (multiline), `/s` (dotall, `.` include `\n`), `/U` (cerca nel buffer `uri` decodificato in Snort 2).

---

## 3. Estrazione Artefatti da PCAP & Analisi Multi-Protocollo

Quando un alert IDS scatta, l'analista deve pivotare sul **PCAP** per ricostruire l'intera transazione ed estrarre eventuali file trasferiti (eseguibili, documenti, script).

### 3.1 Comandi Reali con `tshark`, `tcpdump` e `Zeek`
```bash
# 1. Estrarre tutti gli oggetti HTTP (es. eseguibili, ZIP, PDF) da un PCAP in una cartella
tshark -r incident.pcap --export-objects http,/tmp/extracted_http -q

# 2. Estrarre oggetti SMB (movimento laterale / ransomware su porta 445)
tshark -r incident.pcap --export-objects smb,/tmp/extracted_smb -q

# 3. Ricostruire lo stream TCP #0 in formato ASCII (equivalente a "Follow TCP Stream" di Wireshark)
tshark -r incident.pcap -q -z follow,tcp,ascii,0

# 4. Verificare i magic bytes e l'hash SHA-256 dei file estratti
file /tmp/extracted_http/*
sha256sum /tmp/extracted_http/*

# 5. Elaborare un PCAP con Zeek per generare log strutturati (conn.log, dns.log, http.log, files.log)
zeek -r incident.pcap
# Filtrare colonne da conn.log con zeek-cut
cat conn.log | zeek-cut id.orig_h id.resp_h id.resp_p proto orig_bytes resp_bytes conn_state
```

### 3.2 Indicatori di Compromissione (IoC) nei Protocolli Comuni
- **HTTP**: richieste `POST` periodiche verso IP raw (senza dominio), User-Agent obsoleti o vuoti, risposte `200 OK` con magic bytes `MZ` (`4D 5A`) o `PK` (`50 4B 03 04`) camuffate con estensione `.jpg`/`.css` o MIME `text/plain`.
- **DNS**: alto volume di query `NXDOMAIN` (indicatore di **DGA** — Domain Generation Algorithm), sottodomini molto lunghi codificati in Base32/Hex (DNS Tunneling), record `TXT` di grandi dimensioni.
- **SMB (TCP 445)**: accesso a share amministrative (`ADMIN$`, `C$`, `IPC$`), scrittura di eseguibili remoti + creazione servizi tramite DCE/RPC (`SVCCTL`).
- **ICMP**: payload anomalo (dimensione > 64 byte o testo/comandi in chiaro dentro Echo Request/Reply = **ICMP Tunneling**).

---

## 4. Modelli di Analisi delle Intrusioni

### 4.1 Lockheed Martin Cyber Kill Chain (7 Fasi)
```text
1. Reconnaissance  -> Raccolta info (OSINT, port scan, phishing target)
2. Weaponization   -> Creazione payload (exploit + backdoor in PDF/Office)
3. Delivery        -> Invio alla vittima (email phishing, USB, drive-by web)
4. Exploitation    -> Esecuzione codice sfruttando vulnerabilità/macro
5. Installation    -> Persistenza sull'host (Run key, servizio, web shell)
6. Command & Control (C2) -> Canale bidirezionale verso server attaccante
7. Actions on Objectives  -> Esfiltrazione dati, ransomware, sabotaggio OT
```
*Principio difensivo*: interrompere la catena in una qualsiasi fase impedisce il raggiungimento dell'obiettivo finale (es. bloccare il C2 via DNS/Proxy ferma l'esfiltrazione anche se l'host è stato infettato).

### 4.2 Diamond Model of Intrusion Analysis
Rappresenta ogni evento di intrusione come un diamante con **4 vertici core** collegati tra loro:
```text
                  [ Adversary ]
                   /    |    \
                  /     |     \
   [ Capability ] ------+------ [ Infrastructure ]
                  \     |     /
                   \    |    /
                   [ Victim ]
```
- **Adversary**: l'attore/operatore (spesso inizialmente sconosciuto, collegato tramite clustering di campagne).
- **Capability**: strumenti, tecniche, exploit, malware utilizzati dall'avversario.
- **Infrastructure**: risorse fisiche/logiche usate per consegnare la capability (IP C2, domini, email server, botnet).
- **Victim**: il target (organizzazione, persona, indirizzo IP, PLC industriale).
- **Meta-Features** (attributi di contorno): Timestamp, Phase (Kill Chain), Result, Direction, Methodology, Resources.
- **Pivoting**: il valore operativo del Diamond Model è usare un vertice noto (es. hash malware = *Capability*) per scoprire un altro vertice (es. IP C2 = *Infrastructure*) e trovare altre vittime.

### 4.3 MITRE ATT&CK vs Cyber Kill Chain
| Modello | Focus Principale | Granularità | Quando Usarlo |
|---|---|---|---|
| **Cyber Kill Chain** | Sequenza lineare esterna -> interna | 7 macro-fasi | Comunicazione executive, mappatura difese perimetrali |
| **Diamond Model** | Relazioni tra entità di un singolo evento | 4 vertici + meta-features | Threat Intelligence, pivoting investigativo, clustering campagne |
| **MITRE ATT&CK** | Tattiche (perché) e Tecniche (come) post-compromissione | Matrice dettagliata (Enterprise, Mobile, **ICS**) | Detection engineering, gap analysis SOC, mappatura comportamenti reali |

---

## 5. Classificazione degli Alert (Confusion Matrix)

| Realtà \ Alert IDS | **Alert Generato (Positive)** | **Nessun Alert (Negative)** |
|---|---|---|
| **Traffico Malevolo (Attack)** | **True Positive (TP)** — Rilevamento corretto | **False Negative (FN)** — **PEGGIORE!** Attacco non rilevato |
| **Traffico Benigno (Normal)** | **False Positive (FP)** — Falso allarme (causa *alert fatigue*) | **True Negative (TN)** — Normale operatività |

> **Trappola d'esame**: Tra tutti i 4 esiti, il **False Negative (FN)** è il più pericoloso per la sicurezza perché un attacco reale passa inosservato. Tuttavia, un eccesso di **False Positive (FP)** porta all'*alert fatigue*, facendo ignorare agli analisti anche i True Positive.

### 5.1 Deterministic vs Probabilistic Analysis
- **Deterministic Analysis**: ogni passo è certo e riproducibile; un singolo evento soddisfa esattamente una condizione nota (es. firma Snort su exploit noto, hash SHA-256 identico a malware noto).
- **Probabilistic Analysis**: si basa su modelli statistici e baseline comportamentali per stimare la probabilità di un attacco (es. anomaly detection, machine learning su traffico cifrato ETA, rilevamento esfiltrazione anomala).
