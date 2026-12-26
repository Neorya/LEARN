# Deep Dive Tecnico RHEL 9 & Playbook Scenari d'Esame (RHCSA EX200)

Questo documento integra i capitoli 01–05 con gli **internals del kernel e di systemd su RHEL 9**, le **matrici decisionali ("Quando usare X vs Y")**, i **file di configurazione completi**, gli **edge-case ad alta frequenza d'esame** e i **playbook di troubleshooting passo-passo** per sbloccare rapidamente situazioni critiche durante le 3 ore dell'EX200.

---

## 1. Architetture e Internals RHEL 9 (Diagrammi ASCII)

### 1.1 Catena di Boot RHEL 9 (UEFI/BLS → `dracut` → `systemd` PID 1) e Punti di Interruzione

```text
+-----------------------------------------------------------------------------+
| 1. Firmware UEFI (/boot/efi/EFI/redhat/grubx64.efi) o BIOS MBR              |
+--------------------------------------+--------------------------------------+
                                       |
                                       v
+-----------------------------------------------------------------------------+
| 2. GRUB2 + BLS (/boot/grub2/grub.cfg + /boot/loader/entries/*.conf)         |
|    Modifica permanente: grubby --update-kernel=ALL --args="..."             |
|    Modifica temporanea: tasto 'e' sulla riga linux -> Ctrl+x                |
+---+--------------------+-----------------------------+----------------------+
    |                    |                             |
    | [rd.break]         | [init=/bin/sh]              | [avvio normale]
    v                    v                             v
+----------------+ +-------------------+ +------------------------------------+
| Initramfs      | | Kernel monta /    | | 3. vmlinuz + initramfs-*.img       |
| switch_root:/# | | ed esegue /bin/sh | |    (systemd in RAM + driver LVM)   |
| /sysroot (ro)  | | come PID 1        | |    Monta rootfs reale su /sysroot  |
| -> remount,rw  | | -> remount,rw /   | +-----------------+------------------+
| -> chroot      | | -> passwd root    |                   | switch-root
| -> passwd root | | -> /.autorelabel  |                   v
| -> /.autorel.  | | -> exec /sbin/init| +------------------------------------+
+----------------+ +-------------------+ | 4. /usr/lib/systemd/systemd (PID 1)|
                                         |    - systemd-fstab-generator       |
                                         |    - local-fs.target (fstab!)      |
                                         |      [SE ERRORE -> emergency.target|
                                         |    - sysinit.target -> basic.target|
                                         |    - default.target (multi-user)   |
                                         +------------------------------------+
```

**Parametri kernel critici da conoscere a memoria in GRUB2:**
- `rd.break`: ferma l'initramfs immediatamente prima dello `switch-root` verso `/sysroot` (usato per reset password di `root`).
- `init=/bin/sh`: bypassa completamente `systemd` avviando direttamente una shell come PID 1 (fallback se `rd.break` richiede `sulogin` o se `systemd` è danneggiato).
- `systemd.unit=rescue.target`: avvia in modalità single-user con filesystem montati e servizi base (richiede password di `root`).
- `systemd.unit=emergency.target`: shell minimale con `/` montato `ro` e **senza** montare `/etc/fstab` (ideale per riparare un `/etc/fstab` rotto conoscendo la password di `root`).
- `enforcing=0`: avvia temporaneamente SELinux in modalità **Permissive** per il solo boot corrente (salvavita se hai dimenticato `touch /.autorelabel` dopo `rd.break`!).

---

### 1.2 Pipeline di Controllo Accessi del Kernel: DAC → ACL → SELinux MAC

Ogni volta che un processo (es. `httpd`, UID `48`, domain `httpd_t`) tenta una syscall (`open()`, `bind()`, `execve()`), il kernel valuta i controlli **in sequenza stretta** — basta **un solo DENY** per bloccare l'operazione:

```text
  Processo (UID=48, GID=48, SELinux Domain=httpd_t)
         |
         v
  [1. DAC — Permessi POSIX UGO + ACL]
      |-- Se UID processo == UID file -> controlla SOLO i bit Owner (ferma qui!)
      |-- Altrimenti se esiste Named User ACL -> controlla (Named User & ACL mask)
      |-- Altrimenti se GID/supp. matchano Group/Named Group -> controlla (Group & mask)
      |-- Altrimenti -> controlla bit Others
      |--> SE NEGATO: EACCES (Permission denied) — SELinux NON viene nemmeno interrogato!
         | (se CONSENTITO)
         v
  [2. SELinux LSM Hook (Access Vector Cache -> Policy DB)]
      |-- Controlla regola TE: allow httpd_t httpd_sys_content_t:file { read open getattr };
      |-- Controlla Booleani attivi (es. httpd_enable_homedirs, httpd_can_network_connect)
      |-- Controlla Categorie MCS (es. container_t:s0:c12,c45 vs container_file_t:s0:c12,c45)
      |--> SE NEGATO:
           - In Enforcing: EACCES + log AVC in /var/log/audit/audit.log
           - In Permissive: CONSENTITO + log AVC (solo audit)
         | (se CONSENTITO)
         v
  [3. Operazione Eseguita dal Kernel]
```

> [!IMPORTANT]
> **Conseguenza pratica per il troubleshooting**: se un utente o servizio riceve `Permission denied` ma `ausearch -m AVC -ts recent` è **vuoto**, il problema **NON è SELinux** (a meno di una rara regola `dontaudit`), bensì **DAC** (permessi UGO, bit `x` mancante su una directory padre, `mask` ACL ristretta, o attributo `chattr +i`).

---

### 1.3 Stack Storage & Device Mapper in RHEL 9

```text
  Disco Fisico/Virtuale:  /dev/vdb (es. 10 GiB)
            |
            v  [parted -s /dev/vdb mklabel gpt && mkpart ...]
  Partizione GPT:         /dev/vdb1 (flag: lvm)     /dev/vdb2 (linux-swap)
            |                                                |
            v  [pvcreate /dev/vdb1]                          v [mkswap]
  Physical Volume (PV):   Header LVM (MDA) + Area PE      Swap Area
            |
            v  [vgcreate -s 16M vg_data /dev/vdb1]
  Volume Group (VG):      Pool di Physical Extents (PE = 16 MiB ciascuno)
            |
            v  [lvcreate -n lv_app -l 50 vg_data]  (50 * 16 MiB = 800 MiB)
  Device Mapper (DM):     /dev/dm-2  <-- symlink --  /dev/vg_data/lv_app
                                     <-- symlink --  /dev/mapper/vg_data-lv_app
            |
            v  [mkfs.xfs /dev/vg_data/lv_app]
  Filesystem + VFS:       Superblock XFS (UUID=...) montato su /srv/app
            |
            v  [/etc/fstab -> systemd-fstab-generator -> srv-app.mount]
  Mount Persistente:      Verificato con: systemctl daemon-reload && mount -a && findmnt --verify
```

---

### 1.4 Architettura Podman Rootless + Systemd User + User Namespaces

```text
  [Host RHEL 9 — PID 1 systemd]
        |
        | (al boot, SENZA login interattivo grazie a: loginctl enable-linger walhalla)
        v
  user@1005.service  (systemd --user per walhalla, UID=1005)
        |  Legge: ~/.config/systemd/user/*.service
        |         ~/.config/containers/systemd/*.container  (generatore Quadlet!)
        v
  conmon (Container Monitor, processo leggero per singolo container)
        |
        v
  crun (OCI Runtime) -> Crea Namespaces isolati:
     +--------------------------------------------------------------------+
     | User Namespace (/etc/subuid & /etc/subgid):                        |
     |   Container UID 0 (root)     ---> Host UID 1005 (walhalla)         |
     |   Container UID 1..65536     ---> Host UID 100000..165535          |
     |                                                                    |
     | Network Namespace (pasta / slirp4netns):                           |
     |   Host Port 8080 (>1024!)    ---> Container Port 80/8080           |
     |                                                                    |
     | Mount Namespace + SELinux MCS:                                     |
     |   Host ~/data (:Z)           ---> Container /var/www/html          |
     |   Label: container_file_t:s0:c100,c200 (esclusiva per container)   |
     +--------------------------------------------------------------------+
```

---

## 2. Matrici Decisionali ("Quando Usare X vs Y")

### 2.1 Boot Recovery: Quale Parametro Kernel Scegliere?

| Metodo | Richiede Password `root`? | `/` montato? | `/etc/fstab` montato? | Quando usarlo all'EX200 |
| :--- | :---: | :---: | :---: | :--- |
| **`rd.break`** | **No** | `/sysroot` (`ro`) | No | **Scelta #1** per resettare la password di `root` sconosciuta |
| **`init=/bin/sh`** | **No** | `/` (`ro`) | No | Fallback se `rd.break` si blocca su `sulogin` o console seriale problematica |
| **`systemd.unit=emergency.target`** | **Sì** | `/` (`ro`) | **No** | Riparare `/etc/fstab` corrotto quando **conosci** la password di `root` |
| **`systemd.unit=rescue.target`** | **Sì** | `/` (`rw`) | **Sì** | Riparare servizi/rete/SELinux quando `/etc/fstab` è sano |
| **`enforcing=0`** | — | Normale | Normale | Recuperare un nodo bloccato dopo `rd.break` senza `/.autorelabel` (poi `restorecon` + `setenforce 1`) |

### 2.2 Storage & Filesystem: XFS vs ext4 vs Stratis vs LVM-VDO

| Criterio | **XFS** | **ext4** | **Stratis** | **LVM Thin / VDO** |
| :--- | :--- | :--- | :--- | :--- |
| **Default RHEL 9** | Sì | No (supportato) | Opzionale (`stratisd`) | Opzionale (`vdo`/`kmod-kvdo`) |
| **Estensione online** | Sì (`lvextend -r` / `xfs_growfs <mnt>`) | Sì (`lvextend -r` / `resize2fs <dev>`) | Automatica (pool-backed) | Sì (thin-pool + LV) |
| **Riduzione (Shrink)** | **NO (impossibile!)** | **Sì** (offline: `umount` + `lvreduce -r`) | No | No (XFS interno) |
| **Riparazione offline** | `xfs_repair /dev/vg/lv` | `e2fsck -f /dev/vg/lv` | `xfs_repair` | Dipende dal FS interno |
| **Opzione `fstab` critica** | `defaults 0 0` | `defaults 0 2` | `defaults,x-systemd.requires=stratisd.service 0 0` | `defaults 0 0` |
| **Quando sceglierlo** | Default per nuovi volumi e prestazioni alte | Obbligatorio se il task richiede **riduzione** o specifica `ext4` | Solo se richiesto esplicitamente dal task | Deduplicazione/compressione (VDO) o over-provisioning (Thin) |

### 2.3 Automount & NFS: `/etc/fstab` vs `autofs` Indiretta vs `autofs` Diretta

| Meccanismo | File Configurazione | Comportamento | Quando usarlo |
| :--- | :--- | :--- | :--- |
| **`/etc/fstab` (NFS)** | `/etc/fstab` con `_netdev,nofail` | Montato permanentemente al boot | Condivisione statica sempre attiva per servizi di sistema |
| **`autofs` Mappa Indiretta** | `/etc/auto.master.d/rhome.autofs` (`/rhome /etc/auto.rhome`) + wildcard `*` e `&` | `autofs` gestisce l'intera directory padre `/rhome`; monta `/rhome/<user>` on-demand | **Home directory NFS** (`/rhome/*`) o più export sotto lo stesso prefisso |
| **`autofs` Mappa Diretta** | `/etc/auto.master.d/direct.autofs` (`/- /etc/auto.direct`) | Monta un **singolo percorso assoluto** (`/mnt/docs/proj`) senza oscurare altri file in `/mnt/docs` | Singoli mountpoint on-demand dentro directory che contengono altri file locali |

### 2.4 Scheduling: `cron` vs `at` vs `systemd.timer`

| Strumento | Frequenza | Recupera job persi a macchina spenta? | Logging | Quando usarlo |
| :--- | :--- | :---: | :--- | :--- |
| **`at`** | Una tantum (*one-shot*) | No | Mail/stdout | Esecuzione singola futura (`at now + 30 minutes`) |
| **`cron`** (`crontab -u` / `/etc/cron.d/`) | Ricorrente (minuto..mese) | No (solo `anacron` per daily/weekly) | `/var/log/cron` | Task ricorrenti classici utente o sistema |
| **`systemd.timer`** | Ricorrente o relativo al boot (`OnBootSec`, `OnCalendar`) | **Sì** con `Persistent=true` | `journalctl -u <unit>` | Precisione al secondo, dipendenze systemd, logging integrato |

### 2.5 SELinux: `semanage fcontext` vs `-e` (Equivalence) vs `restorecon` vs `chcon`

| Comando | Persistente a `restorecon` / reboot? | Caso d'Uso Esatto |
| :--- | :---: | :--- |
| `semanage fcontext -a -t <type> "/dir(/.*)?"` | **Sì** (scrive in `/etc/selinux/targeted/contexts/files/file_contexts.local`) | Assegnare un tipo specifico a una directory custom |
| `semanage fcontext -a -e /var/www /srv/www` | **Sì** (regola di **equivalenza**) | Clonare **tutte** le sotto-regole di `/var/www` (es. `html`, `cgi-bin`) su `/srv/www` in un colpo solo! |
| `restorecon -Rv /srv/www` | Applica le regole su disco | **Sempre obbligatorio** dopo `semanage fcontext` o dopo un `mv` |
| `chcon -t <type> file` | **NO** (solo temporaneo sull'inode) | **Evitare all'esame**, usare solo per test rapidissimi |
| `semanage port -a -t http_port_t -p tcp 82` | **Sì** | Aggiungere una porta non ancora assegnata a nessun tipo SELinux |
| `semanage port -m -t http_port_t -p tcp 8000` | **Sì** | **Modificare** (`-m`) una porta già assegnata a un altro tipo (es. `soundd_port_t` → `http_port_t`) |

### 2.6 Podman Persistenza: `podman generate systemd` vs Quadlet (`.container`)

| Criterio | `podman generate systemd --files --new` | **Quadlet** (`~/.config/containers/systemd/*.container`) |
| :--- | :--- | :--- |
| **Compatibilità RHEL 9** | RHEL 9.0–9.x (deprecato ma funzionante) | Nativo da RHEL 9.2+ (Podman $\ge$ 4.4) |
| **Nome unit generato** | `container-<nome>.service` | `<nomefile>.service` (generato in `/run/user/<UID>/systemd/generator/`) |
| **Attivazione** | `systemctl --user daemon-reload` + `enable --now` | `systemctl --user daemon-reload` + **`start`** (NON `enable`!) |
| **Container manuale preesistente** | Va **creato prima**, poi **fermato e rimosso** | Non serve creare alcun container manuale prima |
| **Scelta d'esame** | Se il task richiede esplicitamente `container-<nome>.service` | Se il task lascia libera scelta o cita Quadlet (più pulito e rapido) |

---

## 3. File di Configurazione Completi di Riferimento (RHEL 9)

### 3.1 `/etc/fstab` Completo Multi-Scenario
```text
# <device/UUID>                             <mountpoint>  <type>  <options>                                     <dump> <pass>
UUID=6c4a12ef-98b2-4e11-a001-123456789abc   /             xfs     defaults                                      0      0
UUID=a1b2c3d4-1111-2222-3333-444455556666   /mnt/db       ext4    defaults,noatime                              0      2
UUID=99887766-aaaa-bbbb-cccc-ddddeeeeffff   none          swap    defaults,pri=10                               0      0
UUID=11223344-5566-7788-99aa-bbccddeeff00   /mnt/stratis  xfs     defaults,x-systemd.requires=stratisd.service  0      0
nfs.example.com:/exports/shared             /mnt/shared   nfs4    defaults,_netdev,nofail                       0      0
```
*Verifica obbligatoria prima di qualsiasi reboot:*
```bash
systemctl daemon-reload
findmnt --verify --verbose
mount -a
swapon -a
```

### 3.2 Keyfile NetworkManager (`/etc/NetworkManager/system-connections/eth0.nmconnection`)
```ini
[connection]
id=eth0
type=ethernet
interface-name=eth0
autoconnect=true

[ipv4]
method=manual
address1=192.168.122.10/24,192.168.122.1
address2=192.168.122.20/24
route1=10.50.0.0/16,192.168.122.254
dns=192.168.122.1;8.8.8.8;
dns-search=example.com;

[ipv6]
method=auto
```
*Applicazione dopo modifica manuale:*
```bash
chmod 600 /etc/NetworkManager/system-connections/eth0.nmconnection
chown root:root /etc/NetworkManager/system-connections/eth0.nmconnection
nmcli connection reload
nmcli connection up eth0
```

### 3.3 Quadlet Avanzato con Volume Gestito e Dipendenze (`~/.config/containers/systemd/`)
```ini
# ~/.config/containers/systemd/webapp.volume
[Volume]
Label=app=ex200
```
```ini
# ~/.config/containers/systemd/webapp.container
[Unit]
Description=WebApp Rootless Container (Quadlet)
After=network-online.target

[Container]
Image=registry.example.com/ubi9/httpd-24:latest
ContainerName=webapp
PublishPort=8080:8080
Environment=APP_MODE=production
# Volume host con :Z (SELinux privato) e :U (chown automatico sull'UID interno del container!)
Volume=/home/walhalla/webdata:/var/www/html:Z,U
# Oppure volume Quadlet gestito:
Volume=webapp.volume:/var/log/httpd:Z

[Service]
Restart=always
TimeoutStartSec=300

[Install]
WantedBy=default.target
```
*Verifica sintassi Quadlet senza avviare nulla (dry-run del generatore!):*
```bash
/usr/libexec/podman/quadlet -dryrun -user
```

### 3.4 `/etc/systemd/journald.conf.d/persistent.conf`
```ini
[Journal]
Storage=persistent
Compress=yes
SystemMaxUse=500M
MaxRetentionSec=1month
```

---

## 4. Playbook di Troubleshooting Passo-Passo (Scenari d'Esame)

### Playbook 1 — Nodo in `Emergency Mode` al Boot (`/etc/fstab` Rotto)
**Sintomo**: al riavvio appare `You are in emergency mode. Give root password for maintenance`.
1. Inserisci la password di `root` (se non la conosci, riavvia con `rd.break` o `init=/bin/sh`).
2. Identifica l'errore esatto nei log del boot corrente:
   ```bash
   journalctl -xb -p err
   ```
3. Rimonta `/` in scrittura (in emergency mode è spesso `ro`):
   ```bash
   mount -o remount,rw /
   ```
4. Controlla dispositivi reali e UUID:
   ```bash
   lsblk -f
   blkid
   ```
5. Correggi `/etc/fstab` (es. UUID errato, typo in `defaults`, mountpoint inesistente, mancanza di `_netdev,nofail` su NFS o `x-systemd.requires=stratisd.service` su Stratis).
6. Valida **prima** di riavviare:
   ```bash
   systemctl daemon-reload
   findmnt --verify
   mount -a
   ```
7. Esci o riavvia: `systemctl default` oppure `systemctl reboot`.

---

### Playbook 2 — Servizio Web (`httpd`) Fallisce Start o Restituisce `403 Forbidden`
**Segui esattamente questi 6 passi in ordine:**
1. **Errore systemd/sintassi Apache**:
   ```bash
   httpd -t
   systemctl status httpd --no-pager -l
   ```
2. **Controllo porta SELinux** (se errore `Permission denied: could not bind to address [::]:PORT`):
   ```bash
   semanage port -l | grep -w http_port_t
   # Se porta libera:
   semanage port -a -t http_port_t -p tcp <PORTA>
   # Se porta già assegnata a un altro tipo (es. "ValueError: Port tcp/8000 already defined"):
   semanage port -m -t http_port_t -p tcp <PORTA>
   ```
3. **Controllo contesti file SELinux** (se `403 Forbidden`):
   ```bash
   ls -Zd /srv/myweb /srv/myweb/index.html
   semanage fcontext -a -t httpd_sys_content_t "/srv/myweb(/.*)?"
   restorecon -Rv /srv/myweb
   ```
4. **Controllo AVC e Booleani** (es. Apache che accede a home directory, NFS o backend DB):
   ```bash
   ausearch -m AVC,USER_AVC -ts recent
   sealert -a /var/log/audit/audit.log | grep -E "SELinux is preventing|setsebool|semanage"
   # Esempi comuni:
   setsebool -P httpd_enable_homedirs on
   setsebool -P httpd_can_network_connect on
   ```
5. **Controllo permessi DAC sull'intero albero di directory**:
   ```bash
   namei -l /srv/myweb/index.html
   ```
   *(Ogni directory padre deve avere il bit `x` per `others` o per il gruppo `apache`!)*
6. **Controllo rete e `firewalld`**:
   ```bash
   ss -tulpn | grep httpd
   firewall-cmd --list-all
   firewall-cmd --permanent --add-port=<PORTA>/tcp && firewall-cmd --reload
   curl -i http://localhost:<PORTA>/
   ```

---

### Playbook 3 — Container Rootless Podman Fallisce o Non Ripartirà al Reboot
**Checklist diagnostica rapida (accedendo SEMPRE via `ssh <utente>@localhost`):**
1. **`Failed to connect to bus`**: sei entrato con `su -` o `sudo -u`. Esci e riconnettiti con `ssh <utente>@localhost`. Verifica `echo $XDG_RUNTIME_DIR` (deve essere `/run/user/<UID>`).
2. **Non parte dopo il reboot**:
   ```bash
   loginctl show-user <utente> -p Linger
   # Se Linger=no:
   loginctl enable-linger <utente>
   ls -l /var/lib/systemd/linger/
   ```
3. **Errore `name is already in use`**: avevi lasciato il container manuale attivo prima di avviare `container-<nome>.service`:
   ```bash
   podman rm -f <nome>
   systemctl --user restart container-<nome>.service
   ```
4. **`Permission denied` dentro il container sul bind mount**:
   - Controlla `:Z` nel mount (`ls -Zd ~/dir` deve mostrare `container_file_t`).
   - Controlla se il processo nel container gira con UID != 0 (es. `1001` o `48`): usa `:Z,U` nel volume oppure `podman unshare chown -R <UID_CONTAINER>:<GID_CONTAINER> ~/dir`.
5. **Unit Quadlet non vista da systemd**:
   ```bash
   /usr/libexec/podman/quadlet -dryrun -user
   systemctl --user daemon-reload
   journalctl --user -u <nome>.service -b
   ```

---

### Playbook 4 — `autofs` Non Monta le Home Directory NFS
1. Controlla che il file in `/etc/auto.master.d/` termini esattamente con **`.autofs`** (es. `rhome.autofs`, MAI `.conf`!).
2. Verifica sintassi e debug live di `autofs` in foreground:
   ```bash
   systemctl stop autofs
   automount -f -v
   # In un altro terminale accedi a /rhome/remoteuser1 e osserva l'errore esatto!
   # Poi premi Ctrl+c e riavvia normalmente:
   systemctl enable --now autofs
   ```
3. Verifica raggiungibilità server NFS ed export:
   ```bash
   showmount -e nfs.example.com
   # Test mount manuale temporaneo per isolare problemi NFS da problemi autofs:
   mount -t nfs4 nfs.example.com:/rhome/remoteuser1 /mnt && umount /mnt
   ```
4. Se il mount funziona ma l'utente non può accedere alla propria home via SSH con SELinux `Enforcing`:
   ```bash
   setsebool -P use_nfs_home_dirs on
   ```

---

### Playbook 5 — Login Bloccato Dopo `rd.break` (Dimenticato `/.autorelabel`)
**Sintomo**: hai resettato la password di `root` con `rd.break`, hai riavviato, ma il login rifiuta la password o torna immediatamente al prompt.
**Recupero rapido in 30 secondi (senza aspettare un secondo autorelabel completo!):**
1. Al menu GRUB2 premi `e`, aggiungi **`enforcing=0`** alla fine della riga `linux` e premi `Ctrl+x`.
2. Il sistema si avvia in modalità `Permissive`: accedi come `root` con la nuova password.
3. Ripristina il contesto di `/etc/shadow` e riattiva subito `Enforcing`:
   ```bash
   ls -Z /etc/shadow          # Mostrerà unlabeled_t!
   restorecon -v /etc/shadow  # Ripristina shadow_t!
   setenforce 1
   getenforce                 # Verifica: Enforcing
   ```

---

### Playbook 6 — Permessi/ACL Apparentemente Corretti Ma `Permission denied`
1. Ispeziona l'intera catena di directory con `namei -l /percorso/completo/file`.
2. Ispeziona le ACL e cerca il commento `#effective:`:
   ```bash
   getfacl /percorso/completo/file
   # Se vedi: user:natasha:rw-   #effective:r--
   # significa che la mask è r-- (spesso dopo un chmod g-w)!
   setfacl -m m::rw- /percorso/completo/file
   ```
3. Controlla se sul file sono attivi attributi estesi filesystem (`i` = immutable, `a` = append-only):
   ```bash
   lsattr /percorso/file
   # Se presente 'i':
   chattr -i /percorso/file
   ```

---

## 5. Edge-Case e Trappole d'Esame EX200 (Tabella Riassuntiva Avanzata)

| Area | Trappola / Edge-Case | Soluzione Esatta |
| :--- | :--- | :--- |
| **NetworkManager** | `nmcli con mod` su una connessione attiva non cambia l'IP fino al riavvio/riattivazione | Esegui sempre `nmcli con up <nome>` (o `nmcli dev reapply <iface>`) |
| **DNF / RPM** | Errore `Failed to download metadata` per cache corrotta o `gpgcheck=1` senza `gpgkey` | Controlla `baseurl` con `curl -I`, imposta `gpgcheck=0` (o `gpgkey=`), poi `dnf clean all && dnf repolist` |
| **LVM** | `vgcreate` ha PE default `4 MiB`; se il task chiede `50 extents` con `PE 16 MiB` e usi `-L 800M` con PE default, il grader controlla `PE Size = 16.00 MiB` e fallisce! | Usa sempre `vgcreate -s 16M <vg> <pv>` e `lvcreate -l 50 -n <lv> <vg>` |
| **SELinux `mv` vs `cp`** | Spostare un file da `/root/index.html` a `/var/www/html/` con `mv` mantiene `admin_home_t` → `403 Forbidden` | Usa `cp` oppure esegui sempre `restorecon -Rv /var/www/html` dopo `mv` |
| **SELinux Port** | `semanage port -a` fallisce con `Port tcp/8000 already defined` | Usa `-m` (`semanage port -m -t http_port_t -p tcp 8000`) |
| **Firewalld** | Modifiche fatte senza `--permanent` spariscono al reboot | Se le hai già applicate a runtime e funzionano, salvale con `firewall-cmd --runtime-to-permanent`! |
| **Utenti & `autofs`** | Creare un utente la cui home è su NFS con `useradd -d /rhome/u1 u1` crea la dir locale e interferisce con `autofs` | Usa `-M` (`--no-create-home`): `useradd -M -d /rhome/u1 u1` |
| **Cron** | Variabile `%` non escapata in `crontab` (cron interpreta `%` come newline!) | Escapa sempre `\%` nei comandi cron (es. `date +\%Y-\%m-\%d`) |
| **Podman** | Immagine tirata da `root` non è visibile dall'utente rootless `walhalla` | Ogni utente ha il proprio storage in `~/.local/share/containers/storage/`: esegui `podman pull`/`build` come `walhalla` |
| **Grubby** | Modificare `/etc/default/grub` su RHEL 9 **non** aggiorna i file BLS senza `grub2-mkconfig` | Su RHEL 9 usa direttamente `grubby --update-kernel=ALL --args="..."` (aggiorna immediatamente `/boot/loader/entries/*.conf`) |
