# Capitolo 99 — Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting LFCS

> **Livello**: *Advanced / Production & Exam Mastery*  
> **Target**: Linux Foundation Certified System Administrator (**LFCS**) su **Ubuntu 22.04/24.04 LTS** (con note cross-distro RHEL/Rocky)  
> **Scopo**: raccogliere in un unico riferimento avanzato gli *internals* del kernel Linux, architetture di sottosistema (diagrammi ASCII), configurazioni complete pronte per la produzione/esame, matrici decisionali ("Quando usare X vs Y"), edge-case nascosti e **playbook di troubleshooting passo-passo** per i guasti più frequenti all'esame pratico.

---

## 1. Internals e Architetture di Sottosistema (Diagrammi ASCII)

### 1.1 Flusso di Boot Completo: UEFI/BIOS $\rightarrow$ GRUB2 $\rightarrow$ `initramfs` $\rightarrow$ `systemd`

Capire esattamente dove si blocca il boot permette di decidere in 10 secondi se intervenire su GRUB2, `initramfs`, `/etc/crypttab`, `/etc/fstab` o sulle unit `systemd`.

```text
+-------------------+     +------------------------+     +-------------------------------+
|  UEFI / BIOS FW   | --> |        GRUB2           | --> |   Linux Kernel (vmlinuz)      |
|  ESP: /boot/efi   |     |  /boot/grub/grub.cfg   |     |   Decompressione in RAM       |
|  (grubx64.efi)    |     |  (da /etc/default/grub)|     |   Monta initrd.img (tmpfs)    |
+-------------------+     +------------------------+     +-------------------------------+
                                                                        |
                                                                        v
+-----------------------------------------------------------------------+----------------+
|  FASE EARLY USERSPACE (initramfs / initrd.img)                                         |
|  1. Carica moduli kernel critici (nvme, virtio_blk, ext4, xfs, dm-mod, dm-crypt, md)   |
|  2. Assembla Software RAID (mdadm.conf copiato dentro initramfs!)                      |
|  3. Sblocca root cifrata LUKS (crypttab) e attiva LVM (vgchange -ay)                   |
|  4. Monta root FS reale su /root (ro) ed esegue switch_root / pivot_root               |
+-----------------------------------------------------------------------+----------------+
                                                                        |
                                                                        v
+-----------------------------------------------------------------------+----------------+
|  FASE USERSPACE (PID 1: /lib/systemd/systemd)                                          |
|  local-fs-pre.target -> systemd-fstab-generator -> local-fs.target (/etc/fstab!)       |
|         |                                                                              |
|         v                                                                              |
|  sysinit.target -> basic.target -> network-pre.target -> network.target                |
|         |                                                      |                       |
|         v                                                      v                       |
|  multi-user.target (servizi server, sshd, nginx, timers)  network-online.target        |
|         |                                                                              |
|         v                                                                              |
|  default.target (symlink -> multi-user.target o graphical.target)                      |
+----------------------------------------------------------------------------------------+
```

**Comandi di diagnostica boot `systemd-analyze`**:
```bash
systemd-analyze time                         # Tempo speso in firmware, loader, kernel, userspace
systemd-analyze blame | head -n 15           # Servizi piu lenti all'avvio
systemd-analyze critical-chain               # Catena critica di dipendenze che ritarda il boot
systemd-analyze verify /etc/systemd/system/mia.service   # Controlla errori sintassi/dipendenze unit
```

---

### 1.2 Flusso Pacchetti nel Kernel: Netfilter / `nftables` Hooks e Priorità

In `nftables` (e `iptables-nft`), ogni hook del kernel viene attraversato in ordine di **priorità numerica crescente** (valori negativi = eseguiti prima). Conoscere le priorità standard evita conflitti tra NAT, filtering e conntrack.

```text
                                 [ NIC Ingress ]
                                        |
                                        v
                        +-------------------------------+
                        |  ingress (prio -450 / 0)      |  <-- Solo family 'netdev' (filtro ultra-precoce)
                        +-------------------------------+
                                        |
                                        v
                        +-------------------------------+
                        |  prerouting                   |
                        |   - raw        (prio -300)    |  <-- NOTRACK (bypass conntrack)
                        |   - mangle     (prio -150)    |  <-- Modifica TOS/mark
                        |   - dstnat     (prio -100)    |  <-- DNAT / Port Forwarding (prima del routing!)
                        +-------------------------------+
                                        |
                                        v
                                { Routing Decision }
                                 /                \
               [Destinazione Locale]            [Destinazione Esterna: ip_forward=1]
                       |                                        |
                       v                                        v
        +-----------------------------+          +-----------------------------+
        |  input                      |          |  forward                    |
        |   - mangle     (prio -150)  |          |   - mangle     (prio -150)  |
        |   - filter     (prio   0)   |          |   - filter     (prio   0)   |
        +-----------------------------+          +-----------------------------+
                       |                                        |
                       v                                        |
              [ Processo Locale ]                               |
                       |                                        |
                       v                                        |
        +-----------------------------+                         |
        |  output                     |                         |
        |   - raw        (prio -300)  |                         |
        |   - mangle     (prio -150)  |                         |
        |   - dstnat     (prio -100)  |                         |
        |   - filter     (prio   0)   |                         |
        +-----------------------------+                         |
                       |                                        |
                       +-------------------+--------------------+
                                           |
                                           v
                        +-------------------------------+
                        |  postrouting                  |
                        |   - mangle     (prio -150)    |
                        |   - srcnat     (prio +100)    |  <-- SNAT / MASQUERADE (dopo il routing!)
                        +-------------------------------+
                                           |
                                           v
                                  [ NIC Egress ]
```

---

### 1.3 Stack Storage Linux: VFS $\rightarrow$ Page Cache $\rightarrow$ Device-Mapper $\rightarrow$ Block Layer

```text
+----------------------------------------------------------------------+
|  Userspace Process (open, read, write, fsync)                        |
+----------------------------------------------------------------------+
                                  |  syscall
                                  v
+----------------------------------------------------------------------+
|  VFS (Virtual File System): dentry cache, inode cache, mount table   |
+----------------------------------------------------------------------+
                                  |
                                  v
+----------------------------------------------------------------------+
|  Page Cache (RAM)  <-- vm.dirty_ratio / vm.swappiness / sync         |
+----------------------------------------------------------------------+
                                  |
                                  v
+----------------------------------------------------------------------+
|  Filesystem Driver (ext4 / xfs / btrfs / tmpfs / nfs)                |
+----------------------------------------------------------------------+
                                  |  struct bio
                                  v
+----------------------------------------------------------------------+
|  Device-Mapper (dm-linear/LVM, dm-thin, dm-snapshot, dm-crypt/LUKS)  |
+----------------------------------------------------------------------+
                                  |
                                  v
+----------------------------------------------------------------------+
|  MD Layer (Software RAID: md0 -> raid1 / raid5 / raid10)             |
+----------------------------------------------------------------------+
                                  |
                                  v
+----------------------------------------------------------------------+
|  Block Layer & I/O Scheduler (mq-deadline, bfq, none per NVMe)       |
|  Device Drivers: nvme0n1, sda, vda, loop0                            |
+----------------------------------------------------------------------+
```

---

### 1.4 Gerarchia `cgroups v2` sotto `systemd`

Su Ubuntu 22.04/24.04 LTS il kernel usa **cgroups v2 (unified hierarchy)** montato in `/sys/fs/cgroup/`. `systemd` organizza tutti i processi in tre tipi di unità di controllo risorse:
- **`.slice`**: contenitore gerarchico di risorse (`system.slice`, `user.slice`, `machine.slice`).
- **`.service`**: daemon gestito da `systemd` dentro una slice.
- **`.scope`**: processi avviati esternamente (es. sessioni SSH utente, container) raggruppati da `systemd`.

```text
/sys/fs/cgroup/  (root slice -.slice)
 ├── init.scope             (PID 1: systemd)
 ├── system.slice           (Servizi di sistema)
 │    ├── ssh.service
 │    ├── nginx.service     (CPUQuota=50%, MemoryMax=512M)
 │    └── apps.slice        (Custom slice: MemoryHigh=1G, MemoryMax=2G)
 │         └── worker.service
 ├── user.slice             (Sessioni utente interattive)
 │    └── user-1000.slice
 │         ├── session-3.scope
 │         └── user@1000.service
 └── machine.slice          (VM KVM/libvirt e container)
```

---

### 1.5 Valutazione dello Stack PAM (`/etc/pam.d/*`)

Ogni riga PAM ha struttura: `<type> <control> <module-path> [module-arguments]`.

```text
Richiesta Login (sshd / login / su / sudo)
   |
   +--> [1] auth     (Chi sei? password, key, faillock, TOTP)
   +--> [2] account  (Puoi entrare ora? scadenza, orario, nologin)
   +--> [3] password (Cambio password: pam_pwquality, pam_unix)
   +--> [4] session  (Setup/Teardown ambiente: pam_limits, pam_mkhomedir, pam_systemd)
```

| Control Flag | Se il modulo **riesce (OK)** | Se il modulo **fallisce (FAIL)** |
| :--- | :--- | :--- |
| **`required`** | Continua al modulo successivo | Continua fino alla fine dello stack, ma l'esito finale sarà **DENY** |
| **`requisite`** | Continua al modulo successivo | **Interrompe immediatamente** e restituisce **DENY** |
| **`sufficient`** | **Interrompe immediatamente** e restituisce **ALLOW** (se nessun `required` precedente è fallito) | Ignora il fallimento e continua al modulo successivo |
| **`optional`** | Continua | Ignora il fallimento (determinante solo se è l'unico modulo dello stack) |
| **`include`** | Inserisce le righe di un altro file PAM (es. `common-auth`) | — |

---

## 2. Configurazioni Complete Pronte per Produzione ed Esame

### 2.1 Netplan Avanzato: LACP Bonding (802.3ad) + VLAN 802.1Q + Policy Routing

File `/etc/netplan/10-prod-bond-vlan.yaml` (`chmod 600`):
```yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    ens33: {}
    ens34: {}
  bonds:
    bond0:
      interfaces: [ens33, ens34]
      parameters:
        mode: 802.3ad
        lacp-rate: fast
        mii-monitor-interval: 100
        transmit-hash-policy: layer3+4
  vlans:
    vlan100:
      id: 100
      link: bond0
      addresses: [10.100.0.10/24]
      routes:
        - to: default
          via: 10.100.0.1
          table: 100
      routing-policy:
        - from: 10.100.0.0/24
          table: 100
          priority: 200
      nameservers:
        addresses: [10.100.0.53, 1.1.1.1]
        search: [prod.internal]
```
Verifiche:
```bash
sudo netplan generate && sudo netplan try
cat /proc/net/bonding/bond0
ip -d link show vlan100
ip rule show
ip route show table 100
```

---

### 2.2 `nftables` Completo: Firewall Stateful + Set Dinamici + Rate-Limiting + NAT/Masquerade

File `/etc/nftables.conf`:
```nft
#!/usr/sbin/nft -f
flush ruleset

define WAN_IF = "ens33"
define LAN_IF = "ens34"
define LAN_NET = 10.50.0.0/24

table inet filter {
    set trusted_admins {
        type ipv4_addr
        flags interval
        elements = { 192.168.50.0/24, 10.50.0.10 }
    }

    set ssh_ratelimit {
        type ipv4_addr
        flags dynamic,timeout
        timeout 1m
    }

    chain input {
        type filter hook input priority 0; policy drop;

        iifname "lo" accept
        ct state established,related accept
        ct state invalid drop

        # ICMP base (ping, MTU discovery)
        ip protocol icmp icmp type { echo-request, destination-unreachable, time-exceeded } limit rate 10/second accept
        ip6 nexthdr icmpv6 accept

        # SSH solo da admin fidati oppure con rate-limit globale (max 5 conn/min per IP)
        ip saddr @trusted_admins tcp dport 22 accept
        tcp dport 22 ct state new add @ssh_ratelimit { ip saddr limit rate over 5/minute } counter drop
        tcp dport 22 accept

        # Web pubblico
        tcp dport { 80, 443 } accept

        # Logga e scarta il resto (con rate-limit per non saturare i log!)
        limit rate 5/minute log prefix "NFT-INPUT-DROP: " flags all counter drop
    }

    chain forward {
        type filter hook forward priority 0; policy drop;
        ct state established,related accept
        iifname $LAN_IF oifname $WAN_IF ip saddr $LAN_NET accept
    }

    chain output {
        type filter hook output priority 0; policy accept;
    }
}

table ip nat {
    chain prerouting {
        type nat hook prerouting priority -100; policy accept;
        # DNAT / Port Forwarding: traffico WAN:8080 -> host interno 10.50.0.20:80
        iifname $WAN_IF tcp dport 8080 dnat to 10.50.0.20:80
    }

    chain postrouting {
        type nat hook postrouting priority 100; policy accept;
        # SNAT / Masquerade per uscita LAN verso WAN (richiede net.ipv4.ip_forward=1!)
        oifname $WAN_IF ip saddr $LAN_NET masquerade
    }
}
```
Comandi di validazione e gestione:
```bash
sudo nft -c -f /etc/nftables.conf          # Dry-run sintattico (OBBLIGATORIO)
sudo nft -f /etc/nftables.conf             # Caricamento atomico!
sudo systemctl enable --now nftables
sudo nft list ruleset -a                   # Mostra handle numerici per delete mirato
sudo nft add element inet filter trusted_admins { 203.0.113.10 }
```

---

### 2.3 `systemd` Unit con Resource Control (`cgroups v2`) e Sandboxing / Hardening

File `/etc/systemd/system/apps.slice`:
```ini
[Unit]
Description=Custom Slice for Application Services
Before=slices.target

[Slice]
CPUQuota=150%
MemoryHigh=1G
MemoryMax=1536M
TasksMax=256
```

File `/etc/systemd/system/secure-api.service`:
```ini
[Unit]
Description=Hardened Production API Service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
Slice=apps.slice
User=apiuser
Group=apiuser
WorkingDirectory=/srv/api
ExecStart=/usr/bin/python3 /srv/api/main.py
Restart=on-failure
RestartSec=3s
StartLimitIntervalSec=60
StartLimitBurst=5

# Resource Control (cgroups v2)
CPUQuota=50%
MemoryMax=256M
IOWeight=200
LimitNOFILE=16384

# Sandboxing & Hardening (verificabile con systemd-analyze security)
NoNewPrivileges=true
PrivateTmp=true
PrivateDevices=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/var/lib/api /var/log/api
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE
ProtectKernelTunables=true
ProtectKernelModules=true
RestrictNamespaces=true

[Install]
WantedBy=multi-user.target
```
Verifiche:
```bash
sudo systemctl daemon-reload && sudo systemctl enable --now secure-api.service
systemd-analyze security secure-api.service        # Punteggio di esposizione (0.0 = max hardening)
systemctl show secure-api.service -p Slice -p MemoryMax -p CPUQuota
systemd-cgtop -n 1                                 # Uso risorse per cgroup
```
*(Nota: `AmbientCapabilities=CAP_NET_BIND_SERVICE` consente a un utente non-root come `apiuser` di fare bind sulle porte privilegiate `< 1024`, es. `80`/`443`, senza bisogno di SUID o `root`!)*

---

### 2.4 `chrony` (Server + Client NTP) e `rsyslog` (Forwarding Remoto)

**Chrony (`/etc/chrony/chrony.conf`)**:
```conf
# Pool NTP upstream con iburst (sincronizzazione iniziale rapida)
pool 2.ubuntu.pool.ntp.org iburst maxsources 4
server ntp.corp.local iburst prefer

# File di drift e step iniziale se l'offset > 1 secondo nei primi 3 aggiornamenti
driftfile /var/lib/chrony/chrony.drift
makestep 1.0 3
rtcsync

# Abilitare la macchina come server NTP per la subnet interna (opzionale)
allow 10.50.0.0/24
local stratum 10
```
```bash
sudo systemctl restart chrony
chronyc tracking          # Offset, stratum, reference ID
chronyc sources -v        # ^* = sorgente attualmente sincronizzata, ^? = irraggiungibile
chronyc makestep          # Forza allineamento immediato dell'orologio
```

**Rsyslog Forwarding TCP (`/etc/rsyslog.d/50-remote.conf`)**:
```conf
# Sintassi RainerScript moderna: inoltra authpriv e errori via TCP (@@) con coda su disco
authpriv.* action(
    type="omfwd"
    target="10.50.0.50"
    port="514"
    protocol="tcp"
    queue.type="LinkedList"
    queue.filename="fwdRule1"
    action.resumeRetryCount="-1"
)
# Sintassi legacy equivalente:
# authpriv.* @@10.50.0.50:514   (@@ = TCP, @ = UDP)
```
Validazione: `sudo rsyslogd -N1 && sudo systemctl restart rsyslog`.

---

## 3. Matrici Decisionali ("Quando Usare X vs Y")

### 3.1 Firewall: `ufw` vs `nftables` vs `iptables`

| Criterio | `ufw` | `nftables` | `iptables` (`iptables-nft`) |
| :--- | :--- | :--- | :--- |
| **Livello di astrazione** | Alto (wrapper semplificato) | Nativo kernel moderno | Legacy (oggi tradotto in nft) |
| **Sintassi / Velocità all'esame** | Rapidissima per regole base (`allow`/`deny`/`limit`) | Potente, atomica, leggibile | Verbosa, non atomica |
| **NAT / DNAT / Masquerade** | Scomodo (richiede editing manuale di `/etc/ufw/before.rules`) | **Ideale** (`table ip nat`) | Supportato (`-t nat`) |
| **Set dinamici & Rate-limit avanzato** | Solo `ufw limit` base | **Nativo** (`set`, `map`, `meter`) | Richiede `ipset` esterno |
| **Quando sceglierlo in LFCS** | Regole host semplici (apri/chiudi porte, subnet) se non specificato diversamente | Firewall complessi, router/NAT, o quando richiesto esplicitamente | Solo se il task nomina esplicitamente `iptables` |

---

### 3.2 Pianificazione: `cron` vs `systemd.timer` vs `at`

| Criterio | `cron` (`/etc/cron.d/`, `crontab`) | `systemd.timer` | `at` |
| :--- | :--- | :--- | :--- |
| **Tipo di esecuzione** | Ricorrente (minuto $\rightarrow$ anno) | Ricorrente o relativa al boot (`OnBootSec`) | **Una tantum** (one-shot) |
| **Recupero job mancati a PC spento** | No (richiede `anacron`) | **Sì** (`Persistent=true`) | Sì (se scaduto al boot) |
| **Logging centralizzato** | Mail/syslog (spesso perso senza MTA) | **Nativo in `journalctl -u`** | Mail locale |
| **Controllo risorse / dipendenze** | Nessuno | **Completo** (`After=`, `MemoryMax=`, `User=`) | Nessuno |
| **Granularità** | Minuti | **Secondi / Microsecondi** + `RandomizedDelaySec` | Minuti |

---

### 3.3 Filesystem Linux: `ext4` vs `xfs` vs `btrfs`

| Caratteristica | `ext4` | `xfs` | `btrfs` |
| :--- | :--- | :--- | :--- |
| **Estensione online** | Sì (`resize2fs /dev/...`) | Sì (`xfs_growfs /mnt/...`) | Sì (`btrfs fs resize`) |
| **Riduzione (Shrink)** | **Sì** (solo **offline** dopo `e2fsck -f`) | **MAI supportata!** | **Sì** (anche online) |
| **Snapshot / CoW nativi** | No (usa LVM snapshot) | No (reflink solo per file) | **Sì** (subvolume + snapshot) |
| **Allocazione inode** | Fissa alla creazione (`mkfs.ext4 -N/-i`) | **Dinamica** (quasi impossibile esaurire inode) | Dinamica |
| **Riparazione** | `e2fsck -f` (smontato) | `xfs_repair` (smontato) | `btrfs scrub` (online) / `check` |
| **Best fit** | Uso generale, `/boot`, volumi che potrebbero ridursi | File di grandi dimensioni, DB ad alto throughput | Snapshot frequenti, checksum dati |

---

### 3.4 Storage Layering: `mdadm` RAID vs LVM vs LVM-RAID

| Esigenza | Strumento Consigliato | Motivo Tecnico |
| :--- | :--- | :--- |
| Ridondanza dischi + flessibilità volumi/resize | **`mdadm` (sotto) + LVM (sopra)** | Stack standard LFCS: RAID protegge il PV, LVM gestisce LV/snapshot/resize. |
| Aggiungere cifratura a dati ridondati | **`mdadm` $\rightarrow$ LUKS $\rightarrow$ LVM** | Cifri una volta sola l'array RAID, poi crei multipli LV cifrati con una sola passphrase! |
| Ridimensionamento elastico senza ridondanza | **Solo LVM** | Aggiungi nuovi dischi con `vgextend` e allarghi a caldo con `lvextend -r`. |
| Evacuare un disco fisico prima di rimuoverlo | **`pvmove /dev/sdb1 && vgreduce vg /dev/sdb1`** | Sposta i Physical Extents online su altri PV dello stesso VG senza downtime. |

---

### 3.5 Virtualizzazione e Isolamento: Docker vs Podman vs KVM (`virsh`)

| Criterio | Docker | Podman | KVM / `libvirt` (`virsh`) |
| :--- | :--- | :--- | :--- |
| **Isolamento** | Kernel condiviso (namespaces + cgroups) | Kernel condiviso (namespaces + cgroups) | **Kernel separato** (hypervisor hardware) |
| **Architettura** | Client-Server (`dockerd` root daemon) | **Daemonless** (fork/exec diretto, **rootless** nativo) | Hypervisor `qemu-kvm` + `libvirtd` |
| **Overhead RAM/Avvio** | MB / millisecondi | MB / millisecondi | Centinaia di MB / secondi |
| **Integrazione `systemd`** | Restart policy del daemon | Quadlet / `podman generate systemd` | `virsh autostart <vm>` |
| **Quando usarlo** | Microservizi Linux, deploy rapidi OCI | Container sicuri senza daemon root | OS diversi (Windows/altri kernel), isolamento forte |

---

### 3.6 Link & Mount: Hard Link vs Soft Link vs Bind Mount

| Operazione | Hard Link (`ln`) | Soft Link (`ln -s`) | Bind Mount (`mount --bind`) |
| :--- | :---: | :---: | :---: |
| Funziona su directory | No | Sì | **Sì** |
| Attraversa filesystem | No | Sì | **Sì** |
| Funziona dentro `chroot` / SFTP jail | Sì (stesso FS) | Si rompe se punta fuori dal chroot | **Sì** (soluzione standard!) |
| Persistente al reboot | Sì (su FS) | Sì (su FS) | Richiede voce `bind` in `/etc/fstab` |

---

## 4. Comandi Avanzati e Sintassi Esatta (Cheat-Sheet di Precisione)

### 4.1 `ss` e `tcpdump` con Filtri Avanzati
```bash
# ss: filtrare per stato e porta sorgente/destinazione
ss -tulpn                                           # Tutte le porte TCP/UDP in ascolto con PID
ss -tan state established '( dport = :443 or sport = :443 )'
ss -s                                               # Statistiche aggregate socket (ottimo per SYN flood)

# tcpdump: espressioni BPF (Berkeley Packet Filter)
sudo tcpdump -i any -nn 'tcp port 80 and host 10.50.0.10'
sudo tcpdump -i ens33 -nn -c 20 'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'  # Solo pacchetti SYN e RST
sudo tcpdump -i ens33 -nn -A -s 0 'port 80'         # Mostra payload ASCII HTTP in chiaro
sudo tcpdump -r capture.pcap -nn 'icmp'             # Analizza un file pcap salvato
```

### 4.2 LVM Avanzato: `pvmove`, `vgreduce`, Thin Pool, Ripristino Metadati
```bash
# Evacuare e rimuovere un disco fisico /dev/sdb1 dal VG vg_data senza downtime
sudo pvmove /dev/sdb1                   # Sposta tutti i PE allocati su altri PV liberi del VG
sudo vgreduce vg_data /dev/sdb1         # Rimuove il PV dal VG
sudo pvremove /dev/sdb1                 # Cancella le label LVM dal disco

# Ispezionare layout PE -> LV dettagliato
sudo lvs -a -o +devices,segtype,data_percent

# Backup e ripristino metadati LVM (/etc/lvm/backup/ e /etc/lvm/archive/)
sudo vgcfgbackup vg_data
sudo vgcfgrestore --list vg_data
```

### 4.3 `mdadm` Avanzato: Assemblaggio, Grow e Pulizia Superblock
```bash
# Riassemblare un array esistente (es. dopo boot in rescue)
sudo mdadm --assemble --scan

# Espandere un RAID 1 da 2 a 3 dischi (aggiunge una 3a replica!)
sudo mdadm --manage /dev/md0 --add /dev/sdd1
sudo mdadm --grow /dev/md0 --raid-devices=3

# Pulizia DEFINITIVA di un disco ex-RAID prima di riutilizzarlo (altrimenti il kernel lo riassembla!)
sudo mdadm --stop /dev/md0
sudo mdadm --zero-superblock /dev/sdb1 /dev/sdc1
sudo wipefs -a /dev/sdb1 /dev/sdc1
```

### 4.4 `tar` Avanzato con ACL, Extended Attributes e Incrementali
```bash
# Preservare ACL, xattr (es. SELinux/capabilities) e permessi numerici
sudo tar --acls --xattrs --numeric-owner -cJpf /backup/srv_full.tar.xz /srv

# Backup incrementale (livello 0, poi livello 1 usando lo snapshot file .snar)
sudo tar -czf /backup/lvl0.tar.gz -g /backup/snapshot.snar /srv/data
sudo tar -czf /backup/lvl1.tar.gz -g /backup/snapshot.snar /srv/data
```

### 4.5 `apt` / `dpkg` Avanzato: Recovery, Pinning e Ricerca File Non Installati
```bash
# Riparare dipendenze rotte o configurazione interrotta
sudo dpkg --configure -a
sudo apt --fix-broken install

# Estrarre un file da un .deb senza installarlo
dpkg-deb -x pacchetto.deb /tmp/extracted

# Vedere tutte le versioni disponibili e la priorita dei repository
apt-cache policy nginx

# Reinstallare un pacchetto ripristinando i file di config mancanti in /etc
sudo apt-get -o Dpkg::Options::="--force-confmiss" install --reinstall nginx-common
```

---

## 5. Playbook di Troubleshooting Passo-Passo (Scenari Reali d'Esame)

### Playbook 1 — Disco Pieno (`No space left on device`) ma `df -h` Mostra Spazio Libero!

**Sintomo**: un'applicazione restituisce `ENOSPC: No space left on device`, ma `df -h` mostra solo il 45% utilizzato.

**Diagnosi passo-passo**:
1. **Controlla gli inode** (causa n. 1: milioni di piccoli file in `/var/spool` o `/tmp`):
   ```bash
   df -i
   # Se IUse% == 100%, trova la directory colpevole:
   sudo find /var -xdev -printf '%h\n' | sort | uniq -c | sort -rn | head -n 10
   ```
2. **Controlla file eliminati ma ancora aperti da un processo** (`deleted` in `lsof`):
   *In Linux, `rm` rimuove solo la directory entry; i blocchi disco vengono liberati solo quando l'ultimo processo chiude il File Descriptor!*
   ```bash
   sudo lsof +L1                       # Elenca file con link count < 1 ancora aperti
   # Alternativa senza lsof:
   sudo find /proc/*/fd -ls 2>/dev/null | grep '(deleted)'
   ```
   **Risoluzione senza uccidere il processo (se critico)** oppure riavviando il servizio:
   ```bash
   # Soluzione pulita: ricarica/riavvia il servizio che tiene aperto il log eliminato
   sudo systemctl reload nginx    # oppure restart
   # Soluzione d'emergenza (tronca il FD a 0 byte senza riavviare):
   sudo truncate -s 0 /proc/<PID>/fd/<FD_NUM>
   ```
3. **Controlla blocchi riservati a `root` su `ext4`** (default 5% riservato a UID 0):
   ```bash
   sudo tune2fs -l /dev/vg_data/lv_app | grep -E 'Block count|Reserved block'
   # Riduci la riserva all'1% su un volume solo dati:
   sudo tune2fs -m 1 /dev/vg_data/lv_app
   ```

---

### Playbook 2 — Servizio `systemd` in Stato `failed` o `activating (auto-restart)`

**Diagnosi passo-passo**:
```bash
# 1. Ispeziona stato, codice di uscita (status=203/EXEC, 217/USER, 1/FAILURE...) e ultime righe
systemctl status <servizio> --no-pager -l

# 2. Leggi i log completi dell'ultima esecuzione
journalctl -u <servizio> -n 50 --no-pager

# 3. Controlla la unit effettiva (inclusi eventuali drop-in nascosti!)
systemctl cat <servizio>
systemd-analyze verify /etc/systemd/system/<servizio>.service
```

**Tabella Decodifica Exit Code `systemd` (oro puro all'esame!)**:

| Exit Code `systemd` | Significato Esatto | Azione Correttiva |
| :--- | :--- | :--- |
| **`203/EXEC`** | Binario in `ExecStart` non trovato, non eseguibile (`chmod +x`), shebang `#!/bin/bash` sbagliato o spazio/CR Windows (`\r`) | Verifica path assoluto, `chmod +x`, `file <script>`, `dos2unix` |
| **`200/CHDIR`** | `WorkingDirectory=` non esiste o non è accessibile dall'utente | Crea directory o correggi permessi/ownership |
| **`217/USER`** | Utente specificato in `User=` non esiste in `/etc/passwd` | Crea utente con `useradd` o correggi typo |
| **`226/NAMESPACE`** | Fallimento setup sandboxing (`ReadWritePaths=` inesistente con `ProtectSystem=strict`) | Crea il percorso o rimuovi path inesistente |
| **`start-limit-hit`** | Troppi riavvii falliti nell'intervallo `StartLimitIntervalSec` | Risolvi la causa, poi esegui `systemctl reset-failed <servizio>` |

---

### Playbook 3 — Boot Bloccato in `Emergency Mode` (Errore `/etc/fstab` o `/etc/crypttab`)

**Sintomo**: al riavvio il sistema si ferma con *"You are in emergency mode. Give root password for maintenance"*.

**Risoluzione passo-passo**:
1. Inserisci la password di `root` e ispeziona il motivo del fallimento:
   ```bash
   journalctl -xb -p err
   ```
2. Rimonta `/` in lettura-scrittura se è in `ro`:
   ```bash
   mount -o remount,rw /
   ```
3. Verifica `/etc/fstab` e `/etc/crypttab`:
   ```bash
   blkid                           # Confronta UUID reali con quelli scritti in fstab/crypttab
   findmnt --verify                # Segnala esattamente la riga errata in /etc/fstab!
   ```
4. Correggi il typo (o aggiungi `nofail` per dischi opzionali), ricarica e testa:
   ```bash
   systemctl daemon-reload
   mount -a
   systemctl default               # Riprende il boot normale verso multi-user.target (o reboot)
   ```

---

### Playbook 4 — SSH `Permission denied (publickey)` o Connessione Rifiutata

**Diagnosi sistematica (Lato Client + Lato Server)**:
1. **Test porta TCP**: `nc -zv <IP> 22`
   - *Connection refused*: `sshd` non è attivo o ascolta su un'altra porta (`ss -tulpn | grep sshd`).
   - *Timeout*: firewall (`ufw`/`nftables`) o routing bloccato.
2. **Debug verboso lato client**: `ssh -vvv user@host` (verifica quale chiave viene offerta e se il server rifiuta `publickey` o `password`).
3. **Log lato server**: `journalctl -u ssh -n 30 --no-pager` (o `/var/log/auth.log`).
4. **Checklist cause più frequenti**:
   - **Permessi sbagliati**: `chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys` (e la home directory `~` **non** deve essere scrivibile da `group`/`others`: `chmod go-w ~`!).
   - **Ownership sbagliata**: `chown -R user:user /home/user/.ssh`.
   - **Drop-in `sshd_config.d/`**: controlla `sshd -T -C user=alice,host=127.0.0.1,addr=127.0.0.1 | grep -E 'pubkey|password|allowusers|permitroot'`.
   - **Account bloccato o scaduto**: controlla `chage -l user` e `/etc/shadow` (campo 8 scadenza) e shell in `/etc/passwd` (`/usr/sbin/nologin` impedisce il login!).

---

### Playbook 5 — Troubleshooting Connettività di Rete (Bottom-Up L1 $\rightarrow$ L7)

```bash
# Layer 1-2: Interfaccia UP? Carrier presente? Indirizzo MAC/ARP risolto?
ip -br link show
ip neigh show

# Layer 3: IP assegnato correttamente? Rotta verso la destinazione presente?
ip -br addr show
ip route get <DEST_IP>
ping -c 3 <GATEWAY_IP>

# Layer 4: Il servizio ascolta sull'IP giusto (0.0.0.0 vs 127.0.0.1)? Firewall blocca?
ss -tulpn | grep <PORT>
sudo nft list ruleset | grep -E 'drop|reject|<PORT>'
nc -zv <DEST_IP> <PORT>

# Layer 7 / DNS: Risoluzione nomi e risposta applicativa
getent hosts <HOSTNAME>
resolvectl status
curl -v http://<HOSTNAME>:<PORT>/
```

---

### Playbook 6 — Processi Zombie (`Z`), Uninterruptible (`D`) e OOM Killer

- **Processo Zombie (`Z`)**: non consuma CPU né RAM, occupa solo uno slot nella process table. `kill -9 <ZOMBIE_PID>` **non ha effetto** perché è già morto!
  ```bash
  # Trova il PPID (padre) dello zombie:
  ps -eo pid,ppid,stat,comm | awk '$3 ~ /^Z/'
  # Invia SIGCHLD al padre (o riavvia il servizio padre se bloccato):
  kill -CHLD <PPID>
  ```
- **Processo in Uninterruptible Sleep (`D`)**: bloccato in una syscall di I/O (es. mount NFS morto o disco guasto). Non risponde a `SIGKILL`.
  - Verifica se un mount NFS è bloccato (`mount | grep nfs`, `dmesg | tail`) e smonta con `umount -l` (*lazy*) o `umount -f` (*force*).
- **OOM Killer**: se un processo scompare all'improvviso senza errori applicativi, controlla il ring buffer del kernel:
  ```bash
  dmesg -T | grep -iE 'killed process|out of memory|oom'
  journalctl -k | grep -i oom
  ```

---

## 6. Trappole d'Esame LFCS di Livello Avanzato (Edge-Case Critici)

1. **`systemd` Drop-In su Direttive Accumulabili**: in `override.conf`, scrivere semplicemente `ExecStart=/nuovo/bin` produce un errore `Service has more than one ExecStart= setting`. Devi sempre prima azzerarla:
   ```ini
   [Service]
   ExecStart=
   ExecStart=/nuovo/bin --arg
   ```
2. **Spazi / Quoting nei Timer e `OnCalendar`**: un `OnCalendar` malformato fa fallire l'abilitazione del timer. Testa **sempre** con `systemd-analyze calendar "<espressione>"`.
3. **Ordine delle regole in `ufw` e `nftables`**: sia UFW che `nftables` usano logica **first-match** dentro una chain. Aggiungere `ufw deny from 1.2.3.4` *dopo* `ufw allow 22/tcp` lascia passare comunque l'IP sulla porta 22! Usa `ufw insert 1 deny from 1.2.3.4`.
4. **Cifratura LUKS su `crypttab` senza `initramfs` aggiornato**: se cifri un volume montato al boot o un RAID `mdadm`, esegui sempre `sudo update-initramfs -u` e verifica che `/etc/crypttab` abbia l'UUID del container `crypto_LUKS` (non quello del filesystem interno!).
5. **ACL Mask silenziosamente ridotta da `chmod`**: su un file con ACL (`ls -l` mostra `+`), `chmod g-w file` **non** cambia solo il gruppo proprietario ma abbassa la **ACL mask**, tagliando i permessi effettivi (`#effective:r--`) di tutti gli utenti ACL! Ripristina con `setfacl -m m::rwx file`.
6. **File `/etc/cron.d/*` ignorati silenziosamente da `cron`**: `cron` rifiuta i file in `/etc/cron.d/` se contengono punti nel nome (es. `backup.sh` o `job.conf` su Debian/Ubuntu!), se non sono di proprietà `root:root`, se sono scrivibili da group/other (`chmod 644`), o se manca una newline finale a fine file! Usa nomi alfanumerici con trattini/underscore (es. `/etc/cron.d/daily_backup`).
7. **AppArmor dopo modifica manuale profilo**: modificare un file in `/etc/apparmor.d/` non ha effetto finché non lo ricarichi nel kernel con `sudo apparmor_parser -r /etc/apparmor.d/<profilo>` (o `systemctl reload apparmor`).
8. **Sudoers: ordine delle regole (vince l'ULTIMA!)**: a differenza di OpenSSH (dove vince la **prima** occorrenza), in `/etc/sudoers` e `/etc/sudoers.d/` vince l'**ultima** regola che fa match! Se un utente è sia nel gruppo `%sudo` (che richiede password) sia in una regola `NOPASSWD:` in `/etc/sudoers.d/99-user`, la regola `99-` vince perché viene letta per ultima.
