# Dominio 2 — Threats, Vulnerabilities, and Mitigations (22%)

Il Dominio 2 è il secondo più pesante dell'esame SY0-701. Copre chi attacca (Threat Actors), come attacca (vettori, social engineering, malware, vulnerabilità) e quali contromisure applicare per mitigare il rischio.

---

## 2.1 Threat Actors e Motivazioni

### Tipologie di Threat Actors

| Threat Actor | Caratteristiche Principali | Risorse / Sofisticazione | Motivazioni Tipiche |
| :--- | :--- | :--- | :--- |
| **Nation-State (APT)** | Supportati da governi, persistenti, stealth, uso di zero-day | Molto alte (budget statale) | Spionaggio, guerra politica/economica, sabotaggio infrastrutture critiche |
| **Unskilled Attacker (Script Kiddie)** | Usa tool pubblici e exploit già pronti senza comprenderli a fondo | Basse | Curiosità, notorietà, vendetta personale |
| **Hacktivist** | Attivisti guidati da ideologia politica o sociale | Medie | Filosofiche/politiche (DDoS, defacement, data leak) |
| **Insider Threat** | Dipendenti, ex-dipendenti o contractor con accesso legittimo (intenzionali o accidentali) | Accesso privilegiato interno | Guadagno finanziario, vendetta, spionaggio industriale, negligenza |
| **Organized Crime** | Gruppi criminali strutturati (es. gang Ransomware-as-a-Service) | Alte | Profitto finanziario (estorsione, furto credenziali/carte) |
| **Shadow IT** | Risorse IT/Cloud adottate da reparti aziendali senza approvazione della sicurezza | Interne (non malevole) | Efficienza operativa (crea però vulnerabilità non monitorate) |

### Attributi dei Threat Actors
- **Internal vs External**: provenienza rispetto al perimetro organizzativo.
- **Resources / Funding**: capacità economica e tecnologica.
- **Level of Sophistication / Capability**: capacità di sviluppare exploit custom (zero-day) rispetto all'uso di tool commodity.

---

## 2.2 Vettori di Attacco e Superfici d'Esposizione

- **Message-Based**: Email (phishing, allegati malevoli), SMS (**Smishing**), Instant Messaging (Slack, Teams, WhatsApp).
- **Image-Based**: codici malevoli o payload nascosti in immagini (steganografia, exploit nei parser grafici) o **QR Code malevoli (Quishing)**.
- **File-Based**: macro Office malevole, PDF con JavaScript, archivi compressi con eseguibili camuffati.
- **Voice Call**: **Vishing** (Voice Phishing), sempre più spesso potenziato da *deepfake audio AI*.
- **Removable Device**: chiavette USB infette lasciate in parcheggi (*USB Drop Attack*).
- **Vulnerable Software / Unsecured Networks**: porte esposte, servizi non patchati, Wi-Fi aperti o mal configurati (Evil Twin).
- **Supply Chain**: compromissione di un fornitore software, di una libreria open-source (es. npm/PyPI) o di un MSP per colpire centinaia di clienti a valle (es. caso SolarWinds).

---

## 2.3 Ingegneria Sociale (Social Engineering)

Sfrutta la psicologia umana anziché bug tecnici.

### Tecniche Principali
- **Phishing**: email fraudolente di massa per rubare credenziali o consegnare malware.
- **Spear Phishing**: phishing altamente mirato contro individui o organizzazioni specifiche usando OSINT.
- **Whaling**: spear phishing diretto a dirigenti di alto livello (C-level: CEO, CFO).
- **BEC (Business Email Compromise)**: compromissione o spoofing di email dirigenziali per autorizzare bonifici fraudolenti.
- **Vishing / Smishing**: phishing via telefono o SMS.
- **Pretexting**: creazione di uno scenario inventato credibile (es. finto tecnico IT o revisore) per estorcere informazioni.
- **Watering Hole**: compromissione di un sito web legittimo frequentato abitualmente dal target.
- **Typosquatting**: registrazione di domini simili a quelli legittimi (es. `g00gle.com`, `micros0ft.com`).
- **Brand Impersonation**: uso di loghi e domini imitati per simulare banche, corrieri o provider cloud.
- **Misinformation / Disinformation**: diffusione di informazioni false (involontaria vs deliberata per manipolare opinioni o mercati).

### Principi Psicologici Sfruttati
1. **Authority**: fingersi il CEO, l'ufficio legale o le forze dell'ordine.
2. **Urgency**: "Il tuo account verrà bloccato entro 30 minuti!".
3. **Intimidation**: minacce di sanzioni disciplinari o legali.
4. **Scarcity**: "Solo 3 posti/bonus rimasti!".
5. **Familiarity / Liking**: creare empatia o fingersi un collega.
6. **Social Proof / Consensus**: "Tutti i membri del tuo team hanno già compilato il modulo".

---

## 2.4 Tipologie di Vulnerabilità

### Applicative e di Memoria
- **Memory Injection / Buffer Overflow**: scrittura di dati oltre i limiti di un buffer in memoria per sovrascrivere l'indirizzo di ritorno e dirottare l'esecuzione del codice. *Mitigazioni*: ASLR, DEP/NX, bounds checking, linguaggi memory-safe (Rust, Go).
- **Race Condition (TOC/TOU — Time-of-Check to Time-of-Use)**: vulnerabilità in cui lo stato di una risorsa cambia tra il momento in cui viene verificata e il momento in cui viene utilizzata.
- **SQL Injection (SQLi)**: inserimento di sintassi SQL malevola negli input per leggere, modificare o eliminare dati nel database. *Mitigazione primaria*: **Parameterized Queries / Prepared Statements**.
- **Cross-Site Scripting (XSS)**: iniezione di JavaScript malevolo eseguito nel browser della vittima (*Reflected*, *Stored*, *DOM-based*). *Mitigazioni*: Output Encoding, Input Validation, **Content Security Policy (CSP)**, cookie `HttpOnly`.
- **CSRF (Cross-Site Request Forgery)**: induce il browser autenticato della vittima a inviare richieste non volute a un'app web. *Mitigazioni*: **Anti-CSRF Token** e attributo cookie `SameSite=Strict/Lax`.
- **Directory Traversal**: uso di `../../etc/passwd` per accedere a file fuori dalla web root.
- **Malformed Input / Improper Error Handling**: stack trace dettagliati che rivelano versioni software o struttura DB.

### Infrastruttura, Cloud, Hardware e Supply Chain
- **OS-Based / Web-Based / Mobile-Based**: sistemi End-of-Life (EOL), jailbreak/rooting, sideloading di app non verificate.
- **Virtualization Vulnerabilities**: **VM Escape** (un attaccante esce dalla VM guest e compromette l'hypervisor), **Resource Reuse** (memoria o disco non azzerati tra VM).
- **Cloud-Specific**: bucket S3 pubblici, IAM con permessi eccessivi, API non autenticate, SSRF verso il metadata service (`169.254.169.254`).
- **Hardware / Firmware**: firmware non firmato, **EOL/EOSL** (End of Life / End of Service Life), attacchi side-channel (Spectre/Meltdown).
- **Zero-Day**: vulnerabilità sconosciuta al vendor per la quale non esiste ancora una patch ufficiale.
- **Misconfigurations**: credenziali di default, porte non necessarie aperte, cifratura debole, permessi eccessivi.
- **Cryptographic Vulnerabilities**: uso di algoritmi obsoleti (DES, RC4, MD5, SHA-1), chiavi corte, riuso di IV/nonce, attacchi **Downgrade** (forzare TLS 1.0 o SSLv3).

---

## 2.5 Indicatori di Attacco Malizioso

### Malware
| Tipo | Comportamento Chiave |
| :--- | :--- |
| **Ransomware** | Cifra i file della vittima (spesso con doppia estorsione: cifratura + minaccia di pubblicazione dati) chiedendo un riscatto |
| **Trojan** | Software apparentemente legittimo che nasconde una funzione malevola (es. RAT — Remote Access Trojan) |
| **Worm** | Si auto-replica e propaga autonomamente in rete senza interazione utente |
| **Virus** | Richiede un file host e l'esecuzione da parte dell'utente per propagarsi |
| **Spyware / Keylogger** | Raccoglie segretamente informazioni, credenziali o tasti digitati |
| **Rootkit** | Si nasconde a livello kernel o firmware/UEFI per mantenere persistenza invisibile all'OS |
| **Logic Bomb** | Codice dormiente che si attiva al verificarsi di una condizione specifica (es. una data o la rimozione di un utente da AD) |
| **Bloatware** | Software preinstallato indesiderato che aumenta la superficie d'attacco |
| **Fileless Malware** | Risiede esclusivamente in RAM sfruttando tool legittimi del sistema (PowerShell, WMI — *Living off the Land*) |

### Attacchi Fisici, di Rete e Crittografici
- **Physical**: Brute force fisico, RFID cloning, Environmental (HVAC/energia).
- **Network**:
  - **DDoS** (Volumetrico, Protocollo SYN Flood, Applicativo HTTP Flood, Amplificazione DNS/NTP).
  - **DNS Attacks**: DNS Poisoning/Spoofing, DNS Hijacking, DNS Tunneling (esfiltrazione dati).
  - **Wireless**: Evil Twin, Rogue AP, Deauthentication/Disassociation, Bluesnarfing/Bluejacking.
  - **On-Path (già MITM)**: ARP Poisoning/Spoofing, SSL Stripping.
  - **Replay Attack**: cattura e ritrasmissione di pacchetti/token validi. *Mitigazione*: timestamp, nonce, numeri di sequenza.
- **Password & Cryptographic Attacks**:
  - **Brute Force** vs **Dictionary Attack**.
  - **Password Spraying**: testare poche password comuni su moltissimi account per evitare l'account lockout.
  - **Credential Stuffing**: riutilizzo di coppie email/password trafugate da altri data breach.
  - **Rainbow Table**: tabelle precalcolate di hash. *Mitigazione*: **Salting**.
  - **Birthday Attack**: sfrutta il paradosso del compleanno per trovare collisioni di hash più velocemente.
  - **Collision Attack**: trovare due input diversi con lo stesso hash.

### Indicatori di Compromissione (IoC)
Account lockout improvvisi, accessi simultanei da geolocalizzazioni impossibili (*impossible travel*), picchi anomali di traffico in uscita (esfiltrazione), file mancanti o rinominati con estensioni sconosciute, consumo anomalo di CPU/memoria (cryptojacking), alert AV/EDR, modifiche impreviste a log o file di sistema.

---

## 2.6 Tecniche di Mitigazione

| Tecnica | Descrizione e Applicazione |
| :--- | :--- |
| **Segmentation** | Isolamento di reti/VLAN/subnet (es. separare OT/IoT, Guest Wi-Fi, DMZ e Server DB) per limitare il movimento laterale |
| **Access Control** | ACL, RBAC, ABAC, principio del **Least Privilege** e **Separation of Duties** |
| **Application Allow List** | Consente l'esecuzione solo a binari esplicitamente approvati (molto più efficace della deny list) |
| **Isolation / Containment** | Quarantena EDR, sandbox per allegati sospetti, air-gapping per sistemi critici |
| **Patching & Encryption** | Ciclo regolare di patch management + cifratura at-rest e in-transit |
| **Monitoring** | SIEM, IDS/IPS, EDR, FIM per rilevare precocemente le anomalie |
| **Hardening** | Rimozione software/porte inutili, disabilitazione servizi non richiesti, cambio password default, configurazione sicura (CIS Benchmarks) |
| **Decommissioning** | Rimozione sicura e sanitizzazione di hardware/software obsoleto (EOL) per eliminare vulnerabilità non patchabili |
