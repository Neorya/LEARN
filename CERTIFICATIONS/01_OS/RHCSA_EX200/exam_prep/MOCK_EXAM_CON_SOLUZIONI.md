# Mock Exam EX200 Completo — Simulazione Reale RHEL 9 (23 Task & Scenari Avanzati con Soluzioni)

Questa simulazione riproduce fedelmente struttura, difficoltà, stile e tranelli dell'esame ufficiale **Red Hat Certified System Administrator (EX200 su RHEL 9)**.

- **Tempo massimo consigliato**: **180 minuti (3 ore)**
- **Ambiente**: 2 nodi RHEL 9 (`node1.example.com` e `node2.example.com`)
- **Regole di valutazione**:
  - **SELinux** deve essere in modalità **`Enforcing`** su entrambi i nodi.
  - **`firewalld`** deve essere attivo e abilitato su entrambi i nodi.
  - Tutte le configurazioni devono **sopravvivere a un riavvio completo** (`systemctl reboot`).
  - Prova prima a risolvere ogni task da solo, poi espandi il blocco `<details>` per confrontare comandi, verifiche e spiegazione.

---

## Parte A — Configurazione su `node1.example.com` (Task 1–9)

### Task 1 — Configurazione Rete Statica e Hostname (`node1`)
Configura l'interfaccia di rete principale (`eth0`) di `node1` con i seguenti parametri persistenti:
- **Hostname**: `node1.example.com`
- **Indirizzo IPv4**: `192.168.122.10/24`
- **Gateway**: `192.168.122.1`
- **DNS**: `192.168.122.1` con dominio di ricerca `example.com`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Imposta hostname persistente
hostnamectl set-hostname node1.example.com

# 2. Identifica il nome esatto della connessione NetworkManager
nmcli connection show

# 3. Configura i parametri IPv4 statici e autoconnect
nmcli connection modify eth0 \
    ipv4.addresses 192.168.122.10/24 \
    ipv4.gateway 192.168.122.1 \
    ipv4.dns 192.168.122.1 \
    ipv4.dns-search example.com \
    ipv4.method manual \
    connection.autoconnect yes

# 4. Attiva immediatamente la connessione
nmcli connection up eth0
```

**Verifica:**
```bash
hostnamectl --static
ip -br addr show eth0
ip route show
cat /etc/resolv.conf
```
**Perché:** `nmcli connection modify` aggiorna il keyfile in `/etc/NetworkManager/system-connections/eth0.nmconnection` rendendo la modifica persistente; `nmcli connection up` la applica immediatamente al kernel.
</details>

---

### Task 2 — Configurazione Repository DNF Locali (`node1` e `node2`)
Configura entrambi i nodi per utilizzare i repository DNF interni disponibili agli URL:
- `http://repo.example.com/rhel9/BaseOS`
- `http://repo.example.com/rhel9/AppStream`

Disabilita il controllo GPG (`gpgcheck=0`) e assicurati che entrambi i repository siano abilitati.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
cat <<'EOF' > /etc/yum.repos.d/ex200.repo
[BaseOS]
name=RHEL 9 BaseOS Local
baseurl=http://repo.example.com/rhel9/BaseOS
enabled=1
gpgcheck=0

[AppStream]
name=RHEL 9 AppStream Local
baseurl=http://repo.example.com/rhel9/AppStream
enabled=1
gpgcheck=0
EOF

dnf clean all
dnf repolist
```

**Verifica:**
```bash
dnf repolist enabled
dnf list httpd
```
**Perché:** Senza repository BaseOS e AppStream funzionanti non è possibile installare alcun pacchetto offline (`autofs`, `httpd`, `podman`, `policycoreutils-python-utils`).
</details>

---

### Task 3 — SELinux, Apache HTTP su Porta Non Standard e Firewalld (`node1`)
Un server web `httpd` è configurato per ascoltare sulla porta **`82/tcp`** e servire contenuti dalla directory custom **`/srv/webcontent`**, ma il servizio non si avvia o restituisce `403 Forbidden`.
1. Assicurati che SELinux sia in modalità `Enforcing` persistente.
2. Configura SELinux e `firewalld` affinché `httpd` si avvii correttamente, ascolti sulla porta `82/tcp` e serva `/srv/webcontent/index.html` anche dopo un riavvio.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Verifica SELinux Enforcing persistente
setenforce 1
sed -i 's/^SELINUX=.*/SELINUX=enforcing/' /etc/selinux/config

# 2. Installa gli strumenti semanage se mancanti
dnf install -y policycoreutils-python-utils httpd

# 3. Etichetta la porta 82/tcp come http_port_t in SELinux
semanage port -a -t http_port_t -p tcp 82

# 4. Etichetta ricorsivamente /srv/webcontent come httpd_sys_content_t (persistente!)
semanage fcontext -a -t httpd_sys_content_t "/srv/webcontent(/.*)?"
restorecon -Rv /srv/webcontent

# 5. Apri la porta 82/tcp su firewalld in modo permanente
firewall-cmd --permanent --add-port=82/tcp
firewall-cmd --reload

# 6. Abilita e riavvia httpd
systemctl enable --now httpd
systemctl restart httpd
```

**Verifica:**
```bash
getenforce
semanage port -l | grep -w 82
ls -Zd /srv/webcontent
firewall-cmd --list-ports
curl -I http://node1.example.com:82/
```
**Perché:** `httpd` in modalità `Enforcing` fallisce il bind su porte non presenti in `http_port_t` e fallisce la lettura di file fuori da `/var/www/html` se non etichettati `httpd_sys_content_t`. `semanage fcontext` + `restorecon` garantisce persistenza rispetto a `chcon`.
</details>

---

### Task 4 — Utenti, Gruppi, Password Aging e `sudo` (`node1`)
1. Crea il gruppo **`sysmgrs`** con GID `4000`.
2. Crea gli utenti **`natasha`** e **`harry`** appartenenti al gruppo supplementare `sysmgrs` (password: `flectrag`).
3. Crea l'utente **`sarah`** con UID `3533`, che **non** appartiene a `sysmgrs` e **non** deve avere accesso a una shell interattiva (password: `flectrag`).
4. Configura il sistema affinché tutte le **nuove** password utente scadano automaticamente dopo **20 giorni**, e applica una scadenza password di **20 giorni** anche all'utente esistente `natasha`.
5. Consenti ai membri del gruppo `sysmgrs` di eseguire qualsiasi comando con `sudo` senza inserire la password.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Gruppo sysmgrs
groupadd -g 4000 sysmgrs

# 2. Utenti natasha e harry
useradd -G sysmgrs natasha
useradd -G sysmgrs harry
echo "flectrag" | passwd --stdin natasha
echo "flectrag" | passwd --stdin harry

# 3. Utente sarah senza shell interattiva
useradd -u 3533 -s /sbin/nologin sarah
echo "flectrag" | passwd --stdin sarah

# 4. Scadenza password 20 giorni (nuovi utenti + natasha)
sed -i 's/^PASS_MAX_DAYS.*/PASS_MAX_DAYS   20/' /etc/login.defs
chage -M 20 natasha

# 5. Regola sudoers per il gruppo sysmgrs
echo "%sysmgrs ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/sysmgrs
chmod 440 /etc/sudoers.d/sysmgrs
visudo -c
```

**Verifica:**
```bash
id natasha; id harry; id sarah
getent passwd sarah
grep ^PASS_MAX_DAYS /etc/login.defs
chage -l natasha | grep Maximum
su - natasha -c "sudo -n id"
```
**Perché:** `/etc/login.defs` si applica solo agli account creati *successivamente*, quindi `chage -M 20 natasha` è indispensabile per l'account già creato. `visudo -c` previene errori di sintassi in `/etc/sudoers.d/`.
</details>

---

### Task 5 — Directory Collaborativa con SGID, Sticky Bit e ACL (`node1`)
1. Crea la directory **`/home/managers`** di proprietà del gruppo `sysmgrs`:
   - Deve essere leggibile, scrivibile e accessibile dai membri di `sysmgrs`, ma **non** da altri utenti (`others`).
   - I nuovi file creati in `/home/managers` devono ereditare automaticamente il gruppo `sysmgrs`.
   - Gli utenti non possono eliminare file creati da altri utenti.
2. Copia `/etc/fstab` in **`/var/tmp/fstab`**:
   - Proprietario e gruppo: `root:root`.
   - Nessuno può eseguirlo.
   - L'utente `natasha` deve poter leggere e scrivere `/var/tmp/fstab`.
   - L'utente `harry` non deve poter né leggere né scrivere `/var/tmp/fstab`.
   - Tutti gli altri utenti devono poterlo leggere.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Directory collaborativa /home/managers
mkdir -p /home/managers
chown root:sysmgrs /home/managers
chmod 3770 /home/managers   # 2 (SGID) + 1 (Sticky) + 770 (rwxrwx---)

# 2. ACL su /var/tmp/fstab
cp /etc/fstab /var/tmp/fstab
chown root:root /var/tmp/fstab
chmod 0644 /var/tmp/fstab
setfacl -m u:natasha:rw-,u:harry:--- /var/tmp/fstab
```

**Verifica:**
```bash
ls -ld /home/managers
# Atteso: drwxrws--T. ... root sysmgrs /home/managers (o rwxrws--t se o+x, ma con 3770 è drwxrws--T!)
getfacl /var/tmp/fstab
```
**Perché:** Il bit SGID (`2000`) impone l'ereditarietà del gruppo `sysmgrs` sui nuovi file; lo Sticky Bit (`1000`) impedisce di cancellare file altrui. Su `/var/tmp/fstab` si applicano prima `chown`/`chmod` e solo dopo `setfacl` per non alterare la `mask` ACL.
</details>

---

### Task 6 — Configurazione `autofs` per Home Directory NFS (`node1`)
Configura `autofs` affinché la home directory dell'utente remoto `remoteuser1` (e di eventuali altri utenti in `/rhome/*`) sia montata automaticamente on-demand in lettura/scrittura da `nfs.example.com:/rhome/<username>` sul percorso locale `/rhome/<username>`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Installa autofs e nfs-utils
dnf install -y autofs nfs-utils

# 2. Crea la master map in /etc/auto.master.d/ (estensione .autofs OBBLIGATORIA!)
echo "/rhome   /etc/auto.rhome" > /etc/auto.master.d/rhome.autofs

# 3. Crea la mappa indiretta con wildcard * e sostituzione &
echo "*   -rw,sync,fstype=nfs4   nfs.example.com:/rhome/&" > /etc/auto.rhome

# 4. Abilita e riavvia autofs
systemctl enable --now autofs
systemctl restart autofs
```

**Verifica:**
```bash
systemctl is-active autofs && systemctl is-enabled autofs
su - remoteuser1 -c "pwd && touch ~/testfile && ls -l ~/testfile"
mount | grep rhome
```
**Perché:** Le mappe indirette con wildcard `*` e `&` scalano automaticamente a qualsiasi utente sotto `/rhome/`. L'estensione `.autofs` in `/etc/auto.master.d/` è richiesta dalla direttiva `+dir:/etc/auto.master.d` di `/etc/auto.master`.
</details>

---

### Task 7 — Cron Job e Sincronizzazione NTP (`node1`)
1. Configura un cron job per l'utente **`natasha`** che esegua ogni giorno alle **14:23** il comando `/bin/echo "hiya"`.
2. Configura `chronyd` per sincronizzare l'orario di sistema con il server NTP **`ntp.example.com`**.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Cron job per natasha
echo "23 14 * * * /bin/echo \"hiya\"" | crontab -u natasha -
systemctl enable --now crond

# 2. Configurazione chronyd
sed -i 's/^pool /#pool /' /etc/chrony.conf
echo "server ntp.example.com iburst" >> /etc/chrony.conf
systemctl enable --now chronyd
systemctl restart chronyd
```

**Verifica:**
```bash
crontab -u natasha -l
chronyc sources -v
```
**Perché:** `crontab -u natasha -` carica il crontab direttamente in `/var/spool/cron/natasha` senza errori di formato (ricorda: nei crontab utente NON si mette il campo username!).
</details>

---

### Task 8 — Ricerca File, `grep` e Archivio `tar` (`node1`)
1. Trova tutti i file di proprietà dell'utente **`natasha`** nell'intero sistema e copiali nella directory **`/root/findresults`** preservando i permessi.
2. Estrai tutte le righe del file `/usr/share/dict/words` contenenti la stringa **`seismic`** (case-sensitive) e salvale in **`/root/wordlist`** nell'ordine originale senza righe vuote.
3. Crea un archivio compresso con **`bzip2`** chiamato **`/root/backup.tar.bz2`** contenente l'intera directory `/usr/local`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Find e copia file di natasha
mkdir -p /root/findresults
find / -user natasha -type f -exec cp -a {} /root/findresults/ \; 2>/dev/null

# 2. Grep su /usr/share/dict/words
grep 'seismic' /usr/share/dict/words > /root/wordlist

# 3. Archivio tar + bzip2 (-j)
tar -cjf /root/backup.tar.bz2 /usr/local
```

**Verifica:**
```bash
ls -la /root/findresults
head -n 5 /root/wordlist && wc -l /root/wordlist
file /root/backup.tar.bz2
tar -tjf /root/backup.tar.bz2 | head -n 10
```
**Perché:** `cp -a` preserva permessi, ownership e timestamp; `2>/dev/null` sopprime gli errori di accesso su `/proc`. Il flag `-j` di `tar` invoca la compressione `bzip2`.
</details>

---

### Task 9 — Container Rootless Podman Persistente con `systemd --user` (`node1`)
Come utente non privilegiato **`walhalla`** (crealo se non esiste, con password `flectrag`):
1. Effettua il login al registry `registry.example.com` (o usa un'immagine locale/disponibile, es. `registry.example.com/rsyslog:latest`).
2. Avvia un container rootless chiamato **`logserver`** che monti la directory host **`/home/walhalla/container_journal`** su **`/var/log/journal`** dentro il container (con corretta etichettatura SELinux).
3. Configura il container affinché si avvii **automaticamente al boot del sistema** tramite **`systemd --user`** (`container-logserver.service`) **senza che `walhalla` debba effettuare il login**.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# Come root: assicurati che podman sia installato e l'utente esista
dnf install -y container-tools
id walhalla || (useradd walhalla && echo "flectrag" | passwd --stdin walhalla)

# OBBLIGATORIO: accedi via SSH (MAI con su -!) per avere sessione DBus/logind valida
ssh walhalla@localhost

# --- Comandi eseguiti come walhalla ---
mkdir -p ~/container_journal ~/.config/systemd/user

# Login al registry (se richiesto)
podman login registry.example.com

# Avvio iniziale del container con bind mount :Z
podman run -d --name logserver \
    -v /home/walhalla/container_journal:/var/log/journal:Z \
    registry.example.com/rsyslog:latest

# Genera la unit systemd utente con --new
cd ~/.config/systemd/user
podman generate systemd --name logserver --files --new

# Ferma e rimuovi il container manuale prima di attivarlo via systemd
podman stop logserver
podman rm logserver

# Ricarica, abilita e avvia il servizio utente
systemctl --user daemon-reload
systemctl --user enable --now container-logserver.service

# OBBLIGATORIO: abilita linger per persistenza al reboot senza login!
loginctl enable-linger walhalla
```

**Verifica:**
```bash
systemctl --user status container-logserver.service
podman ps
loginctl show-user walhalla -p Linger
# Atteso: Linger=yes
```
**Perché:** Senza `ssh walhalla@localhost`, `systemctl --user` non trova il bus D-Bus dell'utente. Senza `loginctl enable-linger`, il container non riparte dopo il riavvio di grading. Il flag `:Z` etichetta la directory con `container_file_t` per SELinux.
</details>

---

## Parte B — Configurazione su `node2.example.com` (Task 10–15)

### Task 10 — Boot Recovery e Reset Password di `root` (`node2`)
Non conosci la password di `root` su `node2.example.com`. Interrompi il processo di boot e imposta la password di `root` a **`flectrag`**, assicurandoti che SELinux rimanga in modalità `Enforcing` e il sistema si avvii normalmente.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

1. Alla schermata di **GRUB2**, premi un tasto freccia, seleziona il kernel RHEL 9 e premi **`e`**.
2. Vai alla fine della riga `linux` e aggiungi **`rd.break`**, quindi premi **`Ctrl+x`**.
3. Alla shell `switch_root:/#`:
```bash
mount -o remount,rw /sysroot
chroot /sysroot
echo "flectrag" | passwd --stdin root
touch /.autorelabel
exit
exit
```
4. Attendi il riavvio automatico (il primo boot impiegherà ~30–60 secondi per il relabeling SELinux).

**Verifica:**
```bash
# Accedi come root con password flectrag, poi verifica:
getenforce
# Atteso: Enforcing
```
**Perché:** `passwd` in ambiente `rd.break` ricrea `/etc/shadow` senza etichetta SELinux; `touch /.autorelabel` ripristina i contesti al boot successivo impedendo il blocco dei login.
</details>

---

### Task 11 — Ridimensionamento Online di un Logical Volume XFS (`node2`)
Il Logical Volume **`/dev/vg0/vo`** (attualmente montato su `/mnt/vo` con filesystem XFS) ha dimensione 150 MiB. Ridimensionalo portandolo a **300 MiB** (è accettabile una tolleranza tra 270 MiB e 330 MiB) senza perdere i dati esistenti.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Verifica spazio libero nel Volume Group vg0
vgs vg0
lvs /dev/vg0/vo
df -hT /mnt/vo

# 2. Estendi contemporaneamente LV e filesystem XFS (-r = --resizefs)
lvextend -r -L 300M /dev/vg0/vo
```

**Verifica:**
```bash
lvs /dev/vg0/vo
df -hT /mnt/vo
```
**Perché:** `-r` chiama automaticamente `xfs_growfs` subito dopo `lvextend`. Se il VG non avesse spazio libero sufficiente, dovresti prima aggiungere una nuova partizione/disco al VG con `pvcreate` + `vgextend vg0 /dev/vdbX`.
</details>

---

### Task 12 — Creazione Partizione Swap Persistente (`node2`)
Aggiungi una nuova partizione di **swap da 512 MiB** sul disco secondario `/dev/vdb` (usando partizionamento GPT) e configurala affinché sia attiva immediatamente e persistente al riavvio (senza rimuovere la swap preesistente).

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Verifica partizioni esistenti su /dev/vdb
lsblk /dev/vdb
parted /dev/vdb print

# 2. Se il disco è nuovo, crea label GPT e partizione da 512 MiB
parted -s /dev/vdb mklabel gpt
parted -s /dev/vdb mkpart primary linux-swap 1MiB 513MiB
udevadm settle

# 3. Formatta come swap e ricava l'UUID
mkswap /dev/vdb1
blkid /dev/vdb1

# 4. Aggiungi a /etc/fstab tramite UUID
UUID=$(blkid -s UUID -o value /dev/vdb1)
echo "UUID=${UUID}  none  swap  defaults  0 0" >> /etc/fstab

# 5. Ricarica systemd e attiva swap
systemctl daemon-reload
swapon -a
```

**Verifica:**
```bash
swapon --show
free -h
```
**Perché:** Usare l'UUID in `/etc/fstab` evita rotture se l'ordine dei dischi cambia al reboot. `swapon -a` verifica direttamente la validità della riga in `/etc/fstab`.
</details>

---

### Task 13 — Creazione Volume Group con Extent Size Custom, LV ext4 e Mount Persistente (`node2`)
Sullo spazio libero di `/dev/vdb`:
1. Crea una partizione da 1 GiB (tipo LVM).
2. Crea un Volume Group chiamato **`datastore`** con Physical Extent size di **`16 MiB`**.
3. Crea un Logical Volume chiamato **`database`** di esattamente **`50` extents** dentro `datastore`.
4. Formatta `/dev/datastore/database` con filesystem **`ext4`** e montalo permanentemente su **`/mnt/database`**.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Crea partizione 2 da 1 GiB su /dev/vdb (dopo 513MiB)
parted -s /dev/vdb mkpart primary 513MiB 1537MiB
parted -s /dev/vdb set 2 lvm on
udevadm settle

# 2. Crea PV e VG con PE size (-s) 16M
pvcreate /dev/vdb2
vgcreate -s 16M datastore /dev/vdb2

# 3. Crea LV di esattamente 50 extents (-l minuscolo!)
lvcreate -n database -l 50 datastore

# 4. Formatta ext4 e monta permanentemente via UUID
mkfs.ext4 /dev/datastore/database
mkdir -p /mnt/database
UUID=$(blkid -s UUID -o value /dev/datastore/database)
echo "UUID=${UUID}  /mnt/database  ext4  defaults  0 2" >> /etc/fstab

systemctl daemon-reload
mount -a
```

**Verifica:**
```bash
vgdisplay datastore | grep "PE Size"
lvdisplay /dev/datastore/database | grep "Current LE"
df -hT /mnt/database
```
**Perché:** `-s 16M` imposta il Physical Extent size a 16 MiB; `-l 50` crea un LV di esattamente 50 Logical Extents (800 MiB). `mount -a` garantisce che `/etc/fstab` sia privo di errori.
</details>

---

### Task 14 — Profilo `tuned` Consigliato e `journald` Persistente (`node2`)
1. Configura `tuned` per utilizzare il profilo consigliato dal sistema per questa macchina.
2. Configura `systemd-journald` affinché i log di sistema sopravvivano al riavvio.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Profilo tuned consigliato
systemctl enable --now tuned
REC=$(tuned-adm recommend)
tuned-adm profile "$REC"

# 2. Journald persistente
mkdir -p /etc/systemd/journald.conf.d /var/log/journal
cat <<'EOF' > /etc/systemd/journald.conf.d/persistent.conf
[Journal]
Storage=persistent
EOF
systemd-tmpfiles --create --prefix /var/log/journal
systemctl restart systemd-journald
```

**Verifica:**
```bash
tuned-adm active
ls -ld /var/log/journal
# Dopo il reboot:
journalctl --list-boots
```
**Perché:** `tuned-adm recommend` rileva automaticamente l'ambiente (es. `virtual-guest` su VM). `Storage=persistent` + directory `/var/log/journal` garantisce che `journald` scriva su disco invece che in `/run/log/journal` (RAM).
</details>

---

### Task 15 — Script Bash con Condizionali ed Exit Code (`node2`)
Crea uno script eseguibile **`/usr/local/bin/rhcsa_check`** che:
- Se invocato con l'argomento `redhat`, stampa `fedora` su `stdout` ed esce con codice `0`.
- Se invocato con l'argomento `fedora`, stampa `redhat` su `stdout` ed esce con codice `0`.
- Se invocato senza argomenti o con qualsiasi altro argomento, stampa esattamente `/usr/local/bin/rhcsa_check redhat|fedora` su **`stderr`** ed esce con codice **`1`**.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
cat <<'EOF' > /usr/local/bin/rhcsa_check
#!/bin/bash

if [[ $# -ne 1 ]]; then
    echo "/usr/local/bin/rhcsa_check redhat|fedora" >&2
    exit 1
fi

case "$1" in
    redhat)
        echo "fedora"
        exit 0
        ;;
    fedora)
        echo "redhat"
        exit 0
        ;;
    *)
        echo "/usr/local/bin/rhcsa_check redhat|fedora" >&2
        exit 1
        ;;
esac
EOF

chmod +x /usr/local/bin/rhcsa_check
```

**Verifica:**
```bash
bash -n /usr/local/bin/rhcsa_check
/usr/local/bin/rhcsa_check redhat; echo "exit=$?"
/usr/local/bin/rhcsa_check fedora; echo "exit=$?"
/usr/local/bin/rhcsa_check invalid 2>/tmp/err.txt; echo "exit=$?"; cat /tmp/err.txt
```
**Perché:** L'uso di `>&2` indirizza il messaggio di errore su `stderr` come richiesto; `[[ $# -ne 1 ]]` intercetta anche invocazioni con 0 o 2+ argomenti.
</details>

---

## Parte C — Scenari Avanzati PBQ & Troubleshooting ad Alta Difficoltà (Task 16–23)

Questa sezione aggiunge **8 nuovi scenari di difficoltà elevata** (Performance-Based Questions, troubleshooting reale e domande diagnostiche con analisi dei distrattori) per coprire gli edge-case più insidiosi dell'esame EX200 su RHEL 9.

---

### Task 16 (PBQ Troubleshooting) — Ripristino da `emergency.target` per `/etc/fstab` Corrotto e NFS Persistente (`node2`)
Dopo una modifica errata a `/etc/fstab`, `node2.example.com` non completa più il boot e si ferma in **`emergency mode`**. Sai che in `/etc/fstab` sono state aggiunte due righe problematiche:
1. Un volume ext4 montato su `/mnt/archive` con un typo nelle opzioni (`defualts`) e un percorso volatile `/dev/vdb3`.
2. Un mount NFSv4 da `nfs.example.com:/exports/logs` su `/mnt/nfslogs` privo di protezione in caso di irraggiungibilità della rete o del server NFS.

Ripristina il normale avvio del sistema, sostituisci `/dev/vdb3` con il suo `UUID`, assicurati che `/mnt/nfslogs` attenda la rete e non blocchi mai il boot, e valida `/etc/fstab` prima del riavvio.

<details>
<summary>Mostra Soluzione Motivata e Analisi dei Distrattori</summary>

```bash
# 1. In emergency mode, dopo aver inserito la password di root, rimonta / in lettura/scrittura
mount -o remount,rw /

# 2. Ispeziona l'errore esatto del boot e ricava l'UUID reale di /dev/vdb3
journalctl -xb -p err | tail -n 20
UUID_ARCH=$(blkid -s UUID -o value /dev/vdb3)

# 3. Crea i mountpoint se mancanti
mkdir -p /mnt/archive /mnt/nfslogs

# 4. Correggi le righe in /etc/fstab (usa vim / sed):
#    UUID=<UUID_ARCH>                 /mnt/archive  ext4  defaults                0 2
#    nfs.example.com:/exports/logs    /mnt/nfslogs  nfs4  defaults,_netdev,nofail 0 0

# 5. OBBLIGATORIO: ricarica systemd-fstab-generator e verifica sintassi + mount
systemctl daemon-reload
findmnt --verify --verbose
mount -a

# 6. Riprendi il boot normale
systemctl default
# (oppure systemctl reboot)
```

**Analisi dei Distrattori / Errori Comuni:**
- *Dimenticare `mount -o remount,rw /`*: in `emergency.target` il filesystem `/` è spesso `read-only` e `vim /etc/fstab` non riesce a salvare.
- *Usare solo `_netdev` senza `nofail`*: se il server NFS è temporaneamente spento al boot, il sistema può comunque andare in timeout/emergency mode; `nofail` evita il blocco.
- *Riavviare senza `findmnt --verify` e `mount -a`*: un secondo typo ti rimanderà dritto in emergency mode.
</details>

---

### Task 17 (PBQ SELinux Avanzato) — Equivalenza `semanage fcontext -e`, Porta Già Definita (`-m`) e Booleano DB (`node1`)
Un'applicazione web Apache (`httpd`) deve:
1. Servire i file dalla nuova struttura **`/srv/webapp/html`** (dove un collega ha **spostato con `mv`** `index.html` da `/root/`).
2. Ascoltare sulla porta **`8000/tcp`** (che in RHEL 9 è già assegnata a un altro tipo SELinux).
3. Connettersi via rete a un database PostgreSQL remoto sulla porta `5432/tcp`.

Configura SELinux in modalità `Enforcing` persistente e `firewalld` affinché tutti e 3 i requisiti funzionino anche dopo il reboot.

<details>
<summary>Mostra Soluzione Motivata e Analisi dei Distrattori</summary>

```bash
# 1. Usa una regola di EQUIVALENZA (-e) per ereditare tutte le regole di /var/www su /srv/webapp
semanage fcontext -a -e /var/www /srv/webapp
# Applica ricorsivamente (corregge anche index.html che aveva admin_home_t dopo 'mv'!)
restorecon -Rv /srv/webapp

# 2. Porta 8000/tcp è già definita come soundd_port_t -> usa -m (modify), NON -a (add)!
semanage port -l | grep -w 8000
semanage port -m -t http_port_t -p tcp 8000

# 3. Consenti a httpd di connettersi via rete ai database in modo PERSISTENTE (-P)
setsebool -P httpd_can_network_connect_db on

# 4. Apri porta 8000/tcp su firewalld in modo permanente e riavvia httpd
firewall-cmd --permanent --add-port=8000/tcp
firewall-cmd --reload
systemctl enable --now httpd
```

**Verifica:**
```bash
semanage fcontext -l -C
ls -Z /srv/webapp/html/index.html
semanage port -l | grep -w http_port_t | grep -w 8000
getsebool httpd_can_network_connect_db
```

**Analisi dei Distrattori / Errori Comuni:**
- *Usare `semanage port -a -t http_port_t -p tcp 8000`*: fallisce con `ValueError: Port tcp/8000 already defined`; serve `-m`.
- *Usare `chcon -t httpd_sys_content_t /srv/webapp/html/index.html`*: non è persistente a un `restorecon` o relabel.
- *Abilitare `setsebool httpd_can_network_connect_db on` senza `-P`*: viene perso al riavvio di grading.
</details>

---

### Task 18 (PBQ Storage Avanzato) — Riduzione Sicura (`shrink`) di un LV `ext4` + Swap con Priorità Custom (`node2`)
Sul nodo `node2`:
1. Il Logical Volume `/dev/datastore/database` (filesystem **`ext4`**, montato su `/mnt/database`) ha attualmente dimensione **800 MiB** e contiene dati importanti. **Riducilo in sicurezza a 512 MiB** senza perdere i dati.
2. Nello spazio liberato nel VG `datastore`, crea un LV di swap chiamato **`lv_swap_fast`** da **256 MiB** e configuralo in `/etc/fstab` affinché sia montato con priorità di swap **`pri=20`** (usato prima delle altre swap di default).

<details>
<summary>Mostra Soluzione Motivata e Analisi dei Distrattori</summary>

```bash
# 1. Verifica che il filesystem sia effettivamente ext4 (MAI ridurre XFS!)
df -hT /mnt/database

# 2. Smonta il filesystem (lo shrink ext4 è SOLO offline)
umount /mnt/database

# 3. Riduci in un solo passo sicuro: -r esegue e2fsck + resize2fs PRIMA di tagliare il LV!
lvreduce -r -L 512M /dev/datastore/database

# 4. Rimonta e verifica integrità dati e dimensione
mount /mnt/database
df -hT /mnt/database
lvs /dev/datastore/database

# 5. Crea LV swap da 256M con priorità pri=20 in /etc/fstab
lvcreate -n lv_swap_fast -L 256M datastore
mkswap /dev/datastore/lv_swap_fast
UUID_SW=$(blkid -s UUID -o value /dev/datastore/lv_swap_fast)
echo "UUID=${UUID_SW}  none  swap  defaults,pri=20  0 0" >> /etc/fstab

systemctl daemon-reload
swapon -a
swapon --show
```

**Analisi dei Distrattori / Errori Comuni:**
- *Eseguire `lvreduce -L 512M` senza `-r` (e senza `resize2fs` preventivo)*: tronca il blocco sottostante lasciando il superblock ext4 convinto di avere 800 MiB → **corruzione immediata del filesystem**!
- *Provare a ridurre senza `umount`*: `ext4` non supporta lo shrink online.
- *Usare `pri=-20` pensando che funzionino come `nice`*: in `swapon`, **priorità più alta = numero positivo più grande** (default `-2`, `-3`, ...; `pri=20` viene usata per prima!).
</details>

---

### Task 19 (PBQ Podman Quadlet + UID Mapping) — Container Rootless Non-Root (`USER 1001`) con Quadlet (`node1`)
Come utente **`walhalla`** (via SSH):
1. Hai un'immagine locale `localhost/pyapp:1.0` che esegue il processo applicativo internamente come **`UID 1001`** (non `root`) e scrive file di stato nella directory interna `/data` esponendo la porta `8090/tcp`.
2. Configura un servizio persistente tramite **Podman Quadlet** (`~/.config/containers/systemd/pyapp.container`) che:
   - Mappi la porta host **`8090`** sulla porta container **`8090`**.
   - Monti la directory host **`/home/walhalla/pyapp_data`** su **`/data`** garantendo sia il contesto SELinux privato sia i permessi di scrittura per l'UID interno `1001`.
   - Riparti automaticamente al boot del server senza login di `walhalla`.
3. Apri la porta `8090/tcp` su `firewalld`.

<details>
<summary>Mostra Soluzione Motivata e Analisi dei Distrattori</summary>

```bash
# Come root: apri la porta su firewalld
firewall-cmd --permanent --add-port=8090/tcp
firewall-cmd --reload

# Accedi come walhalla tramite SSH (MAI su -!)
ssh walhalla@localhost

mkdir -p ~/pyapp_data ~/.config/containers/systemd

# Crea il file Quadlet con :Z,U (SELinux privato + chown automatico UID 1001 nel user namespace!)
cat <<'EOF' > ~/.config/containers/systemd/pyapp.container
[Unit]
Description=Python App Rootless Container (Quadlet)
After=network-online.target

[Container]
Image=localhost/pyapp:1.0
ContainerName=pyapp
PublishPort=8090:8090
Volume=/home/walhalla/pyapp_data:/data:Z,U

[Service]
Restart=always

[Install]
WantedBy=default.target
EOF

# Verifica sintassi Quadlet, ricarica e avvia (NON serve systemctl --user enable con Quadlet!)
/usr/libexec/podman/quadlet -dryrun -user
systemctl --user daemon-reload
systemctl --user start pyapp.service

# Abilita linger per avvio automatico al boot senza login
loginctl enable-linger walhalla
loginctl show-user walhalla -p Linger
```

*(Nota: se la versione di Podman non supportasse `:U`, l'alternativa equivalente prima di avviare il servizio è `podman unshare chown -R 1001:1001 ~/pyapp_data` con volume `:Z`).*

**Analisi dei Distrattori / Errori Comuni:**
- *Eseguire `systemctl --user enable pyapp.service` su un file Quadlet*: fallisce con `unit files are generated, cannot be enabled` (con Quadlet l'abilitazione avviene tramite la sezione `[Install] WantedBy=default.target` al `daemon-reload`, basta `start`!).
- *Usare solo `:Z` senza `:U` né `podman unshare chown`*: il processo `UID 1001` nel container è mappato su un subUID dell'host (es. `101000`) e riceve `Permission denied` scrivendo in una directory di proprietà di `walhalla` (`UID 0` nel container).
</details>

---

### Task 20 (PBQ Autofs Mappa Diretta + SELinux NFS) — Mount On-Demand Senza Oscurare File Locali (`node1`)
La directory locale `/mnt/projects` contiene già file locali importanti (es. `/mnt/projects/README_LOCAL.txt`) che **non devono sparire**. Configura **`autofs`** affinché il percorso esatto **`/mnt/projects/alpha`** venga montato on-demand in **sola lettura (`ro`)** da `nfs.example.com:/exports/alpha`, e abilita il booleano SELinux che permette alle applicazioni di accedere a home directory su NFS.

<details>
<summary>Mostra Soluzione Motivata e Analisi dei Distrattori</summary>

```bash
dnf install -y autofs nfs-utils

# Mappa DIRETTA (/-) obbligatoria per NON oscurare gli altri file in /mnt/projects!
echo "/-   /etc/auto.direct" > /etc/auto.master.d/direct.autofs
echo "/mnt/projects/alpha   -ro,sync,fstype=nfs4   nfs.example.com:/exports/alpha" > /etc/auto.direct

# Booleano SELinux persistente per NFS home dirs
setsebool -P use_nfs_home_dirs on

systemctl enable --now autofs
systemctl restart autofs
```

**Verifica:**
```bash
ls -la /mnt/projects/README_LOCAL.txt   # Deve essere ancora visibile!
ls -la /mnt/projects/alpha              # Attiva il mount on-demand
mount | grep /mnt/projects/alpha        # Verifica opzione (ro,...)
getsebool use_nfs_home_dirs
```

**Analisi dei Distrattori / Errori Comuni:**
- *Usare una mappa indiretta `/mnt/projects /etc/auto.projects`*: `autofs` prende possesso dell'intera directory `/mnt/projects` e **nasconde** `/mnt/projects/README_LOCAL.txt`! Per montare un singolo percorso senza toccare i file fratelli serve la **mappa diretta `/-`**.
- *Nominare il file `/etc/auto.master.d/direct.conf`*: viene ignorato perché `/etc/auto.master` include solo `*.autofs`.
</details>

---

### Task 21 (PBQ Systemd Timer, Drop-in Override & `grubby`) — Automazione e Tuning Persistente (`node2`)
1. Crea un **systemd timer** (`/etc/systemd/system/sysaudit.timer` + `sysaudit.service`) che esegua ogni **lunedì e giovedì alle 03:15** il comando `/usr/bin/logger -t sysaudit "Audit completato"`, recuperando automaticamente eventuali esecuzioni perse a macchina spenta (`Persistent=true`).
2. Aggiungi il parametro kernel **`audit=1`** a **tutti** i kernel RHEL 9 installati in modo persistente (BLS).
3. Aggiungi un override systemd pulito al servizio `sshd.service` affinché si riavvii sempre in caso di crash (`Restart=on-failure`, `RestartSec=5s`) **senza modificare** `/usr/lib/systemd/system/sshd.service`.

<details>
<summary>Mostra Soluzione Motivata e Analisi dei Distrattori</summary>

```bash
# 1. Systemd Service + Timer
cat <<'EOF' > /etc/systemd/system/sysaudit.service
[Unit]
Description=System Audit Logger

[Service]
Type=oneshot
ExecStart=/usr/bin/logger -t sysaudit "Audit completato"
EOF

cat <<'EOF' > /etc/systemd/system/sysaudit.timer
[Unit]
Description=Esegue sysaudit ogni lunedi e giovedi alle 03:15

[Timer]
OnCalendar=Mon,Thu *-*-* 03:15:00
Persistent=true

[Install]
WantedBy=timers.target
EOF

# Verifica la sintassi OnCalendar prima di abilitare!
systemd-analyze calendar "Mon,Thu *-*-* 03:15:00"
systemctl daemon-reload
systemctl enable --now sysaudit.timer

# 2. Parametro kernel persistente via grubby (aggiorna /boot/loader/entries/*.conf)
grubby --update-kernel=ALL --args="audit=1"
grubby --info=ALL | grep args

# 3. Drop-in override pulito per sshd.service
mkdir -p /etc/systemd/system/sshd.service.d
cat <<'EOF' > /etc/systemd/system/sshd.service.d/override.conf
[Service]
Restart=on-failure
RestartSec=5s
EOF
systemctl daemon-reload
systemctl cat sshd.service | tail -n 10
```

**Analisi dei Distrattori / Errori Comuni:**
- *Abilitare `sysaudit.service` invece di `sysaudit.timer`*: il `.service` `oneshot` verrebbe eseguito solo al boot e non secondo la schedulazione.
- *Modificare `/etc/default/grub` senza eseguire `grub2-mkconfig` (o dimenticare `--update-bls-cmdline`)*: su RHEL 9 `grubby` è il tool ufficiale che aggiorna direttamente gli entry BLS.
- *Modificare `/usr/lib/systemd/system/sshd.service`*: verrà sovrascritto al primo `dnf update openssh-server`; usa sempre `/etc/systemd/system/<unit>.d/override.conf` (o `systemctl edit`).
</details>

---

### Task 22 (Scenario Diagnostico Avanzato) — Login Bloccato Dopo `rd.break` Senza `/.autorelabel`
Un candidato ha appena resettato la password di `root` su `node2` usando `rd.break`, `mount -o remount,rw /sysroot`, `chroot /sysroot`, `passwd root`, `exit`, `exit`, **dimenticando `touch /.autorelabel`**. Al riavvio, la schermata di login rifiuta la nuova password di `root` anche se è corretta. Qual è la procedura **più rapida e pulita** per ripristinare il sistema con SELinux in `Enforcing`?

- **A.** Modificare `/etc/selinux/config` impostando `SELINUX=disabled`, riavviare e poi reimpostarlo su `enforcing`.
- **B.** Avviare una volta aggiungendo `enforcing=0` alla riga `linux` di GRUB2, fare login come `root`, eseguire `restorecon -v /etc/shadow` e poi `setenforce 1`.
- **C.** Avviare con `rd.break` ed eseguire `setenforce 0` prima di `passwd root`.
- **D.** Avviare con `init=/bin/sh` ed eseguire `chcon -t passwd_file_t /etc/shadow`.

<details>
<summary>Mostra Soluzione Motivata e Spiegazione dei Distrattori</summary>

**Risposta Corretta: B**

**Spiegazione:**
- Aggiungendo **`enforcing=0`** in GRUB2 per il solo boot corrente, il kernel carica la policy SELinux in modalità `Permissive` (quindi `/etc/shadow` con contesto `unlabeled_t` può essere letto e il login di `root` riesce immediatamente). Una volta loggato, `restorecon -v /etc/shadow` ripristina il contesto corretto **`shadow_t`** in meno di un secondo (senza dover attendere un intero autorelabel del disco) e `setenforce 1` riporta subito SELinux in `Enforcing`!

**Perché i distrattori sono errati:**
- **A (Errato):** Su RHEL 9 `SELINUX=disabled` in `/etc/selinux/config` è deprecato e disabilitare/riabilitare SELinux richiede comunque un autorelabel completo di tutto il filesystem, sprecando minuti preziosi.
- **C (Errato):** Nell'ambiente initramfs `rd.break` la policy SELinux non è ancora caricata, quindi `setenforce 0` non ha effetto e non impedisce a `passwd` di scrivere `/etc/shadow` senza etichetta.
- **D (Errato):** Il contesto corretto di `/etc/shadow` è **`shadow_t`** (non `passwd_file_t`), e inoltre `chcon` dentro `init=/bin/sh` senza policy caricata fallisce o è inaffidabile.
</details>

---

### Task 23 (Scenario Diagnostico Avanzato) — ACL `mask` e Ordine di Valutazione DAC
Su `/var/tmp/report.txt` esegui `getfacl /var/tmp/report.txt` e ottieni:
```text
# file: var/tmp/report.txt
# owner: root
# group: sysmgrs
user::rw-
user:natasha:rw-        #effective:r--
group::r--
mask::r--
other::r--
```
L'utente `natasha` riferisce di ottenere `Permission denied` quando prova a modificare `/var/tmp/report.txt`, nonostante la riga `user:natasha:rw-` e nonostante `ausearch -m AVC -ts recent` sia completamente vuoto. Qual è la causa esatta e quale comando risolve il problema?

- **A.** SELinux sta bloccando silenziosamente `natasha` tramite una regola `dontaudit`; occorre eseguire `restorecon -v /var/tmp/report.txt`.
- **B.** Il gruppo proprietario `sysmgrs` ha solo `r--`, che prevale sempre sulle ACL utente; occorre aggiungere `natasha` a `sysmgrs` e fare `chmod g+w`.
- **C.** La `mask` ACL è impostata a `r--` (tipicamente dopo un `chmod g-w` eseguito *dopo* `setfacl`), limitando i permessi effettivi di `natasha` a `r--`; occorre eseguire `setfacl -m m::rw- /var/tmp/report.txt` (oppure `setfacl -m u:natasha:rw- /var/tmp/report.txt`, che ricalcola la mask).
- **D.** Il file ha il bit `o-w` su `other::r--`, quindi nessun utente diverso da `root` può scriverlo; occorre eseguire `chmod 666 /var/tmp/report.txt`.

<details>
<summary>Mostra Soluzione Motivata e Spiegazione dei Distrattori</summary>

**Risposta Corretta: C**

**Spiegazione:**
- Nelle ACL POSIX, la **`mask`** definisce il **limite massimo effettivo** (bitwise AND) applicato a tutti gli utenti nominati (`user:natasha`), al gruppo proprietario e ai gruppi nominati. Poiché `mask::r--`, `rw- AND r-- = r--` (`#effective:r--`). Eseguire `setfacl -m m::rw- /var/tmp/report.txt` (o riapplicare `setfacl -m u:natasha:rw-`) riporta la `mask` a `rw-`, ripristinando la scrittura per `natasha`.

**Perché i distrattori sono errati:**
- **A (Errato):** Il problema è chiaramente visibile nell'output DAC di `getfacl` (`#effective:r--`), prima ancora che SELinux venga valutato.
- **B (Errato):** Le ACL `named user` (`user:natasha`) vengono valutate **prima** del gruppo proprietario, non dopo; inoltre dare `g+w` aprirebbe la scrittura a tutto il gruppo `sysmgrs` violando il principio del minimo privilegio.
- **D (Errato):** `chmod 666` renderebbe il file scrivibile da **tutti** gli utenti del sistema (`other::rw-`), violando gravemente i requisiti di sicurezza.
</details>

---

## Checklist Finale Pre-Consegna (Obbligatoria!)
Prima di concludere la simulazione, riavvia **entrambi i nodi** (`systemctl reboot`) e verifica:
1. `getenforce` → `Enforcing` su entrambi i nodi.
2. `systemctl is-active firewalld` → `active` su entrambi i nodi.
3. `df -hT` e `swapon --show` → tutti i mountpoint LVM/ext4/XFS e la swap sono attivi.
4. `curl http://node1.example.com:82/` → risponde `200 OK`.
5. `ssh walhalla@node1 "podman ps"` → il container `logserver` è `Up` senza averlo avviato a mano.
6. `journalctl --list-boots` su `node2` → mostra almeno 2 boot (`-1` e `0`).
