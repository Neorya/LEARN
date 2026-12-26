# Lab 01 — Storage GPT/LVM, Directory Collaborative (SGID/ACL), Autofs e SELinux HTTP

In questo laboratorio *Learn by Doing* metterai in pratica lo stack completo di **storage locale**, **permessi avanzati**, **autofs** e **pubblicazione di un servizio web su porta custom con SELinux in Enforcing e firewalld** su RHEL 9 (o compatibili come Rocky Linux 9 / AlmaLinux 9).

> [!NOTE]
> **Prerequisiti dell'ambiente di laboratorio**:
> - Una VM RHEL 9 / Rocky 9 / AlmaLinux 9 con accesso `root`.
> - Un disco secondario vuoto (es. `/dev/vdb` o `/dev/sdb` da almeno 4 GiB) — se non hai un disco aggiuntivo sulla VM, puoi creare un disco virtuale di test con un *loop device* (vedi Passo 0).
> - SELinux attivo in modalità `Enforcing` (`getenforce`) e `firewalld` attivo.

---

## Passo 0 (Opzionale) — Creazione di un Disco Virtuale Loop Device (se non hai `/dev/vdb`)

Se la tua VM ha un solo disco, crea un file immagine da 3 GiB ed esponilo come block device `/dev/loop0` (oppure salta questo passo se hai già `/dev/vdb` e sostituisci `/dev/loop0` con `/dev/vdb` nei passi successivi):

```bash
dd if=/dev/zero of=/var/tmp/disk_lab01.img bs=1M count=3072 status=progress
losetup -fP --show /var/tmp/disk_lab01.img
# Annota il device restituito (es. /dev/loop0) e verifica con:
lsblk
```
*(Nota: i loop device non sopravvivono al reboot senza un servizio dedicato; su una VM KVM/VirtualBox è sempre preferibile aggiungere un vero disco virtuale secondario `/dev/vdb` da 4 GiB).*

---

## Passo 1 — Partizionamento GPT del Disco

Sostituisci `DISK=/dev/vdb` con il tuo disco vuoto:

```bash
DISK=/dev/vdb

# 1. Crea tabella partizioni GPT
parted -s "$DISK" mklabel gpt

# 2. Crea partizione 1 da 1.5 GiB per LVM
parted -s "$DISK" mkpart primary 1MiB 1537MiB
parted -s "$DISK" set 1 lvm on

# 3. Crea partizione 2 da 512 MiB per Swap
parted -s "$DISK" mkpart primary linux-swap 1537MiB 2049MiB

# 4. Forza udev e il kernel a registrare subito le nuove partizioni
udevadm settle
lsblk -f "$DISK"
```

---

## Passo 2 — Stack LVM (PV → VG → LV XFS) + Estensione Online + Swap Persistente

### 2.1 Creazione VG con PE Size 16 MiB e LV XFS
```bash
# Crea Physical Volume e Volume Group con Physical Extent da 16 MiB
pvcreate "${DISK}1"
vgcreate -s 16M vg_lab01 "${DISK}1"

# Crea Logical Volume di 40 extents (40 * 16 MiB = 640 MiB)
lvcreate -n lv_web -l 40 vg_lab01

# Formatta in XFS
mkfs.xfs /dev/vg_lab01/lv_web

# Crea il mountpoint e aggiungi la riga in /etc/fstab tramite UUID
mkdir -p /srv/labweb
UUID_WEB=$(blkid -s UUID -o value /dev/vg_lab01/lv_web)
echo "UUID=${UUID_WEB}  /srv/labweb  xfs  defaults  0 0" >> /etc/fstab

systemctl daemon-reload
mount -a
df -hT /srv/labweb
```

### 2.2 Estensione Online di LV + XFS
Ora simula una crescita improvvisa dello storage portando `lv_web` a **1 GiB** senza smontare `/srv/labweb`:
```bash
lvextend -r -L 1G /dev/vg_lab01/lv_web
lvs /dev/vg_lab01/lv_web
df -hT /srv/labweb
```
Osserva che sia `lvs` sia `df -hT` riportano subito ~1.0 GiB grazie al flag `-r` (`--resizefs`).

### 2.3 Attivazione Swap Persistente
```bash
mkswap "${DISK}2"
UUID_SWAP=$(blkid -s UUID -o value "${DISK}2")
echo "UUID=${UUID_SWAP}  none  swap  defaults  0 0" >> /etc/fstab

systemctl daemon-reload
swapon -a
swapon --show
```

---

## Passo 3 — Directory Collaborativa con SGID, Sticky Bit e ACL POSIX

Creiamo il gruppo `webteam`, due utenti (`alice` e `bob`) e una directory collaborativa `/srv/labweb/shared`:

```bash
groupadd webteam
useradd -G webteam alice
useradd -G webteam bob
useradd charlie    # Utente esterno al gruppo webteam

mkdir -p /srv/labweb/shared
chown root:webteam /srv/labweb/shared
chmod 3770 /srv/labweb/shared
```

Ora testa l'ereditarietà del gruppo (SGID) e la protezione in cancellazione (Sticky Bit):
```bash
su - alice -c "touch /srv/labweb/shared/alice_file.txt"
ls -l /srv/labweb/shared/alice_file.txt
# Verifica che il gruppo del file sia 'webteam' (non 'alice'!)

# Verifica che bob NON possa cancellare il file di alice (Sticky Bit)
su - bob -c "rm -f /srv/labweb/shared/alice_file.txt"
# Atteso: Operation not permitted!
```

Ora concedi eccezionalmente a `charlie` (non membro di `webteam`) il solo accesso in **lettura** (`r-x` sulla directory e `r--` sul file) usando le **ACL POSIX**:
```bash
setfacl -m u:charlie:r-x /srv/labweb/shared
setfacl -m u:charlie:r-- /srv/labweb/shared/alice_file.txt
getfacl /srv/labweb/shared/alice_file.txt

# Verifica: charlie può leggere ma NON scrivere
su - charlie -c "cat /srv/labweb/shared/alice_file.txt && echo OK"
su - charlie -c "touch /srv/labweb/shared/charlie.txt"  # Atteso: Permission denied
```

---

## Passo 4 — Servizio HTTP su Porta Custom (`8082/tcp`) con SELinux e Firewalld

1. Installa Apache (`httpd`) e gli strumenti SELinux:
   ```bash
   dnf install -y httpd policycoreutils-python-utils
   ```
2. Crea una pagina di test dentro il nuovo volume XFS `/srv/labweb`:
   ```bash
   echo "<h1>RHCSA Lab 01 - SELinux Enforcing OK!</h1>" > /srv/labweb/index.html
   ```
3. Configura un VirtualHost su porta **`8082`** con `DocumentRoot /srv/labweb`:
   ```bash
   cat <<'EOF' > /etc/httpd/conf.d/lab01.conf
   Listen 8082
   <VirtualHost *:8082>
       DocumentRoot /srv/labweb
       <Directory /srv/labweb>
           Require all granted
       </Directory>
   </VirtualHost>
   EOF
   ```
4. **Prova ad avviare `httpd` PRIMA di configurare SELinux** per osservare l'errore reale:
   ```bash
   systemctl restart httpd
   # FALLISCE! Controlla il motivo reale nei log di audit:
   ausearch -m AVC -ts recent | tail -n 10
   ```
   Vedrai un denial AVC `name_bind` sulla porta `8082`!
5. **Risolvi con SELinux (`semanage port` + `semanage fcontext` + `restorecon`) e `firewalld`**:
   ```bash
   # Consenti a httpd di fare bind sulla porta 8082/tcp
   semanage port -a -t http_port_t -p tcp 8082

   # Etichetta persistentemente /srv/labweb e tutto il contenuto come httpd_sys_content_t
   semanage fcontext -a -t httpd_sys_content_t "/srv/labweb(/.*)?"
   restorecon -Rv /srv/labweb

   # Apri la porta 8082/tcp su firewalld in modo permanente
   firewall-cmd --permanent --add-port=8082/tcp
   firewall-cmd --reload

   # Avvia e abilita httpd
   systemctl enable --now httpd
   ```
6. Verifica il funzionamento:
   ```bash
   ls -Z /srv/labweb/index.html
   ss -tulpn | grep 8082
   curl http://localhost:8082/
   ```

---

## Passo 5 — Configurazione Pratica di `autofs` (Simulazione Locale NFS Loopback)

Per esercitarti su `autofs` anche su una singola VM senza un secondo server NFS, esportiamo temporaneamente `/exports/rhome` via NFS locale (`127.0.0.1`) e montiamolo via `autofs` su `/rhome`:

```bash
# 1. Installa nfs-utils e autofs
dnf install -y nfs-utils autofs

# 2. Prepara un export NFS locale per l'utente remote1
mkdir -p /exports/rhome/remote1
echo "Benvenuto nella home NFS montata via autofs!" > /exports/rhome/remote1/README.txt
echo "/exports/rhome 127.0.0.1(rw,sync,no_root_squash)" > /etc/exports.d/lab01.exports
systemctl enable --now nfs-server
exportfs -rav

# 3. Configura autofs (mappa indiretta wildcard!)
echo "/rhome   /etc/auto.rhome" > /etc/auto.master.d/rhome.autofs
echo "*   -rw,sync,fstype=nfs4   127.0.0.1:/exports/rhome/&" > /etc/auto.rhome
systemctl enable --now autofs
systemctl restart autofs

# 4. Verifica: prima dell'accesso /rhome/remote1 non è montato; appena vi accedi, si monta al volo!
mount | grep rhome
ls -la /rhome/remote1
cat /rhome/remote1/README.txt
mount | grep rhome
```

---

## Verifica Finale (Checklist Post-Reboot)
Se hai usato un vero disco secondario (`/dev/vdb`), esegui `systemctl reboot` e controlla tutti i punti:
- [ ] `getenforce` restituisce `Enforcing`.
- [ ] `df -hT /srv/labweb` mostra il volume LVM XFS da ~1 GiB montato.
- [ ] `swapon --show` mostra la nuova partizione swap attiva.
- [ ] `curl http://localhost:8082/` restituisce `<h1>RHCSA Lab 01 - SELinux Enforcing OK!</h1>`.
- [ ] `ls -la /rhome/remote1` monta automaticamente la directory via `autofs`.
