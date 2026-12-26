# Capitolo 3 — Networking, Netplan, Firewall e Servizi di Rete

> **Dominio LFCS**: *Networking* — **Peso d'esame: 25%**  
> **Obiettivo**: configurare interfacce di rete, routing statico e IP forwarding in modo persistente (Netplan e `nmcli`), gestire DNS e sincronizzazione oraria, blindare il sistema con `nftables`/`iptables`/`ufw` e SSH hardening, configurare reverse proxy HTTP (Nginx/Apache) e diagnosticare problemi di rete con `ip`, `ss`, `tcpdump`, `curl` e `nc`.

---

## 1. Stack TCP/IP Linux e `iproute2` (`ip`)

Il pacchetto moderno `iproute2` (`ip`, `ss`) ha sostituito definitivamente i vecchi `net-tools` (`ifconfig`, `route`, `netstat`). Le modifiche fatte con `ip` sono **temporanee** (valide fino al riavvio).

```bash
# Interfacce Layer 2 (MAC, stato UP/DOWN, MTU)
ip -br link show
sudo ip link set dev ens33 up
sudo ip link set dev ens33 mtu 1400

# Indirizzi IP Layer 3 (IPv4 e IPv6)
ip -br -c addr show
sudo ip addr add 192.168.50.10/24 dev ens33
sudo ip addr del 192.168.50.10/24 dev ens33

# Tabella di routing (LPM - Longest Prefix Match)
ip route show
sudo ip route add 10.20.0.0/16 via 192.168.50.1 dev ens33
sudo ip route replace default via 192.168.50.1
ip route get 8.8.8.8                  # Mostra esatto next-hop e interfaccia scelta dal kernel

# Tabella ARP / Neighbor Discovery (IPv4/IPv6)
ip neigh show
```

---

## 2. Configurazione di Rete Persistente: Netplan (Ubuntu) e `nmcli` (RHEL)

### 2.1 Netplan (`/etc/netplan/*.yaml`) — Standard Ubuntu LTS
Netplan è un livello dichiarativo YAML che genera automaticamente la configurazione per il renderer sottostante (`systemd-networkd` su server o `NetworkManager` su desktop).

> **Sicurezza dei permessi**: i file in `/etc/netplan/` devono avere permessi `0600` (`chmod 600 /etc/netplan/*.yaml`), altrimenti `netplan apply` emette warning o rifiuta configurazioni sensibili.

Esempio completo con IP statico, rotte statiche, DNS e interfaccia secondaria in DHCP (`/etc/netplan/01-netcfg.yaml`):
```yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    ens33:
      dhcp4: false
      addresses:
        - 192.168.50.10/24
        - 192.168.50.11/24
      routes:
        - to: default
          via: 192.168.50.1
        - to: 10.20.0.0/16
          via: 192.168.50.254
          metric: 100
      nameservers:
        search: [corp.local, example.com]
        addresses: [1.1.1.1, 8.8.8.8]
    ens34:
      dhcp4: true
```
*(Nota: `gateway4:` è deprecato in Ubuntu 22.04/24.04; usa sempre `routes: [{to: default, via: ...}]`!)*

```bash
# Validare e testare con rollback automatico dopo 120s se si perde la sessione SSH!
sudo netplan try

# Applicare immediatamente la configurazione
sudo netplan apply

# Ispezionare lo stato effettivo
networkctl status ens33
```

### 2.2 NetworkManager (`nmcli`) — Cross-Distro / RHEL
```bash
nmcli device status
nmcli connection show

# Creare una connessione statica persistente
sudo nmcli con add type ethernet con-name static-eth0 ifname eth0 \
  ipv4.method manual ipv4.addresses 192.168.50.10/24 \
  ipv4.gateway 192.168.50.1 ipv4.dns "1.1.1.1 8.8.8.8"

# Modificare e riattivare
sudo nmcli con mod static-eth0 +ipv4.routes "10.20.0.0/16 192.168.50.254"
sudo nmcli con up static-eth0
```

---

## 3. Risoluzione DNS e Hostname

L'ordine di risoluzione dei nomi è governato da `/etc/nsswitch.conf` (riga `hosts: files dns`).
1. `/etc/hosts` — mappatura locale statica (`192.168.50.20 db01.corp.local db01`).
2. `systemd-resolved` — stub resolver locale su `127.0.0.53:53` (su Ubuntu `/etc/resolv.conf` è un symlink a `/run/systemd/resolve/stub-resolv.conf`).

```bash
# Impostare l'hostname persistente (/etc/hostname)
sudo hostnamectl set-hostname web01.corp.local

# Ispezionare i DNS attivi su Ubuntu (systemd-resolved)
resolvectl status
resolvectl query google.com

# Query DNS diagnostiche
dig @8.8.8.8 example.com A +short
dig example.com MX
dig -x 8.8.8.8 +short       # Reverse DNS (PTR)
host example.com
getent hosts db01           # Rispetta /etc/nsswitch.conf (testa anche /etc/hosts!)
```

---

## 4. IP Forwarding e Firewalling (`ufw`, `nftables`, `iptables`)

### IP Forwarding (Trasformare Linux in un Router)
```bash
echo "net.ipv4.ip_forward = 1" | sudo tee /etc/sysctl.d/99-forwarding.conf
sudo sysctl --system
```

```mermaid
flowchart LR
    PKT["Pacchetto in ingresso"] --> PREROUTING["prerouting (DNAT)"]
    PREROUTING --> ROUTE{"Decisione Routing"}
    ROUTE -->|"Destinazione Locale"| INPUT["input (Filtro Locale)"]
    INPUT --> APP["Processo Locale"]
    APP --> OUTPUT["output (Filtro Uscita)"]
    ROUTE -->|"Destinazione Esterna"| FORWARD["forward (ip_forward=1)"]
    OUTPUT --> POSTROUTING["postrouting (SNAT/MASQUERADE)"]
    FORWARD --> POSTROUTING
    POSTROUTING --> OUT["Interfaccia Uscita"]
```

### 4.1 `ufw` (Uncomplicated Firewall — Standard Ubuntu)
```bash
# 1. SEMPRE consentire SSH prima di abilitare UFW!
sudo ufw allow 22/tcp comment 'SSH Admin'
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Regole comuni d'esame
sudo ufw allow from 192.168.50.0/24 to any port 80,443 proto tcp
sudo ufw allow in on ens33 to any port 5432 proto tcp
sudo ufw deny from 203.0.113.50
sudo ufw limit 22/tcp            # Rate-limiting anti brute-force

# Abilitazione, verifica numerata ed eliminazione
sudo ufw enable
sudo ufw status verbose
sudo ufw status numbered
sudo ufw delete 3
```

### 4.2 `nftables` (Framework Moderno del Kernel — Sostituto di `iptables`)
Configurazione persistente in `/etc/nftables.conf` (abilitata con `systemctl enable --now nftables`):
```nft
#!/usr/sbin/nft -f
flush ruleset

table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;
        iifname "lo" accept
        ct state established,related accept
        ct state invalid drop
        ip protocol icmp accept
        tcp dport { 22, 80, 443 } accept
    }
    chain forward {
        type filter hook forward priority 0; policy drop;
    }
    chain output {
        type filter hook output priority 0; policy accept;
    }
}
```
```bash
sudo nft -c -f /etc/nftables.conf     # Check sintassi senza applicare
sudo nft -f /etc/nftables.conf        # Applica ruleset
sudo nft list ruleset -a              # Mostra ruleset con handle numerici
```

**NAT / Masquerade e Port Forwarding (DNAT) con `nftables`** (richiede `net.ipv4.ip_forward = 1`):
```nft
table ip nat {
    chain prerouting {
        type nat hook prerouting priority -100; policy accept;
        iifname "ens33" tcp dport 8080 dnat to 10.50.0.20:80
    }
    chain postrouting {
        type nat hook postrouting priority 100; policy accept;
        oifname "ens33" ip saddr 10.50.0.0/24 masquerade
    }
}
```
*(Per configurazioni Netplan avanzate con LACP Bonding 802.3ad, VLAN 802.1Q e policy routing, vedi il [Capitolo 99 — Deep Dive Tecnico](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).)*

### 4.3 `iptables` (Legacy / `iptables-nft`)
```bash
sudo iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT
sudo iptables -A INPUT -p tcp -s 10.0.0.0/8 --dport 8080 -j ACCEPT
sudo iptables -P INPUT DROP
# Persistenza su Ubuntu: apt install iptables-persistent && netfilter-persistent save
sudo iptables -L -n -v --line-numbers
```

---

## 5. SSH Hardening, Chiavi e Tunneling

File di configurazione del demone: `/etc/ssh/sshd_config` e drop-in in `/etc/ssh/sshd_config.d/*.conf` (su Ubuntu i drop-in in `sshd_config.d/` sono inclusi all'inizio di `sshd_config`, e in OpenSSH **vince la prima occorrenza**!).

```conf
# /etc/ssh/sshd_config.d/99-hardening.conf
Port 22
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
AllowUsers admin opsuser
ClientAliveInterval 300
ClientAliveCountMax 2
X11Forwarding no
```
```bash
# Validare SEMPRE prima del reload!
sudo sshd -t
sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication|allowusers'
sudo systemctl reload ssh
```

### Autenticazione a Chiavi e Tunneling
```bash
# Generare coppia Ed25519 e copiarla sul server
ssh-keygen -t ed25519 -C "admin@lfcs"
ssh-copy-id -i ~/.ssh/id_ed25519.pub admin@192.168.50.10

# Permessi OBBLIGATORI (altrimenti sshd ignora le chiavi per sicurezza!):
# ~/.ssh -> 700, ~/.ssh/authorized_keys -> 600, ~/.ssh/id_ed25519 -> 600

# Local Port Forwarding: accede al DB remoto 10.0.0.5:5432 tramite localhost:15432
ssh -f -N -L 15432:10.0.0.5:5432 admin@bastion.corp.local

# Remote Port Forwarding: espone il proprio localhost:8080 sulla porta 9000 del server
ssh -f -N -R 9000:127.0.0.1:8080 admin@bastion.corp.local
```

---

## 6. Sincronizzazione Oraria (`chrony` e `systemd-timesyncd`)

I certificati TLS, Kerberos, i log distribuiti e i cluster richiedono clock sincronizzati.
- **`systemd-timesyncd`**: client SNTP leggero preinstallato su Ubuntu (`/etc/systemd/timesyncd.conf`, direttiva `NTP=`).
- **`chrony`**: implementazione NTP completa (client e server), gestisce meglio drift e connessioni intermittenti (`/etc/chrony/chrony.conf`, servizio `chrony`).

```bash
timedatectl status
sudo timedatectl set-timezone Europe/Rome
sudo timedatectl set-ntp true

# Verifica Chrony (se installato)
chronyc tracking
chronyc sources -v
```

---

## 7. Web Server e Reverse Proxy (Nginx / Apache)

Esempio d'esame classico: configurare **Nginx** come reverse proxy sulla porta `80` verso un backend applicativo locale su `127.0.0.1:8080`, oppure servire una directory statica su VirtualHost.

```nginx
# /etc/nginx/sites-available/app-proxy.conf
server {
    listen 80;
    server_name app.corp.local;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
```bash
# Abilitare il sito su Ubuntu (symlink in sites-enabled)
sudo ln -s /etc/nginx/sites-available/app-proxy.conf /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t                          # Validazione sintassi OBBLIGATORIA
sudo systemctl reload nginx
```
Su **Apache (`apache2`)**: configurazioni in `/etc/apache2/sites-available/`, abilitazione con `a2ensite`, moduli reverse proxy con `a2enmod proxy proxy_http`, validazione con `apache2ctl configtest`.

---

## 8. Diagnostica di Rete (`ss`, `tcpdump`, `curl`, `nc`)

| Strumento | Comandi Essenziali |
| :--- | :--- |
| **`ss`** | `ss -tulpn` (porte TCP/UDP in ascolto + processo/PID), `ss -tan state established` |
| **`tcpdump`** | `sudo tcpdump -i ens33 -nn port 80`, `sudo tcpdump -i any -nn host 192.168.50.10 -w capture.pcap` |
| **`curl`** | `curl -I http://app.corp.local` (solo header), `curl -k -v -H "Host: app.corp.local" http://127.0.0.1` |
| **`nc` (netcat)** | `nc -zv 192.168.50.10 5432` (test porta TCP aperta), `nc -lvnp 9999` (listener TCP rapido) |

---

## 9. Trappole d'Esame LFCS (Capitolo 3)

1. **Drop-in `sshd_config.d/` su Ubuntu**: su Ubuntu cloud image spesso esiste `/etc/ssh/sshd_config.d/50-cloud-init.conf` o `60-cloudimg-settings.conf` con `PasswordAuthentication yes`. Poiché in OpenSSH vince la **prima** direttiva incontrata, se aggiungi `PasswordAuthentication no` alla fine di `/etc/ssh/sshd_config` **non avrà effetto**! Verifica sempre con `sshd -T | grep passwordauthentication`.
2. **Indentazione YAML in Netplan**: YAML rifiuta i caratteri `TAB`. Usa solo spazi e verifica con `netplan try` o `netplan generate`.
3. **Firewall UFW vs `nftables`**: non abilitare entrambi contemporaneamente, altrimenti le regole vanno in conflitto. Controlla cosa è attivo (`ufw status`, `systemctl is-active nftables`).
4. **Connessione bloccata da `localhost` vs `0.0.0.0`**: se un servizio ascolta su `127.0.0.1:8080` (`ss -tulpn`), nessun client esterno potrà raggiungerlo nemmeno aprendo il firewall — serve bind su `0.0.0.0` o un reverse proxy.
5. **Dimenticare `nginx -t` / `sshd -t`**: riavviare un servizio con un errore di sintassi lo lascia in stato `failed`. Testa sempre la configurazione prima del reload.
