# Lab 02 — Hardening e Audit dei Privilegi Linux

## Obiettivo
Creare un ambiente di simulazione sicuro in `/tmp/oscp_lab02` per identificare errori tipici di configurazione dei permessi (script pianificati scrivibili, `PATH` relativo, permessi eccessivi su file sensibili) e applicare le relative correzioni di hardening.

## Domini Coperti
- **04 — Linux Privilege Model & Hardening**

## Prerequisiti
- Shell Linux (`bash`), comandi standard (`chmod`, `find`, `stat`).
- Nessun privilegio `root` richiesto (simulazione isolata su file locali).

## Procedura Passo-Passo

### Step 1: Creazione di una struttura di configurazione simulata
Creare file di configurazione e uno script di manutenzione con permessi intenzionalmente permissivi in `/tmp/oscp_lab02`:

```bash
mkdir -p /tmp/oscp_lab02/bin /tmp/oscp_lab02/etc
cat << 'EOF' > /tmp/oscp_lab02/bin/maintenance.sh
#!/bin/bash
tar -czf /tmp/oscp_lab02/backup.tar.gz /tmp/oscp_lab02/etc
EOF
echo "DB_SECRET=placeholder_value" > /tmp/oscp_lab02/etc/app.conf
chmod 777 /tmp/oscp_lab02/bin/maintenance.sh
chmod 644 /tmp/oscp_lab02/etc/app.conf
```

### Step 2: Audit dei permessi eccessivi (world-writable e file sensibili)
Individuare file scrivibili da chiunque (`-perm -0002`) e verificare i permessi dei file di configurazione:

```bash
find /tmp/oscp_lab02 -type f -perm -0002 -ls
stat -c "%a %n" /tmp/oscp_lab02/etc/app.conf
```

**Output atteso**:
- `maintenance.sh` segnalato con permessi `rwxrwxrwx` (`777`).
- `app.conf` leggibile da tutti gli utenti locali (`644`).

### Step 3: Verifica dei percorsi relativi nello script
Controllare se lo script invoca comandi senza percorso assoluto (`tar` invece di `/bin/tar`):

```bash
grep -nE '^[a-zA-Z0-9_-]+\s' /tmp/oscp_lab02/bin/maintenance.sh
```

### Step 4: Applicazione delle misure di hardening
1. Riscrivere lo script usando percorsi assoluti.
2. Applicare permessi restrittivi (`700` allo script, `600` al file di configurazione).

```bash
cat << 'EOF' > /tmp/oscp_lab02/bin/maintenance.sh
#!/bin/bash
/usr/bin/env tar -czf /tmp/oscp_lab02/backup.tar.gz /tmp/oscp_lab02/etc
EOF
chmod 700 /tmp/oscp_lab02/bin/maintenance.sh
chmod 600 /tmp/oscp_lab02/etc/app.conf
```

## Verifica Finale
Verificare che non esistano più file world-writable nella directory di laboratorio e che i permessi rispettino il principio del minimo privilegio:

```bash
find /tmp/oscp_lab02 -type f -perm -0002
stat -c "%a %n" /tmp/oscp_lab02/bin/maintenance.sh /tmp/oscp_lab02/etc/app.conf
```

**Output atteso**:
- Nessun risultato dal comando `find`.
- `700 /tmp/oscp_lab02/bin/maintenance.sh` e `600 /tmp/oscp_lab02/etc/app.conf`.
