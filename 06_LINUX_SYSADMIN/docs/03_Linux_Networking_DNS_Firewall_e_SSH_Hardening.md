# Modulo 03: Packet Flow Kernel, `iproute2`, Netfilter/Conntrack, TCP/PMTUD, VLAN/Bonding/Netns, `nftables`, WireGuard & SSH

> **Livello:** Principal Linux Systems Engineer / Senior SRE
> **Obiettivo:** Padroneggiare lo stack di rete Linux dall'hardware NIC fino al socket applicativo: Ring Buffer, SoftIRQ/NAPI, Netfilter hooks, saturazione **`nf_conntrack`**, TCP State Machine e **PMTUD/MTU blackhole**, configurazione persistente (`nmcli`/`netplan`), networking avanzato (VLAN, Bridge, Bonding LACP, Policy Routing, **Network Namespaces**), `tcpdump` BPF, **`nftables`**, **WireGuard** e **SSH Hardening / CA / Tunneling**.

---

## 1. Packet Flow Completo nel Kernel Linux (NIC → Applicazione)

Comprendere il percorso esatto di un pacchetto nel kernel ti permette di capire *dove* vengono droppati i pacchetti sotto carico:

```mermaid
flowchart LR
    NIC["1. NIC Hardware\nDMA -> RX Ring Buffer\n(ethtool -g)"] --> IRQ["2. Hard IRQ -> SoftIRQ\nNAPI polling\n(ksoftirqd / RSS)"]
    IRQ --> XDP["3. XDP / TC\n(eBPF hook ultraveloce)"]
    XDP --> NF1["4. Netfilter PREROUTING\nConntrack + DNAT"]
    NF1 --> RT["5. Routing Decision\n(ip rule -> ip route)"]
    RT -->|"IP Locale"| NF2["6a. Netfilter INPUT\n(nftables filter)"] --> SOCK["7. Socket RX Buffer\n-> App recv()/epoll"]
    RT -->|"Altro Host"| NF3["6b. Netfilter FORWARD\n-> POSTROUTING (SNAT)"] --> TX["TX Ring Buffer -> NIC"]
```

### 1.1 Diagnosi dei Drop Silenziosi a Basso Livello
Quando hai packet loss ma la CPU totale sembra bassa:
1. **Ring Buffer NIC saturo**: `ethtool -S eth0 | grep -iE "drop|miss|err|fifo|ovf"`. Aumenta il buffer con `sudo ethtool -G eth0 rx 4096 tx 4096`.
2. **SoftIRQ / Backlog saturo**: guarda `/proc/net/softnet_stat` (1 riga per core CPU; la **2ª colonna in hex** è il numero di pacchetti droppati perché `net.core.netdev_max_backlog` era pieno; la **3ª colonna** indica `time_squeeze`, cioè `net.core.netdev_budget` esaurito!).
3. **Saturazione `nf_conntrack` (Trappola #1 su Firewall, NAT, Docker e Kubernetes!)**:
   Netfilter memorizza ogni flusso attivo (IP/porta sorgente/destinazione, stato) nella hash table **`nf_conntrack`**. Se un picco di traffico riempie `nf_conntrack_max`, il kernel **scarta silenziosamente tutti i nuovi pacchetti** loggando in `dmesg -T`: `nf_conntrack: table full, dropping packet`.
   ```bash
   sysctl net.netfilter.nf_conntrack_count net.netfilter.nf_conntrack_max
   # In /etc/sysctl.d/99-network.conf (su server ad alto traffico):
   #   net.netfilter.nf_conntrack_max = 262144
   #   net.netfilter.nf_conntrack_tcp_timeout_time_wait = 30
   ```

---

## 2. `iproute2`, Stati TCP Critici & Bug MTU / PMTUD

```bash
ip -c -br addr                         # Interfacce, stato e IP compatti
ip -s link show eth0                   # Contatori RX/TX, errors, dropped, carrier
ip route show table all                # Tutte le tabelle di routing (main, local, custom)
ip route get 1.1.1.1                   # Simula la decisione reale del kernel (interfaccia, src IP, gateway!)
ip neigh show                          # Tabella ARP (IPv4) e NDP (IPv6)
sudo ss -tulpn                         # Porte TCP/UDP in ascolto + processo proprietario
ss -s                                  # Statistiche globali socket
ss -tan | awk '{print $1}' | sort | uniq -c | sort -rn   # Distribuzione stati TCP!
```

### 2.1 Anatomia degli Stati TCP in Produzione (`ss -tan`)
| Stato TCP | Cosa Sta Succedendo | Quando è un Problema & Soluzione |
| :--- | :--- | :--- |
| **`LISTEN`** | Server pronto ad accettare connessioni (controlla `Recv-Q` vs `Send-Q` in `ss -lnt`!). | Se `Recv-Q` si avvicina a `Send-Q` (backlog), l'app non chiama `accept()` abbastanza velocemente → aumenta worker e `net.core.somaxconn`! |
| **`SYN-RECV`** | Ricevuto `SYN`, inviato `SYN-ACK`, in attesa dell'`ACK` finale. | Migliaia di `SYN-RECV` = **SYN Flood** o firewall asimmetrico → attiva `net.ipv4.tcp_syncookies = 1`. |
| **`ESTABLISHED`** | Connessione attiva. | Controlla `Recv-Q`/`Send-Q` su `ss -tn`: code alte indicano app lenta a leggere o rete congestionata. |
| **`CLOSE-WAIT`** | Il peer remoto ha chiuso (`FIN`), ma **l'app locale NON ha chiamato `close()`**! | **Bug applicativo certo (socket leak)!** Non si risolve con `sysctl`, va corretto il codice/riavviato il processo. |
| **`TIME-WAIT`** | Il lato che ha chiuso per primo attende `2 × MSL` (60s) per assorbire pacchetti ritardati. | Normale fino a qualche migliaio; oltre ~20.000 può esaurire le **porte effimere** (`ip_local_port_range`) → usa **HTTP Keep-Alive** verso upstream + `net.ipv4.tcp_tw_reuse = 1`. |

### 2.2 Il Bug Subdolo delle VPN & Cloud: MTU Blackhole (PMTUD)
* **Sintomo**: `ping` funziona, SSH fa il login, ma appena esegui un comando con output grande (`dmesg`, `ls -laR`) o apri una pagina HTTPS la sessione **si congela completamente!**
* **Causa**: la rete locale ha MTU 1500, ma un link VPN (WireGuard MTU 1420, IPsec 1380, PPPoE 1492) è più stretto; un firewall intermedio blocca erroneamente ICMP Type 3 Code 4 (*Fragmentation Needed*), impedendo al *Path MTU Discovery* di ridurre la dimensione dei pacchetti!
* **Diagnosi in 5 secondi** (`-M do` imposta il flag IP *Don't Fragment*; payload 1472 + 20 IP + 8 ICMP = 1500 byte):
  ```bash
  ping -M do -s 1472 -c 3 10.0.1.20     # Se fallisce, scendi a 1400, 1392, 1360 finché passa!
  # Fix lato router/firewall: consenti ICMP frag-needed oppure applica TCP MSS Clamping in nftables!
  ```

---

## 3. Configurazione Persistente & Networking Avanzato Linux

### 3.1 `nmcli` (RHEL/Rocky/Fedora) vs `netplan` (Ubuntu Server)
```bash
# RHEL / Rocky (NetworkManager)
sudo nmcli con mod "eth0" ipv4.addresses 192.168.56.20/24 \
  ipv4.gateway 192.168.56.1 ipv4.dns "1.1.1.1 8.8.8.8" ipv4.method manual
sudo nmcli con up "eth0"

# Ubuntu Server (netplan in /etc/netplan/01-netcfg.yaml):
# USA SEMPRE 'netplan try' da remoto -> rollback automatico in 120s se perdi SSH!
sudo netplan try
```

### 3.2 VLAN 802.1Q, Linux Bridge, Bonding (LACP 802.3ad) & Policy-Based Routing
```bash
# 1. Interfaccia VLAN 802.1Q (tag ID 100) sopra eth0
sudo ip link add link eth0 name eth0.100 type vlan id 100
sudo ip addr add 10.100.0.10/24 dev eth0.100 && sudo ip link set eth0.100 up

# 2. Linux Bridge L2 (switch virtuale nel kernel, base di KVM/Proxmox e Docker!)
sudo ip link add br0 type bridge && sudo ip link set br0 up
sudo ip link set eth1 master br0
bridge link show && bridge fdb show br br0    # Tabella MAC learning dello switch virtuale!

# 3. Bonding (aggregazione NIC per ridondanza/banda):
#    mode 1 = active-backup (nessuna config switch richiesta)
#    mode 4 = 802.3ad LACP (banda aggregata + failover, richiede LACP sullo switch!)
cat /proc/net/bonding/bond0

# 4. Policy-Based Routing (multi-homing con 2 NIC e 2 gateway diversi -> evita routing asimmetrico!)
sudo ip route add default via 10.20.0.1 dev eth1 table 100
sudo ip rule add from 10.20.0.5/32 table 100 priority 100
ip rule show
```

### 3.3 Network Namespaces (`ip netns`) & `veth` Pairs (Il Motore della Rete Container)
```bash
# Crea un ambiente di rete isolato collegato all'host tramite cavo virtuale (veth pair):
sudo ip netns add lab-ns
sudo ip link add veth-host type veth peer name veth-ns
sudo ip link set veth-ns netns lab-ns
sudo ip addr add 10.200.1.1/24 dev veth-host && sudo ip link set veth-host up
sudo ip netns exec lab-ns ip link set lo up
sudo ip netns exec lab-ns ip addr add 10.200.1.2/24 dev veth-ns
sudo ip netns exec lab-ns ip link set veth-ns up
sudo ip netns exec lab-ns ping -c 2 10.200.1.1
# Pulizia: sudo ip netns del lab-ns
```

---

## 4. Troubleshooting L2 → L7, DNS, `tcpdump` BPF, `nftables` & WireGuard

### 4.1 DNS & Debugging L4/L7
```bash
# Ordine reale risoluzione nomi in /etc/nsswitch.conf (hosts: files dns)
resolvectl status
dig +short example.com A
dig @1.1.1.1 example.com +trace        # Segue tutta la delega dalla root zone '.' fino al nameserver autoritativo
mtr -rwzbc 20 8.8.8.8                  # Latenza e packet loss hop-by-hop (ASN + jitter)
nc -zv -w 3 10.0.1.20 5432             # Test porta TCP aperta con timeout 3s

# Breakdown preciso dei tempi HTTP/TLS:
curl -w "\ndns:%{time_namelookup}s tcp:%{time_connect}s tls:%{time_appconnect}s ttfb:%{time_starttransfer}s total:%{time_total}s\n" \
     -o /dev/null -s https://example.com
```

### 4.2 `tcpdump` — Filtri BPF da Senior SRE
```bash
# 1. Solo handshake e reset TCP (SYN, FIN, RST): scopri subito porte filtrate vs rifiutate!
sudo tcpdump -i any -nn 'tcp[tcpflags] & (tcp-syn|tcp-fin|tcp-rst) != 0 and port 443'

# 2. Cattura traffico DNS live senza buffering (-l)
sudo tcpdump -i any -nn -l port 53

# 3. Cattura ICMP (utile per debug PMTUD / Firewall 'admin-prohibited'!)
sudo tcpdump -i any -nn icmp or icmp6

# 4. Salva capture completa (-s 0) per analisi in Wireshark, ruotando ogni 100 MB (-C 100 -W 5) così non riempi il disco!
sudo tcpdump -i eth0 -nn -s 0 -C 100 -W 5 -w /tmp/trace.pcap 'host 10.0.1.20 and not port 22'
```

### 4.3 `nftables` Production Ruleset (con Sets, Rate Limiting & NAT)
```nft
#!/usr/sbin/nft -f
flush ruleset

table inet filter {
    set trusted_ssh {
        type ipv4_addr
        flags interval
        elements = { 10.0.0.0/8, 192.168.56.0/24 }
    }
    chain input {
        type filter hook input priority 0; policy drop;
        iif "lo" accept
        ct state established,related accept
        ct state invalid drop
        ip protocol icmp limit rate 10/second accept
        ip6 nexthdr icmpv6 limit rate 10/second accept
        ip saddr @trusted_ssh tcp dport 22 ct state new limit rate 5/minute accept
        tcp dport { 80, 443 } accept
        counter log prefix "nft-input-drop: " limit rate 5/minute drop
    }
    chain forward { type filter hook forward priority 0; policy drop; }
    chain output  { type filter hook output  priority 0; policy accept; }
}
```
```bash
sudo nft -c -f /etc/nftables.conf      # '-c' valida la sintassi SENZA applicare le regole!
sudo nft list ruleset                  # Mostra l'intero ruleset attivo nel kernel
```
*(Trappola Docker + UFW: Docker scrive direttamente nelle hook Netfilter di `PREROUTING`/`FORWARD`, bypassando `ufw`! Usa sempre `-p 127.0.0.1:5432:5432` per i servizi locali).*

### 4.4 WireGuard (VPN Kernel-Space Moderna)
WireGuard gira direttamente nel kernel Linux usando crittografia moderna (Curve25519 + ChaCha20-Poly1305 + BLAKE2s), handshake velocissimo, roaming trasparente e **stealth totale** (scarta silenziosamente qualsiasi pacchetto UDP non autenticato: invisibile a `nmap`!).
```ini
# /etc/wireguard/wg0.conf (permessi 0600!)
[Interface]
Address = 10.99.0.1/24
ListenPort = 51820
PrivateKey = <SERVER_PRIVATE_KEY>

[Peer]
PublicKey = <CLIENT_PUBLIC_KEY>
AllowedIPs = 10.99.0.2/32
```
```bash
sudo systemctl enable --now wg-quick@wg0
sudo wg show
```

---

## 5. SSH Hardening, Certificati SSH (CA) & Tunneling (`-L`, `-R`, `-D`, `-J`)

### 5.1 Hardening `/etc/ssh/sshd_config.d/99-hardening.conf`
```text
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AllowUsers ops deploy
MaxAuthTries 3
LoginGraceTime 30
X11Forwarding no
AllowAgentForwarding no
ClientAliveInterval 300
ClientAliveCountMax 2
```
* Procedura anti-lockout: **`sudo sshd -t && sudo systemctl reload sshd`**, poi testa un nuovo login in un secondo terminale lasciando aperta la sessione attuale!

### 5.2 I 4 Tunnel SSH & `~/.ssh/config`
* **`-L 127.0.0.1:5433:10.0.1.20:5432`** (Local Forward): porta locale cifrata verso DB privato dietro bastion.
* **`-R 9000:127.0.0.1:8000`** (Remote Forward): espone servizio locale su porta remota.
* **`-D 127.0.0.1:1080`** (Dynamic SOCKS5): proxy dinamico verso l'intera rete interna.
* **`-J ops@bastion admin@10.0.1.50`** (ProxyJump): salto multi-hop senza mai copiare chiavi private sul bastion!
* **SSH Certificate Authority (Enterprise)**: invece di distribuire `authorized_keys` su 500 server, firmi le chiavi utente con una CA centrale (`ssh-keygen -s ca_user_key -I mario -n ops -V +8h id_ed25519.pub`): i certificati scadono automaticamente dopo 8 ore e i server devono conoscere solo `TrustedUserCAKeys /etc/ssh/ca_user.pub`!
