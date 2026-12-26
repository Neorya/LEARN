# Mock Exam Completo — CompTIA Linux+ (XK0-005) con Soluzioni Commentate

Questa simulazione d'esame riproduce la difficoltà, lo stile scenario-based e la distribuzione per domini dell'esame reale **CompTIA Linux+ XK0-005**:
- **18 Domande a Scelta Multipla** basate su scenari reali di produzione (di cui le ultime 6 ad alta difficoltà su systemd, PAM, `vmstat`/`iostat`, ACL mask, LVM/RAID e networking container).
- **5 Performance-Based Questions (PBQ)** di natura diagnostica e operativa.

**Istruzioni**: rispondi a tutte le 23 domande in un massimo di **35–40 minuti** senza consultare gli appunti, poi apri i blocchi `<details>` per verificare le risposte e analizzare il perché di ogni distrattore.

---

## Parte A — Domande a Scelta Multipla Scenario-Based (1–18)

### Domanda 1 (Dominio 4.0 — Troubleshooting Storage)
Un'applicazione web smette di scrivere file di sessione riportando l'errore `No space left on device`. Un amministratore esegue i seguenti comandi sul server:
```text
$ df -h /var
Filesystem               Size  Used Avail Use% Mounted on
/dev/mapper/vg0-lv_var    50G   18G   32G  36% /var

$ df -i /var
Filesystem               Inodes   IUsed IFree IUse% Mounted on
/dev/mapper/vg0-lv_var  3276800 3276800     0  100% /var
```
Qual è la causa del problema e qual è l'azione correttiva più appropriata?

- **A.** Il volume logico `/dev/mapper/vg0-lv_var` è pieno; eseguire `lvextend -r -L +20G /dev/mapper/vg0-lv_var`
- **B.** Un processo mantiene aperti file eliminati; eseguire `lsof +L1` e riavviare il processo
- **C.** Il filesystem ha esaurito gli inode a causa di un numero eccessivo di piccoli file; individuare la directory con il maggior numero di file e rimuoverli con `find ... -delete`
- **D.** Il filesystem `/var` è stato rimontato in read-only; smontarlo ed eseguire `e2fsck -f`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: C**

- **Spiegazione**: `df -h` mostra il 36% di spazio blocchi occupato (32G liberi), ma `df -i` mostra `IUse% = 100%` (`IFree = 0`). Su un filesystem come ext4 il numero di inode è fissato alla creazione: milioni di file di sessione o spool di pochi byte possono saturare tutti gli inode impedendo la creazione di nuovi file. Trovare la directory (es. `find /var -xdev -printf '%h\n' | sort | uniq -c | sort -nr | head`) ed eliminare i file superflui con `find ... -delete` (evitando `rm *` che andrebbe in `Argument list too long`) risolve immediatamente il problema.
- **Perché gli altri sono errati**:
  - **A**: Estendere il LV aumenta spazio/inode ma non rimuove la causa radice (crescita incontrollata di piccoli file) ed è un'operazione non necessaria se c'è il 64% di spazio libero.
  - **B**: `lsof +L1` diagnostica la discrepanza tra `df -h` al 100% e `du -sh` basso; qui `df -h` è solo al 36%.
  - **D**: Nessun indizio di errori di I/O o mount `ro`.
</details>

---

### Domanda 2 (Dominio 1.0 — System Management / LVM & Filesystem)
Un amministratore ha appena aggiunto un nuovo disco `/dev/sdd` da 50 GB al Volume Group `vg_db` e ha eseguito:
```bash
lvextend -L +50G /dev/vg_db/lv_pgdata
```
Il volume `/dev/vg_db/lv_pgdata` è formattato in **XFS** e montato su `/var/lib/pgsql`. Tuttavia, eseguendo `df -h /var/lib/pgsql`, lo spazio disponibile non è aumentato. Quale comando deve eseguire l'amministratore?

- **A.** `resize2fs /dev/vg_db/lv_pgdata`
- **B.** `xfs_growfs /var/lib/pgsql`
- **C.** `xfs_growfs /dev/vg_db/lv_pgdata`
- **D.** `umount /var/lib/pgsql && xfs_repair /dev/vg_db/lv_pgdata && mount /var/lib/pgsql`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: L'amministratore ha eseguito `lvextend` senza il flag `-r` (`--resizefs`), quindi il Logical Volume è cresciuto ma il filesystem XFS al suo interno no. Per espandere online un filesystem **XFS**, il comando corretto è `xfs_growfs` passando come argomento il **mount point** (`/var/lib/pgsql`).
- **Perché gli altri sono errati**:
  - **A**: `resize2fs` funziona solo per filesystem ext2/ext3/ext4, non per XFS.
  - **C**: `xfs_growfs` tradizionalmente richiede il **mount point** (non il device path) e il filesystem deve essere montato.
  - **D**: `xfs_repair` serve a riparare corruzioni del filesystem, non ad espanderlo.
</details>

---

### Domanda 3 (Dominio 2.0 — Security / SELinux)
Un amministratore su Rocky Linux 9 sposta il file `/tmp/index.html` nella document root di Apache con il comando `mv /tmp/index.html /var/www/html/index.html`. I permessi sono `0644` (`root:root`), identici agli altri file funzionanti, ma i client ricevono `403 Forbidden`. L'output di `ls -Z /var/www/html/index.html` mostra:
```text
unconfined_u:object_r:user_tmp_t:s0 /var/www/html/index.html
```
Qual è la soluzione **più corretta e conforme alle best practice di sicurezza**?

- **A.** Eseguire `setenforce 0` per evitare che SELinux blocchi Apache
- **B.** Eseguire `chmod 777 /var/www/html/index.html`
- **C.** Eseguire `restorecon -v /var/www/html/index.html`
- **D.** Eseguire `setsebool -P httpd_enable_homedirs on`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: C**

- **Spiegazione**: Il comando `mv` sposta il puntatore all'inode **preservando il contesto SELinux originale** (`user_tmp_t`), che il dominio `httpd_t` non è autorizzato a leggere. Poiché la policy SELinux predefinita conosce già il contesto corretto per `/var/www/html` (`httpd_sys_content_t`), `restorecon -v /var/www/html/index.html` ripristina l'etichetta corretta in modo pulito e sicuro.
- **Perché gli altri sono errati**:
  - **A**: Disabilitare o mettere in Permissive SELinux indebolisce l'intero server ed è sempre sbagliato all'esame se esiste un fix mirato.
  - **B**: I permessi POSIX (`0644`) sono già corretti; SELinux (MAC) opera indipendentemente da DAC.
  - **D**: Quel booleano riguarda le home directory (`~/public_html`), non `/var/www/html`.
</details>

---

### Domanda 4 (Dominio 4.0 — Troubleshooting Storage / File Descriptors)
Un server di produzione riporta `/` pieno al 100% (`df -h`). L'amministratore elimina un enorme file di log da 35 GB (`/var/log/legacy_app.log`), ma `df -h` continua a segnalare 100% di utilizzo, mentre `du -sh /var/log` mostra solo 200 MB. Quale comando consente di identificare il processo responsabile?

- **A.** `fuser -m /var/log/legacy_app.log`
- **B.** `lsof +L1`
- **C.** `lsattr /var/log`
- **D.** `iostat -xz 1`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Quando un file viene cancellato con `rm` mentre un processo lo tiene ancora aperto, il suo link count scende a `0`, ma i blocchi su disco restano allocati finché il processo non chiude il file descriptor. `lsof +L1` elenca tutti i file aperti con link count inferiore a 1 (`(deleted)`), mostrando PID, processo e dimensione reale occupata.
- **Perché gli altri sono errati**:
  - **A**: Il path `/var/log/legacy_app.log` non esiste più nella directory, quindi `fuser` su quel path fallisce.
  - **C**: `lsattr` mostra attributi ext4/XFS (`i`, `a`), non file descriptor aperti.
  - **D**: `iostat` misura throughput e latenza I/O, non file aperti.
</details>

---

### Domanda 5 (Dominio 1.0 — System Management / Systemd)
Un amministratore deve assicurarsi che il servizio `cups.service` sia **completamente disabilitato** su un server headless, in modo che non possa essere avviato né al boot, né manualmente con `systemctl start`, né implicitamente come dipendenza di un altro servizio. Quale comando deve eseguire?

- **A.** `systemctl disable --now cups.service`
- **B.** `systemctl stop cups.service && systemctl disable cups.service`
- **C.** `systemctl mask --now cups.service`
- **D.** `rm -f /usr/lib/systemd/system/cups.service`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: C**

- **Spiegazione**: `systemctl mask --now cups.service` ferma il servizio (`--now`) e crea un symlink `/etc/systemd/system/cups.service -> /dev/null`, impedendo qualsiasi forma di avvio (manuale, al boot o come dipendenza).
- **Perché gli altri sono errati**:
  - **A & B**: `disable` impedisce solo l'avvio automatico al boot, ma il servizio può ancora essere avviato manualmente o da altre unit.
  - **D**: Mai cancellare file in `/usr/lib/systemd/system/`: al prossimo aggiornamento del pacchetto verrebbero ricreati e rompe l'integrità del package manager.
</details>

---

### Domanda 6 (Dominio 4.0 — Troubleshooting Processi)
Eseguendo `ps aux`, un amministratore nota 15 processi in stato `Z` (`defunct`) appartenenti a un'applicazione custom. Tenta di eliminarli con `kill -9 <PID>`, ma i processi restano presenti nella tabella dei processi. Qual è l'azione corretta per rimuoverli?

- **A.** Eseguire `kill -15 <PID>` perché `SIGKILL` non funziona sui processi `defunct`
- **B.** Identificare il loro Parent PID (`PPID`) e inviare `SIGCHLD` oppure riavviare/terminare il processo padre
- **C.** Eseguire `renice -n 19 -p <PID>` per farli terminare dallo scheduler
- **D.** Riavviare obbligatoriamente il server, poiché i processi zombie non possono mai essere rimossi a caldo

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Un processo **Zombie (`Z`)** è già terminato e non esegue più codice; rimane nella process table solo per conservare il proprio exit status finché il processo padre (`PPID`) non invoca `wait()`. Per questo nessun segnale inviato allo zombie (`kill -9` o `kill -15`) ha effetto. Bisogna intervenire sul **PPID** (inviandogli `SIGCHLD` o riavviandolo/terminandolo, così i figli passano a PID 1 `systemd` che li ripulisce).
- **Perché gli altri sono errati**:
  - **A**: Nessun segnale ha effetto su un processo già morto.
  - **C**: `renice` cambia la priorità di scheduling, irrilevante per uno zombie.
  - **D**: Il reboot non è necessario (salvo il rarissimo caso in cui il padre sia un processo bloccato in stato `D` irrecuperabile).
</details>

---

### Domanda 7 (Dominio 2.0 — Security / Firewall & NAT)
Un server Linux con due schede di rete (`eth0` WAN, `eth1` LAN `192.168.50.0/24`) deve fungere da router NAT per la LAN. L'amministratore ha già configurato la regola `MASQUERADE` su `eth0`, ma i client nella LAN non riescono a raggiungere Internet anche se riescono a pingare l'IP di `eth1`. Quale parametro deve essere abilitato in modo persistente?

- **A.** `net.ipv4.conf.all.rp_filter = 0` in `/etc/sysctl.d/99-router.conf`
- **B.** `net.ipv4.ip_forward = 1` in `/etc/sysctl.d/99-router.conf` e applicato con `sysctl --system`
- **C.** `iptables -P INPUT ACCEPT`
- **D.** `nmcli con mod eth0 ipv4.method shared` senza modificare il kernel

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Di default su Linux l'inoltro dei pacchetti IPv4 tra interfacce è **disabilitato** (`net.ipv4.ip_forward = 0`). Senza abilitarlo (`= 1`) e renderlo persistente in `/etc/sysctl.d/*.conf` + `sysctl --system`, il kernel scarta tutti i pacchetti non destinati a sé stesso (catena `FORWARD`).
- **Perché gli altri sono errati**:
  - **A**: `rp_filter` riguarda il Reverse Path Filtering (anti-spoofing), non abilita il routing tra interfacce.
  - **C**: La catena `INPUT` riguarda il traffico destinato all'host locale, non quello transitante (`FORWARD`).
  - **D**: `ipv4.method shared` si applica all'interfaccia LAN (e configura dnsmasq), non a `eth0` WAN.
</details>

---

### Domanda 8 (Dominio 3.0 — Scripting Bash)
Un amministratore scrive uno script Bash per confrontare lo spazio usato (`$USED`, intero) con una soglia (`$LIMIT`, intero):
```bash
if [ "$USED" > "$LIMIT" ]; then
    echo "ALLARME"
fi
```
Eseguendo lo script con `USED=20` e `LIMIT=80`, lo script stampa comunque `ALLARME` e crea un file vuoto chiamato `80` nella directory corrente! Perché accade e come si corregge?

- **A.** Manca lo shebang `#!/bin/bash`; aggiungere lo shebang risolve il confronto
- **B.** Dentro `[ ... ]`, `>` è interpretato dalla shell come operatore di redirezione stdout; sostituire con `[ "$USED" -gt "$LIMIT" ]`
- **C.** Bisogna togliere le virgolette doppie attorno a `$USED` e `$LIMIT`
- **D.** Occorre usare `==` invece di `>`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Nel comando `[` (POSIX `test`), il carattere `>` non quotato viene interpretato da Bash come **redirezione di output** verso un file chiamato `$LIMIT` (`80`), lasciando `[ "$USED" ]` che valuta come vero perché `$USED` è una stringa non vuota! Per confronti numerici interi in `[ ]` o `[[ ]]` bisogna sempre usare **`-gt`** (oppure il contesto aritmetico `(( USED > LIMIT ))`).
- **Perché gli altri sono errati**:
  - **A, C, D**: Nessuna di queste corregge l'operatore di redirezione `>` dentro `[ ]`.
</details>

---

### Domanda 9 (Dominio 3.0 — Containers & SELinux)
Su un server RHEL 9 con SELinux in modalità `Enforcing`, un ingegnere avvia un container Nginx rootless con Podman:
```bash
podman run -d --name web -p 8080:80 -v /srv/html:/usr/share/nginx/html:ro docker.io/library/nginx
```
I permessi su `/srv/html` sono `0755`, ma i log di Nginx mostrano `open() "/usr/share/nginx/html/index.html" failed (13: Permission denied)`. Quale modifica al comando `podman run` risolve il problema nel modo più sicuro?

- **A.** Aggiungere `--privileged`
- **B.** Cambiare il flag del volume in `-v /srv/html:/usr/share/nginx/html:ro,Z`
- **C.** Eseguire `chmod -R 777 /srv/html`
- **D.** Aggiungere `--network host`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Su host con SELinux Enforcing, un bind mount host (`/srv/html`) ha un contesto (`var_t` o `default_t`) non leggibile dal tipo `container_t`. L'opzione **`:Z`** (o `:z` se condiviso tra più container) istruisce Podman/Docker a rietichettare automaticamente la directory host con il contesto `container_file_t` appropriato.
- **Perché gli altri sono errati**:
  - **A**: `--privileged` disabilita quasi tutti gli isolamenti di sicurezza del container (anti-pattern grave).
  - **C**: I permessi DAC `777` non bypassano un denial SELinux (MAC).
  - **D**: `--network host` riguarda lo stack di rete, non i volumi.
</details>

---

### Domanda 10 (Dominio 4.0 — Troubleshooting Rete)
Un servizio API ascolta sulla porta TCP `8443`. Dal server stesso, `curl -k https://127.0.0.1:8443/health` restituisce `200 OK`, ma da un client nella stessa subnet `curl -k https://10.0.10.25:8443/health` fallisce istantaneamente con `Connection refused`. Il firewall è configurato per consentire `8443/tcp`. L'amministratore esegue `ss -tulnp | grep 8443` e ottiene:
```text
tcp   LISTEN 0  128  127.0.0.1:8443  0.0.0.0:*  users:(("python3",pid=2190,fd=5))
```
Qual è la causa del problema?

- **A.** Il firewall `firewalld` ha una regola `DROP` sulla porta 8443
- **B.** Il servizio è in ascolto solo sull'interfaccia di loopback (`127.0.0.1`) invece che su `0.0.0.0` o `10.0.10.25`
- **C.** Il certificato TLS è scaduto
- **D.** C'è un MTU mismatch tra client e server

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: L'output di `ss -tulnp` mostra `Local Address:Port = 127.0.0.1:8443`. Il processo Python accetta connessioni esclusivamente dal loopback locale, quindi qualsiasi pacchetto indirizzato a `10.0.10.25:8443` riceve un TCP RST (`Connection refused`). Bisogna riconfigurare l'applicazione per fare bind su `0.0.0.0:8443` (o `10.0.10.25:8443`) e riavviarla.
- **Perché gli altri sono errati**:
  - **A**: Una regola `DROP` causerebbe un timeout silenzioso, non un `Connection refused` istantaneo (e inoltre il firewall è già aperto).
  - **C & D**: Non si arriva nemmeno all'handshake TCP, figuriamoci a TLS o a pacchetti grandi.
</details>

---

### Domanda 11 (Dominio 1.0 — System Management / Kernel Modules & Boot)
Per conformità di sicurezza su un server Ubuntu, un amministratore deve impedire il caricamento del modulo kernel `usb-storage` in modo persistente, evitando anche che venga caricato indirettamente come dipendenza di altri moduli. Quale configurazione in `/etc/modprobe.d/disable-usb.conf` garantisce questo risultato?

- **A.** `rmmod usb-storage`
- **B.** `blacklist usb-storage` e `install usb-storage /bin/true`
- **C.** `deny usb-storage`
- **D.** `sysctl -w kernel.usb_storage=0`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: `blacklist usb-storage` impedisce il caricamento automatico via alias hardware/udev, ma un altro modulo o un comando `modprobe usb-storage` esplicito potrebbe comunque caricarlo. Aggiungere `install usb-storage /bin/true` (o `/bin/false`) sostituisce l'azione di caricamento del modulo con l'esecuzione di `/bin/true`, bloccandolo completamente. Dopo la modifica è buona norma rigenerare l'initramfs (`update-initramfs -u`).
- **Perché gli altri sono errati**:
  - **A**: `rmmod` è un comando CLI runtime, non una direttiva valida nei file `modprobe.d`.
  - **C & D**: Sintassi/parametri inesistenti.
</details>

---

### Domanda 12 (Dominio 3.0 — Git & Automazione)
Un ingegnere ha committato e pushato per errore una modifica errata (commit `a1b2c3d`) sul branch `main`, che è già stato scaricato da altri 4 colleghi. Qual è il comando Git più sicuro per annullare le modifiche introdotte da `a1b2c3d` senza riscrivere la storia condivisa?

- **A.** `git reset --hard a1b2c3d~1 && git push --force`
- **B.** `git revert a1b2c3d && git push`
- **C.** `git rebase -i HEAD~2`
- **D.** `git stash drop`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: `git revert <commit>` crea un **nuovo commit** che applica esattamente le modifiche inverse del commit errato, preservando la storia pubblica e permettendo agli altri membri del team di eseguire un normale `git pull` senza conflitti di storia divergente.
- **Perché gli altri sono errati**:
  - **A & C**: Riscrivono la storia di un branch condiviso (richiedendo `--force` push), rompendo i repository locali dei colleghi.
  - **D**: `git stash` riguarda modifiche locali non committate.
</details>

---

### Domanda 13 (Dominio 1.0 — Systemd Dependencies & Ordering — Alta Difficoltà)
Un ingegnere crea una unit file `/etc/systemd/system/billing.service` per un'applicazione che deve assolutamente avviarsi **solo dopo** che `postgresql.service` sia già attivo, e deve fallire/fermarsi se `postgresql.service` fallisce. La sezione `[Unit]` attuale è:
```ini
[Unit]
Description=Billing Microservice
Requires=postgresql.service
```
Al boot del server, `billing.service` fallisce quasi sempre con `Connection refused` verso PostgreSQL, ma se avviato manualmente 5 secondi dopo funziona correttamente. Qual è la causa esatta e quale modifica risolve il problema?

- **A.** Sostituire `Requires=postgresql.service` con `Wants=postgresql.service`
- **B.** Aggiungere `After=postgresql.service` nella sezione `[Unit]` (mantenendo `Requires=postgresql.service`) e ricaricare con `systemctl daemon-reload`
- **C.** Spostare `Requires=postgresql.service` dentro la sezione `[Install]`
- **D.** Aggiungere `Conflicts=postgresql.service` nella sezione `[Unit]`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: In `systemd`, le direttive di **dipendenza di attivazione** (`Requires=`, `Wants=`) sono completamente ortogonali alle direttive di **ordinamento** (`After=`, `Before=`). Scrivere solo `Requires=postgresql.service` fa sì che systemd avvii entrambi i servizi **in parallelo**: `billing.service` parte prima che PostgreSQL abbia aperto il socket! Aggiungere `After=postgresql.service` impone l'attesa dell'avvio di PostgreSQL prima di lanciare `billing.service`.
- **Perché gli altri sono errati**:
  - **A**: `Wants=` è una dipendenza debole (non ferma `billing` se PostgreSQL fallisce) e comunque non impone alcun ordine di avvio.
  - **C**: `Requires=` è una direttiva valida solo in `[Unit]`, non in `[Install]`.
  - **D**: `Conflicts=` farebbe l'opposto: fermerebbe `postgresql.service` all'avvio di `billing.service`.
</details>

---

### Domanda 14 (Dominio 2.0 — Security / PAM Control Flags & `pam_faillock` — Alta Difficoltà)
Su un server RHEL 9, un utente (`bob`) riferisce di non riuscire più ad accedere via SSH anche inserendo la password corretta. L'amministratore ispeziona `/etc/pam.d/system-auth` e trova:
```text
auth        required      pam_faillock.so preauth silent deny=5 unlock_time=1800
auth        sufficient    pam_unix.so try_first_pass
auth        [default=die] pam_faillock.so authfail deny=5 unlock_time=1800
```
Eseguendo `faillock --user bob`, compaiono 5 tentativi falliti negli ultimi 3 minuti. Quale affermazione descrive correttamente il comportamento dei flag PAM e il comando per sbloccare subito `bob`?

- **A.** `sufficient` su `pam_unix.so` ignora sempre il fallimento precedente di `pam_faillock.so`; eseguire `passwd -u bob`
- **B.** Un fallimento su un modulo `required` (`pam_faillock.so preauth`) fa comunque fallire l'intera catena anche se un modulo `sufficient` successivo ha successo; sbloccare con `faillock --user bob --reset`
- **C.** Bisogna commentare `pam_faillock.so` e riavviare `sshd`
- **D.** `bob` ha la password scaduta; sbloccare con `chage -E -1 bob`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Secondo la semantica PAM, un modulo **`sufficient`** concede l'accesso immediato **solo se nessun modulo `required` precedente è fallito**. Poiché `bob` ha raggiunto `deny=5`, `pam_faillock.so preauth` (`required`) fallisce; anche se `bob` inserisce la password giusta a `pam_unix.so`, l'autenticazione viene negata per `unlock_time=1800` secondi. Il comando corretto per azzerare il contatore è **`faillock --user bob --reset`**.
- **Perché gli altri sono errati**:
  - **A**: `sufficient` NON annulla mai un `required` fallito in precedenza; inoltre `passwd -u` rimuove il lock `!` in `/etc/shadow`, non il contatore `faillock`.
  - **C**: Disabilitare il controllo anti-bruteforce viola le policy di sicurezza.
  - **D**: Il problema è il lockout `faillock`, non la scadenza account di `chage`.
</details>

---

### Domanda 15 (Dominio 4.0 — Troubleshooting Performance `vmstat` — Alta Difficoltà)
Un server database virtuale su KVM (4 vCPU) manifesta latenze estreme sulle query. L'amministratore esegue `vmstat 1 4` e ottiene il seguente output:
```text
procs -----------memory---------- ---swap-- -----io---- -system-- ------cpu-----
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st
 2 18      0 520140  38210 910400    0    0 64200 12400 4100 9200  6  4  7 83  0
 1 21      0 518900  38210 912000    0    0 71500 11800 4350 9800  5  3  5 87  0
```
Qual è la diagnosi **più accurata** basata su questo output e quale comando va eseguito subito dopo?

- **A.** Swap thrashing critico per esaurimento RAM; aggiungere swap con `mkswap` e `swapon`
- **B.** Saturazione CPU sull'hypervisor host (CPU steal); migrare la VM su un altro host KVM
- **C.** Collo di bottiglia I/O storage (`wa` all'83–87%, 18–21 processi bloccati in stato `D` nella colonna `b`); eseguire `iostat -xz 1` e `iotop -oPa`
- **D.** Saturazione CPU applicativa (`us`); aumentare le vCPU da 4 a 8

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: C**

- **Spiegazione**: La colonna **`b`** (processi in *uninterruptible sleep*, stato `D`) è altissima (`18–21`), la colonna **`wa`** (tempo CPU speso in attesa di completamento I/O) è all'**83–87%**, e **`bi`/`bo`** mostrano un traffico di blocchi molto intenso. Al contrario `us` (user CPU) è al 5–6%, `si`/`so` (swap-in/swap-out) sono `0` e `st` (steal time) è `0`. Il collo di bottiglia è chiaramente lo **storage I/O**, da investigare con `iostat -xz 1` (`%util`, `await`) e `iotop -oPa`.
- **Perché gli altri sono errati**:
  - **A**: `swpd`, `si` e `so` sono tutti `0` (nessuno swapping in corso).
  - **B**: La colonna `st` (steal time) è `0`, quindi l'hypervisor non sta rubando CPU.
  - **D**: `us` è solo al 5–6% e la run queue `r` è 1–2 (inferiore ai 4 vCPU).
</details>

---

### Domanda 16 (Dominio 2.0 — Security / ACL Mask `#effective` — Alta Difficoltà)
Un amministratore concede a `alice` l'accesso in lettura e scrittura al file `/srv/finance/q4.csv`, ma `alice` riceve comunque `Permission denied` quando tenta di modificarlo. L'output di `getfacl /srv/finance/q4.csv` mostra:
```text
# file: srv/finance/q4.csv
# owner: root
# group: finance
user::rw-
user:alice:rw-                  #effective:r--
group::r--
mask::r--
other::---
```
Perché `alice` non riesce a scrivere il file e qual è il comando esatto per risolvere il problema senza aprire il file ad `other`?

- **A.** `alice` non appartiene al gruppo `finance`; eseguire `usermod -aG finance alice`
- **B.** La ACL `mask::r--` limita i permessi effettivi di tutte le voci ACL utente/gruppo a sola lettura (`#effective:r--`); eseguire `setfacl -m m::rw- /srv/finance/q4.csv`
- **C.** Il file ha il bit immutabile attivo; eseguire `chattr -i /srv/finance/q4.csv`
- **D.** Eseguire `chmod 644 /srv/finance/q4.csv`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Nelle POSIX ACL, la voce **`mask::`** definisce il **tetto massimo dei permessi effettivi** per tutti gli utenti nominati (`user:alice`), il gruppo proprietario e i gruppi nominati. Poiché `mask::r--`, il permesso `user:alice:rw-` viene mascherato a **`#effective:r--`**. Aggiornare la maschera con **`setfacl -m m::rw- /srv/finance/q4.csv`** (oppure riapplicare `setfacl -m u:alice:rw-` senza `-n`, che ricalcola la mask) ripristina immediatamente i permessi `rw-` per `alice`.
- **Perché gli altri sono errati**:
  - **A**: Il gruppo `finance` ha comunque `r--` e verrebbe anch'esso limitato dalla `mask::r--`.
  - **C**: L'output `getfacl` rivela già in modo inequivocabile la causa (`#effective:r--`).
  - **D**: `chmod` sui bit di gruppo di un file con ACL modifica proprio la `mask` (quindi `644` manterrebbe `mask::r--` e aprirebbe anche `other::r--`!).
</details>

---

### Domanda 17 (Dominio 1.0 — System Management / LVM Migration `pvmove` — Alta Difficoltà)
Un Volume Group `vg_prod` è composto da due Physical Volume: `/dev/sdb` (100 GB, con errori SMART imminenti) e `/dev/sdc` (200 GB, appena aggiunto e completamente libero). Tutti i dati del Logical Volume `/dev/vg_prod/lv_db` (60 GB) risiedono attualmente su `/dev/sdb`. Qual è la **sequenza esatta di comandi** per sostituire `/dev/sdb` a caldo senza perdere dati?

- **A.** `vgreduce vg_prod /dev/sdb && pvremove /dev/sdb`
- **B.** `pvmove /dev/sdb && vgreduce vg_prod /dev/sdb && pvremove /dev/sdb`
- **C.** `lvreduce -L -100G /dev/vg_prod/lv_db && pvremove /dev/sdb`
- **D.** `mdadm /dev/vg_prod --fail /dev/sdb --remove /dev/sdb`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Prima di poter rimuovere un PV che contiene *Physical Extents* allocati da un VG, occorre migrare online tutti gli extent verso altri PV liberi del medesimo VG (`/dev/sdc`) usando **`pvmove /dev/sdb`**. Solo quando `pvmove` termina al 100%, si rimuove il PV dal Volume Group (`vgreduce vg_prod /dev/sdb`) e si cancellano i metadati LVM dal disco (`pvremove /dev/sdb`).
- **Perché gli altri sono errati**:
  - **A**: `vgreduce` fallisce su un PV ancora in uso (e forzarlo distruggerebbe il LV).
  - **C**: `lvreduce` troncherebbe il database!
  - **D**: `mdadm` gestisce Software RAID (`/dev/md*`), non Volume Group LVM.
</details>

---

### Domanda 18 (Dominio 3.0 — Containers Networking & DNS — Alta Difficoltà)
Uno sviluppatore avvia due container Docker sullo stesso host Linux:
```bash
docker run -d --name db postgres:16
docker run -d --name api myorg/api:1.0
```
Entrambi i container risultano `Up` sulla rete predefinita `bridge` (`docker0`). Tuttavia, quando `api` tenta di connettersi all'hostname `db:5432`, la risoluzione DNS fallisce (`Name or service not known`), mentre la connessione verso l'IP interno `172.17.0.2:5432` funziona. Qual è la soluzione corretta e conforme alle best practice?

- **A.** Riavviare entrambi i container con `--network none`
- **B.** Creare una rete **user-defined bridge** (`docker network create app-net`) e avviare/collegare entrambi i container a `--network app-net`
- **C.** Modificare manualmente `/etc/hosts` sull'host Linux aggiungendo `172.17.0.2 db`
- **D.** Aggiungere `--privileged` al container `api`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione**: Per design, la rete **`bridge` predefinita (`docker0`)** di Docker **non** offre risoluzione DNS automatica per nome container (supportava solo il flag legacy `--link`, ormai deprecato). Creando una rete **user-defined bridge** (`docker network create app-net`), Docker attiva il resolver DNS embedded (`127.0.0.11`) che risolve automaticamente `db` e `api` tramite il nome container.
- **Perché gli altri sono errati**:
  - **A**: `--network none` disabilita completamente la rete del container.
  - **C**: I container non ereditano le modifiche live di `/etc/hosts` dell'host, e l'IP del container cambia ad ogni ricreazione.
  - **D**: `--privileged` non abilita il DNS interno di Docker ed è un grave anti-pattern di sicurezza.
</details>

---

## Parte B — Performance-Based Questions (PBQ 19–23)

### PBQ 19 (Dominio 4.0 + 1.0 — Diagnosi Boot Fallito e Ripristino `/etc/fstab`)
**Scenario**: Dopo aver aggiunto un disco dati e una condivisione NFS in `/etc/fstab`, il server al riavvio non completa il boot e cade in `emergency.target`. Ispezionando `/etc/fstab` leggi:
```text
UUID=1111-2222  /           ext4  defaults                1 1
UUID=3333-4444  /data       xfs   defaults                0 2
10.0.10.99:/exp /mnt/nfs    nfs4  defaults                0 0
```
Eseguendo `blkid`, noti che `/dev/sdb1` (XFS) ha `UUID="3333-4444"`, ma il server NFS `10.0.10.99` è attualmente spento per manutenzione. Inoltre, tentando di salvare `/etc/fstab`, `vi` riporta `Read-only file system`.

**Compito**: Elenca in ordine esatto i 4 passaggi/comandi necessari per correggere `/etc/fstab` in modo resiliente e completare il boot senza errori.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Procedura Corretta**:
1. **Rimontare `/` in lettura/scrittura**:
   ```bash
   mount -o remount,rw /
   ```
2. **Correggere le opzioni in `/etc/fstab`**:
   - Per `/data` (XFS): impostare il campo `fsck_pass` (colonna 6) a `0` (XFS non usa `fsck` al boot) e opzionalmente aggiungere `nofail`.
   - Per `/mnt/nfs` (NFSv4): aggiungere **`_netdev,nofail`** alle opzioni di mount (`defaults,_netdev,nofail`), così `systemd` attende la rete e non blocca il boot se il server NFS è irraggiungibile.
   ```text
   UUID=1111-2222  /           ext4  defaults                 1 1
   UUID=3333-4444  /data       xfs   defaults,nofail          0 0
   10.0.10.99:/exp /mnt/nfs    nfs4  defaults,_netdev,nofail  0 0
   ```
3. **Ricaricare systemd e testare `/etc/fstab` prima di riavviare**:
   ```bash
   systemctl daemon-reload
   mount -a
   ```
4. **Riprendere il boot / riavviare**:
   ```bash
   systemctl reboot
   ```
</details>

---

### PBQ 20 (Dominio 2.0 + 4.0 — Hardening SSH e Ripristino Servizio su Porta Non Standard)
**Scenario**: Su un server RHEL 9 (con `firewalld` e `SELinux` in `Enforcing`), l'amministratore modifica `/etc/ssh/sshd_config` impostando:
- `Port 2222`
- `PermitRootLogin no`
- `PasswordAuthentication no`

Al comando `systemctl restart sshd`, il servizio fallisce con:
`sshd[4102]: error: Bind to port 2222 on 0.0.0.0 failed: Permission denied.`

**Compito**:
1. Spiega perché `sshd` riceve `Permission denied` su porta 2222.
2. Scrivi la sequenza esatta di comandi per risolvere il blocco SELinux, aprire la porta sul firewall `firewalld`, verificare la sintassi di `sshd_config` e riavviare `sshd` correttamente.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**1. Causa Radice**:
SELinux limita il dominio `sshd_t` al binding solo sulle porte etichettate come `ssh_port_t` (di default solo TCP `22`). Poiché la porta `2222` non è associata a `ssh_port_t`, il kernel nega la syscall `bind()` con `Permission denied` (verificabile con `ausearch -m avc -ts recent`).

**2. Sequenza Esatta di Comandi**:
```bash
# 1. Validare la sintassi di sshd_config
sshd -t

# 2. Autorizzare la porta TCP 2222 in SELinux per il tipo ssh_port_t
semanage port -a -t ssh_port_t -p tcp 2222

# 3. Aprire la porta 2222/tcp in firewalld in modo permanente e ricaricare
firewall-cmd --zone=public --add-port=2222/tcp --permanent
firewall-cmd --reload

# 4. Riavviare sshd e verificare l'ascolto su 2222
systemctl restart sshd
ss -tulnp | grep 2222
```
*(Nota operativa: prima di rimuovere il servizio `ssh` dalla porta 22 su firewalld, testare sempre una nuova connessione `ssh -p 2222 user@host` in un secondo terminale!)*
</details>

---

### PBQ 21 (Dominio 3.0 + 4.0 — Pipeline di Analisi Log e Diagnosi Librerie)
**Scenario**:
1. Hai un file `/var/log/nginx/access.log` in cui il campo 1 è l'IP client e il campo 9 è lo status code HTTP (es. `200`, `404`, `500`). Scrivi una **singola pipeline Bash** (usando `awk`, `sort`, `uniq`, `head`) per stampare i **3 indirizzi IP** che hanno generato il maggior numero di errori **`500`**, ordinati in ordine decrescente di occorrenze.
2. Un collega ha compilato un binario `/opt/tools/scanner` che fallisce con:
   `./scanner: error while loading shared libraries: libscan.so.1: cannot open shared object file`
   La libreria esiste fisicamente in `/opt/tools/lib/libscan.so.1`. Scrivi i comandi per diagnosticare le dipendenze e risolvere il problema in modo **persistente a livello di sistema**.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**1. Pipeline Bash per Top 3 IP con HTTP 500**:
```bash
awk '$9 == 500 {print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -nr | head -n 3
```
- `awk '$9 == 500 {print $1}'`: filtra solo le righe con status code `500` nella nona colonna e stampa l'IP (colonna 1).
- `sort | uniq -c`: raggruppa e conta le occorrenze per IP.
- `sort -nr | head -n 3`: ordina numericamente in modo decrescente (`-nr`) e prende i primi 3.

**2. Diagnosi e Risoluzione Persistente Librerie Condivise**:
```bash
# Verifica dipendenze mancanti
ldd /opt/tools/scanner

# Registra il percorso custom nella configurazione del dynamic linker
echo "/opt/tools/lib" | sudo tee /etc/ld.so.conf.d/scanner.conf

# Rigenera la cache /etc/ld.so.cache
sudo ldconfig

# Verifica che libscan.so.1 sia ora risolta
ldd /opt/tools/scanner
```
</details>

---

### PBQ 22 (Dominio 2.0 + 4.0 — Troubleshooting SSH Login Multi-Causa & Regola `auditd` Persistente)
**Scenario**: L'utente `dev1` su un server Rocky Linux 9 (SELinux Enforcing) non riesce ad accedere via SSH con la propria chiave pubblica (`Permission denied (publickey)`). L'amministratore raccoglie i seguenti output diagnostici:
```text
$ ls -ld ~dev1/.ssh ~dev1/.ssh/authorized_keys
drwxrwxr-x. 2 dev1 dev1 4096 Dec  3 09:10 /home/dev1/.ssh
-rw-r--r--. 1 dev1 dev1  102 Dec  3 09:10 /home/dev1/.ssh/authorized_keys

$ ls -Z /home/dev1/.ssh/authorized_keys
unconfined_u:object_r:user_tmp_t:s0 /home/dev1/.ssh/authorized_keys

$ grep -E "^(AllowGroups|StrictModes|PubkeyAuthentication)" /etc/ssh/sshd_config
PubkeyAuthentication yes
StrictModes yes
AllowGroups ssh-users

$ id dev1
uid=1004(dev1) gid=1004(dev1) groups=1004(dev1),1005(developers)
```

**Compito**:
1. Individua **tutte e 3 le cause radice** che impediscono il login SSH a `dev1`.
2. Scrivi la sequenza esatta di comandi per risolvere tutte e 3 le cause (senza rimuovere `dev1` dal gruppo `developers`!).
3. Scrivi la regola persistente in `/etc/audit/rules.d/99-ssh.rules` e il comando di caricamento per monitorare tutte le modifiche in scrittura/attributi (`wa`) su `/etc/ssh/sshd_config` con chiave `sshd_cfg`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**1. Le 3 Cause Radice**:
1. **Permessi troppo permissivi con `StrictModes yes`**: `/home/dev1/.ssh` ha `775` (scrivibile dal gruppo!) e `authorized_keys` ha `644`; `sshd` richiede `700` su `.ssh` e `600` su `authorized_keys`.
2. **Contesto SELinux errato**: `authorized_keys` ha tipo `user_tmp_t` (probabilmente spostato con `mv` da `/tmp`) invece di `ssh_home_t`.
3. **Gruppo mancante**: `AllowGroups ssh-users` limita SSH ai soli membri di `ssh-users`, ma `dev1` appartiene solo a `dev1` e `developers`.

**2. Comandi di Remediation Esatti**:
```bash
# 1. Correggi i permessi di .ssh e authorized_keys
chmod 700 /home/dev1/.ssh
chmod 600 /home/dev1/.ssh/authorized_keys

# 2. Ripristina il contesto SELinux corretto (ssh_home_t)
restorecon -Rv /home/dev1/.ssh

# 3. Aggiungi dev1 al gruppo ssh-users preservando 'developers' (-aG!)
usermod -aG ssh-users dev1
```

**3. Regola `auditd` Persistente e Caricamento**:
```bash
echo "-w /etc/ssh/sshd_config -p wa -k sshd_cfg" | sudo tee /etc/audit/rules.d/99-ssh.rules
sudo augenrules --load
# Verifica: auditctl -l | grep sshd_cfg
```
</details>

---

### PBQ 23 (Dominio 1.0 + 4.0 — Recovery Password Root con `rd.break` & Ripristino Sincronizzazione `chronyd` per Kerberos)
**Scenario**:
1. Su una VM RHEL 9 in ambiente isolato con **SELinux Enforcing**, la password di `root` è stata smarrita e nessun utente locale ha privilegi `sudo`. Devi reimpostare la password di `root` dalla console GRUB2 usando **`rd.break`** garantendo che il login successivo funzioni con SELinux attivo.
2. Una volta effettuato l'accesso, gli utenti Active Directory non riescono più ad autenticarsi tramite Kerberos: `kinit ops@CORP.LOCAL` fallisce con `kinit: Clock skew too great while getting initial credentials`. Eseguendo `chronyc tracking`, lo scostamento (`System time`) risulta di `412 secondi`.

**Compito**:
1. Elenca in ordine esatto i comandi da eseguire nella shell `switch_root:/#` dopo il boot con `rd.break`.
2. Indica i comandi per verificare le sorgenti NTP di `chronyd`, forzare immediatamente il riallineamento dell'orologio di sistema e verificare lo stato NTP con `timedatectl`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**1. Procedura Esatta di Reset Password Root con `rd.break` (RHEL 9 + SELinux)**:
```bash
# 1. Rimonta /sysroot (la root reale, montata di default in ro) in lettura/scrittura
mount -o remount,rw /sysroot

# 2. Cambia la root nel filesystem del sistema installato
chroot /sysroot

# 3. Imposta la nuova password di root
passwd root

# 4. CRITICO: segnala a SELinux di rietichettare /etc/shadow al prossimo boot!
touch /.autorelabel

# 5. Esci dal chroot e poi dall'initramfs (avvia il reboot automatico)
exit
exit
```
*(Senza `touch /.autorelabel`, il file `/etc/shadow` riscritto durante `rd.break` avrebbe contesto `unlabeled_t` o `shadow_t` mancante e SELinux impedirebbe ogni login al riavvio!)*

**2. Diagnosi e Ripristino Immediato `chronyd` per Kerberos**:
```bash
# 1. Verifica sorgenti NTP configurate e raggiungibilità (cerca ^* o ^+)
chronyc sources -v

# 2. Forza lo step immediato dell'orologio senza attendere il lento slew graduale
chronyc makestep

# 3. Verifica lo stato sincronizzato del sistema
chronyc tracking
timedatectl status
```
</details>
