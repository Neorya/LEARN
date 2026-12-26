# 04 — Linux Privilege Model & Hardening

## Obiettivi del Modulo
- Comprendere il modello di controllo degli accessi Linux (UID/GID, bit speciali, POSIX capabilities, namespace).
- Identificare configurazioni errate comuni che compromettono la separazione dei privilegi.
- Applicare tecniche di audit locale e hardening di sistema e container.

## 1. Modello dei Privilegi su Linux

Linux separa i privilegi tra utenti ordinari e superutente (`UID 0`), integrando meccanismi granulari come le **POSIX Capabilities** e l'isolamento tramite **namespace** e **cgroups**.

```
+-------------------------------------------------------+
| Utente / Processo (UID, EUID, GID, Gruppi secondari)  |
+---------------------------+---------------------------+
                            |
        +-------------------+-------------------+
        v                   v                   v
[Permessi Filesystem] [Capabilities]    [Policy / MAC]
(rwx, SUID, SGID)     (cap_net_bind...) (AppArmor/SELinux)
```

## 2. Principali Aree di Audit dei Privilegi

| Area | Meccanismo Linux | Rischio di Configurazione Errata | Contromisura Difensiva |
| :--- | :--- | :--- | :--- |
| **SUID / SGID** | Esecuzione con EUID/EGID del proprietario del file | Binari con bit SUID non necessari che consentono letture/scritture arbitrarie | Rimuovere SUID superflui (`chmod u-s`), montare partizioni con `nosuid` |
| **Capabilities** | Privilegi kernel granulari per singolo binario | Assegnazione eccessiva (es. `cap_setuid`, `cap_dac_override`) su interpreti | Verificare con `getcap` e limitare alle sole capability minime |
| **Cron & Timer** | Esecuzione pianificata di task di sistema | Script eseguiti da `root` ma scrivibili da utenti non privilegiati o con `PATH` relativo | Usare percorsi assoluti, permessi `700`/`750` e ownership `root:root` |
| **Variabile PATH** | Risoluzione dei comandi privi di percorso assoluto | Inclusione di directory scrivibili (o `.`) prima delle directory di sistema | Impostare `secure_path` in `sudoers` e usare percorsi assoluti negli script |
| **Container (Docker/LXD)** | Isolamento processi tramite namespace | Appartenenza di utenti non fidati a gruppi di gestione daemon (`docker`, `lxd`) | Trattare l'accesso al daemon come privilegiato; usare rootless container |

## 3. Comandi di Audit Difensivo Locale

Questi comandi consentono all'amministratore o all'auditor di verificare la postura di sicurezza dell'host:

```bash
# Identità corrente e gruppi assegnati
id

# Verifica permessi sudo configurati per l'utente corrente
sudo -l

# Ricerca file con bit SUID impostato sul filesystem
find / -perm -4000 -type f 2>/dev/null

# Inventario delle POSIX capabilities assegnate ai binari
getcap -r / 2>/dev/null

# Controllo dei job pianificati di sistema
ls -la /etc/cron* /etc/crontab
```

## 4. Hardening di `sudoers` e Servizi

- **Principio del minimo privilegio in `/etc/sudoers`**:
  - Evitare wildcard ampie nei percorsi o comandi che permettono di invocare editor o pager con shell secondarie.
  - Verificare sempre la sintassi con `visudo -c`.
- **Hardening dei servizi `systemd`**:
  - Applicare direttive di sandboxing nelle unit file: `NoNewPrivileges=yes`, `ProtectSystem=strict`, `PrivateTmp=yes`, `User=<service-user>`.

> **Trappola d'esame**: Un utente che appartiene a gruppi amministrativi indiretti (come `adm`, `disk`, `docker` o `lxd`) o che può modificare uno script richiamato da un timer `systemd` rappresenta un rischio equivalente a una configurazione `sudo` permissiva. Controllare sempre gruppi, timer, permessi delle directory padre e mount options (`/etc/fstab`).

## 5. Checklist Rapida di Hardening Linux
1. Mantenere il kernel e i pacchetti di sistema aggiornati alle ultime patch di sicurezza.
2. Applicare `nosuid,nodev,noexec` sulle partizioni temporanee (`/tmp`, `/var/tmp`, `/dev/shm`).
3. Revisionare periodicamente i binari SUID e le capabilities con una baseline approvata.
4. Abilitare e verificare i profili MAC (AppArmor o SELinux) in modalità enforcing.
