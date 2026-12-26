# 99 — Deep Dive Tecnico, Architetture, Matrici Decisionali e Playbook di Troubleshooting (LPIC-1 & LPIC-2)

Questo documento integra i 5 capitoli teorici del corso con **approfondimenti architetturali avanzati**, **diagrammi ASCII degli internals di sistema**, **matrici decisionali ("Quando usare X vs Y")**, **file di configurazione completi pronti per la produzione**, **playbook operativi di troubleshooting passo-passo** e una **raccolta mirata di trappole d'esame *fill-in-the-blank*** per tutti e quattro gli esami LPI (`101-500`, `102-500`, `201-450`, `202-450`).

---

## 1. Internals e Architetture Critiche (Diagrammi ASCII)

### 1.1 Flusso dei Pacchetti nel Kernel Linux (Netfilter: `iptables` / `nftables`)

Comprendere esattamente l'ordine in cui un pacchetto attraversa le tabelle e le catene Netfilter è essenziale per configurare router NAT, port forwarding (`DNAT`) e firewall stateful senza errori (Topic **212.1**):

```text
                       [ Pacchetto in Ingresso (NIC) ]
                                      |
                                      v
                      +-------------------------------+
                      |          PREROUTING           |
                      |  raw -> conntrack -> mangle   |
                      |       -> nat (DNAT)           |
                      +---------------+---------------+
                                      |
                                      v
                           < Decisione di Routing >
                          /                        \
            (Destinazione Locale)            (Destinazione Esterna:
                     |                        richiede ip_forward=1)
                     v                                      v
         +-----------------------+            +---------------------------+
         |         INPUT         |            |          FORWARD          |
         |    mangle -> filter   |            |     mangle -> filter      |
         +-----------+-----------+            +-------------+-------------+
                     |                                      |
                     v                                      |
           [ Processo Locale ]                              |
                     |                                      |
                     v                                      |
         < Decisione di Routing >                           |
                     |                                      |
                     v                                      |
         +-----------------------+                          |
         |        OUTPUT         |                          |
         | raw -> conntrack ->   |                          |
         | mangle -> nat ->      |                          |
         |       filter          |                          |
         +-----------+-----------+                          |
                     \                                      /
                      \                                    /
                       v                                  v
                      +------------------------------------+
                      |            POSTROUTING             |
                      |   mangle -> nat (SNAT/MASQUERADE)  |
                      +-----------------+------------------+
                                        |
                                        v
                        [ Pacchetto in Uscita (NIC) ]
```

**Implicazioni critiche d'esame:**
1. **DNAT (Port Forwarding)** avviene in `nat/PREROUTING` **prima** della decisione di routing; quindi il pacchetto indirizzato a un host interno attraverserà la catena `filter/FORWARD` (NON `INPUT`!) usando già il **nuovo IP di destinazione**.
2. **SNAT / MASQUERADE** avviene in `nat/POSTROUTING` **dopo** `FORWARD`/`OUTPUT`; per questo nelle regole `MASQUERADE` si usa sempre l'interfaccia di uscita **`-o`** (`-i` è illegale in `POSTROUTING`).
3. Per instradare pacchetti tra interfacce è **obbligatorio** `sysctl -w net.ipv4.ip_forward=1` (altrimenti il kernel scarta il traffico prima di `FORWARD`).

---

### 1.2 Architettura di Autenticazione e Risoluzione Identità (`NSS` + `PAM` + `SSSD`/`LDAP`)

Spesso all'esame LPIC-2 si confondono i ruoli di **NSS** (*Name Service Switch*) e **PAM** (*Pluggable Authentication Modules*). Questo diagramma chiarisce chi fa cosa (Topic **210.2, 210.3, 210.4**):

```text
  [ Applicazione: sshd / login / sudo / su ]
       |                                  |
       | 1. "Chi e' mario? UID/GID/Home?" | 2. "La password/policy di mario e' valida?"
       v                                  v
+-----------------------------+   +-------------------------------------+
|   NSS (/etc/nsswitch.conf)  |   |     PAM (/etc/pam.d/<servizio>)     |
|   passwd: files sss         |   |  auth     -> pam_faillock, pam_unix |
|   group:  files sss         |   |              pam_sss                |
|   shadow: files sss         |   |  account  -> pam_nologin, pam_sss   |
+-------------+---------------+   |  password -> pam_pwquality, pam_sss |
              |                   |  session  -> pam_limits, pam_mkhomedir
              v                   +------------------+------------------+
     +--------+---------+                            |
     |                  |                            v
     v                  +------------------> +---------------+
[/etc/passwd]                                |  SSSD Daemon  | (/etc/sssd/sssd.conf, 0600)
[/etc/shadow]                                | Cache Locale  | (/var/lib/sss/db/)
[/etc/group]                                 +-------+-------+
                                                     |
                                                     | LDAPS (636) / STARTTLS (389)
                                                     v
                                             +---------------+
                                             |   OpenLDAP    | (slapd + cn=config)
                                             |  DIT (LDIF)   |
                                             +---------------+
```

- **NSS** risponde a domande di **identità/anagrafica** (`getent passwd mario`, `id mario`, risoluzione `hosts`).
- **PAM** risponde a domande di **autenticazione, autorizzazione account, cambio password e setup sessione**.

---

### 1.3 Flusso Interno Postfix + Dovecot + Sieve (Topic 211)

```text
  [MUA Mittente]
       |  TCP 587 (Submission + STARTTLS + SASL Auth via Dovecot socket)
       v
  +----------------------------------------------------------------------+
  |  POSTFIX (MTA)                                                       |
  |  smtpd ---> cleanup (aliases/virtual) ---> incoming/active queue     |
  |                                                  |                   |
  |                         +------------------------+----------------+  |
  |                         | (Esterno: MX lookup)                    |  |
  |                         v (TCP 25 SMTP)                           v  |
  |                   [smtp client]                             [lmtp/local]
  +-------------------------+-----------------------------------------+--+
                            |                                         |
                            v                                         v (Unix socket / TCP 24)
                    [MTA Destinatario]                       +----------------------+
                                                             | DOVECOT LMTP + Sieve |
                                                             | (filtri ~/.dovecot.sieve)
                                                             +----------+-----------+
                                                                        |
                                                                        v
                                                             [ ~/Maildir/{new,cur,tmp} ]
                                                                        ^
                                                                        | IMAPS (993) / POP3S (995)
                                                                 [MUA Destinatario]
```

---

### 1.4 Sequenza di Boot UEFI + GRUB2 + `initramfs` + `systemd` (Topic 101.2, 202)

```text
[Firmware UEFI]
   |-- legge variabile NVRAM BootOrder (gestita da efibootmgr)
   |-- monta ESP (FAT32, GUID EF00, /boot/efi)
   v
[shimx64.efi (Secure Boot)] --> [grubx64.efi]
   |-- legge /boot/grub/grub.cfg (generato da /etc/default/grub + /etc/grub.d/*)
   |-- carica in RAM: vmlinuz-<ver> + initramfs-<ver>.img
   v
[Kernel Linux]
   |-- decomprime initramfs in tmpfs (/)
   |-- esegue /init dell'initramfs: carica driver NVMe/RAID(mdadm)/LVM/LUKS
   |-- monta il root filesystem REALE in sola lettura (ro) su /sysroot
   |-- switch_root -> passa il controllo a /sbin/init (/lib/systemd/systemd, PID 1)
   v
[systemd (PID 1)]
   |-- local-fs.target (fsck + mount /etc/fstab in rw)
   |-- sysinit.target -> basic.target -> network.target -> multi-user.target -> graphical.target
```

---

## 2. Matrici Decisionali ("Quando usare X vs Y")

### 2.1 Storage, Filesystem e Automount

| Confronto | Opzione A | Opzione B | Quando scegliere A vs B (Criterio d'Esame) |
| :--- | :--- | :--- | :--- |
| **`ext4` vs `XFS`** | `ext4`: grow online, **shrink offline** (`e2fsck` + `resize2fs`) | `XFS`: grow online (`xfs_growfs /mnt`), **NO shrink**, altissime prestazioni file grandi/I/O parallelo | Scegli `ext4` se può servire ridurre il volume in futuro; scegli `XFS` per grandi volumi enterprise/DB (default RHEL). |
| **`Btrfs` vs `LVM+ext4`** | `Btrfs`: CoW, snapshot istantanei, checksum dati, RAID integrato, subvolume | `LVM2 + ext4/XFS`: volume manager a blocchi maturo, thin provisioning, `pvmove` | Scegli `Btrfs` per snapshot leggeri + protezione silent data corruption (`btrfs scrub`); scegli `LVM+XFS/ext4` per database ad alta scrittura casuale (no overhead CoW). |
| **`RAID 5` vs `RAID 6` vs `RAID 10`** | RAID 5: min 3 dischi, 1 guasto, $(N-1)S$ | RAID 6: min 4 dischi, 2 guasti, $(N-2)S$; RAID 10: min 4 dischi, stripe di mirror, $(N/2)S$ | RAID 5 per archivi generici; RAID 6 per dischi ad alta capacità (rischio secondo guasto durante rebuild); RAID 10 per DB ad alte IOPS in scrittura (nessun calcolo parità). |
| **`/etc/fstab` vs `autofs`** | `/etc/fstab`: mount statico persistente al boot | `autofs` (`/etc/auto.master`): mount on-demand + umount automatico dopo `--timeout` | Usa `/etc/fstab` per filesystem locali/critici sempre necessari; usa `autofs` per share NFS/SMB numerose o home dinamiche (`* 192.168.1.10:/home/&`) evitando blocchi al boot se il server remoto è down. |

### 2.2 Networking, Firewall, Web e VPN

| Confronto | Opzione A | Opzione B | Quando scegliere A vs B (Criterio d'Esame) |
| :--- | :--- | :--- | :--- |
| **`SNAT` vs `MASQUERADE`** | `SNAT --to-source <IP_FISSO>` | `MASQUERADE` | Usa `SNAT` su router con **IP WAN statico** (più veloce, non deve rileggere l'IP ad ogni pacchetto); usa `MASQUERADE` su interfacce con **IP WAN dinamico** (DHCP/PPPoE). |
| **`iptables` vs `nftables`** | `iptables`/`ip6tables`: 4 tool separati (IPv4, IPv6, ARP, bridge), regole lineari | `nftables`: singolo framework (`table inet`), set/mappe native $O(1)$, atomicità reload | `nftables` è lo standard moderno; `iptables` resta pesantemente testato in LPIC-2 (`212.1`). |
| **`OpenVPN tun` vs `tap`** | `dev tun`: tunnel **Layer 3** (pacchetti IP, routing) | `dev tap`: tunnel **Layer 2** (frame Ethernet, bridging, trasporta broadcast/ARP) | Usa `tun` nel 95% dei casi (meno overhead, scalabile, compatibile mobile); usa `tap` solo se servono protocolli non-IP o broadcast L2 sulla stessa subnet. |
| **`Apache MPM` vs `Nginx`** | Apache: `prefork` (1 proc/conn, legacy), `worker` (multi-thread), `event` (keep-alive async) | Nginx: architettura **event-driven asincrona** non bloccante, consumo RAM minimo | Usa Apache se servono `.htaccess` per directory o moduli specifici; usa Nginx come reverse proxy, load balancer, terminatore TLS o per decine di migliaia di connessioni concorrenti. |

### 2.3 DNS, File Sharing, Mail e Automazione

| Confronto | Opzione A | Opzione B | Quando scegliere A vs B (Criterio d'Esame) |
| :--- | :--- | :--- | :--- |
| **`TSIG` vs `DNSSEC`** | `TSIG`: chiave **simmetrica** HMAC (`tsig-keygen`) tra 2 server | `DNSSEC`: crittografia **asimmetrica** (`ZSK`/`KSK`, `RRSIG`, `DS`) end-to-end | Usa `TSIG` per autenticare zone transfer (`AXFR`/`IXFR`) e DDNS tra Master e Slave; usa `DNSSEC` per garantire ai resolver client che le risposte DNS non siano state alterate (anti-spoofing). |
| **`NFSv3` vs `NFSv4` vs `Samba 4`** | `NFSv3`: stateless + `rpcbind` (111) + porte random | `NFSv4`: stateful, **solo TCP 2049**, Kerberos, pseudo-root; `Samba 4`: SMB/CIFS TCP 445 | Usa `NFSv4` per ambienti Linux/Unix dietro firewall; usa `Samba 4` per ambienti misti con client Windows o integrazione Active Directory. |
| **`mbox` vs `Maildir`** | `mbox`: singolo file `/var/mail/user` | `Maildir`: 1 file per email in `~/Maildir/{cur,new,tmp}` | Usa `Maildir` in produzione (nessun problema di locking, sicuro su NFS, backup incrementali efficienti). |
| **`cron` vs `anacron` vs `at` vs `systemd.timer`** | `cron`: schedulazione ricorrente al minuto (server sempre accesi); `at`: esecuzione singola | `anacron`: recupera job giornalieri/settimanali persi a PC spento; `systemd.timer`: precisione al secondo + `Persistent=true` + log in `journald` | Usa `at` per task una tantum; `anacron` su laptop; `systemd.timer` su sistemi moderni quando servono dipendenze da servizi, logging integrato e recupero job mancati. |

---

## 3. File di Configurazione Completi "Production-Ready" Commentati

### 3.1 BIND 9 Split-Horizon (`view`) + Chiave `TSIG` (Topic 207)

Uno scenario avanzato ricorrente in LPIC-2 è servire IP interni ai client LAN e IP pubblici a Internet (**Split-Horizon DNS** tramite blocchi `view`) proteggendo il trasferimento verso lo Slave con **TSIG**:

```text
// /etc/bind/named.conf.local (estratto Split-Horizon + TSIG)
// Generazione chiave: tsig-keygen -a hmac-sha256 xfer-key > /etc/bind/xfer.key
include "/etc/bind/xfer.key";

acl "lan_interna" {
    127.0.0.0/8;
    192.168.10.0/24;
};

view "internal" {
    match-clients { lan_interna; !key xfer-ext-key; };
    recursion yes;

    zone "esempio.lab" IN {
        type master;
        file "/etc/bind/zones/db.esempio.lab.internal";
        allow-transfer { key "xfer-key"; };
        also-notify { 192.168.10.11 key "xfer-key"; };
    };
};

view "external" {
    match-clients { any; };
    recursion no;

    zone "esempio.lab" IN {
        type master;
        file "/etc/bind/zones/db.esempio.lab.external";
        allow-transfer { none; };
    };
};
```
> **Regola fondamentale BIND:** se utilizzi almeno un blocco `view`, **tutte** le zone definite in `named.conf` (incluse le zone default come `.` root hints) devono stare all'interno di una `view`, altrimenti `named-checkconf` fallirà.

### 3.2 Postfix `master.cf` Submission (Porta 587 con STARTTLS + SASL) (Topic 211.1)

```text
# /etc/postfix/master.cf (estratto servizio submission TCP 587)
# service   type  private unpriv  chroot  wakeup  maxproc command + args
submission  inet  n       -       y       -       -       smtpd
  -o syslog_name=postfix/submission
  -o smtpd_tls_security_level=encrypt
  -o smtpd_sasl_auth_enable=yes
  -o smtpd_sasl_type=dovecot
  -o smtpd_sasl_path=private/auth
  -o smtpd_reject_unlisted_recipient=no
  -o smtpd_relay_restrictions=permit_sasl_authenticated,reject
```
> **Nota d'esame:** sulla porta `25` (`smtp`) si usa `smtpd_tls_security_level=may` (opportunistico per compatibilità con altri MTA); sulla porta `587` (`submission`) si forza `smtpd_tls_security_level=encrypt` + `permit_sasl_authenticated,reject` per i MUA client.

### 3.3 OpenVPN Server Completo con `tls-crypt` (Topic 212.5)

```ini
# /etc/openvpn/server/server.conf
port 1194
proto udp
dev tun                                     # Layer 3 routed VPN

ca /etc/openvpn/server/ca.crt
cert /etc/openvpn/server/server.crt
key /etc/openvpn/server/server.key          # Permessi 0600!
dh none                                     # Con ECDH (TLS 1.2/1.3) o /etc/openvpn/dh2048.pem
tls-crypt /etc/openvpn/server/ta.key        # Autentica E cifra il control channel (anti-DoS)

topology subnet
server 10.8.0.0 255.255.255.0               # Pool IP VPN
ifconfig-pool-persist /var/log/openvpn/ipp.txt

push "route 192.168.10.0 255.255.255.0"     # Rotta verso LAN aziendale
push "dhcp-option DNS 192.168.10.10"

keepalive 10 120
cipher AES-256-GCM
user nobody
group nogroup
persist-key
persist-tun
verb 3
```

### 3.4 Router/Firewall Stateful `nftables` Completo IPv4/IPv6 + NAT (Topic 212.1)

```nft
#!/usr/sbin/nft -f
# /etc/nftables.conf — Router/Firewall dual-stack stateful
flush ruleset

define WAN_IF = "eth0"
define LAN_IF = "eth1"
define LAN_NET = 192.168.10.0/24

table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;
        iifname "lo" accept
        ct state established,related accept
        ct state invalid drop
        ip protocol icmp accept
        ip6 nexthdr icmpv6 accept
        iifname $LAN_IF tcp dport 22 accept
        tcp dport { 80, 443 } accept
    }

    chain forward {
        type filter hook forward priority 0; policy drop;
        ct state established,related accept
        ct state invalid drop
        iifname $LAN_IF oifname $WAN_IF accept
        # Consente traffico verso server web interno raggiunto via DNAT
        iifname $WAN_IF oifname $LAN_IF ip daddr 192.168.10.30 tcp dport 80 accept
    }

    chain output {
        type filter hook output priority 0; policy accept;
    }
}

table ip nat {
    chain prerouting {
        type nat hook prerouting priority -100; policy accept;
        iifname $WAN_IF tcp dport 8080 dnat to 192.168.10.30:80
    }
    chain postrouting {
        type nat hook postrouting priority 100; policy accept;
        ip saddr $LAN_NET oifname $WAN_IF masquerade
    }
}
```
> Validazione senza applicare: **`nft -c -f /etc/nftables.conf`**. Applicazione: **`nft -f /etc/nftables.conf`**. Ispezione: **`nft list ruleset`**.

---

## 4. Playbook di Troubleshooting Passo-Passo (Incident Response da Esame)

### Playbook 1: Il Server Linux Non Fa il Boot (Topic 101.2, 202.2)

1. **Sintomo A — Prompt `grub rescue>`** (GRUB non trova `/boot/grub`):
   ```text
   ls                                      # Elenca dischi/partizioni es. (hd0,gpt1) (hd0,gpt2)
   ls (hd0,gpt2)/boot/grub                 # Trova la partizione che contiene grub.cfg e moduli
   set root=(hd0,gpt2)
   set prefix=(hd0,gpt2)/boot/grub
   insmod normal
   normal                                  # Carica il menu GRUB standard
   ```
   Una volta avviato il sistema: `grub-install /dev/sda && update-grub`.

2. **Sintomo B — `Kernel panic - not syncing: VFS: Unable to mount root fs` o `initramfs` mancante/corrotto**:
   - Avvia da **Live ISO** e ricostruisci l'ambiente in **`chroot`**:
   ```bash
   lsblk -f                                # Identifica / (es. /dev/sda2 o /dev/vg0/lv_root) e /boot
   mount /dev/vg0/lv_root /mnt
   mount /dev/sda1 /mnt/boot               # Se /boot e' separato (+ /mnt/boot/efi su UEFI)
   mount --bind /dev /mnt/dev
   mount --bind /proc /mnt/proc
   mount --bind /sys /mnt/sys
   chroot /mnt /bin/bash
   # Dentro chroot:
   update-initramfs -u -k all              # Debian/Ubuntu (oppure: dracut --regenerate-all --force su RHEL)
   grub-install /dev/sda && update-grub
   exit && umount -R /mnt && reboot
   ```

3. **Sintomo C — Blocco in `emergency.target` per errore in `/etc/fstab`**:
   - La root `/` è montata in sola lettura (`ro`). Rimonta in `rw`, correggi `/etc/fstab` e testa prima di riavviare:
   ```bash
   mount -o remount,rw /
   vi /etc/fstab                           # Commenta o correggi UUID/opzioni (es. aggiungi nofail)
   mount -a                                # Verifica che non ci siano errori
   systemctl default                       # Riprende il boot verso default.target
   ```

---

### Playbook 2: `No space left on device`, ma `df -h` Mostra 40% di Spazio Libero! (Topic 104.2, 203.1)

Due cause classiche da esame LPIC-1/2:
1. **Causa 1 — Esaurimento degli Inode** (milioni di piccoli file di sessione/spool/cache):
   ```bash
   df -i                                   # Controlla colonna IUse% -> se 100%, inode esauriti!
   # Trova la directory colpevole contando i file per sottodirectory:
   find /var -xdev -printf '%h\n' | sort | uniq -c | sort -rn | head -n 10
   ```
2. **Causa 2 — File eliminati (`rm`) ma ancora aperti da un processo in esecuzione** (i blocchi restano allocati finché il file descriptor non viene chiuso!):
   ```bash
   lsof +L1                                # Elenca file aperti con link count < 1 (deleted!)
   # Esempio output: java  2410  app  4w  REG  8,1  42949672960  /var/log/app.log (deleted)
   # Soluzione pulita: ricarica o riavvia il servizio (es. systemctl restart app)
   # Oppure svuota il file descriptor senza riavviare: : > /proc/2410/fd/4
   ```

---

### Playbook 3: Server Lento — Triangolazione Sistematica Performance (Topic 200.1)

Segui questa sequenza esatta (metodo USE: *Utilization, Saturation, Errors*):
1. **`uptime`**: controlla Load Average (1m, 5m, 15m) e confrontalo col numero di core (`nproc`).
2. **`vmstat 1 5`** (ignora la 1ª riga = media dal boot!):
   - `r > nproc` e `us+sy ~ 100%` → **Collo di bottiglia CPU** → approfondisci con **`mpstat -P ALL 1`** (single-thread vs multi-thread) e `top`/`ps -eo pid,ppid,cmd,%cpu --sort=-%cpu | head`.
   - `si`/`so > 0` costanti e `free -h` (`available` bassissima) → **Memory Thrashing (RAM esaurita)** → `ps -eo pid,cmd,%mem,rss --sort=-%mem | head` e controlla `dmesg | grep -i oom`.
   - `b > 0` e `wa` alto (> 20%) → **Collo di bottiglia Disk I/O** → approfondisci con **`iostat -xz 1 5`** (`await` alta + `%util` vicino al 100%) e **`iotop -oPa`** per trovare il PID colpevole.
3. **Analisi storica retrospettiva**: se il picco è avvenuto ieri notte alle 03:00, usa **`sar`**:
   ```bash
   sar -u -f /var/log/sysstat/sa15 -s 02:30:00 -e 04:00:00   # CPU storica
   sar -r -f /var/log/sysstat/sa15 -s 02:30:00 -e 04:00:00   # RAM storica
   sar -d -p -f /var/log/sysstat/sa15                        # I/O dischi
   ```

---

### Playbook 4: Troubleshooting DNS BIND 9 & DNSSEC (Topic 207)

1. **Sintomo: Slave non aggiorna i record modificati sul Master**:
   - Verifica il **Serial SOA** su entrambi: `dig @master esempio.lab SOA +short` vs `dig @slave esempio.lab SOA +short`.
   - Verifica raggiungibilità **TCP 53** (non solo UDP!): `nc -zv master 53`.
   - Forza trasferimento sullo Slave e controlla i log: `rndc retransfer esempio.lab` e `journalctl -u named -n 50`.
   - Verifica `allow-transfer`, chiave `TSIG` e permessi scrittura della directory cache sullo Slave (`/var/cache/bind`).
2. **Sintomo: Query DNS restituisce `SERVFAIL` su dominio firmato DNSSEC**:
   - Confronta **`dig @resolver esempio.org A`** (restituisce `SERVFAIL`) con **`dig @resolver esempio.org A +cd`** (*Checking Disabled* — bypassa validazione DNSSEC).
   - Se con `+cd` la risposta arriva correttamente, il problema è **DNSSEC** (firma `RRSIG` scaduta, record `DS` non allineato nella zona padre, oppure orologio di sistema del resolver non sincronizzato con NTP!).

---

### Playbook 5: SSH Rifiuta Accesso o Utente Bloccato (Topic 110.3, 210.2, 212.3, 212.4)

1. Verifica sintassi e configurazione effettiva di `sshd`: `sshd -t && sshd -T | grep -E 'pubkey|permitroot|allowusers|strictmodes'`.
2. Avvia un'istanza di debug temporanea su porta alternativa (non tocca la sessione attiva!): **`sshd -d -p 2222`** e connettiti con **`ssh -vvv -p 2222 user@host`**.
3. Controlla permessi rigorosi (`StrictModes yes`): home non scrivibile da group/other (`755` o `700`), `~/.ssh` (`700`), `~/.ssh/authorized_keys` (`600`).
4. Controlla blocchi PAM/Fail2ban/nologin:
   ```bash
   ls -la /etc/nologin                     # Se esiste, blocca tutti i non-root!
   faillock --user mario                   # Verifica lock PAM (sblocca con: faillock --user mario --reset)
   fail2ban-client status sshd             # Verifica se l'IP e' bannato (sblocca con: set sshd unbanip <IP>)
   ```

---

## 5. Compendio delle 20 Trappole d'Esame *Fill-in-the-Blank* (LPIC-1 & LPIC-2)

| # | Esame | Domanda Tipica *Fill-in-the-Blank* | Risposta Esatta | Trappola / Errore Comune |
| :-: | :---: | :--- | :--- | :--- |
| 1 | 101 | Comando per sapere a quale pacchetto `.deb` appartiene `/bin/ls` | `dpkg -S /bin/ls` | Confondere con `dpkg -L` (che elenca i file di un pacchetto) |
| 2 | 101 | Comando per sapere a quale pacchetto `.rpm` appartiene `/bin/ls` | `rpm -qf /bin/ls` | Confondere con `rpm -ql` |
| 3 | 101 | Comando per rigenerare `/etc/ld.so.cache` dopo aggiunta libreria | `ldconfig` | Scrivere `ldd` (che solo visualizza le dipendenze) |
| 4 | 101 | File che imposta la configurazione sorgente di GRUB2 | `/etc/default/grub` | Scrivere `/boot/grub/grub.cfg` (generato automaticamente) |
| 5 | 101 | Redirezione corretta di stdout e stderr sullo stesso file | `> file 2>&1` | Scrivere `2>&1 > file` (manda stderr al terminale!) |
| 6 | 102 | File che limita l'uso di `crontab` ai soli utenti elencati | `/etc/cron.allow` | Dimenticare che se esiste ignora `/etc/cron.deny` |
| 7 | 102 | Comando obbligatorio dopo modifica di `/etc/aliases` | `newaliases` | Dimenticare di ricostruire `/etc/aliases.db` |
| 8 | 102 | File che se presente impedisce il login a tutti tranne `root` | `/etc/nologin` | Confondere con `/sbin/nologin` (shell utente) |
| 9 | 102 | Variabile che sovrascrive `LANG` e tutte le altre `LC_*` | `LC_ALL` | Scrivere `LANG` (che invece ha la priorità più bassa!) |
| 10 | 102 | Flag `usermod` per aggiungere a gruppi supplementari senza sovrascrivere | `-aG` | Usare solo `-G` (cancella gli altri gruppi supplementari!) |
| 11 | 201 | Target `make` kernel che pulisce `.o` **preservando `.config`** | `make clean` | Scrivere `make mrproper` (che elimina `.config`!) |
| 12 | 201 | Comando per espandere online un filesystem XFS montato su `/data` | `xfs_growfs /data` | Passare `/dev/vg/lv` invece del mountpoint, o usare `resize2fs` |
| 13 | 201 | File virtuale del kernel con lo stato degli array RAID `mdadm` | `/proc/mdstat` | Confondere con `/etc/mdadm/mdadm.conf` |
| 14 | 201 | Comando per ricaricare le regole `udev` senza riavviare | `udevadm control --reload-rules` | Scrivere `udevadm reload` (incompleto) |
| 15 | 201 | File master di configurazione di `autofs` | `/etc/auto.master` | Scrivere `/etc/autofs.conf` (che contiene solo opzioni demone) |
| 16 | 202 | Comando per validare `/etc/samba/smb.conf` | `testparm` | Scrivere `smbcheck` (inesistente) |
| 17 | 202 | Comando Postfix per compilare `/etc/postfix/virtual` in `.db` | `postmap` | Scrivere `newaliases` (solo per `/etc/aliases`) |
| 18 | 202 | Comando BIND 9 per ricaricare zone senza riavviare `named` | `rndc reload` | Dimenticare prima di incrementare il Serial SOA |
| 19 | 202 | File di configurazione locale di Fail2ban da personalizzare | `/etc/fail2ban/jail.local` | Modificare `/etc/fail2ban/jail.conf` (sovrascritto dagli update) |
| 20 | 202 | Comando OpenLDAP per backup **offline** del database DIT | `slapcat` | Confondere con `ldapsearch` (client online) |
