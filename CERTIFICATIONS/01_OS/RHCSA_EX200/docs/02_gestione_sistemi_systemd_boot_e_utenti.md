# Capitolo 02 — Gestione Sistemi, Processo di Boot, Systemd, Utenti e Scheduling

Questo capitolo copre in profondità i domini **Operate running systems**, **Manage users and groups** e la parte di scheduling/servizi di **Deploy, configure, and maintain systems** su Red Hat Enterprise Linux 9.

---

## 1. Processo di Boot di RHEL 9

Comprendere esattamente ogni fase dell'avvio di RHEL 9 è indispensabile per diagnosticare sistemi che non si avviano e per eseguire il **reset della password di `root`** senza corrompere SELinux.

```mermaid
flowchart TD
    FW["1. Firmware UEFI / BIOS (POST e selezione disco)"] --> GRUB["2. Bootloader GRUB2 (/boot/grub2/grub.cfg + BLS /boot/loader/entries/)"]
    GRUB --> KERN["3. Kernel Linux (vmlinuz) + Initramfs (initramfs-*.img in RAM)"]
    KERN -->|"Monta rootfs in /sysroot (ro)"| SWROOT["4. systemd nell'initramfs esegue switch-root su /"]
    SWROOT --> SYSD["5. /usr/lib/systemd/systemd (PID 1) legge default.target"]
    SYSD --> TGT["6. Avvio unit parallelo (sysinit -> basic -> multi-user / graphical)"]
```

### Dettaglio delle fasi chiave
1. **UEFI / BIOS**: inizializza l'hardware (POST) e carica il bootloader (su UEFI dalla partizione ESP `/boot/efi/EFI/redhat/grubx64.efi`; su BIOS dal MBR).
2. **GRUB2 e BLS (Boot Loader Specification)**: in RHEL 9 i menu di boot non sono più scritti direttamente dentro `grub.cfg`, ma definiti come file individuali in `/boot/loader/entries/*.conf`. Per modificare permanentemente i parametri del kernel (es. `quiet`, `rhgb`, `crashkernel`) si usa **`grubby`**:
   ```bash
   # Mostra tutte le entry del kernel e gli argomenti correnti
   grubby --info=ALL
   # Aggiunge un parametro kernel a tutti i kernel installati
   grubby --update-kernel=ALL --args="console=ttyS0,115200"
   # Rimuove un parametro
   grubby --update-kernel=ALL --remove-args="rhgb quiet"
   ```
3. **Kernel & `initramfs`**: il kernel scompatta `initramfs` (un archivio `cpio` compresso contenente driver storage, LVM, moduli filesystem e una mini-istanza di `systemd`) in RAM per poter montare il vero filesystem root `/` (che può trovarsi su LVM, RAID o disco cifrato).
4. **`switch-root` e `systemd` (PID 1)**: una volta montato il root filesystem reale in `/sysroot`, `initramfs` cede il controllo al vero `/usr/lib/systemd/systemd` (PID 1), che rimonta `/` in lettura/scrittura e attiva il target di default (`/etc/systemd/system/default.target`).

---

## 2. Reset della Password di `root` su RHEL 9 (Procedura Ufficiale d'Esame)

All'esame EX200, su uno dei due nodi non conoscerai la password di `root`. Esistono due metodi ufficiali su RHEL 9: **`rd.break`** (il più pulito e storico) e **`init=/bin/sh`** (utile se `rd.break` chiede la password di root per `sulogin` o se `rhgb`/`console` interferiscono).

### Metodo A: `rd.break` (Interruzione nell'initramfs)
1. Riavvia il nodo e al menu di **GRUB2** premi un tasto freccia per fermare il timer, seleziona il kernel RHEL 9 e premi **`e`** (edit).
2. Trova la riga che inizia con `linux` (può estendersi su più righe). Vai alla fine della riga (`Ctrl+e` o `End`) e aggiungi:
   ```text
   rd.break
   ```
   *(Consiglio: se sulla riga è presente `console=ttyS0` e stai lavorando sulla console grafica VGA, assicurati di avere `console=tty0` o rimuovi la redirezione seriale se non vedi l'output).*
3. Premi **`Ctrl+x`** per avviare. Entrerai nella shell di emergenza dell'initramfs (`switch_root:/#`), dove il vero `/` è montato in sola lettura su `/sysroot`.
4. Esegui in sequenza esatta:
   ```bash
   # 1. Rimonta /sysroot in lettura/scrittura
   mount -o remount,rw /sysroot

   # 2. Cambia la root directory nel sistema reale
   chroot /sysroot

   # 3. Reimposta la password di root
   passwd root
   # (inserisci la nuova password due volte)

   # 4. OBBLIGATORIO: forza il relabeling SELinux al prossimo boot!
   touch /.autorelabel

   # 5. Esci da chroot e dalla shell initramfs (il sistema si riavvierà)
   exit
   exit
   ```

> [!CAUTION]
> **Perché `touch /.autorelabel` è ASSOLUTAMENTE OBBLIGATORIO?**
> Nell'ambiente `rd.break` la policy SELinux non è caricata. Quando `passwd` aggiorna `/etc/shadow`, crea un nuovo file temporaneo e lo rinomina in `/etc/shadow` **senza contesto SELinux** (oppure con contesto `unlabeled_t`). Al riavvio successivo, con SELinux in `Enforcing`, `systemd`/`login`/`sshd` **non potranno leggere `/etc/shadow`** e nessun utente (neanche `root`) riuscirà più ad accedere! Il file `/.autorelabel` istruisce systemd a rieseguire `restorecon` su tutto il filesystem al boot e poi cancellarsi automaticamente.

### Metodo B: `init=/bin/sh` (Alternativa su RHEL 9)
In alcune build di RHEL 9 con console particolari, `init=/bin/sh` è ancora più diretto:
1. Alla riga `linux` di GRUB2 aggiungi `init=/bin/sh` (e opzionalmente rimuovi `ro` sostituendolo con `rw`, oppure rimonta dopo) e premi `Ctrl+x`.
2. Alla shell `sh-5.1#`:
   ```bash
   mount -o remount,rw /
   passwd root
   # In alternativa a /.autorelabel, puoi caricare la policy e fare restorecon mirato:
   # /usr/sbin/load_policy -i
   # restorecon -v /etc/shadow
   # Ma touch /.autorelabel resta il metodo più sicuro e garantito!
   touch /.autorelabel
   exec /sbin/init
   ```
   *(Nota: con `init=/bin/sh`, `reboot` non funziona perché systemd non è PID 1; usa `exec /sbin/init` oppure `/sbin/reboot -f` dopo `sync`).*

---

## 3. Gestione di `systemd`: Unit, Servizi e Target

`systemd` gestisce tutte le risorse di sistema tramite **Unit** (`.service`, `.socket`, `.target`, `.mount`, `.timer`, `.path`).

### 3.1 Gerarchia di Precedenza dei File Unit
| Percorso | Ruolo | Priorità |
| :--- | :--- | :---: |
| `/etc/systemd/system/` | Unit create/modificate dall'amministratore (e drop-in `.d/`) | **1 (Massima)** |
| `/run/systemd/system/` | Unit generate dinamicamente a runtime (perse al reboot) | 2 |
| `/usr/lib/systemd/system/` | Unit fornite dai pacchetti RPM (MAI modificare direttamente!) | 3 (Minima) |

### 3.2 Comandi `systemctl` Essenziali
```bash
# Stato, avvio, arresto, riavvio, ricaricamento configurazione senza downtime
systemctl status httpd.service
systemctl start httpd
systemctl stop httpd
systemctl restart httpd
systemctl reload httpd

# Abilitazione persistente al boot + avvio immediato in un solo comando (--now!)
systemctl enable --now httpd
systemctl disable --now postfix

# Mascheramento: impedisce l'avvio anche manuale o come dipendenza (symlink a /dev/null)
systemctl mask iptables.service
systemctl unmask iptables.service

# Verifica rapida per script e check post-reboot
systemctl is-active httpd
systemctl is-enabled httpd
systemctl --failed

# Modifica sicura di una unit tramite drop-in override (/etc/systemd/system/<unit>.d/override.conf)
systemctl edit httpd.service
systemctl daemon-reload
```

### 3.3 Systemd Targets (ex Runlevel)
| Target Systemd | Vecchio Runlevel | Descrizione |
| :--- | :---: | :--- |
| `poweroff.target` | 0 | Spegnimento del sistema |
| `rescue.target` | 1 | Modalità single-user con filesystem montati e servizi base |
| `multi-user.target` | 3 | Multi-utente, rete attiva, solo CLI (standard server RHEL 9) |
| `graphical.target` | 5 | Multi-utente con interfaccia grafica (GDM/GNOME) |
| `reboot.target` | 6 | Riavvio del sistema |
| `emergency.target` | — | Shell minimale di emergenza (`/` in read-only, nessun servizio) |

```bash
# Controlla il target di default corrente
systemctl get-default

# Imposta il target di default persistente (crea symlink /etc/systemd/system/default.target)
systemctl set-default multi-user.target

# Passa immediatamente a un altro target senza riavviare
systemctl isolate rescue.target
```

---

## 4. Logging Persistente con `systemd-journald`

Per impostazione predefinita, se la directory `/var/log/journal` esiste (in RHEL 9 `Storage=auto` è il default), `journald` salva i log in modo persistente; se invece la directory non esiste o `Storage=volatile`, i log vengono tenuti in `/run/log/journal` (tmpfs in RAM) e **persi al reboot**.

### Configurare `journald` Persistente (Task Frequente EX200)
1. Modifica `/etc/systemd/journald.conf` (o meglio crea un drop-in `/etc/systemd/journald.conf.d/persistent.conf`):
   ```ini
   [Journal]
   Storage=persistent
   SystemMaxUse=500M
   ```
2. Crea la directory (se assente) e riavvia `systemd-journald`:
   ```bash
   mkdir -p /var/log/journal
   systemd-tmpfiles --create --prefix /var/log/journal
   systemctl restart systemd-journald
   ```
3. Verifica dopo un reboot:
   ```bash
   journalctl --list-boots
   ```
   Se compaiono almeno due righe (`-1` e `0`), i log sono persistenti!

### Interrogare `journalctl`
```bash
# Log di una specifica unit dall'ultimo boot (-b), in tempo reale (-f)
journalctl -u sshd.service -b -f

# Filtra per priorità (emerg, alert, crit, err, warning, notice, info, debug)
journalctl -p err..emerg --since "2026-01-01 09:00:00" --until "1 hour ago"

# Filtra per PID o UID o eseguibile
journalctl _PID=1234
journalctl _UID=1000
```

---

## 5. Gestione Processi, Segnali, Priorità (`nice`/`renice`) e `tuned`

### 5.1 Ispezione e Segnali
```bash
# Vista completa processi con albero (-f / axf) o ordinata per CPU/MEM
ps aux --sort=-%cpu | head -n 10
ps -eo pid,ppid,user,ni,pri,%cpu,%mem,comm --sort=-%mem

# Trova PID per nome o utente
pgrep -u apache -l httpd

# Invia segnali (kill -l lista tutti i segnali)
kill -15 <PID>      # SIGTERM (default): chiusura pulita
kill -9 <PID>       # SIGKILL: terminazione forzata immediata dal kernel
kill -1 <PID>       # SIGHUP: ricarica configurazione
pkill -u harry      # Termina tutti i processi dell'utente harry
```

### 5.2 Priorità di Scheduling (`nice` e `renice`)
Lo scheduler CFS (Completely Fair Scheduler) del kernel Linux assegna il tempo CPU in base al **valore di nice** compreso tra **`-20`** (massima priorità) e **`+19`** (minima priorità). Default: `0`. Solo `root` può impostare valori negativi o abbassare il nice di un processo esistente.

```bash
# Avvia un processo con priorità ridotta (+10) o elevata (-5, solo root)
nice -n 10 tar -czf /tmp/backup.tar.gz /usr
nice -n -5 /usr/local/bin/critical_job

# Modifica la priorità di un processo già in esecuzione (PID 2450)
renice -n -10 -p 2450

# Modifica la priorità di tutti i processi dell'utente natasha
renice -n 5 -u natasha
```

### 5.3 Profili di Performance con `tuned`
`tuned` è il demone RHEL 9 che ottimizza dinamicamente parametri kernel (`sysctl`), governor CPU, I/O scheduler e gestione energetica tramite profili predefiniti.

```bash
# Assicurati che tuned sia attivo e abilitato
systemctl enable --now tuned

# Verifica il profilo consigliato per questo hardware/VM
tuned-adm recommend
# Output tipico su VM KVM: virtual-guest

# Elenca tutti i profili disponibili e quello attivo
tuned-adm list
tuned-adm active

# Applica il profilo consigliato (o quello richiesto dall'esame, es. throughput-performance)
tuned-adm profile virtual-guest
```

---

## 6. Gestione Utenti, Gruppi, Password Aging e `sudo`

### 6.1 File Fondamentali
| File | Contenuto |
| :--- | :--- |
| `/etc/passwd` | `user:x:UID:GID:GECOS:home:shell` (leggibile da tutti; `x` indica password in shadow) |
| `/etc/shadow` | Hash password (SHA-512/yescrypt), data ultima modifica, parametri aging (solo `root`) |
| `/etc/group` | `groupname:x:GID:membri_supplementari` |
| `/etc/login.defs` | Valori **di default per i NUOVI utenti** (range UID/GID, `PASS_MAX_DAYS`, `PASS_MIN_DAYS`, `PASS_WARN_AGE`, `UMASK`) |
| `/etc/skel/` | File template copiati nella home di ogni nuovo utente creato con `useradd -m` |

### 6.2 Creazione e Modifica Utenti/Gruppi
```bash
# Crea gruppo con GID specifico
groupadd -g 3000 sysmgrs

# Crea utente con UID specifico (-u), gruppo supplementare (-G), commento (-c), shell non interattiva (-s)
useradd -u 3533 -G sysmgrs -c "Service Account" -s /sbin/nologin sarah

# ATTENZIONE: per AGGIUNGERE un gruppo supplementare a un utente esistente usa SEMPRE -aG!
# Senza -a, usermod -G SOVRASCRIVE e rimuove tutti gli altri gruppi supplementari!
usermod -aG wheel,sysmgrs natasha

# Imposta password in modo non interattivo
echo "RedHat123!" | passwd --stdin natasha

# Blocca (-L) e sblocca (-U) un account (aggiunge/rimuove '!' in /etc/shadow)
usermod -L harry
usermod -U harry

# Elimina utente e la sua home directory (-r)
userdel -r tempuser
```

### 6.3 Password Aging (`chage` e `/etc/login.defs`)
- **Per i nuovi utenti futuri**: modifica `/etc/login.defs`:
  ```text
  PASS_MAX_DAYS   90
  PASS_MIN_DAYS   1
  PASS_WARN_AGE   7
  ```
- **Per gli utenti già esistenti**: `login.defs` NON è retroattivo! Usa `chage`:
  ```bash
  # Visualizza policy corrente dell'utente
  chage -l natasha

  # Imposta scadenza password ogni 90 giorni (-M), avviso 7 giorni prima (-W),
  # inattività post-scadenza 10 giorni (-I), scadenza account il 2027-12-31 (-E)
  chage -M 90 -W 7 -I 10 -E 2027-12-31 natasha

  # Forza il cambio password al prossimo login
  chage -d 0 natasha
  ```

### 6.4 Privilegi `sudo` (`/etc/sudoers.d/`)
Non modificare mai direttamente `/etc/sudoers`: crea sempre un file drop-in in `/etc/sudoers.d/` e validalo con `visudo`!

```bash
# Crea regola: il gruppo sysmgrs può eseguire qualsiasi comando come root senza password
visudo -f /etc/sudoers.d/sysmgrs
```
Contenuto di `/etc/sudoers.d/sysmgrs`:
```text
%sysmgrs ALL=(ALL) NOPASSWD: ALL
```
Verifica sintassi di tutti i file sudoers:
```bash
visudo -c
```

---

## 7. Scheduling dei Task: `at`, `cron` e Systemd Timers

### 7.1 `at` (Esecuzione Singola Pianificata)
Richiede il pacchetto `at` e il demone `atd` attivo (`systemctl enable --now atd`):
```bash
echo "/usr/local/bin/backup.sh" | at now + 2 hours
at 14:30 tomorrow <<< "logger 'Manutenzione avviata'"
atq          # Lista job in coda
atrm 3       # Rimuove job #3
```

### 7.2 `cron` (Esecuzione Ricorrente)
Richiede `crond` attivo (`systemctl enable --now crond`).

Sintassi dei 5 campi temporali:
```text
┌───────────── minuto (0 - 59)
│ ┌───────────── ora (0 - 23)
│ │ ┌───────────── giorno del mese (1 - 31)
│ │ │ ┌───────────── mese (1 - 12 o jan-dec)
│ │ │ │ ┌───────────── giorno della settimana (0 - 7, 0 e 7 = domenica, sun-sat)
│ │ │ │ │
* * * * *  [utente (solo in /etc/cron.d/)]  comando
```

- **Crontab utente** (salvati in `/var/spool/cron/<user>`):
  ```bash
  # Modifica il crontab dell'utente natasha (come root)
  crontab -u natasha -e
  # Esempio: esegui ogni giorno alle 14:23
  23 14 * * * /usr/bin/logger "EX200 in progress"

  # Verifica
  crontab -u natasha -l
  ```
- **Cron di sistema** (`/etc/cron.d/miojob`): include il **6° campo username**!
  ```text
  # /etc/cron.d/healthcheck — esegui ogni 5 minuti dal lunedì al venerdì come root
  */5 * * * 1-5 root /usr/local/bin/check.sh
  ```
- **Controllo accessi**: `/etc/cron.allow` (se esiste, solo gli utenti elencati possono usare `cron`) e `/etc/cron.deny`.

### 7.3 Systemd Timers (Alternativa Moderna a `cron`)
Un systemd timer richiede **due unit** con lo stesso nome base in `/etc/systemd/system/`:
1. `backup.service` (`Type=oneshot`)
2. `backup.timer` (definisce la pianificazione `OnCalendar=` o `OnUnitActiveSec=`)

```ini
# /etc/systemd/system/backup.service
[Unit]
Description=Backup giornaliero configurazioni

[Service]
Type=oneshot
ExecStart=/usr/bin/tar -czf /var/backups/etc.tar.gz /etc
```

```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Esegue backup.service ogni giorno alle 02:30

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
```

Attivazione e verifica (si abilita il **`.timer`**, NON il `.service`!):
```bash
systemctl daemon-reload
systemctl enable --now backup.timer
systemctl list-timers --all
# Verifica la sintassi di un'espressione OnCalendar
systemd-analyze calendar "Mon..Fri *-*-* 08:00:00"
```

---

## 8. Trappole d'Esame EX200

1. **Dimenticare `touch /.autorelabel` durante il reset di `root`**: il sistema si riavvia, ma SELinux blocca il login di `root` e di tutti gli utenti. Se ti succede, rientra in `rd.break`, rimonta `/sysroot` in `rw`, `touch /sysroot/.autorelabel` e riavvia.
2. **Dimenticare `-a` in `usermod -aG`**: `usermod -G wheel natasha` rimuove `natasha` da tutti gli altri gruppi configurati nei task precedenti!
3. **Confondere `/etc/login.defs` con `chage`**: `login.defs` vale solo per i **nuovi** utenti creati *dopo* la modifica; per utenti esistenti serve sempre `chage`.
4. **Dimenticare il campo utente in `/etc/cron.d/`** o metterlo in `crontab -e`: in `crontab -e` NON va messo lo username; in `/etc/cron.d/*` e `/etc/crontab` è obbligatorio.
5. **Usare `PATH` incompleto in `cron`**: `cron` ha un `$PATH` minimale (`/usr/bin:/bin`). Usa sempre percorsi assoluti (es. `/usr/bin/logger`, `/usr/sbin/logrotate`).
6. **Abilitare `.service` invece di `.timer`**: per i systemd timers si esegue `systemctl enable --now nome.timer`.
7. **Dimenticare `systemctl enable` oltre a `start`**: un servizio avviato solo con `start` sarà spento dopo il reboot di grading. Usa sempre `systemctl enable --now`.
