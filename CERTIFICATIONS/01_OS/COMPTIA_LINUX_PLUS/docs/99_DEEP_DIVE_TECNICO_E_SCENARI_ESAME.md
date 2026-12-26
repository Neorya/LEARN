# Deep Dive Tecnico e Scenari d'Esame — CompTIA Linux+ (XK0-005)

Questo documento integra i 4 capitoli di dominio con **architetture interne (diagrammi ASCII)**, **file di configurazione completi pronti per la produzione**, **matrici decisionali ("Quando usare X vs Y")**, **playbook di troubleshooting passo-passo** ed **edge-case ad alta frequenza d'esame XK0-005**.

---

## 1. Internals e Architetture Critiche (Diagrammi ASCII)

### 1.1 Virtual File System (VFS): Directory Entry, Inode, Blocchi e File Descriptor
Capire come il kernel collega **nome file**, **inode** e **file descriptor** spiega immediatamente gli hard link, `df` vs `du` e `lsof +L1`.

```text
  USER SPACE (Processo PID 4521)             KERNEL SPACE (VFS)                         STORAGE (ext4/XFS)
  +----------------------------+             +-----------------------------------+      +------------------------+
  | File Descriptor Table      |             | Open File Description (struct file)|     | Inode Table            |
  |  FD 0 -> /dev/pts/0        |             |  offset: 42949672960              |      | Inode #131078          |
  |  FD 1 -> /dev/pts/0        |             |  flags:  O_WRONLY | O_APPEND      |      |  mode:  0640 (-rw-r----)|
  |  FD 4 -> [ptr] ------------+------------>|  f_inode -------------------------+----->|  uid/gid: 1001:1001    |
  +----------------------------+             +-----------------------------------+      |  nlink: 0  <-- UNLINK! |
                                                                                        |  refcount: 1 (FD 4)    |
  Directory /var/log/ (Dentry Cache)                                                    |  blocks -> [40 GB data]|
  +----------------------------------+                                                  +------------------------+
  | "app.log"  --> (rimosso da rm!)  |  <-- nlink scende da 1 a 0, ma refcount=1:
  | "syslog"   --> Inode #131090     |      i blocchi NON vengono liberati finche'
  +----------------------------------+      PID 4521 non chiude FD 4 (o muore)!
```

- **Hard link**: due directory entry puntano allo stesso Inode (`nlink = 2`). Cancellando una entry, `nlink` scende a `1` e i dati restano intatti.
- **`rm` su file aperto**: `nlink` scende a `0` (`du` non lo vede più perché attraversa le directory entry), ma `refcount > 0` (`df` continua a contare i blocchi allocati nel superblock). `lsof +L1` elenca tutti gli inode con `nlink < 1` ancora aperti.

---

### 1.2 Pipeline Netfilter, Conntrack e Routing (`iptables` / `nftables` / `firewalld`)

```text
                          [ NIC RX (eth0) ]
                                  |
                                  v
                     +-------------------------+
                     |  PREROUTING (raw->mangle|
                     |  ->conntrack->nat DNAT) |
                     +------------+------------+
                                  |
                                  v
                       +---------------------+
                       |   ROUTING DECISION  |
                       +----+-----------+----+
          Destinato a host  |           |  Destinato ad altro host
          locale            v           v  (SOLO se net.ipv4.ip_forward=1!)
                   +--------------+   +--------------+
                   |    INPUT     |   |   FORWARD    |
                   | (mangle->    |   | (mangle->    |
                   |  filter)     |   |  filter)     |
                   +------+-------+   +------+-------+
                          |                  |
                          v                  |
                  [ Processo Locale ]        |
                  (es. sshd, nginx)          |
                          |                  |
                          v                  |
                   +--------------+          |
                   |    OUTPUT    |          |
                   | (raw->conntrk|          |
                   |  ->mangle->  |          |
                   |  nat->filter)|          |
                   +------+-------+          |
                          |                  |
                          +--------+---------+
                                   |
                                   v
                     +-------------------------+
                     | POSTROUTING (mangle->   |
                     | nat SNAT / MASQUERADE)  |
                     +------------+------------+
                                  |
                                  v
                          [ NIC TX (eth1) ]
```

- **Regola stateful**: una volta consentita una connessione in ingresso (`NEW`), i pacchetti di ritorno vengono tracciati da `nf_conntrack` come `ESTABLISHED,RELATED` e passano senza dover aprire porte effimere alte (`32768-60999`).
- **Trappola NAT**: `DNAT` (port forwarding verso server interno) si applica in **`PREROUTING`**; `SNAT`/`MASQUERADE` (condivisione IP WAN in uscita) si applica in **`POSTROUTING`**.

---

### 1.3 Boot Sequence UEFI + Secure Boot e Modalità di Recovery

```text
  [UEFI Firmware]
        |  (legge NVRAM BootOrder -> efibootmgr -v)
        v
  [ESP FAT32 /boot/efi/EFI/<distro>/shimx64.efi]  <-- Firmato Microsoft/Distro (Secure Boot)
        |  (verifica firma GRUB2)
        v
  [grubx64.efi] --> legge /boot/grub2/grub.cfg (o /boot/grub/grub.cfg) + BLS /boot/loader/entries/*.conf
        |  (carica in RAM vmlinuz-<ver> e initramfs-<ver>.img)
        v
  [Kernel Linux + initramfs (tmpfs)]
        |  +---> [Parametro: rd.break] ---------> Shell pre-switch_root (/sysroot montato RO)
        |                                         (Reset root password RHEL + touch /.autorelabel)
        |  (carica driver NVMe, dm-crypt/LUKS, mdadm, LVM2)
        v
  [switch_root -> /sbin/init -> /usr/lib/systemd/systemd (PID 1)]
        |
        +---> [systemd.unit=emergency.target] --> Solo / in RO, nessun servizio, nessuna rete
        +---> [systemd.unit=rescue.target]    --> Mount locali da fstab, sysinit, no rete/multi-user
        +---> [default.target]                --> multi-user.target (server) o graphical.target (GUI)
```

---

### 1.4 Stack di Autenticazione NSS + PAM

```text
  [Applicazione: sshd / login / sudo / su]
        |
        +---(1. Risoluzione Identità: UID/GID/Home/Shell)---> /etc/nsswitch.conf
        |                                                       passwd: files sss systemd
        |                                                       group:  files sss systemd
        |                                                       hosts:  files dns myhostname
        |
        +---(2. Autenticazione & Policy)--------------------> /etc/pam.d/<servizio>
              |
              +-> [auth]     Verifica chi sei (pam_faillock, pam_unix, pam_sss, pam_google_authenticator)
              +-> [account]  Account valido/scaduto/orario? (pam_unix, pam_access, pam_time)
              +-> [password] Cambio password & complessità (pam_pwquality, pam_pwhistory, pam_unix)
              +-> [session]  Setup/cleanup sessione (pam_limits, pam_mkhomedir, pam_systemd)
```

---

### 1.5 Architettura Container Linux (Namespaces + cgroups v2 + OverlayFS + SELinux MCS)

```text
  +------------------------------------------------------------------+
  | Container Process (PID 1 interno = PID 8412 sull'host)           |
  |  Namespaces: [pid] [net] [mnt] [uts] [ipc] [user (rootless)]     |
  |  cgroups v2: /sys/fs/cgroup/... (memory.max=512M, cpu.max=100%)  |
  |  SELinux:    system_u:system_r:container_t:s0:c102,c489 (MCS)    |
  +-------------------------------+----------------------------------+
                                  |
                         [ OverlayFS Mount ]
              +-------------------+-------------------+
              |                   |                   |
        (Read-Write)        (Read-Only)         (Bind Mount)
    [upperdir: container]  [lowerdir: image]   [/srv/data:/data:Z]
    (effimero, perso con   (layer condivisi    (etichettato container_file_t
     rm del container)      immutabili OCI)     con stesse categorie MCS!)
```

---

## 2. File di Configurazione Completi di Riferimento

### 2.1 `systemd-journald` Persistente e `logrotate`
Per rendere persistenti i log di `journald` tra i riavvii su distro che usano `/run/log/journal`:

```ini
# /etc/systemd/journald.conf.d/99-persistent.conf
[Journal]
Storage=persistent
Compress=yes
SystemMaxUse=1G
SystemKeepFree=2G
MaxRetentionSec=30day
RateLimitIntervalSec=30s
RateLimitBurst=10000
```
Applicazione: `systemctl restart systemd-journald` e verifica spazio con `journalctl --disk-usage` (pulizia immediata: `journalctl --vacuum-size=500M` o `--vacuum-time=7d`).

Configurazione `logrotate` per evitare il bug dei file aperti (`lsof +L1`):
```text
# /etc/logrotate.d/custom_api
/var/log/custom_api/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0640 apiuser adm
    sharedscripts
    postrotate
        # Invia SIGHUP (o USR1 per nginx) per far riaprire il nuovo FD al demone!
        /usr/bin/systemctl reload custom_api.service >/dev/null 2>&1 || true
    endscript
}
```
*(Nota d'esame: se il demone non supporta il reload del FD tramite segnale, usare `copytruncate` al posto di `create`+`postrotate`, sapendo però che esiste una minima finestra di perdita righe tra copia e troncamento. Test dry-run: `logrotate -d /etc/logrotate.d/custom_api`; forzatura: `logrotate -f ...`).*

### 2.2 Sincronizzazione Oraria con `chronyd` (Critica per Kerberos, TLS e Cluster)
```text
# /etc/chrony.conf (RHEL) o /etc/chrony/chrony.conf (Debian/Ubuntu)
pool 2.pool.ntp.org iburst
server ntp1.corp.local iburst prefer
driftfile /var/lib/chrony/drift
makestep 1.0 3
rtcsync
logdir /var/log/chrony
```
Comandi esatti di verifica:
```bash
timedatectl status                 # Verifica timezone, NTP enabled e synchronized
timedatectl set-timezone Europe/Rome
chronyc sources -v                 # ^* = sorgente selezionata, ^+ = combinata, ^? = irraggiungibile
chronyc tracking                   # Mostra Stratum, System time offset e Last offset
chronyc makestep                   # Forza allineamento immediato dell'orologio (emergenza Kerberos)
```

### 2.3 Regole `udev` Persistenti (`/etc/udev/rules.d/`)
Per assegnare un symlink stabile (`/dev/app_backup`) e permessi specifici a un disco/device basandosi su seriale o vendor:
```text
# /etc/udev/rules.d/99-backup-disk.rules
SUBSYSTEM=="block", KERNEL=="sd*", ATTRS{serial}=="WD-WCAV123456", SYMLINK+="app_backup", OWNER="backup", GROUP="disk", MODE="0660"
```
Comandi di ispezione e reload senza reboot:
```bash
udevadm info -a -n /dev/sdb | grep -i serial
udevadm control --reload-rules
udevadm trigger --subsystem-match=block
```

### 2.4 Firewall `nftables` Completo Stateful IPv4/IPv6 (`/etc/nftables.conf`)
```nft
#!/usr/sbin/nft -f
flush ruleset

table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;

        # Loopback e traffico già stabilito
        iifname "lo" accept
        ct state established,related accept
        ct state invalid drop

        # ICMP / ICMPv6 essenziale (incluso Path MTU Discovery!)
        ip protocol icmp icmp type { echo-request, destination-unreachable, time-exceeded } accept
        ip6 nexthdr icmpv6 icmpv6 type { echo-request, nd-neighbor-solicit, nd-neighbor-advert, nd-router-advert, packet-too-big } accept

        # Servizi ammessi
        ip saddr 10.0.10.0/24 tcp dport 22 accept
        tcp dport { 80, 443 } accept

        # Log e reject/drop esplicito
        limit rate 5/minute log prefix "nft-input-drop: "
    }

    chain forward {
        type filter hook forward priority 0; policy drop;
    }

    chain output {
        type filter hook output priority 0; policy accept;
    }
}
```
Validazione sintattica dry-run prima di applicare: `nft -c -f /etc/nftables.conf`, poi `nft -f /etc/nftables.conf` e `systemctl enable --now nftables`.

### 2.5 Regole `auditd` Persistenti (`/etc/audit/rules.d/99-hardening.rules`)
```text
# Monitoraggio file identità (Watch rules: -w <path> -p <r|w|x|a> -k <key>)
-w /etc/passwd -p wa -k identity_mod
-w /etc/shadow -p wa -k identity_mod
-w /etc/sudoers -p wa -k sudoers_mod
-w /etc/sudoers.d/ -p wa -k sudoers_mod

# Monitoraggio syscall privilegiate (es. execve eseguito da root/sudo)
-a always,exit -F arch=b64 -S execve -F euid=0 -F auid>=1000 -F auid!=4294967295 -k root_commands

# Rende immutabile la configurazione audit fino al reboot (deve essere l'ultima riga!)
-e 2
```
Applicazione (usare `augenrules --load`, oppure `service auditd restart` perché `systemctl restart auditd` è spesso bloccato da `RefuseManualStop=yes` nella unit di `auditd`!).

### 2.6 Podman Quadlet (Systemd Native Container) & Cloud-init
Su RHEL 9 / Fedora, **Quadlet** sostituisce il deprecato `podman generate systemd`: basta creare un file `.container` in `/etc/containers/systemd/` (o `~/.config/containers/systemd/` per rootless):
```ini
# /etc/containers/systemd/webapp.container
[Unit]
Description=Production WebApp Container (Quadlet)
After=network-online.target

[Container]
Image=docker.io/library/nginx:alpine
PublishPort=8080:80
Volume=/srv/html:/usr/share/nginx/html:ro,Z
UserNS=keep-id

[Service]
Restart=always

[Install]
WantedBy=multi-user.target default.target
```
Attivazione: `systemctl daemon-reload && systemctl start webapp.service`.

**Cloud-init (`#cloud-config`)** per bootstrap automatico VM cloud:
```yaml
#cloud-config
hostname: web01.corp.local
timezone: Europe/Rome
package_update: true
packages:
  - nginx
  - chrony
  - fail2ban
users:
  - name: opsadmin
    groups: [wheel, sudo]
    shell: /bin/bash
    sudo: ["ALL=(ALL) NOPASSWD:ALL"]
    ssh_authorized_keys:
      - ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIExampleKey opsadmin@corp
runcmd:
  - systemctl enable --now nginx chronyd
```

---

## 3. Matrici Decisionali ("Quando Usare X vs Y")

### 3.1 Systemd: Dipendenze di Ordinamento vs Attivazione
**Errore n.1 all'esame**: confondere l'ordine di avvio con la dipendenza!

| Direttiva `[Unit]` | Avvia l'altra unit? | Impone l'ordine? | Se l'altra unit fallisce/si ferma? | Caso d'uso tipico |
| :--- | :---: | :---: | :--- | :--- |
| **`Wants=B`** | Sì (debole) | **NO** (avvio parallelo) | A continua normalmente | Dipendenza opzionale (es. `network-online.target`) |
| **`Requires=B`** | Sì (forte) | **NO** (avvio parallelo!) | Se B fallisce/si ferma, anche A si ferma | Dipendenza stretta (usare **sempre** insieme a `After=B`!) |
| **`BindsTo=B`** | Sì (fortissima) | **NO** | Anche se B termina inaspettatamente, A viene fermata | Servizi legati a un device o container specifico |
| **`After=B`** | **NO** | **Sì** (A parte dopo B) | Nessuna dipendenza di attivazione | Garantire che DB sia su prima di App (abbinare a `Requires=` o `Wants=`) |
| **`Conflicts=B`** | No (ferma B!) | No | Avviare A ferma automaticamente B | Servizi mutuamente esclusivi (es. `iptables` vs `firewalld`) |

### 3.2 Storage & Filesystem: Quando Scegliere Cosa

| Esigenza Operativa | Tecnologia Corretta | Perché NON le alternative |
| :--- | :--- | :--- |
| Ridurre (shrink) un volume a freddo | **ext4** (`umount` -> `e2fsck -f` -> `resize2fs` -> `lvreduce`) | **XFS** non supporta lo shrink in nessun caso |
| Milioni di file piccoli variabili nel tempo | **XFS** (allocazione dinamica inode) o **Btrfs** | **ext4** ha numero di inode fissato a `mkfs` (rischio `df -i` 100%) |
| Estendere un LV + filesystem in un comando | `lvextend -r -L +10G /dev/vg/lv` | Senza `-r`, il FS resta della vecchia dimensione |
| Spostare dati da un disco PV guasto prima di rimuoverlo | `pvmove /dev/sdb` -> `vgreduce vg /dev/sdb` -> `pvremove /dev/sdb` | Rimuovere `/dev/sdb` senza `pvmove` distrugge gli extent del LV! |
| Ridondanza SAN con 2 HBA / 2 switch FC o iSCSI | **DM-Multipath** (`/dev/mapper/mpatha`) | `mdadm` è per RAID di dischi distinti, non per più path verso la stessa LUN |
| Mount NFS/SMB resiliente al boot | Opzioni **`_netdev,nofail`** in `/etc/fstab` | Senza `_netdev` tenta il mount prima della rete; senza `nofail` cade in `emergency.target` |

### 3.3 Sicurezza, Permessi e Controllo Accessi

| Problema / Requisito | Strumento Corretto | Alternativa Errata / Trappola |
| :--- | :--- | :--- |
| Impedire a `root` di sovrascrivere `/etc/resolv.conf` | `chattr +i /etc/resolv.conf` | `chmod 444` (root ignora i permessi DAC) |
| Permettere a `alice` (non nel gruppo) di scrivere un file | `setfacl -m u:alice:rw file` | `chmod o+w` (aprirebbe a TUTTI gli utenti!) |
| Far ereditare il gruppo della cartella ai nuovi file | `chmod g+s /srv/team` (SGID `2770`) | Solo `chgrp` (i nuovi file erediterebbero il gruppo primario dell'utente) |
| Rendere persistente il contesto SELinux di `/srv/web` | `semanage fcontext -a -t httpd_sys_content_t "/srv/web(/.*)?" && restorecon -Rv /srv/web` | `chcon -R -t ...` (perso al primo `restorecon` o relabel) |
| Permettere ad Apache di usare porta `8088` con SELinux | `semanage port -a -t http_port_t -p tcp 8088` | `setenforce 0` (disattiva protezione sull'intero host) |
| Concedere solo `systemctl restart nginx` a un team | `visudo -f /etc/sudoers.d/web` con percorso assoluto `/usr/bin/systemctl restart nginx` | Dare `ALL` o aggiungere al gruppo `wheel` |

### 3.4 Automazione, Git e Diagnostica

| Scenario | Scelta Corretta | Alternativa Errata / Quando NON usarla |
| :--- | :--- | :--- |
| Creare VPC, subnet, dischi e 10 VM su AWS/VMware | **Terraform** (provisioning IaC) | Ansible è ottimizzato per configuration management dentro le VM |
| Configurare pacchetti, file e servizi su 50 server Linux | **Ansible** (agentless SSH, idempotente) | Script Bash non idempotenti o SSH manuale |
| Annullare un commit errato già pushato su `main` | `git revert <hash>` + `git push` | `git reset --hard` + `push --force` (corrompe storia condivisa) |
| Integrare 1 solo bugfix da un altro branch | `git cherry-pick <hash>` | `git merge` (porterebbe tutti i commit del branch) |
| Investigare picco CPU/RAM avvenuto ieri alle 03:00 | `sar -u -f /var/log/sa/saXX` (`sysstat`) | `top`/`vmstat` mostrano solo lo stato live corrente |
| Scoprire quale file/socket blocca un binario che crasha | `strace -f -e trace=file,network <cmd>` | `ldd` controlla solo le librerie condivise `.so` |

---

## 4. Playbook Operativi di Troubleshooting (Passo-Passo)

### Playbook 1: Reset Password Root su RHEL 9 (SELinux Enforcing) & Boot Recovery
1. Al menu GRUB2 seleziona il kernel e premi **`e`**.
2. Trova la riga `linux` e aggiungi alla fine **`rd.break`** (su RHEL 9 se `console=...` è presente, assicurati di avere output sulla console attiva). Premi **`Ctrl+X`**.
3. Nella shell `switch_root:/#`:
   ```bash
   mount -o remount,rw /sysroot
   chroot /sysroot
   passwd root
   # FONDAMENTALE con SELinux: /etc/shadow è stato riscritto senza policy caricata -> contesto errato!
   touch /.autorelabel
   exit
   exit
   ```
4. Il sistema riavvierà, eseguirà automaticamente il relabel SELinux di `/etc/shadow` (e del filesystem) e permetterà il login con la nuova password. *(Dimenticare `touch /.autorelabel` impedisce il login anche con la password corretta!)*

### Playbook 2: Checklist 10 Punti — Utente Non Riesce ad Accedere via SSH
Quando `ssh alice@10.0.10.25` fallisce (`Permission denied` o `Connection closed`), controlla in ordine:
1. **Servizio e porta**: `systemctl status sshd` e `ss -tulnp | grep sshd`.
2. **Firewall**: `firewall-cmd --list-all` o `ufw status` o `nft list ruleset`.
3. **File `/etc/nologin`**: se esiste, blocca **tutti** gli utenti tranne `root`!
4. **Account bloccato o scaduto**: `passwd -S alice` (cerca `L` / `!` in `/etc/shadow`), `chage -l alice` (Account expires / Password expired).
5. **Lockout PAM (`faillock`)**: `faillock --user alice` -> sblocca con `faillock --user alice --reset`.
6. **Shell non interattiva**: `getent passwd alice` -> controlla che non abbia `/sbin/nologin` o `/bin/false`.
7. **Direttive `sshd_config`**: `sshd -T | grep -iE "allowusers|allowgroups|denyusers|passwordauthentication|pubkeyauthentication|permitrootlogin"`.
8. **Permessi chiavi (`StrictModes yes`)**: `ls -ld ~alice ~alice/.ssh ~alice/.ssh/authorized_keys` (devono essere: home non scrivibile da group/others `755`/`700`, `.ssh` `700`, `authorized_keys` `600`, proprietario `alice`).
9. **SELinux su `.ssh`**: `ls -Z ~alice/.ssh` deve avere `ssh_home_t` (fix: `restorecon -Rv ~alice/.ssh`).
10. **Log lato server e debug client**: lato server `journalctl -u sshd -n 30`; lato client `ssh -vvv alice@10.0.10.25`.

### Playbook 3: Server Lentissimo — Classificazione Immediata con `vmstat 1 5`
```text
procs -----------memory---------- ---swap-- -----io---- -system-- ------cpu-----
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st
 1 14      0 412000  45000 180000    0    0 48200  9100 3200 8400  4  3  8 85  0
```
- **CPU-Bound**: `r` (run queue) >> numero vCPU (`nproc`), `us + sy` vicino al 100%, `id` ~ 0%. -> Usa `top -H`, `pidstat 1`, `perf top`.
- **I/O-Bound** *(come l'esempio sopra!)*: `b` (processi bloccati in stato `D`) alto (`14`), **`wa`** (iowait) altissimo (`85%`), `bi/bo` alti. -> Usa `iostat -xz 1` (`await`, `%util`) e `iotop -oPa`.
- **Memory / Swap Thrashing**: `si` e `so` costantemente > 0 (migliaia di KB/s), `free` bassissimo, cache compressa. -> Controlla `free -h` (`available`), `ps aux --sort=-%mem | head`, `dmesg -T | grep -i oom`.
- **Virtualization Steal Time**: **`st`** > 5–10% su una VM significa che l'hypervisor host (KVM/VMware/AWS) è in CPU overcommit e sta "rubando" cicli CPU alla VM. Non risolvibile dentro il guest OS!

### Playbook 4: Container Non Risolve DNS o Fallisce Accesso a Bind Mount
1. **DNS tra container su Docker**: sulla rete `bridge` predefinita (`docker0`), Docker **non** fornisce risoluzione DNS automatica per nome container! Creare una rete custom: `docker network create app-net` e collegare entrambi i container con `--network app-net`.
2. **Container senza connettività Internet**: verifica `sysctl net.ipv4.ip_forward` (`= 1`), regole `FORWARD`/`MASQUERADE` e `/etc/resolv.conf` dentro il container (`podman exec c1 cat /etc/resolv.conf`).
3. **Permission denied su bind mount**:
   - Su RHEL/SELinux Enforcing: aggiungi `:Z` (privato) o `:z` (condiviso) a `-v /host:/container:Z`.
   - Su Podman rootless: i file dell'host appartengono al tuo UID, ma un processo `USER 1001` nel container è mappato su un subUID (`/etc/subuid`). Usa `podman unshare chown -R 1001:1001 /host/dir` oppure `--userns=keep-id`.

---

## 5. Edge-Case e Trappole d'Esame Avanzate XK0-005

1. **`ACL mask` che limita i permessi effettivi**: se `getfacl` mostra `user:alice:rwx #effective:r--` perché `mask::r--`, `alice` NON può scrivere finché non si alza la maschera (`setfacl -m m::rwx file`).
2. **`systemctl edit` richiede doppio `ExecStart=`**: quando si sovrascrive `ExecStart` in un drop-in override (`override.conf`), la **prima** riga deve essere `ExecStart=` vuota per azzerare il comando originale, seguita dalla nuova riga `ExecStart=/nuovo/comando`!
3. **Precedenza `/etc/hosts.allow` vs `/etc/hosts.deny` (TCP Wrappers legacy)** e `/etc/cron.allow` vs `/etc/cron.deny`: se `/etc/cron.allow` esiste (anche vuoto!), **solo** gli utenti lì dentro possono usare `crontab`; `/etc/cron.deny` viene ignorato.
4. **Difference `at` vs `cron` vs `anacron`/`systemd.timer`**: `cron` salta i job se il server è spento all'ora prevista; `anacron` e `systemd.timer` con `Persistent=true` recuperano i job persi al successivo avvio.
5. **Segnali non catturabili**: `SIGKILL` (`9`) e `SIGSTOP` (`19`) sono gestiti direttamente dal kernel e **non** possono essere intercettati (`trap`), bloccati o ignorati da alcun processo.
6. **`find` vs `xargs` con spazi nei nomi file**: `find . -name "*.log" | xargs rm` si rompe se un file contiene spazi o newline; usare sempre `find . -name "*.log" -print0 | xargs -0 rm -f` oppure `find . -name "*.log" -delete`.
7. **`su` vs `su -`**: `su root` mantiene il `$PATH` dell'utente non privilegiato (spesso senza `/sbin` e `/usr/sbin` su Debian!), causando `command not found` per `fdisk` o `usermod`; usare sempre **`su -`**.
8. **Kerberos Clock Skew**: se `kinit` fallisce con `Clock skew too great`, la differenza di orario tra client e KDC supera i 5 minuti -> verificare e forzare `chronyc makestep`.
9. **LVM `lvreduce` ordine distruttivo**: per ridurre un LV ext4, bisogna **prima** ridurre il filesystem (`resize2fs /dev/vg/lv 10G`) e **dopo** il Logical Volume (`lvreduce -L 10G /dev/vg/lv`), oppure usare `lvreduce -r -L 10G /dev/vg/lv`. Invertire l'ordine tronca e distrugge il filesystem!
10. **`ss` vs `netstat` e stato `TIME-WAIT`**: migliaia di socket in `TIME-WAIT` su un reverse proxy sono normali fino a esaurimento porte effimere (`net.ipv4.ip_local_port_range`); socket bloccati in `CLOSE-WAIT` indicano invece un **bug applicativo** (il processo locale non ha chiamato `close()`).
