# Lab 02 — Log Analysis, Hardening Linux/SSH e Incident Response Triage

**Obiettivo del Laboratorio**: Analizzare log simulati di autenticazione e web server per identificare indicatori di compromissione (**Password Spraying**, **SQL Injection**, **Directory Traversal**), verificare configurazioni di hardening SSH e applicare una checklist operativa di **Incident Response (PICERL)**.

**Domini SY0-701 coperti**: Dominio 2 (Indicators of Malicious Activity) e Dominio 4 (Security Operations, Monitoring, Hardening, Incident Response).

---

## Step 1 — Generazione di Log Realistici di Laboratorio

Crea un dataset di log simulati in `/tmp/sy0_701_ir_lab`:

```bash
mkdir -p /tmp/sy0_701_ir_lab
cd /tmp/sy0_701_ir_lab

cat <<'EOF' > auth.log
Nov 30 09:12:01 srv-prod sshd[2101]: Failed password for alice from 198.51.100.44 port 51200 ssh2
Nov 30 09:12:04 srv-prod sshd[2104]: Failed password for bob from 198.51.100.44 port 51204 ssh2
Nov 30 09:12:07 srv-prod sshd[2109]: Failed password for carol from 198.51.100.44 port 51210 ssh2
Nov 30 09:12:10 srv-prod sshd[2112]: Failed password for dave from 198.51.100.44 port 51215 ssh2
Nov 30 09:12:14 srv-prod sshd[2118]: Accepted password for dave from 198.51.100.44 port 51220 ssh2
Nov 30 09:12:40 srv-prod sudo: dave : TTY=pts/0 ; PWD=/home/dave ; USER=root ; COMMAND=/bin/bash
EOF

cat <<'EOF' > access.log
203.0.113.77 - - [30/Nov/2026:09:15:10 +0100] "GET /index.html HTTP/1.1" 200 1024
203.0.113.77 - - [30/Nov/2026:09:15:15 +0100] "GET /login?user=admin%27%20OR%20%271%27=%271 HTTP/1.1" 500 512
203.0.113.77 - - [30/Nov/2026:09:15:22 +0100] "GET /download?file=../../../../etc/passwd HTTP/1.1" 200 2048
203.0.113.77 - - [30/Nov/2026:09:15:30 +0100] "POST /upload HTTP/1.1" 201 128
EOF
```

---

## Step 2 — Threat Hunting & Log Analysis da Terminale

Usa strumenti standard Linux (`grep`, `awk`, `sort`, `uniq`) per estrarre rapidamente gli **IoC (Indicators of Compromise)**:

```bash
# 1. Trova gli IP con il maggior numero di login SSH falliti
grep "Failed password" auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -nr

# 2. Verifica se lo stesso IP sospetto è riuscito ad autenticarsi
grep "Accepted" auth.log

# 3. Controlla eventuali elevazioni di privilegio (sudo) dopo il login sospetto
grep "sudo:" auth.log

# 4. Cerca tentativi di SQLi e Directory Traversal nei log HTTP
grep -E "(OR%20|UNION|%27|\.\./)" access.log
```

### Domande di Analisi (stile PBQ SY0-701)
1. **Quale attacco è visibile in `auth.log`?**
   - *Risposta*: **Password Spraying** dall'IP `198.51.100.44` (un tentativo su molti utenti diversi: `alice`, `bob`, `carol`, `dave`), seguito da compromissione dell'account `dave` e **Privilege Escalation** a `root` via `sudo /bin/bash`.
2. **Quali attacchi sono visibili in `access.log` e quale ha avuto successo?**
   - *Risposta*: Tentativo di **SQL Injection** (HTTP `500`, errore server) e **Directory Traversal** (`../../../../etc/passwd`) con risposta **HTTP 200** (esfiltrazione riuscita!).

---

## Step 3 — Hardening SSH (Baseline di Sicurezza)

Confronta una configurazione `/etc/ssh/sshd_config` debole con una configurazione hardened conforme ai **CIS Benchmarks**:

| Parametro `sshd_config` | Configurazione Debole | Configurazione Hardened | Controllo Applicato |
| :--- | :--- | :--- | :--- |
| `PermitRootLogin` | `yes` | `no` | Impedisce login diretto come root |
| `PasswordAuthentication` | `yes` | `no` | Forza chiavi SSH (o certificati) e blocca brute-force/spraying |
| `PubkeyAuthentication` | `no` | `yes` | Autenticazione asimmetrica forte |
| `MaxAuthTries` | `6` | `3` | Limita tentativi per connessione |
| `AllowUsers` / `AllowGroups` | *(non impostato)* | `AllowGroups ssh-admins` | Principio del *Least Privilege* |
| `ClientAliveInterval` | `0` | `300` | Disconnette sessioni inattive |

Verifica la sintassi di un file di configurazione SSH di test senza toccare il sistema reale:
```bash
cat <<'EOF' > sshd_hardened.conf
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
X11Forwarding no
AllowAgentForwarding no
EOF

# Valida il file di configurazione
cat sshd_hardened.conf
```

---

## Step 4 — Esercitazione Operativa PICERL

Dato l'incidente scoperto nello Step 2 (`198.51.100.44` ha ottenuto root su `srv-prod` e `203.0.113.77` ha letto `/etc/passwd`), ordina e documenta le azioni operative:

1. **Containment (Immediato)**:
   - Isolare `srv-prod` dalla rete (quarantena EDR o rimozione VLAN) evitando di spegnerlo prima di acquisire la RAM.
   - Bloccare gli IP `198.51.100.44` e `203.0.113.77` sul firewall perimetrale.
   - Disabilitare l'account `dave` e revocare tutte le sue sessioni/token attivi.
2. **Acquisizione Forense (Order of Volatility)**:
   - Acquisire dump della RAM, elenco processi (`ps aux`), connessioni (`ss -tulnp`), `auth.log`, `access.log` e calcolare subito l'hash `sha256sum` per la **Chain of Custody**.
3. **Eradication**:
   - Verificare persistenza (`crontab`, `~/.ssh/authorized_keys`, servizi `systemd`).
   - Correggere la vulnerabilità Directory Traversal (validazione path / allow list) e applicare `sshd_hardened.conf` + MFA.
   - Ricostruire il server da un'immagine golden pulita (poiché `root` è stato compromesso!).
4. **Recovery**:
   - Ripristinare i dati applicativi da backup verificato antecedente l'incidente.
   - Monitorare attentamente il traffico e i log nel SIEM.
5. **Lessons Learned**:
   - Implementare regole SIEM per rilevare password spraying, applicare Least Privilege su `sudo` (mai concedere `/bin/bash` completo) e inserire un WAF.

---

## Pulizia Finale

```bash
rm -rf /tmp/sy0_701_ir_lab
```
