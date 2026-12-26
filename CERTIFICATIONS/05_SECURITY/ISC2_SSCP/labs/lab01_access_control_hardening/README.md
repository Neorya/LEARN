# Lab 01 — Access Control, RBAC/sudoers, PAM e Hardening SSH/Firewall

**Obiettivo del Laboratorio**: Implementare praticamente i principi di **Least Privilege**, **Separation of Duties**, **RBAC** su Linux, verifica di file `sudoers` sicuri, configurazione di baseline SSH e regole firewall stateful in un ambiente sandbox locale.

**Domini SSCP coperti**: Dominio 1 (Security Concepts), Dominio 2 (Access Controls), Dominio 6 (Network Security) e Dominio 7 (Systems Security).

---

## Step 1 — Audit dei Permessi DAC e Modello RBAC Locale

Crea una directory di laboratorio in `/tmp/sscp_lab01` per simulare una struttura aziendale con separazione dei ruoli (*Finance*, *Audit*, *Admins*):

```bash
mkdir -p /tmp/sscp_lab01/{finance_data,audit_logs,bin_scripts}
cd /tmp/sscp_lab01

echo "Bilancio Q4 Riservato" > finance_data/q4_report.txt
echo "2026-11-30 10:00:00 LOGIN OK user=alice" > audit_logs/system.log

# Applica permessi restrittivi (Principio Least Privilege)
chmod 600 finance_data/q4_report.txt
chmod 640 audit_logs/system.log

# Verifica i permessi e la proprietà (DAC)
ls -la finance_data/ audit_logs/
```

> **Domanda di controllo**: Perché `chmod 777` viola sia il principio del **Least Privilege** sia la **Confidentiality/Integrity**? Perché concede lettura, scrittura ed esecuzione a `others` (tutti gli utenti locali del sistema).

---

## Step 2 — Progettazione di Policy RBAC in `sudoers` (Senza Modificare il Sistema)

Un errore classico in produzione è concedere `ALL=(ALL) ALL` agli operatori. In ottica SSCP (Least Privilege + Accountability), limita i comandi eseguibili per ruolo.

Crea un file di test `sudoers_rbac.conf` e verificalo con `visudo -c -f` (se disponibile) o ispezionandolo:

```bash
cat <<'EOF' > /tmp/sscp_lab01/sudoers_rbac.conf
# Alias dei comandi consentiti per ruolo
Cmnd_Alias LOG_READ = /usr/bin/journalctl -u nginx, /usr/bin/tail -n 100 /var/log/nginx/error.log
Cmnd_Alias SVC_RESTART = /usr/bin/systemctl restart nginx, /usr/bin/systemctl status nginx

# Logging obbligatorio di tutti i comandi sudo (Accountability)
Defaults logfile="/var/log/sudo.log"
Defaults log_input, log_output
Defaults use_pty

# RBAC: solo il gruppo soc_analysts può leggere i log; solo web_ops può riavviare nginx
%soc_analysts ALL=(root) LOG_READ
%web_ops      ALL=(root) SVC_RESTART
EOF

cat /tmp/sscp_lab01/sudoers_rbac.conf
```

> **Nota SSCP**: Nota l'uso di `Defaults log_input, log_output` (Accounting/PAM) e la separazione dei compiti (**SoD**) tra chi legge i log (`soc_analysts`) e chi gestisce il servizio (`web_ops`).

---

## Step 3 — Hardening Password Policy (PAM) e SSH

Verifica quali parametri definiscono una password policy conforme agli standard moderni (NIST SP 800-63B):

```bash
cat <<'EOF' > /tmp/sscp_lab01/pwquality_baseline.conf
# Lunghezza minima passphrase
minlen = 14
# Numero minimo di classi di caratteri
minclass = 3
# Blocca parole presenti nel dizionario e username
dictcheck = 1
usercheck = 1
# Applica anche a root
enforce_for_root
EOF

cat <<'EOF' > /tmp/sscp_lab01/sshd_hardened.conf
Protocol 2
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
AuthenticationMethods publickey
MaxAuthTries 3
LoginGraceTime 30
ClientAliveInterval 300
ClientAliveCountMax 2
X11Forwarding no
AllowTcpForwarding no
LogLevel VERBOSE
EOF
```

> **Perché `LogLevel VERBOSE` in SSH?** Registra il fingerprint della chiave pubblica usata a ogni login, garantendo **Accountability** e **Non-Repudiation** operativa anche quando più amministratori accedono al sistema.

---

## Step 4 — Definizione di Regole Firewall Stateful (Default Deny)

Scrivi e analizza un set di regole `nftables` / `ufw` basato sul principio **Default Deny (Implicit Deny)** e segmentazione:

```bash
cat <<'EOF' > /tmp/sscp_lab01/firewall_baseline.nft
table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;

        # Consenti loopback e traffico di sessioni già stabilite (Stateful)
        iif "lo" accept
        ct state established,related accept
        ct state invalid drop

        # SSH consentito SOLO dalla VLAN di management (10.10.99.0/24)
        ip saddr 10.10.99.0/24 tcp dport 22 ct state new limit rate 5/minute accept

        # HTTPS pubblico
        tcp dport 443 accept

        # Logga e scarta tutto il resto (Detective + Preventive)
        log prefix "FW_INPUT_DROP: " drop
    }
}
EOF
cat /tmp/sscp_lab01/firewall_baseline.nft
```

---

## Pulizia Finale

```bash
rm -rf /tmp/sscp_lab01
```
