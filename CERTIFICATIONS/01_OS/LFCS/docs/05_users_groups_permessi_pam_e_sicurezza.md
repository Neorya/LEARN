# Capitolo 5 — Users, Groups, Permessi, PAM e Sicurezza (AppArmor/SELinux)

> **Dominio LFCS**: *Users and Groups* — **Peso d'esame: 10%**  
> **Obiettivo**: amministrare account utente e gruppi, scadenze password, delega privilegiata con `sudo`, permessi POSIX standard e speciali (SUID, SGID, Sticky Bit), Access Control List (ACL), attributi estesi `ext4`, limiti risorse PAM e Mandatory Access Control (AppArmor su Ubuntu e confronto con SELinux).

---

## 1. Database degli Account Linux

| File | Permessi Tipici | Formato dei Campi (separati da `:`) |
| :--- | :---: | :--- |
| `/etc/passwd` | `0644` | `user:x:UID:GID:GECOS(comment):home_dir:login_shell` |
| `/etc/shadow` | `0640` (`root:shadow`) | `user:hash:lastchg:min:max:warn:inactive:expire:reserved` |
| `/etc/group` | `0644` | `group_name:x:GID:member1,member2` |
| `/etc/gshadow` | `0640` (`root:shadow`) | `group_name:hash:admins:members` |

- **UID**: `0` = `root`; `1–999` = account di sistema (demoni); `1000+` = utenti regolari (definiti in `/etc/login.defs`).
- **Account bloccato**: in `/etc/shadow` un `!` o `*` davanti all'hash disabilita il login via password (ma **attenzione**: se l'utente ha una chiave SSH in `~/.ssh/authorized_keys`, può ancora accedere via SSH a meno che non si imposti anche la shell a `/usr/sbin/nologin` o una data di scadenza account nel passato!).

---

## 2. Gestione Utenti, Gruppi, `/etc/skel` e Scadenza Password (`chage`)

```bash
# Creare gruppo con GID specifico
sudo groupadd -g 2050 devops

# Creare utente con home (-m), shell (-s), commento (-c), gruppo primario (-g), secondari (-G)
sudo useradd -m -s /bin/bash -c "Alice Rossi" -g devops -G sudo,adm alice
sudo passwd alice

# Creare utente di sistema senza home e senza shell interattiva
sudo useradd -r -M -s /usr/sbin/nologin svc_backup

# Aggiungere un utente a un gruppo secondario SENZA rimuoverlo dagli altri (-aG!)
sudo usermod -aG docker alice

# Bloccare / Sbloccare account e forzare cambio password al primo login
sudo usermod -L -e 1 alice        # Blocca password + scadenza account (blocca anche SSH!)
sudo usermod -U -e "" alice       # Sblocca
sudo passwd -e alice              # Forza cambio password al prossimo login

# Eliminare utente E la sua home directory (-r)
sudo userdel -r alice
```

### Policy Scadenza Password (`chage`)
```bash
# Min 7 giorni tra cambi, Max 90 giorni validità, Warning 14 giorni prima, Inactivity 7 giorni, Scadenza account 2027-12-31
sudo chage -m 7 -M 90 -W 14 -I 7 -E 2027-12-31 alice

# Visualizzare lo stato delle scadenze
sudo chage -l alice
```

### Template Home (`/etc/skel`) e Default Globali (`/etc/login.defs`)
- Tutto ciò che viene collocato in `/etc/skel/` (es. `.bashrc`, `.profile`, directory `projects/`) viene copiato automaticamente nella home di ogni nuovo utente creato con `useradd -m`.
- `/etc/login.defs` definisce i default di creazione: `PASS_MAX_DAYS`, `PASS_MIN_DAYS`, `PASS_WARN_AGE`, `UID_MIN`, `UMASK`, `CREATE_HOME`.

---

## 3. Delega Privilegi: `sudo` e `/etc/sudoers.d/`

Non modificare mai `/etc/sudoers` con un editor normale: un errore di sintassi blocca `sudo` per tutto il sistema! Usa **sempre** `visudo` (che valida la sintassi prima di salvare) e preferisci file drop-in in `/etc/sudoers.d/`:

```bash
sudo visudo -f /etc/sudoers.d/devops
```
Sintassi della regola: `WHO  HOSTS=(RUNAS_USER:RUNAS_GROUP)  [NOPASSWD:] COMMANDS`
```sudoers
# /etc/sudoers.d/devops
# L'utente alice può gestire solo nginx senza password
alice ALL=(root) NOPASSWD: /usr/bin/systemctl restart nginx, /usr/bin/systemctl reload nginx, /usr/bin/systemctl status nginx

# Il gruppo devops (%gruppo) ha accesso completo come root
%devops ALL=(ALL:ALL) ALL

# Utente bob può eseguire comandi come utente postgres
bob ALL=(postgres) /usr/bin/psql
```
Verifica:
```bash
sudo visudo -c                  # Controllo sintassi di sudoers e tutti i drop-in
sudo -l -U alice                # Elenca i privilegi effettivi di alice
```

---

## 4. Permessi POSIX, `umask` e Bit Speciali (SUID, SGID, Sticky Bit)

| Permesso | Valore Ottale | Su File | Su Directory |
| :---: | :---: | :--- | :--- |
| `r` (read) | `4` | Leggere il contenuto | Elencare i nomi dei file (`ls`) |
| `w` (write) | `2` | Modificare il contenuto | Creare, rinominare, **eliminare** file dentro la dir |
| `x` (execute) | `1` | Eseguire come programma/script | **Attraversare** la directory (`cd`, accedere agli inode) |

### `umask` — Maschera di Sottrazione dei Permessi
I permessi di default alla creazione sono `666` per i file (mai eseguibili di default) e `777` per le directory. La `umask` **sottrae** bit (bitwise `AND NOT`):
- `umask 0022` (standard root/server): file = `644` (`rw-r--r--`), dir = `755` (`rwxr-xr-x`).
- `umask 0027` (hardened): file = `640`, dir = `750`.
- `umask 0002` (gruppo collaborativo): file = `664`, dir = `775`.

### Bit Speciali (4ª cifra ottale)

| Bit | Ottale | Simbolo (`ls -l`) | Effetto su File | Effetto su Directory |
| :--- | :---: | :---: | :--- | :--- |
| **SUID** | `4000` | `s`/`S` in user `x` | Il processo gira con l'**EUID del proprietario** del file (es. `/usr/bin/passwd`) | Ignorato su Linux |
| **SGID** | `2000` | `s`/`S` in group `x` | Il processo gira con l'**EGID del gruppo** del file | **Nuovi file/dir ereditano il gruppo della directory** (collaborazione di team!) |
| **Sticky Bit** | `1000` | `t`/`T` in other `x` | Ignorato su Linux | Solo il proprietario del file, il proprietario della dir o `root` può **eliminare** un file (es. `/tmp` = `1777`) |

*(Nota: lettera minuscola `s`/`t` indica che il bit `x` sottostante è attivo; lettera MAIUSCOLA `S`/`T` indica che il bit `x` NON è attivo).*

```bash
# Configurazione classica directory collaborativa per il gruppo devops (SGID + Sticky)
sudo mkdir -p /srv/shared
sudo chown root:devops /srv/shared
sudo chmod 3770 /srv/shared          # 2000 (SGID) + 1000 (Sticky) + 0770
```

---

## 5. ACL (`setfacl`/`getfacl`) e Attributi Estesi (`chattr`/`lsattr`)

### Access Control Lists (ACL)
Quando i soli `user/group/other` non bastano (es. dare permessi di lettura a `bob` e scrittura a `charlie` su un file di `alice` senza creare nuovi gruppi):
```bash
# Dare rwx a bob su un file
setfacl -m u:bob:rwx /srv/shared/report.txt

# Impostare ACL di default (-d) su una directory (ereditata dai futuri file/sottodir)
setfacl -m d:g:auditors:rx /srv/shared

# Ispezionare le ACL (un '+' a fine permessi in ls -l indica ACL attiva)
getfacl /srv/shared/report.txt

# Rimuovere una voce specifica (-x) o tutte le ACL (-b)
setfacl -x u:bob /srv/shared/report.txt
setfacl -b /srv/shared/report.txt
```

### Attributi Estesi Filesystem (`chattr` / `lsattr`)
Indipendenti dai permessi POSIX: si applicano anche a `root`!
- `+i` (*immutable*): il file non può essere modificato, rinominato, linkato né cancellato nemmeno da `root`.
- `+a` (*append-only*): si può solo accodare contenuto (perfetto per audit log).
```bash
sudo chattr +i /etc/resolv.conf      # Blocca modifiche
lsattr /etc/resolv.conf              # Mostra attributi (----i---------e-------)
sudo chattr -i /etc/resolv.conf      # Sblocca
```

---

## 6. PAM e Limiti di Risorse (`/etc/security/limits.conf`)

**PAM (Pluggable Authentication Modules)** gestisce autenticazione (`auth`), autorizzazione (`account`), password (`password`) e setup sessione (`session`) tramite file in `/etc/pam.d/`.

Il modulo `pam_limits.so` applica i limiti di risorse di processo configurati in `/etc/security/limits.conf` e `/etc/security/limits.d/*.conf`:

```conf
# /etc/security/limits.d/99-appuser.conf
# <domain>   <type>  <item>    <value>
appuser      soft    nofile    8192
appuser      hard    nofile    65536
@devops      hard    nproc     512
*            hard    core      0
```
- **Item comuni**: `nofile` (max file descriptor aperti), `nproc` (max processi), `fsize` (max dimensione file in KB), `memlock`, `core` (core dump).
- **Soft vs Hard**: un utente può alzare il proprio limite `soft` fino al `hard` con `ulimit`; solo `root` può alzare il limite `hard`.
- **Verifica**: `su - appuser -c "ulimit -a"` (oppure `ulimit -Sn` / `ulimit -Hn` per `nofile`).

> **Nota fondamentale su `systemd`**: i servizi avviati da `systemd` **NON leggono `/etc/security/limits.conf`**! Per i servizi systemd devi usare `LimitNOFILE=65536` o `LimitNPROC=512` dentro la unit `.service` (o un drop-in override).

---

## 7. Mandatory Access Control (MAC): AppArmor vs SELinux

Mentre i permessi POSIX sono **DAC** (*Discretionary Access Control*, dove il proprietario del file decide chi accede), **AppArmor** (default su Ubuntu/Debian/SUSE) e **SELinux** (default su RHEL/Fedora/Rocky) implementano **MAC** (*Mandatory Access Control*), confinando i processi secondo policy imposte dal kernel.

```mermaid
flowchart LR
    PROC["Processo (es. nginx / mysqld)"] --> DAC{"Controllo DAC (POSIX + ACL)"}
    DAC -->|"Negato"| DENY1["EACCES (Permesso Negato)"]
    DAC -->|"Consentito"| MAC{"Controllo MAC (AppArmor / SELinux)"}
    MAC -->|"Consentito"| ALLOW["Accesso al File/Socket"]
    MAC -->|"Negato"| DENY2["EACCES + Log Audit/dmesg"]
```

| Caratteristica | AppArmor (Ubuntu LTS — Esame LFCS) | SELinux (RHEL / Rocky) |
| :--- | :--- | :--- |
| **Modello di controllo** | **Path-based** (profili associati al percorso dell'eseguibile in `/etc/apparmor.d/`) | **Label-based** (contesti di sicurezza salvati negli xattr degli inode) |
| **Modalità operative** | `enforce` (blocca + log), `complain` (solo log), `unconfined` | `enforcing`, `permissive`, `disabled` |
| **Verifica stato** | `sudo aa-status` | `sestatus` / `getenforce` |
| **Cambio modalità** | `aa-enforce <profilo>`, `aa-complain <profilo>`, `aa-disable <profilo>` | `setenforce 0\|1`, `/etc/selinux/config` |
| **Log violazioni** | `dmesg \| grep apparmor` o `/var/log/kern.log` / `journalctl` | `/var/log/audit/audit.log` (`ausearch -m AVC`) |

### Comandi Essenziali AppArmor (Ubuntu)
```bash
sudo aa-status                                # Mostra profili caricati in enforce/complain
sudo aa-complain /usr/sbin/mysqld             # Mette mysqld in modalità complain (logga senza bloccare)
sudo aa-enforce /usr/sbin/mysqld              # Riporta mysqld in enforce
sudo apparmor_parser -r /etc/apparmor.d/usr.sbin.mysqld   # Ricarica un profilo modificato
```
*(Su Ubuntu i comandi `aa-complain`/`aa-enforce` sono nel pacchetto `apparmor-utils`.)*

---

## 8. Trappole d'Esame LFCS (Capitolo 5)

1. **`usermod -G` senza `-a`**: eseguire `usermod -G docker alice` **rimuove** `alice` da tutti i suoi gruppi secondari precedenti (incluso `sudo`!). Usa **sempre** `usermod -aG`.
2. **Dimenticare `systemd` vs `limits.conf`**: `/etc/security/limits.conf` si applica solo alle sessioni utente gestite da PAM (login SSH, `su`, `sudo`), **non** ai daemon avviati da `systemd`.
3. **Sudoers senza path assoluto o senza `visudo`**: in `/etc/sudoers.d/` usa sempre percorsi assoluti dei binari (verifica con `which <cmd>`, su Ubuntu es. `/usr/bin/systemctl`) e valida sempre con `visudo -c`.
4. **Account bloccato solo con `usermod -L`**: blocca l'autenticazione tramite password ma lascia passare le chiavi SSH! Per bloccare completamente un account aggiungi `-e 1` (`usermod -L -e 1 <user>`) e/o `-s /usr/sbin/nologin`.
5. **ACL mask**: se modifichi i permessi di gruppo con `chmod g-w` su un file che ha ACL attive, `chmod` modifica la **ACL mask**, riducendo i permessi effettivi di tutte le voci ACL utente/gruppo! Verifica sempre con `getfacl`.
