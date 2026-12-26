# 01 — Footprinting, Reconnaissance & Scanning Networks (Moduli 01–03)

Questo capitolo copre i primi tre moduli del blueprint **CEH v13**: fondamenta dell'Ethical Hacking (metodologia, legalità, Cyber Kill Chain), raccolta informazioni passiva e attiva (**Footprinting & Reconnaissance**) e mappatura della rete (**Scanning Networks**).

---

## 1. Fondamenti dell'Ethical Hacking (Modulo 01)

### 1.1 Le 5 Fasi dell'Ethical Hacking
Un assessment autorizzato segue una sequenza strutturata, spesso affiancata alla **Cyber Kill Chain** di Lockheed Martin e al framework **MITRE ATT&CK**:

```text
+--------------------+     +--------------------+     +--------------------+
| 1. Reconnaissance  | --> |    2. Scanning     | --> | 3. Gaining Access  |
| (Passiva / Attiva) |     | (Porte / Servizi)  |     | (Verifica vulner.) |
+--------------------+     +--------------------+     +--------------------+
                                                                |
                                                                v
                           +--------------------+     +--------------------+
                           | 5. Clearing Tracks | <-- | 4. Maintaining Acc.|
                           | (Audit log/cleanup)|     | (Persistenza conc.)|
                           +--------------------+     +--------------------+
```

- **Regole di Ingaggio (RoE — Rules of Engagement)**: Definiscono scope (IP, domini, finestre orarie), limiti (es. divieto di test DoS), contatti di emergenza e NDA. Senza autorizzazione scritta esplicita, qualsiasi attività di scansione invasiva è illegale.
- **Tipologie di Test**:
  - **Black Box**: Nessuna conoscenza preventiva dell'infrastruttura (simula attaccante esterno).
  - **White Box (Crystal Box)**: Accesso completo a diagrammi, credenziali e codice sorgente (massima profondità in minor tempo).
  - **Gray Box**: Conoscenza parziale (es. credenziali di utente standard per simulare insider o compromissione iniziale).

### 1.2 Tipologie di Attori e Terminologia d'Esame
| Categoria | Motivazione e Caratteristiche |
| :--- | :--- |
| **White Hat** | Ethical hacker autorizzato che opera con contratto e RoE per migliorare la postura di sicurezza. |
| **Black Hat** | Attaccante malevolo che agisce senza autorizzazione per profitto, sabotaggio o spionaggio. |
| **Gray Hat** | Opera talvolta senza autorizzazione formale ma senza intento distruttivo (comunque illegale). |
| **Hacktivist** | Motivato da cause politiche, ideologiche o sociali (defacement, DDoS, leak). |
| **State-Sponsored (APT)** | Gruppi altamente finanziati con obiettivi geopolitici, spionaggio persistente e infrastrutture critiche. |
| **Insider Threat** | Dipendente, ex dipendente o fornitore con accesso legittimo (intenzionale o negligente). |

> **Trappola d'esame**: Non confondere **Vulnerability Assessment (VA)** e **Penetration Testing (PT)**. Il VA identifica, classifica e prioritizza le vulnerabilità in modo ampio (spesso senza sfruttarle); il PT tenta di validare attivamente l'impatto reale su obiettivi specifici entro lo scope autorizzato.

---

## 2. Footprinting & Reconnaissance (Modulo 02)

Il **Footprinting** ha l'obiettivo di costruire il profilo completo dell'organizzazione target riducendo l'area di indagine prima di interagire direttamente con i sistemi.

### 2.1 Footprinting Passivo vs Attivo
| Criterio | Footprinting Passivo | Footprinting Attivo |
| :--- | :--- | :--- |
| **Interazione con il target** | Nessuna (solo fonti terze / OSINT) | Diretta (pacchetti verso host/servizi del target) |
| **Rilevabilità (Log/IDS)** | Praticamente nulla | Alta (log web, firewall, DNS server) |
| **Esempi di fonti/tecniche** | WHOIS, DNS pubblici, Certificate Transparency (`crt.sh`), Shodan, Censys, Google Dorks, LinkedIn, Wayback Machine | Zone transfer DNS, banner grabbing diretto, email tracking, social engineering telefonico |

### 2.2 Operatori di Ricerca Avanzata (Google Dorks) per OSINT Difensivo
Gli analisti usano i motori di ricerca per verificare se documenti riservati o pannelli amministrativi siano esposti accidentalmente all'indicizzazione:

| Operatore | Funzione | Esempio di Audit Autorizzato |
| :--- | :--- | :--- |
| `site:` | Limita la ricerca a un dominio o sottodominio | `site:example.org` |
| `filetype:` / `ext:` | Cerca estensioni di file specifiche | `site:example.org filetype:pdf` |
| `intitle:` / `allintitle:` | Cerca parole nel tag `<title>` | `site:example.org intitle:"index of"` |
| `inurl:` | Cerca stringhe nell'URL | `site:example.org inurl:admin` |
| `cache:` | Mostra la copia memorizzata nella cache del motore | `cache:example.org` |

### 2.3 Strumenti CLI e Record DNS Fondamentali
L'interrogazione DNS e WHOIS fornisce informazioni cruciali su infrastruttura, provider cloud, record email e superfici esposte:

```bash
# 1. Interrogazione WHOIS per registrar, blocchi IP (ASN) e contatti tecnici
whois example.org

# 2. Interrogazione record DNS specifici con dig
dig example.org A +short          # Indirizzi IPv4
dig example.org AAAA +short       # Indirizzi IPv6
dig example.org MX +short         # Mail Exchange (server posta)
dig example.org NS +short         # Name Server autorevoli
dig example.org TXT +short        # Record SPF, DMARC, verifiche SaaS/Cloud
dig example.org SOA +short        # Start of Authority (serial, email admin)

# 3. Reverse DNS lookup (record PTR)
dig -x 93.184.216.34 +short

# 4. Verifica configurazione errata di Zone Transfer (AXFR) su NS autorizzato
dig @ns1.example.org example.org AXFR

# 5. Tracciamento del percorso di rete (Network Footprinting)
traceroute -n example.org         # Linux (UDP di default; -I usa ICMP, -T usa TCP)
tracert -d example.org            # Windows (ICMP Echo Request di default)
```

> **Trappola d'esame**: Su Linux `traceroute` invia pacchetti **UDP** verso porte alte (33434+) per default, mentre su Windows `tracert` usa **ICMP Echo Request**. Entrambi sfruttano l'incremento progressivo del campo **TTL (Time-To-Live)** provocando risposte `ICMP Time Exceeded (Type 11, Code 0)` dai router intermedi.

### 2.4 Analisi Header Email e Metadati
- **Email Footprinting**: L'analisi degli header `Received:` (letti **dal basso verso l'alto**, dal mittente originale al destinatario finale) rivela IP dei mail relay, versioni di MTA e configurazioni `SPF` (`v=spf1`), `DKIM` e `DMARC` (`v=DMARC1; p=reject`).
- **Metadati Documenti**: Strumenti come `exiftool` o FOCA estraggono autore, sistema operativo, software di creazione e percorsi di rete interni da PDF, DOCX e immagini pubblicati sul sito aziendale.
- **Contromisure Footprinting**: Minimizzare le informazioni nei record WHOIS (privacy protection), disabilitare Zone Transfer (`allow-transfer { none; };` in BIND), rimuovere metadati dai documenti pubblici, configurare `robots.txt` senza elencare percorsi sensibili, monitorare Certificate Transparency e Shodan.

---

## 3. Scanning Networks (Modulo 03)

La fase di **Scanning** trasforma i dati OSINT in una mappa tecnica precisa di host attivi, porte aperte, servizi in ascolto, versioni software e sistemi operativi.

### 3.1 Handshake TCP e Flag di Controllo
Per interpretare correttamente i risultati degli scanner è indispensabile conoscere i 6 flag TCP principali:
- `SYN` (Synchronize): Avvia la connessione.
- `ACK` (Acknowledge): Conferma la ricezione.
- `FIN` (Finish): Chiusura ordinata della connessione.
- `RST` (Reset): Interruzione immediata (indica tipicamente porta chiusa o blocco attivo).
- `PSH` (Push): Consegna immediata dei dati al livello applicativo.
- `URG` (Urgent): Dati urgenti indicati dall'Urgent Pointer.

```text
  Normal TCP 3-Way Handshake (-sT)        Half-Open / SYN Scan (-sS)
  Client                  Server          Scanner                 Target
    | ------ SYN -------> |                 | ------ SYN -------> |
    | <--- SYN/ACK ------ |                 | <--- SYN/ACK ------ | (Porta OPEN)
    | ------ ACK -------> |                 | ------ RST -------> | (Chiude subito)
    |   (Connessione OK)  |                 |  (Nessun log app.)  |
```

### 3.2 Nmap: Tecniche di Scansione e Risposte Attese
Nmap è lo strumento cardine tanto nell'esame `312-50` quanto nel `CEH Practical`.

| Tecnica | Flag Nmap | Pacchetto Inviato | Risposta: Porta **Open** | Risposta: Porta **Closed** | Note d'Esame |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TCP Connect** | `-sT` | `SYN` (handshake completo) | `SYN/ACK` -> `ACK` | `RST/ACK` | Non richiede privilegi `root`; altamente loggata. |
| **TCP SYN (Stealth)** | `-sS` | `SYN` (half-open) | `SYN/ACK` -> `RST` | `RST/ACK` | Richiede `root`/raw sockets; default se root; veloce. |
| **TCP FIN** | `-sF` | `FIN` | Nessuna (`open\|filtered`) | `RST/ACK` | Sfrutta RFC 793; **non funziona su Windows** (risponde sempre `RST`). |
| **TCP Xmas** | `-sX` | `FIN + PSH + URG` | Nessuna (`open\|filtered`) | `RST/ACK` | Chiamata "Xmas tree" per i flag accesi; inefficace su Windows. |
| **TCP Null** | `-sN` | Nessun flag (`0`) | Nessuna (`open\|filtered`) | `RST/ACK` | Inefficace su Windows/Cisco; utile contro firewall stateless Unix. |
| **TCP ACK** | `-sA` | `ACK` | `RST` -> **Unfiltered** | Nessuna/ICMP -> **Filtered** | **Non determina se la porta è open o closed**, ma mappa le regole di un firewall stateful! |
| **UDP Scan** | `-sU` | Pacchetto UDP | Risposta UDP o nessuna (`open\|filtered`) | `ICMP Type 3 Code 3` (Port Unreachable) | Molto lenta per il rate limiting ICMP. |
| **Idle (Zombie) Scan** | `-sI <zombie>` | `SYN` spoofato con IP zombie | Incremento IPID dello zombie (+2) | Incremento IPID (+1) | Scansione altamente anonima; richiede uno zombie con **IPID incrementale prevedibile**. |

> **Trappola d'esame**: Se una domanda chiede quale scansione Nmap usare per **determinare se un firewall è stateful o stateless** (e mappare quali porte sono filtrate vs non filtrate), la risposta è **TCP ACK Scan (`-sA`)**, NON `-sS` o `-sF`.

### 3.3 Comandi Nmap e Masscan Essenziali per l'Esame

```bash
# Host Discovery (Ping Sweep) senza port scan
nmap -sn 192.168.10.0/24

# Scansione SYN veloce con rilevamento versioni (-sV), OS (-O) e script default (-sC)
# -Pn tratta tutti gli host come attivi (salta ping discovery se ICMP è bloccato)
sudo nmap -sS -sV -O -sC -Pn -p 1-1000 192.168.10.50 -oA scan_report

# Scansione UDP mirata sulle porte più comuni (DNS, SNMP, NTP, DHCP)
sudo nmap -sU --top-ports 20 192.168.10.50

# Controllo Timing Templates: -T0 (Paranoid) fino a -T5 (Insane); -T3 è il default
sudo nmap -sS -T4 -p- 192.168.10.50

# Nmap Scripting Engine (NSE): categorie safe, default, discovery, vuln
nmap --script=banner,http-title -p 80,443,8080 192.168.10.50

# Masscan: scansione asincrona ad altissima velocità per grandi reti (/16, /8)
sudo masscan 10.0.0.0/16 -p80,443,22 --rate=1000 -oG masscan_out.txt
```

### 3.4 Quando Usare Nmap vs Masscan vs Hping3
| Strumento | Punto di Forza | Caso d'Uso Ottimale |
| :--- | :--- | :--- |
| **Nmap** | Precisione, fingerprinting OS/servizi (`-O`, `-sV`), libreria NSE estesa | Assessment dettagliato su singoli host o subnet `/24` – `/22`. |
| **Masscan** | Stack TCP/IP custom asincrono, milioni di pacchetti/sec | Discovery iniziale rapido di porte su spazi IP molto estesi (`/16`+), seguito da Nmap sugli host trovati. |
| **Hping3** | Creazione artigianale di singoli pacchetti TCP/UDP/ICMP con flag personalizzati | Test puntuale di regole firewall, verifica TTL, MTU e comportamenti anomali di rete. |

### 3.5 OS Fingerprinting e Banner Grabbing
- **OS Fingerprinting Attivo (Nmap `-O`)**: Invia sonde TCP/UDP/ICMP specifiche e analizza risposte come **TTL iniziale**, **TCP Window Size**, **DF (Don't Fragment) bit** e ordine delle opzioni TCP.
  - Valori TTL tipici di riferimento: **Linux/Unix = 64**, **Windows = 128**, **Cisco/Solaris = 255**.
- **OS Fingerprinting Passivo (`p0f`)**: Analizza il traffico già presente in rete senza inviare alcun pacchetto al target.
- **Banner Grabbing**: Lettura delle stringhe identificative restituite dai servizi (es. `SSH-2.0-OpenSSH_9.2`, header HTTP `Server:`). In ambito difensivo si mitiga tramite *banner hardening* (es. `ServerTokens Prod` e `ServerSignature Off` in Apache, `server_tokens off;` in Nginx).

---

## 4. Riepilogo Rapido Pre-Esame
- **Formati Output Nmap**: `-oN` (normale), `-oX` (XML), `-oG` (greppable), `-oA` (tutti e tre contemporaneamente).
- **Stati porte Nmap**: `open`, `closed`, `filtered` (firewall blocca), `unfiltered` (raggiungibile ma stato ignoto, tipico di `-sA`), `open|filtered`, `closed|filtered`.
- **Contromisure Scanning**: Firewall stateful con drop silenzioso, IDS/IPS con soglie di rilevamento port-scan, port knocking, disabilitazione servizi non necessari, segmentazione VLAN/DMZ.
