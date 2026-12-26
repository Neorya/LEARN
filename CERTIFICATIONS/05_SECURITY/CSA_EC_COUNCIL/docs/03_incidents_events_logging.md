# Modulo 03 — Incidents, Events & Logging

Questo modulo affronta il cuore operativo della visibilità nel SOC: distinguere tra *Event*, *Alert* e *Incident*, progettare una raccolta log affidabile e interpretare le principali sorgenti di telemetria (Windows, Linux e dispositivi di rete).

---

## 1. Gerarchia: Event vs Alert vs Incident

```text
[ Milioni di Raw Events ] ---> (Normalizzazione & Regole) ---> [ Centinaia di Alerts ]
                                                                         |
                                                                (Triage & Validazione)
                                                                         v
                                                              [ Pochi True Incidents ]
```

- **Event (Evento):** Qualsiasi occorrenza osservabile in un sistema o rete (es. un login riuscito, una richiesta HTTP, l'avvio di un servizio).
- **Alert (Allarme):** Notifica generata da uno strumento di sicurezza (SIEM, IDS, EDR) quando uno o più eventi soddisfano una condizione di sospetto.
- **Incident (Incidente):** Evento o serie di eventi confermati che violano le policy di sicurezza e compromettono Riservatezza, Integrità o Disponibilità (CIA).

> **Trappola d'esame**: Non tutti gli alert sono incidenti, e non tutti gli eventi sono malevoli. Il compito principale del Tier 1 è proprio filtrare gli alert per confermare i veri incidenti.

---

## 2. Architettura di Logging e Best Practice

Per avere valore investigativo e forense, la pipeline di logging deve garantire:
1. **Centralizzazione:** Invio immediato dei log verso un collettore centrale o SIEM (per impedire la manomissione locale su un host compromesso).
2. **Sincronizzazione Oraria (NTP):** Tutti i sistemi devono usare la stessa sorgente temporale (preferibilmente UTC) per correlare eventi tra dispositivi diversi.
3. **Integrità e Retention:** Protezione in sola lettura/hashing dei log archiviati e rispetto dei periodi di conservazione normativi (es. PCI-DSS, GDPR, ISO 27001).
4. **Trasporto Sicuro:** Uso di canali cifrati (es. Syslog over TLS su porta `6514/TCP` anziché `514/UDP` in chiaro).

---

## 3. Telemetria Windows e Sysmon (Concetti Chiave)

In ambienti Windows, i log sono organizzati in canali principali: **Security** (autenticazione, gestione account, accessi), **System** (servizi, driver, riavvii), **Application** (errori software) e **PowerShell / Sysmon** (visibilità avanzata sui processi).

### Categorie Critiche di Eventi Windows per il SOC
| Categoria Operativa | Cosa Monitorare | Valore per il Triage |
| :--- | :--- | :--- |
| **Autenticazione (Logon/Logoff)** | Accessi riusciti (`4624`) vs falliti (`4625`), tipo di logon (interattivo, rete, RDP) | Rilevare brute-force, password spraying e movimenti laterali |
| **Gestione Account e Servizi** | Creazione account (`4720`), installazione nuovi servizi (`4697` / `7045`) | Individuare meccanismi di persistenza o abusi amministrativi |
| **Creazione Processi** | Avvio processi con riga di comando (`4688`) e integrazione **Sysmon** (es. creazione processo e connessioni di rete) | Ricostruire la catena padre-figlio (*parent-child process tree*) |

> **Trappola d'esame**: Di default, Windows non registra la *command line* completa nei log di creazione processo e non include **Sysmon** (che va installato e configurato con una policy XML mirata per evitare rumore eccessivo).

---

## 4. Logging in Ambiente Linux (Syslog, rsyslog, auditd)

Linux utilizza storicamente il protocollo **Syslog** (RFC 5424), basato su **Facility** (chi genera il log, es. `auth`, `kern`, `daemon`) e **Severity** (da `0` Emergency a `7` Debug).

### Percorsi Principali e Servizi
- `/var/log/auth.log` (Debian/Ubuntu) o `/var/log/secure` (RHEL/CentOS): autenticazioni SSH, `sudo`, PAM.
- `/var/log/syslog` o `/var/log/messages`: eventi generali di sistema e demoni.
- `systemd-journald`: log binari strutturati interrogabili via `journalctl`.
- **`auditd`:** Framework di auditing del kernel Linux per monitorare modifiche a file critici, chiamate di sistema e comandi privilegiati.

```bash
# Consultare eventi di autenticazione recenti tramite journalctl
journalctl -u ssh --since "1 hour ago" --no-pager

# Verificare regole attive di auditd
auditctl -l

# Ricercare eventi auditd per chiave personalizzata (es. modifiche a /etc/passwd)
ausearch -k identity_watch -i
```

### Esempio di Inoltro Sicuro in `/etc/rsyslog.d/50-siem.conf`
```text
# Inoltro log auth e kern verso SIEM centrale via TCP (esempio base)
auth,authpriv.*,kern.* @@siem.corp.local:6514
```

---

## 5. Log di Rete: Firewall, IDS/IPS e Web Proxy

| Sorgente | Informazioni Principali | Quando è decisiva nel Triage |
| :--- | :--- | :--- |
| **Firewall** | IP sorgente/destinazione, porte, protocollo, azione (`ALLOW`/`DENY`), byte trasferiti | Confermare se una connessione sospetta è stata bloccata o completata |
| **IDS / IPS** | Firma o anomalia rilevata, severità, direzione del traffico | Identificare tentativi di sfruttamento o scansioni di rete |
| **Web Proxy** | URL completo, metodo HTTP, User-Agent, status code, categoria sito | Analizzare traffico web in uscita, download sospetti e DNS/HTTP anomali |
| **DNS Server** | Query risolte, tipi di record, risposte NXDOMAIN | Individuare domini appena registrati o pattern di beacon anomali |

---

## 6. Checklist Rapida Modulo 03
- [ ] Distinguo correttamente Event, Alert e Incident.
- [ ] So perché la sincronizzazione NTP (UTC) è indispensabile prima di qualsiasi correlazione.
- [ ] Conosco la differenza tra canali Windows (Security, System) e il valore aggiunto di Sysmon.
- [ ] So quali file/strumenti controllare su Linux (`auth.log`/`secure`, `journalctl`, `auditd`) e quali dati cercare nei log Firewall vs Proxy.
