# Modulo 07: Sicurezza Enterprise Linux — PAM, 5 Set Capabilities, SELinux/AppArmor, `auditd`, LUKS2 & PKI/mTLS

> **Livello:** Principal Linux Systems Engineer / Security Engineer
> **Obiettivo:** Padroneggiare i meccanismi di sicurezza che operano **sopra e oltre** i permessi `rwx`: l'architettura modulare **PAM** (`faillock`/`pwquality`), i **5 set di Linux Capabilities**, il **Mandatory Access Control** (**SELinux** Type Enforcement, Domain Transitions, MCS per container, trappola `cp` vs `mv`, moduli custom; **AppArmor**), **Linux Audit Framework (`auditd`)**, cifratura **LUKS2 + TPM2/Clevis** e **PKI/X.509/mTLS**.

---

## 1. PAM (Pluggable Authentication Modules) Internals

Ogni servizio che autentica utenti (`sshd`, `sudo`, `su`, `login`, `passwd`) delega il controllo agli stack in **`/etc/pam.d/<servizio>`**. Ogni riga ha sintassi `type  control  module_path  [arguments]`:

| Stack (`type`) | Responsabilità | Moduli Chiave in Produzione |
| :--- | :--- | :--- |
| **`auth`** | Verifica identità (chi sei?). | `pam_unix.so`, **`pam_faillock.so`** (anti-brute-force), `pam_google_authenticator.so` (MFA), `pam_sss.so` (LDAP/AD). |
| **`account`** | Verifica autorizzazione (puoi entrare ora?). | `pam_unix.so` (scadenza account), `pam_access.so` (`/etc/security/access.conf`), `pam_nologin.so`. |
| **`password`** | Aggiornamento e complessità credenziali. | **`pam_pwquality.so`** (lunghezza/entropia minima), `pam_pwhistory.so` (vieta riuso ultime N password). |
| **`session`** | Setup/teardown ambiente sessione. | `pam_limits.so` (`/etc/security/limits.conf`), `pam_mkhomedir.so`, `pam_systemd.so`, `pam_env.so`. |

### Control Flags & Gestione `pam_faillock`
* **`required`**: deve passare; se fallisce continua comunque lo stack per non rivelare quale controllo ha fallito, ma alla fine nega l'accesso.
* **`requisite`**: fallimento **immediato** (esce subito dallo stack).
* **`sufficient`**: se passa (e nessun `required` precedente è fallito), concede subito l'accesso.
* **`optional`**: il risultato conta solo se è l'unico modulo nello stack.
* **Lockout anti-brute-force (`pam_faillock`)**: configurato in `/etc/security/faillock.conf` (`deny = 5`, `unlock_time = 900`, `even_deny_root` da usare con cautela!).
  ```bash
  sudo faillock --user mario               # Mostra tentativi falliti e IP sorgente
  sudo faillock --user mario --reset       # Sblocca manualmente l'account
  ```
> [!CAUTION]
> **Regola Salva-Vita:** Tieni **sempre** una sessione `root` attiva e separata prima di toccare `/etc/pam.d/`, e verifica un nuovo login in un secondo terminale prima di chiudere la prima sessione!

---

## 2. Linux Capabilities Internals (I 5 Set del Kernel & Bitmask Decoding)

Linux scompone l'onnipotenza di `UID 0` in ~41 privilegi granulari (*Capabilities*, vedi `man 7 capabilities`). Ogni processo ha **5 bitmask di capabilities** visibili in `/proc/<PID>/status`:

```text
CapInh: 0000000000000000    # Inheritable: preservabili attraverso execve()
CapPrm: 0000000000000400    # Permitted: superset massimo attivabile dal processo
CapEff: 0000000000000400    # Effective: quelle EFFETTIVAMENTE controllate dal kernel!
CapBnd: 000001ffffffffff    # Bounding Set: tetto assoluto (rimossa da qui = non più riacquisibile neanche con SUID root!)
CapAmb: 0000000000000000    # Ambient: consente a processi non-root di passare capabilities ai figli!
```

| Capability | Privilegio Atomico | Rischio Sicurezza |
| :--- | :--- | :--- |
| **`CAP_NET_BIND_SERVICE`** | Bind su porte `< 1024` (80, 443) senza essere `root`. | Basso (ottima alternativa a SUID root!). |
| **`CAP_NET_RAW`** | Creare raw socket (`ping`, `tcpdump`). | Medio (permette ARP spoofing / packet sniffing). |
| **`CAP_DAC_OVERRIDE`** | Bypassa controlli `rwx` su tutti i file. | **Critico** (quasi equivalente a `root`!). |
| **`CAP_SYS_PTRACE`** | Fare `ptrace` / code injection su processi altrui. | **Critico** (escalation immediata!). |
| **`CAP_SYS_ADMIN`** | Mount, namespace, `bpf`, `swapon`, decine di syscall privilegiate. | **Critico (= `root` effettivo — mai nei container!)**. |

```bash
# Assegna solo CAP_NET_BIND_SERVICE a un binario (salvato in xattr security.capability):
sudo setcap 'cap_net_bind_service=+ep' /opt/myapp/server
getcap /opt/myapp/server

# Decodifica la bitmask esadecimale di /proc/<PID>/status in nomi leggibili:
grep ^Cap /proc/<PID>/status
capsh --decode=0000000000000400        # -> 0x0000000000000400=cap_net_bind_service

# Audit globale di tutti i file con capabilities sul server:
sudo getcap -r / 2>/dev/null
```

---

## 3. Mandatory Access Control (MAC): SELinux Deep Dive & AppArmor

### 3.1 SELinux: Type Enforcement (TE), Domain Transitions & MCS
In SELinux **tutto è negato di default** se non esiste una regola esplicita `allow` nella policy caricata nel kernel! Ogni processo e inode ha un contesto `user:role:type:level` memorizzato nell'attributo esteso `security.selinux`:

```mermaid
flowchart LR
    INIT["systemd\n(init_t)"] -->|"execve /usr/sbin/nginx\n(httpd_exec_t)"| TRANS["Domain Transition\nAutomatica!"]
    TRANS --> NGX["Processo Nginx\n(httpd_t)"]
    NGX -->|"ALLOW read"| WEB["/var/www/html\n(httpd_sys_content_t)"]
    NGX -.->|"DENY (AVC!)"| SHD["/etc/shadow\n(shadow_t)"]
    NGX -.->|"DENY (AVC!)"| HOME["/home/mario\n(user_home_t)"]
```

* **Domain Transition**: anche se Nginx venisse compromesso da una RCE, il processo gira nel dominio `httpd_t` e il kernel bloccherà qualsiasi lettura di `/etc/shadow` (`shadow_t`) o `/home` (`user_home_t`) **persino se l'attaccante avesse `UID 0`!**
* **MCS (*Multi-Category Security* — es. `s0:c123,c456`)**: usato da **Podman/Docker/KVM (`sVirt`)** per isolare container e VM tra loro: due container entrambi `container_t` ma con categorie diverse (`c12,c99` vs `c45,c77`) non possono mai accedere ai file dell'altro!

> [!WARNING]
> **La Trappola #1 di SELinux (`cp` vs `mv`):**
> * `cp /tmp/app.html /var/www/html/` crea un nuovo inode → **eredita** `httpd_sys_content_t` dalla directory di destinazione.
> * `mv /tmp/app.html /var/www/html/` sposta l'inode esistente → **mantiene il vecchio contesto `user_tmp_t`**, causando **`403 Forbidden`** anche con `chmod 777`! Fix: **`sudo restorecon -Rv /var/www/html`**.

```bash
# I 6 comandi che risolvono il 99% dei problemi SELinux (MAI usare setenforce 0 in produzione!):
getenforce && sestatus
ls -Z /srv/webapp && ps -eZ | grep nginx

# 1. Etichetta persistente di una nuova directory + applicazione immediata
sudo semanage fcontext -a -t httpd_sys_content_t "/srv/webapp(/.*)?"
sudo restorecon -Rv /srv/webapp

# 2. Abilitare una porta non standard per Nginx/SSH
sudo semanage port -a -t http_port_t -p tcp 8443

# 3. Booleani SELinux (es. reverse proxy verso backend in rete)
getsebool -a | grep httpd
sudo setsebool -P httpd_can_network_connect on

# 4. Diagnosi ESATTA di qualsiasi blocco AVC (Access Vector Cache):
sudo ausearch -m avc -ts recent | audit2why

# 5. Ultima risorsa (solo se non esiste contesto/booleano standard): genera modulo policy minimale
sudo ausearch -m avc -ts recent | audit2allow -M my_app_fix
cat my_app_fix.te                      # ISPEZIONA SEMPRE cosa stai autorizzando prima di installarlo!
sudo semodule -i my_app_fix.pp
```

### 3.2 AppArmor (Ubuntu / Debian)
Confinamento basato sui path dei binari (`/etc/apparmor.d/`):
```bash
sudo aa-status                         # Profili in enforce vs complain mode
sudo aa-complain /usr/sbin/nginx       # Logga violazioni senza bloccare
sudo aa-logprof                        # Genera/aggiorna regole dal log in modo guidato
sudo aa-enforce /usr/sbin/nginx        # Ripristina blocco attivo
```

---

## 4. Linux Audit Framework (`auditd`)

`auditd` intercetta le syscall direttamente nel kernel (impossibile da aggirare da userspace) e registra **anche l'`auid` (*Audit/Login UID*)**, che resta fissato all'utente umano originale anche dopo `sudo su -`!

Regole persistenti in **`/etc/audit/rules.d/99-enterprise.rules`**:
```text
# 1. Watch (-w) su file critici (p = permessi: r=read, w=write, x=exec, a=attr change)
-w /etc/passwd -p wa -k identity_changes
-w /etc/shadow -p wa -k identity_changes
-w /etc/sudoers -p wa -k sudoers_changes
-w /etc/sudoers.d/ -p wa -k sudoers_changes
-w /etc/ssh/sshd_config -p wa -k sshd_config

# 2. Syscall audit (-a): registra ogni programma lanciato con euid=0 da un utente umano (auid>=1000)
-a always,exit -F arch=b64 -F euid=0 -F auid>=1000 -F auid!=4294967295 -S execve -k root_exec

# 3. Traccia tentativi falliti di accesso a file protetti (EACCES / EPERM)
-a always,exit -F arch=b64 -S openat,truncate,ftruncate -F exit=-EACCES -F auid>=1000 -F auid!=4294967295 -k access_denied

# 4. Rende le regole immutabili fino al prossimo reboot (decomenta come ULTIMA riga in produzione!):
# -e 2
```
```bash
sudo augenrules --load && sudo auditctl -l
sudo ausearch -k root_exec -i          # '-i' converte UID, syscall e timestamp in formato umano!
sudo aureport --auth --failed --summary
```

---

## 5. Cifratura Dischi LUKS2 (`cryptsetup`), TPM2 & Header Backup

**LUKS2** usa `dm-crypt` nel kernel con cifratura `aes-xts-plain64` (256/512 bit), KDF resistente a GPU **`argon2id`** e fino a **32 keyslot** indipendenti (passphrase, keyfile, chip **TPM2**, chiave FIDO2 o sblocco di rete **Clevis + Tang**).

```bash
# 1. Formattazione, apertura e mount di un volume cifrato LUKS2
sudo cryptsetup luksFormat --type luks2 /dev/sdb1
sudo cryptsetup open /dev/sdb1 vault_data
sudo mkfs.ext4 /dev/mapper/vault_data && sudo mount /dev/mapper/vault_data /mnt/vault

# 2. Ispezione header, cifrario e slot attivi
sudo cryptsetup luksDump /dev/sdb1

# 3. BACKUP VITALE DELL'HEADER LUKS!
#    Senza l'header (primi 16 MB), anche conoscendo la password i dati sono persi per sempre se i settori iniziali si danneggiano!
sudo cryptsetup luksHeaderBackup /dev/sdb1 --header-backup-file /offline-backup/sdb1-luks.hdr

# 4. Sblocco automatico sicuro al boot tramite chip hardware TPM2 (vincolato al PCR 7 = stato Secure Boot!)
sudo systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=7 /dev/sdb1
```

---

## 6. PKI, Certificati X.509 & mTLS con `openssl`

```bash
# 1. Ispeziona certificato remoto, scadenza, SAN e catena completa (-showcerts)
echo | openssl s_client -servername example.com -connect example.com:443 -showcerts 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName

# 2. Verifica crittografica che la catena di certificati sia fidata rispetto al trust store / CA interna
openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt fullchain.pem

# 3. Verifica che certificato e chiave privata corrispondano (funziona sia per RSA sia per ECDSA!)
openssl x509 -pubkey -noout -in server.crt | sha256sum
openssl pkey -pubout -in server.key        | sha256sum

# 4. Aggiungere una CA aziendale interna al Trust Store di sistema:
# Ubuntu/Debian: sudo cp internal-ca.crt /usr/local/share/ca-certificates/ && sudo update-ca-certificates
# RHEL/Rocky:    sudo cp internal-ca.crt /etc/pki/ca-trust/source/anchors/ && sudo update-ca-trust

# 5. Test di Mutual TLS (mTLS: sia il server sia il client presentano un certificato X.509 valido!)
curl --cert client.crt --key client.key --cacert internal-ca.crt https://api.internal/health
```
