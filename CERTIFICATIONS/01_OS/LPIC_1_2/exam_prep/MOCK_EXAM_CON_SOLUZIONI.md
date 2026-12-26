# Mock Exam LPIC-1 (101/102) & LPIC-2 (201/202) con Soluzioni Dettagliate

Questa simulazione contiene **23 domande a scenario realistiche** modellate sul formato ufficiale degli esami LPI: domande a **scelta multipla** (singola/multipla), **PBQ/Troubleshooting di produzione** e domande **Fill-in-the-Blank** (dove occorre scrivere il comando, il flag o il percorso esatto senza consultare manpage).

- **Tempo consigliato**: 40 minuti
- **Soglia di superamento consigliata**: almeno 19/23 risposte corrette (~82%)

---

### Domanda 1 — LPIC-1 (101-500) · Gestione Pacchetti e Librerie
Su un server Debian stai investigando un binario sospetto `/usr/bin/foo` e vuoi sapere **a quale pacchetto `.deb` installato appartiene quel file**, senza dover scaricare nulla dalla rete. Quale comando devi eseguire?

- A) `dpkg -L /usr/bin/foo`
- B) `dpkg -S /usr/bin/foo`
- C) `apt-cache show /usr/bin/foo`
- D) `dpkg -s /usr/bin/foo`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B (`dpkg -S /usr/bin/foo`)**

- **`dpkg -S` (`--search`)** cerca il file nel database locale di `dpkg` e restituisce il nome del pacchetto proprietario (l'equivalente su sistemi RPM è `rpm -qf /usr/bin/foo`).
- **A) Errata**: `dpkg -L <pacchetto>` fa l'operazione inversa: elenca tutti i file installati da un *pacchetto* già noto.
- **C) Errata**: `apt-cache show` accetta nomi di pacchetti, non percorsi di file.
- **D) Errata**: `dpkg -s <pacchetto>` mostra i metadati (stato, versione, dipendenze) di un pacchetto installato.

</details>

---

### Domanda 2 — LPIC-1 (101-500) · Permessi, Bit Speciali e Redirezioni
Un amministratore esegue il comando `chmod 2770 /srv/team` e imposta il gruppo proprietario a `sviluppo`. Qual è l'effetto esatto del bit `2` nella cifra ottale iniziale su questa directory?

- A) Solo il proprietario di un file o `root` potrà cancellare i file dentro `/srv/team`.
- B) Tutti gli script eseguiti dentro `/srv/team` gireranno con l'EUID di `root`.
- C) Tutti i nuovi file e le nuove sottodirectory creati dentro `/srv/team` erediteranno automaticamente il gruppo `sviluppo` anziché il gruppo primario dell'utente creatore.
- D) Viene applicata automaticamente una `umask` di `0027` a tutti gli utenti del gruppo `sviluppo`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: C**

- La prima cifra ottale `2` (`2000`) rappresenta il bit **SGID (Set Group ID)**. Applicato a una **directory** (`drwxrws---`), fa sì che i nuovi file e sottodirectory creati al suo interno ereditino il **gruppo proprietario della directory** (e le sottodirectory ereditano anche il bit SGID).
- **A) Errata**: descrive lo **Sticky Bit** (`1000`, es. `1777` su `/tmp`).
- **B) Errata**: descrive il bit **SUID** (`4000`), che peraltro su Linux è ignorato sulle directory e sugli script interpretati.
- **D) Errata**: i bit speciali non modificano la `umask` di sessione degli utenti.

</details>

---

### Domanda 3 — LPIC-1 (102-500) · Utenti, Gruppi e Cron *(Fill-in-the-Blank)*
Vuoi consentire l'uso di `crontab` **esclusivamente** agli utenti elencati in un file di controllo di sistema, ignorando completamente un eventuale file di negazione presente. Scrivi il **percorso assoluto esatto** di questo file.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: `/etc/cron.allow`**

- Quando **`/etc/cron.allow`** esiste, **solo** gli utenti elencati al suo interno (oltre a `root`) possono utilizzare il comando `crontab`, e `/etc/cron.deny` viene completamente ignorato.
- Se `/etc/cron.allow` non esiste, `cron` controlla `/etc/cron.deny` e consente l'accesso a tutti gli utenti non presenti in quel file.

</details>

---

### Domanda 4 — LPIC-1 (102-500) · SQL e Bash Scripting
In un database relazionale hai la tabella `log_accessi(id, utente, esito)`. Vuoi elencare solo gli utenti che hanno effettuato **più di 10 accessi falliti** (`esito = 'FAIL'`), ordinati dal maggior numero di fallimenti al minore. Quale query SQL è corretta?

- A) `SELECT utente, COUNT(*) AS tot FROM log_accessi WHERE esito = 'FAIL' AND COUNT(*) > 10 GROUP BY utente ORDER BY tot DESC;`
- B) `SELECT utente, COUNT(*) AS tot FROM log_accessi WHERE esito = 'FAIL' GROUP BY utente HAVING COUNT(*) > 10 ORDER BY tot DESC;`
- C) `SELECT utente, COUNT(*) AS tot FROM log_accessi HAVING esito = 'FAIL' GROUP BY utente WHERE tot > 10 ORDER BY tot DESC;`
- D) `SELECT DISTINCT utente, SUM(*) FROM log_accessi WHERE esito = 'FAIL' GROUP BY utente ORDER BY 2 ASC;`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- In SQL standard, `WHERE` filtra le singole righe **prima** del raggruppamento (`esito = 'FAIL'`), mentre **`HAVING`** filtra i **gruppi aggregati** (`COUNT(*) > 10`) dopo `GROUP BY`.
- **A) Errata**: non è consentito usare funzioni di aggregazione (`COUNT(*)`) nella clausola `WHERE`.
- **C) Errata**: ordine delle clausole sintatticamente invalido (`WHERE` deve precedere `GROUP BY`, `HAVING` deve seguirlo).
- **D) Errata**: `SUM(*)` non è valido in SQL (si usa `COUNT(*)`), e `ASC` ordina in modo crescente anziché decrescente.

</details>

---

### Domanda 5 — LPIC-1 (102-500) · Sicurezza Host e SSH
Un utente ha copiato la propria chiave pubblica Ed25519 in `~/.ssh/authorized_keys` su un server Linux con `StrictModes yes` (default di OpenSSH), ma il server continua a chiedere la password. Analizzando `ls -la ~ ~/.ssh`, noti che `~/.ssh` ha permessi `drwxr-xr-x` (`755`) e `~/.ssh/authorized_keys` ha permessi `-rw-rw-r--` (`664`). Qual è la causa?

- A) OpenSSH non supporta chiavi Ed25519 in `authorized_keys`.
- B) Il file `authorized_keys` è scrivibile dal gruppo (`664`): con `StrictModes yes`, `sshd` richiede che `~/.ssh` sia `700` e `authorized_keys` sia `600` (non scrivibili da gruppo/altri).
- C) Bisogna eseguire `newaliases` dopo aver aggiunto una chiave SSH.
- D) Il file deve chiamarsi `~/.ssh/known_hosts`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- Con `StrictModes yes` in `/etc/ssh/sshd_config`, `sshd` rifiuta l'autenticazione a chiave pubblica se la home, `~/.ssh` o `~/.ssh/authorized_keys` sono scrivibili da altri utenti o dal gruppo. I permessi corretti sono `chmod 700 ~/.ssh` e `chmod 600 ~/.ssh/authorized_keys`.
- **A) Errata**: Ed25519 è lo standard raccomandato da OpenSSH.
- **C) Errata**: `newaliases` riguarda gli alias email (`/etc/aliases`).
- **D) Errata**: `known_hosts` è usato dal **client** SSH per memorizzare le chiavi host dei server remoti.

</details>

---

### Domanda 6 — LPIC-2 (201-450) · Capacity Planning
Esegui `vmstat 2 5` su un server database lento e osservi (dalla seconda riga in poi) che le colonne `si` e `so` oscillano costantemente tra `1800` e `4200`, mentre `wa` è al `45%` e `r` è `2`. Quale diagnosi è più accurata?

- A) La CPU è completamente satura da processi in user-space.
- B) Il sistema sta soffrendo di **memory thrashing** (esaurimento RAM con swapping intenso), che a sua volta sta generando elevata attesa I/O disco (`wa`).
- C) La prima riga di `vmstat` mostra un picco anomalo di rete.
- D) Il disco NVMe è guasto e sta perdendo pacchetti TCP.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- In `vmstat`, `si` (*swap-in*) e `so` (*swap-out*) misurano i KB/s letti e scritti sull'area di swap. Valori costantemente elevati indicano grave pressione di memoria (*thrashing*), che provoca saturazione del sottosistema disco (`wa` = CPU I/O wait al 45%).
- **A) Errata**: `r = 2` non indica saturazione CPU in user-space (`us`).
- **C) e D) Errate**: `vmstat` non mostra statistiche di rete TCP, e abbiamo esplicitamente osservato dalla seconda riga in poi (la prima è la media dal boot).

</details>

---

### Domanda 7 — LPIC-2 (201-450) · Compilazione del Kernel Linux *(Fill-in-the-Blank)*
Stai ricompilando un kernel Linux in `/usr/src/linux` e vuoi rimuovere tutti i file oggetto `.o` e i binari della compilazione precedente **conservando il tuo file `.config` personalizzato**. Quale comando `make` devi eseguire?

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: `make clean`**

- **`make clean`** elimina i file compilati (`.o`, `.ko`, binari intermedi) ma **preserva `.config`** e i file necessari per compilare moduli esterni.
- **`make mrproper`** e **`make distclean`** invece **eliminano anche `.config`** (trappola classica LPIC-2!).

</details>

---

### Domanda 8 — LPIC-2 (201-450) · Regole `udev`
Devi scrivere una regola `udev` in `/etc/udev/rules.d/99-usb-storage.rules` affinché una chiavetta USB con Vendor ID `0781` e Product ID `5581` crei il symlink `/dev/archivio_usb`. Quale sintassi è corretta?

- A) `ACTION="add", SUBSYSTEM="block", ATTR{idVendor}="0781", SYMLINK=="archivio_usb"`
- B) `ACTION=="add", SUBSYSTEM=="block", ATTRS{idVendor}=="0781", ATTRS{idProduct}=="5581", SYMLINK+="archivio_usb"`
- C) `ACTION=="add", SUBSYSTEM=="block", ATTR{idVendor}=="0781", ATTR{idProduct}=="5581", NAME+="archivio_usb"`
- D) `EVENT=="add", BUS=="usb", VENDOR=="0781", SYMLINK="archivio_usb"`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- Nelle regole `udev`, **`==`** è l'operatore di confronto (match) e **`+=`** aggiunge un elemento alla lista dei symlink senza sovrascrivere quelli di sistema.
- Poiché `idVendor` e `idProduct` appartengono al dispositivo USB **genitore** rispetto al dispositivo a blocchi (`SUBSYSTEM=="block"`), è obbligatorio usare **`ATTRS{...}`** (che risale l'albero `/sys`) invece di `ATTR{...}`.
- **A) Errata**: operatori invertiti (`=` per match e `==` per azione).
- **C) Errata**: `ATTR{}` non trova attributi del dispositivo padre e `NAME+=` non è usato per symlink su device a blocchi moderni.
- **D) Errata**: chiavi `EVENT`, `BUS`, `VENDOR` inesistenti/obsolete.

</details>

---

### Domanda 9 — LPIC-2 (201-450) · LVM e Filesystem XFS
Hai esteso un Logical Volume formattato in **XFS** e montato su `/srv/database` tramite `lvextend -L +20G /dev/vg_data/lv_db` (senza il flag `-r`). Quale comando devi eseguire ora per rendere immediatamente disponibili i 20 GiB aggiuntivi al filesystem XFS montato?

- A) `resize2fs /dev/vg_data/lv_db`
- B) `xfs_growfs /srv/database`
- C) `xfs_repair -e /dev/vg_data/lv_db`
- D) `umount /srv/database && xfs_shrink /dev/vg_data/lv_db`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B (`xfs_growfs /srv/database`)**

- XFS supporta l'espansione **online** tramite **`xfs_growfs`**, che accetta come argomento il **mountpoint** (`/srv/database`), non il device a blocchi.
- **A) Errata**: `resize2fs` è esclusivamente per filesystem ext2/ext3/ext4.
- **C) Errata**: `xfs_repair` ripara filesystem XFS smontati, non li ridimensiona.
- **D) Errata**: `xfs_shrink` non esiste; XFS non supporta la riduzione di dimensione.

</details>

---

### Domanda 10 — LPIC-2 (201-450) · RAID Software `mdadm`
Un array RAID 5 `/dev/md0` ha subito il guasto del disco `/dev/sdc1`. Dopo aver sostituito fisicamente il disco con uno nuovo (`/dev/sdf1`), quale sequenza di comandi `mdadm` è corretta per rimuovere il disco guasto e ricostruire l'array?

- A) `mdadm --manage /dev/md0 --fail /dev/sdc1 --remove /dev/sdc1 && mdadm --manage /dev/md0 --add /dev/sdf1`
- B) `mdadm --create /dev/md0 --level=5 --add /dev/sdf1`
- C) `mdadm --stop /dev/md0 && mkfs.ext4 /dev/sdf1`
- D) `pvremove /dev/sdc1 && vgextend /dev/md0 /dev/sdf1`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: A**

- In `mdadm`, per sostituire un disco si marca come guasto (`--fail`, se non lo è già), lo si rimuove (`--remove`) e si aggiunge il nuovo disco (`--add`), avviando automaticamente il *rebuild* monitorabile in `/proc/mdstat`.
- **B) Errata**: `--create` ricreerebbe un nuovo array distruggendo i dati esistenti!
- **C) Errata**: fermare l'array e formattare il singolo disco non ricostruisce il RAID.
- **D) Errata**: comandi LVM, non RAID `mdadm`.

</details>

---

### Domanda 11 — LPIC-2 (202-450) · DNS BIND 9
Hai aggiunto un nuovo record `A` nel file di zona `/etc/bind/zones/db.esempio.lab` sul server DNS **Master** e hai eseguito `rndc reload`. Il Master risolve correttamente il nuovo host, ma il server DNS **Slave** continua a restituire `NXDOMAIN` anche dopo aver forzato un reload. Qual è la causa più probabile?

- A) Non hai aggiunto un record `CNAME` sullo slave.
- B) Hai dimenticato di **incrementare il numero di Serial** nel record **SOA** della zona sul Master.
- C) La porta UDP 53 è bloccata per i trasferimenti di zona AXFR.
- D) Hai dimenticato di eseguire `newaliases` sul Master.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- I server DNS Slave decidono se scaricare una nuova versione della zona dal Master confrontando il campo **Serial** del record **SOA**. Se il Serial non è aumentato, lo Slave considera la propria copia già aggiornata.
- **C) Errata**: i trasferimenti di zona AXFR/IXFR avvengono su **TCP 53** (non UDP 53).
- **A) e D) Errate**: completamente non pertinenti.

</details>

---

### Domanda 12 — LPIC-2 (202-450) · File Sharing NFS e Samba
Un amministratore inserisce questa riga in `/etc/exports`:
```text
/srv/condivisa 192.168.10.0/24 (rw,sync,no_subtree_check)
```
Nota lo **spazio** tra `192.168.10.0/24` e `(rw,sync,no_subtree_check)`. Qual è la conseguenza di sicurezza dopo `exportfs -ra`?

- A) `exportfs` rifiuta la riga con errore di sintassi e non esporta nulla.
- B) `/srv/condivisa` viene esportata in **sola lettura (`ro`)** a `192.168.10.0/24` e in **lettura/scrittura (`rw`) a qualsiasi host (`*`)**!
- C) Viene attivato automaticamente `no_root_squash` solo per la LAN.
- D) La condivisione viene esportata solo tramite Samba.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- Questa è una delle **trappole più celebri dell'esame LPIC-2**: in `/etc/exports`, lo spazio separa diversi client! Quindi `192.168.10.0/24` senza opzioni prende i default (`ro`), mentre `(rw,sync,no_subtree_check)` senza host davanti viene interpretato come wildcard **`*`** (tutto il mondo in `rw`).

</details>

---

### Domanda 13 — LPIC-2 (202-450) · Stack PAM
Considera il seguente estratto dello stack `auth` in `/etc/pam.d/servizio`:
```text
auth   required     pam_faillock.so preauth deny=5
auth   sufficient   pam_unix.so
auth   required     pam_deny.so
```
Se `pam_faillock.so` **fallisce** (utente già bloccato dopo 5 tentativi errati), ma l'utente inserisce comunque la password corretta e `pam_unix.so` **riesce**, qual è l'esito finale dell'autenticazione?

- A) Successo immediato, perché `pam_unix.so` è `sufficient`.
- B) **Fallimento**, perché un modulo `required` precedente è fallito: `pam_unix.so` viene comunque eseguito, ma il suo successo come `sufficient` non può sovrascrivere il fallimento precedente; lo stack prosegue fino a `pam_deny.so` e fallisce.
- C) Lo stack si interrompe subito alla riga 1 senza eseguire `pam_unix.so`.
- D) L'account viene sbloccato automaticamente.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- Un modulo **`required`** che fallisce segna lo stack come fallito ma **non interrompe** l'esecuzione (a differenza di `requisite`).
- Un modulo **`sufficient`** che riesce termina immediatamente con successo **SOLO SE nessun modulo `required` precedente è fallito**. Poiché la riga 1 è fallita, l'esito finale è garantito **Fallimento**.

</details>

---

### Domanda 14 — LPIC-2 (202-450) · Postfix E-Mail *(Fill-in-the-Blank)*
Hai appena modificato il file `/etc/postfix/virtual` per aggiungere un nuovo dominio virtuale su Postfix. Quale comando devi eseguire (senza argomenti opzionali) per compilare la tabella hash `/etc/postfix/virtual.db` leggibile da Postfix? *(Scrivi solo il nome del comando)*

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: `postmap`** (comando completo: `postmap /etc/postfix/virtual`)

- Postfix utilizza database indicizzati (`.db` / `.lmdb`) per le tabelle di lookup (`virtual`, `transport`, `access`, `sasl_passwd`). Ogni modifica testuale richiede **`postmap <file>`**.
- Per `/etc/aliases` si usa invece `newaliases` (o `postalias /etc/aliases`).

</details>

---

### Domanda 15 — LPIC-2 (202-450) · Router Linux e `iptables`
Stai configurando un server Linux come router/gateway NAT per la rete locale `192.168.10.0/24` verso Internet sull'interfaccia WAN `eth0` (con IP dinamico). Oltre ad abilitare `net.ipv4.ip_forward=1`, quale regola `iptables` abilita correttamente il Source NAT (Masquerading)?

- A) `iptables -A FORWARD -s 192.168.10.0/24 -o eth0 -j MASQUERADE`
- B) `iptables -t nat -A PREROUTING -s 192.168.10.0/24 -i eth0 -j MASQUERADE`
- C) `iptables -t nat -A POSTROUTING -s 192.168.10.0/24 -o eth0 -j MASQUERADE`
- D) `iptables -t filter -A OUTPUT -s 192.168.10.0/24 -o eth0 -j SNAT`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: C**

- Il target **`MASQUERADE`** (Source NAT per interfacce con IP dinamico) opera **esclusivamente** nella tabella **`-t nat`**, nella catena **`POSTROUTING`**, specificando l'interfaccia di uscita **`-o eth0`**.
- **A) e D) Errate**: `MASQUERADE` e `SNAT` non sono target validi nella tabella `filter`.
- **B) Errata**: `PREROUTING` si usa per il **DNAT** (port forwarding in ingresso), non per il `MASQUERADE` in uscita.

</details>

---

### Domanda 16 — LPIC-1 (101-500) · Troubleshooting Filesystem (PBQ)
Un'applicazione web su un server Linux fallisce la scrittura di nuovi file di sessione con l'errore `No space left on device`. Eseguendo `df -h /var` vedi che il filesystem ext4 ha ancora **42% di spazio libero (18 GiB)**. Quale coppia di controlli diagnostici ti permette di identificare le due cause più probabili (esaurimento inode oppure file eliminati ma ancora aperti da processi)?

- A) `du -sh /var` e `tune2fs -l /dev/sda2`
- B) `df -i /var` e `lsof +L1`
- C) `fsck -f /var` e `free -h`
- D) `blkid /var` e `vmstat 1 5`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B (`df -i /var` e `lsof +L1`)**

- **`df -i`** controlla la percentuale di **inode** utilizzati (`IUse%`): su ext4 il numero di inode è fisso alla creazione del filesystem (`mkfs.ext4`), quindi milioni di file minuscoli possono esaurire il 100% degli inode lasciando decine di GB liberi.
- **`lsof +L1`** elenca tutti i file aperti il cui link count è inferiore a 1 (ossia file cancellati con `rm` ma ancora tenuti aperti da un demone: i blocchi su disco vengono liberati solo alla chiusura del file descriptor o al riavvio del processo).
- **A) Errata**: `du -sh` somma i file visibili nella gerarchia (non mostra file eliminati aperti né l'esaurimento inode).
- **C) Errata**: eseguire `fsck -f` su un filesystem montato in `rw` è estremamente pericoloso e non diagnostica il problema.
- **D) Errata**: `blkid` mostra UUID/FSTYPE e `vmstat` mostra CPU/RAM/swap.

</details>

---

### Domanda 17 — LPIC-1 (102-500) · Redirezioni Bash e Pipeline
Un amministratore esegue lo script `/usr/local/bin/audit.sh` che scrive l'output normale su `stdout` (FD 1) e gli errori su `stderr` (FD 2) lanciando il comando:
```bash
/usr/local/bin/audit.sh 2>&1 > /tmp/audit.log
```
Dove finiscono esattamente `stdout` e `stderr`?

- A) Sia `stdout` che `stderr` vengono scritti dentro `/tmp/audit.log`.
- B) `stdout` viene scritto in `/tmp/audit.log`, mentre `stderr` viene comunque stampato sul **terminale** (dove puntava `stdout` prima della seconda redirezione).
- C) `stderr` viene scritto in `/tmp/audit.log`, mentre `stdout` viene scartato in `/dev/null`.
- D) Il comando fallisce con errore di sintassi Bash.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- Bash valuta le redirezioni **da sinistra verso destra**:
  1. `2>&1` copia il descrittore `1` (che in questo momento punta ancora al **terminale**) sul descrittore `2`.
  2. `> /tmp/audit.log` sposta **solo** il descrittore `1` sul file `/tmp/audit.log`; il descrittore `2` continua a puntare al terminale!
- Per scrivere entrambi i flussi nel file occorre invertire l'ordine: `/usr/local/bin/audit.sh > /tmp/audit.log 2>&1` (oppure `&> /tmp/audit.log`).
- **A), C), D) Errate**: trappole classiche dell'esame LPIC-1 101/102.

</details>

---

### Domanda 18 — LPIC-2 (201-450) · System Recovery in `chroot` (PBQ)
Dopo un aggiornamento del kernel interrotto bruscamente, un server Debian non riesce più ad avviarsi e va in `Kernel panic - not syncing: VFS: Unable to mount root fs` perché l'immagine `initramfs` è corrotta. Avvii il server da una Live ISO, identifichi `/` su `/dev/vg0/lv_root` e `/boot` su `/dev/sda1`. Quale sequenza di comandi è corretta per entrare nell'ambiente del sistema installato e rigenerare `initramfs` e GRUB?

- A) `mount /dev/vg0/lv_root /mnt && chroot /mnt update-grub`
- B) `mount /dev/vg0/lv_root /mnt && mount /dev/sda1 /mnt/boot && mount --bind /dev /mnt/dev && mount --bind /proc /mnt/proc && mount --bind /sys /mnt/sys && chroot /mnt /bin/bash` e poi `update-initramfs -u -k all && update-grub`
- C) `mkinitramfs -o /dev/sda1/initrd.img && reboot`
- D) `grub-install /dev/vg0/lv_root && systemctl isolate rescue.target`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- Per rigenerare correttamente `initramfs` e GRUB da una Live ISO tramite **`chroot`**, è obbligatorio montare `/` su `/mnt`, la partizione `/boot` su `/mnt/boot` (e `/boot/efi` se UEFI) e collegare con **`mount --bind`** i tre pseudo-filesystem runtime **`/dev`**, **`/proc`** e **`/sys`** affinché `update-initramfs` e `grub-mkconfig` possano rilevare dischi, LVM e moduli.
- **A) Errata**: senza `/boot` montato e senza bind-mount di `/dev`, `/proc`, `/sys`, i tool di boot falliscono o scrivono nel posto sbagliato.
- **C) Errata**: `/dev/sda1` è un device a blocchi, non una directory montata.
- **D) Errata**: `grub-install` si esegue sul disco (`/dev/sda`), non su un Logical Volume, e `systemctl isolate` riguarda la Live ISO, non il sistema danneggiato.

</details>

---

### Domanda 19 — LPIC-2 (201-450) · Automount `autofs` *(Fill-in-the-Blank)*
Vuoi configurare `autofs` in modo che l'accesso a qualsiasi sottodirectory `/home/<utente>` monti automaticamente la rispettiva share NFS `192.168.10.20:/exports/home/<utente>` usando un'unica riga wildcard nel file mappa `/etc/auto.home`:
```text
*   -fstype=nfs4,rw,soft   192.168.10.20:/exports/home/___
```
Quale **singolo carattere speciale** di sostituzione chiave devi inserire al posto di `___`?

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: `&`**

- Nelle mappe di `autofs`, la chiave wildcard `*` fa match su qualsiasi nome directory richiesto dall'utente, e il carattere **`&`** nella sorgente viene sostituito dinamicamente con la chiave che ha fatto match (es. accedendo a `/home/mario` monta `192.168.10.20:/exports/home/mario`).
- Il file master `/etc/auto.master` conterrà la riga `/home  /etc/auto.home  --timeout=60`.

</details>

---

### Domanda 20 — LPIC-2 (202-450) · Troubleshooting DNSSEC (PBQ)
Gli utenti della tua rete segnalano che il dominio esterno `partner.example` (firmato con DNSSEC) restituisce improvvisamente **`SERVFAIL`** dal resolver BIND 9 aziendale (`192.168.10.10`). Esegui due test dal server:
1. `dig @192.168.10.10 partner.example A` → **`status: SERVFAIL`**
2. `dig @192.168.10.10 partner.example A +cd` → **`status: NOERROR`** con l'IP corretto `203.0.113.45`.

Cosa dimostra inequivocabilmente questo test?

- A) Il firewall aziendale sta bloccando la porta TCP 53 verso `partner.example`.
- B) Il record `A` di `partner.example` è stato cancellato dal server autorevole.
- C) La risoluzione DNS funziona, ma sta fallendo la **validazione crittografica DNSSEC** (es. firma `RRSIG` scaduta, record `DS` non corrispondente nella zona padre, oppure orologio NTP del resolver fuori sincronia).
- D) Il resolver BIND ha esaurito la memoria RAM della cache.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: C**

- L'opzione **`+cd`** (*Checking Disabled*) di `dig` chiede al resolver di saltare la validazione DNSSEC. Se la query normale fallisce con `SERVFAIL` ma la query con `+cd` restituisce `NOERROR` e l'IP corretto, la catena di fiducia DNSSEC è rotta (`RRSIG` scaduta/invalida, mismatch del record `DS` nel TLD, o clock skew NTP sul resolver).
- **A) e B) Errate**: se la porta fosse bloccata o il record mancasse, anche `dig +cd` fallirebbe o restituirebbe `NXDOMAIN`.
- **D) Errata**: non ha alcuna relazione con il flag `+cd`.

</details>

---

### Domanda 21 — LPIC-2 (202-450) · OpenLDAP `cn=config` e Backup Offline
Devi eseguire un backup **offline** coerente dell'intero albero dati (**DIT**, database `1`) di un server OpenLDAP (`slapd`) in formato LDIF, e separatamente esportare la configurazione dinamica **`cn=config`** (database `0`). Quale coppia di comandi è corretta?

- A) `ldapsearch -n 1 > dati.ldif` e `ldapsearch -n 0 > config.ldif`
- B) `slapcat -n 1 -l dati.ldif` e `slapcat -n 0 -l config.ldif`
- C) `slapadd -n 1 -l dati.ldif` e `slapadd -n 0 -l config.ldif`
- D) `ldapmodify -Y EXTERNAL -H ldapi:/// -f dati.ldif`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B (`slapcat -n 1 -l dati.ldif` e `slapcat -n 0 -l config.ldif`)**

- **`slapcat`** legge direttamente i file di database di `slapd` offline e li esporta in formato LDIF: `-n 0` seleziona il database di configurazione OLC (`cn=config`), mentre `-n 1` seleziona il primo database dati (DIT).
- **A) Errata**: `ldapsearch` è un client **online** (interroga `slapd` via rete) e non accetta il flag `-n 1` per selezionare il database backend.
- **C) Errata**: `slapadd` serve per l'**importazione** (restore), non per il backup!
- **D) Errata**: `ldapmodify -Y EXTERNAL -H ldapi:///` si usa per applicare modifiche dinamiche online a `cn=config`.

</details>

---

### Domanda 22 — LPIC-2 (202-450) · Troubleshooting Code Postfix (PBQ)
Un'applicazione compromessa ha generato 500 email di spam che sono ora bloccate nella coda di Postfix. Vuoi prima **ispezionare il contenuto** (header e corpo) di un messaggio specifico con Queue ID `9A4F21C004` per identificarne l'origine, e poi **eliminare** quel singolo messaggio dalla coda. Quale coppia di comandi Postfix devi eseguire?

- A) `mailq -q 9A4F21C004` e `postmap -d 9A4F21C004`
- B) `postcat -q 9A4F21C004` e `postsuper -d 9A4F21C004`
- C) `postqueue -v 9A4F21C004` e `postqueue -f 9A4F21C004`
- D) `postconf -q 9A4F21C004` e `newaliases -d 9A4F21C004`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B (`postcat -q 9A4F21C004` e `postsuper -d 9A4F21C004`)**

- **`postcat -q <QUEUE_ID>`** stampa envelope, header e body di un messaggio presente nelle code di Postfix.
- **`postsuper -d <QUEUE_ID>`** elimina il messaggio specificato dalla coda (`postsuper -d ALL` svuota l'intera coda).
- **A) Errata**: `postmap` compila tabelle lookup hash/lmdb, non gestisce le code.
- **C) Errata**: `postqueue -f` forza il **flush** (tentativo di invio immediato), che invierebbe lo spam anziché cancellarlo!
- **D) Errata**: `postconf` gestisce i parametri di `main.cf`, `newaliases` ricostruisce `/etc/aliases.db`.

</details>

---

### Domanda 23 — LPIC-2 (202-450) · Troubleshooting Netfilter `DNAT` e Catena `FORWARD` (PBQ)
Su un router Linux (`eth0` = WAN, `eth1` = LAN `192.168.10.0/24`), hai impostato `iptables -P INPUT DROP` e `iptables -P FORWARD DROP`, abilitato `net.ipv4.ip_forward=1`, e aggiunto questa regola di Port Forwarding per esporre un server web interno (`192.168.10.30:80`) sulla porta `8080` della WAN:
```bash
iptables -t nat -A PREROUTING -i eth0 -p tcp --dport 8080 -j DNAT --to-destination 192.168.10.30:80
```
Tuttavia, le connessioni dall'esterno verso `<IP_WAN>:8080` vanno in **timeout**. Quale regola aggiuntiva manca nella tabella `filter`?

- A) `iptables -A INPUT -i eth0 -p tcp --dport 8080 -j ACCEPT`
- B) `iptables -A FORWARD -i eth0 -o eth1 -d 192.168.10.30 -p tcp --dport 80 -j ACCEPT` (oltre a `ESTABLISHED,RELATED` in `FORWARD`)
- C) `iptables -A OUTPUT -o eth1 -p tcp --dport 8080 -j ACCEPT`
- D) `iptables -t nat -A FORWARD -d 192.168.10.30 -p tcp --dport 80 -j ACCEPT`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta corretta: B**

- Nel flusso Netfilter, il **`DNAT`** viene eseguito in **`nat/PREROUTING`** **prima** della decisione di routing. Dopo il DNAT, la destinazione del pacchetto è diventata **`192.168.10.30:80`** (un host non locale), quindi il pacchetto viene instradato attraverso **`filter/FORWARD`** (NON `INPUT`!) con porta di destinazione ormai riscritta a **`80`** (NON `8080`!).
- Poiché `FORWARD` ha policy `DROP`, è indispensabile autorizzare il traffico in **`FORWARD`** verso `-d 192.168.10.30 --dport 80` (più la regola stateful `ESTABLISHED,RELATED` per il traffico di ritorno).
- **A) Errata**: il traffico destinato a `192.168.10.30` non entra mai nella catena `INPUT` del router, e dopo il DNAT la porta è `80`, non `8080`.
- **C) Errata**: `OUTPUT` riguarda solo pacchetti generati localmente dal router.
- **D) Errata**: la catena `FORWARD` non esiste nella tabella `nat`.

</details>
