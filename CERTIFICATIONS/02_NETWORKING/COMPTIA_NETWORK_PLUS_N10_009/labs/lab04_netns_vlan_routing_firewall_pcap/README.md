# Lab 04 — Topologia Multi-VLAN 802.1Q, Inter-VLAN Routing, Firewall Stateful, Fault Injection & Analisi PCAP/Log

**Obiettivi Network+ N10-009 coperti:**
- **Dominio 1:** Incapsulamento 802.1Q, MTU/PMTUD, Subnetting IPv4 (`/26`).
- **Dominio 2:** VLAN, Trunk 802.1Q, Inter-VLAN Routing (Router-on-a-Stick / SVI), NAT/PAT.
- **Dominio 4:** Firewall Stateful vs Stateless ACL, rilevamento ARP Spoofing.
- **Dominio 5:** Troubleshooting avanzato con `ip`, `bridge vlan`, `tcpdump`, `ping -M do`, `ss` e analisi log/contatori.

**Ambiente:** Qualsiasi host/VM Linux con `iproute2`, `iptables`, `tcpdump` e `python3`. Tutti i file temporanei e dataset vengono creati in `/tmp/netplus_lab04/`.

---

## Architettura della Topologia di Laboratorio

Costruiremo in memoria (usando **Linux Network Namespaces** `ip netns` e un **Linux Bridge VLAN-aware**) una rete aziendale completa con 2 VLAN, un Trunk 802.1Q e un Router-on-a-Stick:

```text
  [ ns-pc10 (VLAN 10 - USERS) ]              [ ns-srv20 (VLAN 20 - DMZ) ]
     IP: 10.20.10.10/26                         IP: 10.20.20.20/26
     GW: 10.20.10.1                             GW: 10.20.20.1
            | (access vlan 10)                         | (access vlan 20)
            +-------------------+   +------------------+
                                |   |
                      +-----------------------+
                      |  br-sw0 (802.1Q SW)   |  (vlan_filtering=1)
                      +-----------------------+
                                  |
                          Trunk 802.1Q (vid 10, 20)
                                  |
                      +-----------------------+
                      |  ns-rtr (Router L3)   |
                      |  eth0.10: 10.20.10.1  |
                      |  eth0.20: 10.20.20.1  |
                      |  ip_forward=1 + FW    |
                      +-----------------------+
```

---

## Parte 1 — Generazione Workspace e Dataset di Troubleshooting in `/tmp/netplus_lab04/`

Questo blocco **non richiede privilegi root** e genera in `/tmp/netplus_lab04/` tre artefatti realistici d'esame (log Syslog, contatori interfaccia con Duplex Mismatch e tabella ARP compromessa) da analizzare subito:

```bash
mkdir -p /tmp/netplus_lab04

# 1. Dataset Syslog con diversi livelli di severità (RFC 5424: 0=Emerg .. 7=Debug)
cat << 'EOF' > /tmp/netplus_lab04/network_syslog.log
2026-12-03T09:10:01Z sw-access-02 <134> %LINK-5-CHANGED: Interface Gi0/12, changed state to up
2026-12-03T09:11:14Z sw-access-02 <132> %SPANTREE-4-BPDU_GUARD: Received BPDU on PortFast enable port Gi0/12. Disabling port (err-disabled)
2026-12-03T09:12:03Z sw-core-01   <131> %DAI-3-ARP_INVALID: Invalid ARP packet on Gi1/0/4 vlan 10 src-mac de:ad:be:ef:00:99 src-ip 10.20.10.1
2026-12-03T09:13:45Z rtr-edge-01  <130> %ENV-2-PSU_FAIL: Redundant Power Supply #2 failed - running on PSU #1 only
2026-12-03T09:14:22Z fw-perim-01  <132> %FW-4-DENY: TCP 10.20.10.10:51234 -> 10.20.20.20:22 (Policy: BLOCK_USERS_TO_DMZ_SSH)
EOF

# 2. Dataset Contatori Interfaccia (simula output switch / NIC)
cat << 'EOF' > /tmp/netplus_lab04/iface_counters.txt
Interface: Gi0/24 (Uplink IDF-2 -> MDF)
  Speed: 1000Mb/s (Forced), Duplex: Half (MISMATCH!)
  RX packets: 1842900  errors: 14820  dropped: 310  overruns: 0  CRC/FCS: 14510  runts: 295  giants: 0
  TX packets: 1901120  errors: 9412   dropped: 0    collisions: 9412  late-collisions: 8870
EOF

# 3. Dataset Tabella ARP compromessa (ARP Poisoning / MitM)
cat << 'EOF' > /tmp/netplus_lab04/arp_snapshot.txt
? (10.20.10.1)  at de:ad:be:ef:00:99 [ether] on eth0   # Gateway
? (10.20.10.15) at 00:50:56:a1:22:10 [ether] on eth0   # Host legittimo
? (10.20.10.42) at de:ad:be:ef:00:99 [ether] on eth0   # Attaccante (stesso MAC del Gateway!)
EOF

ls -la /tmp/netplus_lab04/
```

### Analisi Rapida dei Dataset (Comandi CLI)
```bash
# Trova gli eventi critici (severità <= 3: Emergency/Alert/Critical/Error) nel syslog:
grep -E "%[A-Z]+-[0-3]-" /tmp/netplus_lab04/network_syslog.log

# Rileva MAC duplicati nello snapshot ARP (indicatore immediato di ARP Spoofing):
awk '{print $4}' /tmp/netplus_lab04/arp_snapshot.txt | sort | uniq -cd

# Estrai gli errori L1/L2 dai contatori interfaccia:
grep -E "Duplex|CRC|late-collisions|runts" /tmp/netplus_lab04/iface_counters.txt
```

---

## Parte 2 — Provisioning della Topologia Multi-VLAN 802.1Q Live (`ip netns`)

> **Nota:** Richiede `sudo` su una VM o host Linux (non eseguibile in container privi di `CAP_NET_ADMIN`).

Crea e avvia lo script di provisioning in `/tmp/netplus_lab04/setup_topology.sh`:

```bash
cat << 'EOF' > /tmp/netplus_lab04/setup_topology.sh
#!/usr/bin/env bash
set -euo pipefail

# 1. Crea i 3 Network Namespaces (PC VLAN 10, Server VLAN 20, Router L3)
ip netns add ns-pc10
ip netns add ns-srv20
ip netns add ns-rtr

# 2. Crea il Bridge VLAN-aware (Switch Layer 2 802.1Q)
ip link add br-sw0 type bridge vlan_filtering 1
ip link set br-sw0 up

# 3. Crea le coppie veth (cavi virtuali)
ip link add veth-pc10 type veth peer name sw-pc10
ip link add veth-srv20 type veth peer name sw-srv20
ip link add veth-rtr type veth peer name sw-rtr

# Collega lato switch al bridge
for p in sw-pc10 sw-srv20 sw-rtr; do
    ip link set "$p" master br-sw0
    ip link set "$p" up
done

# Configura le VLAN sul bridge (rimuove VLAN 1 di default!)
bridge vlan del dev sw-pc10 vid 1
bridge vlan add dev sw-pc10 vid 10 pvid untagged   # Access Port VLAN 10

bridge vlan del dev sw-srv20 vid 1
bridge vlan add dev sw-srv20 vid 20 pvid untagged  # Access Port VLAN 20

bridge vlan del dev sw-rtr vid 1
bridge vlan add dev sw-rtr vid 10                  # Trunk 802.1Q Tagged VLAN 10
bridge vlan add dev sw-rtr vid 20                  # Trunk 802.1Q Tagged VLAN 20

# 4. Configura ns-pc10 (VLAN 10: 10.20.10.10/26)
ip link set veth-pc10 netns ns-pc10
ip netns exec ns-pc10 ip link set lo up
ip netns exec ns-pc10 ip link set veth-pc10 up
ip netns exec ns-pc10 ip addr add 10.20.10.10/26 dev veth-pc10
ip netns exec ns-pc10 ip route add default via 10.20.10.1

# 5. Configura ns-srv20 (VLAN 20: 10.20.20.20/26) + Web Server Python sulla porta 8080
ip link set veth-srv20 netns ns-srv20
ip netns exec ns-srv20 ip link set lo up
ip netns exec ns-srv20 ip link set veth-srv20 up
ip netns exec ns-srv20 ip addr add 10.20.20.20/26 dev veth-srv20
ip netns exec ns-srv20 ip route add default via 10.20.20.1

# 6. Configura ns-rtr (Router-on-a-Stick con Subinterface 802.1Q .10 e .20)
ip link set veth-rtr netns ns-rtr
ip netns exec ns-rtr ip link set lo up
ip netns exec ns-rtr ip link set veth-rtr up

ip netns exec ns-rtr ip link add link veth-rtr name veth-rtr.10 type vlan id 10
ip netns exec ns-rtr ip link add link veth-rtr name veth-rtr.20 type vlan id 20
ip netns exec ns-rtr ip link set veth-rtr.10 up
ip netns exec ns-rtr ip link set veth-rtr.20 up
ip netns exec ns-rtr ip addr add 10.20.10.1/26 dev veth-rtr.10
ip netns exec ns-rtr ip addr add 10.20.20.1/26 dev veth-rtr.20
ip netns exec ns-rtr sysctl -q -w net.ipv4.ip_forward=1

echo "[OK] Topologia Multi-VLAN 802.1Q avviata con successo!"
EOF
chmod +x /tmp/netplus_lab04/setup_topology.sh
sudo /tmp/netplus_lab04/setup_topology.sh
```

---

## Parte 3 — Verifica 802.1Q Tagging e Firewall Stateful

```bash
# 1. Verifica tabella VLAN sullo switch br-sw0 (Access vs Trunk):
bridge vlan show

# 2. Testa connettività Inter-VLAN da PC (VLAN 10) a Server (VLAN 20):
sudo ip netns exec ns-pc10 ping -c 3 10.20.20.20

# 3. Osserva i tag IEEE 802.1Q reali (vlan 10 e vlan 20) sul Trunk sw-rtr con tcpdump:
sudo tcpdump -i sw-rtr -nn -e -c 6 'icmp'
# (In un altro terminale lancia il ping sopra: vedrai "ethertype 802.1Q (0x8100), vlan 10" e "vlan 20"!)

# 4. Avvia un server HTTP sulla porta 8080 in VLAN 20:
sudo ip netns exec ns-srv20 python3 -m http.server 8080 --bind 0.0.0.0 >/tmp/netplus_lab04/http.log 2>&1 &

# 5. Applica una policy Firewall Stateful su ns-rtr:
#    Consente SOLO HTTP 8080 da VLAN 10 -> VLAN 20 e traffico di ritorno (ESTABLISHED,RELATED); blocca tutto il resto!
sudo ip netns exec ns-rtr iptables -P FORWARD DROP
sudo ip netns exec ns-rtr iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
sudo ip netns exec ns-rtr iptables -A FORWARD -i veth-rtr.10 -o veth-rtr.20 -p tcp --dport 8080 -j ACCEPT

# Verifica: HTTP 8080 funziona, ICMP ping viene bloccato!
sudo ip netns exec ns-pc10 curl -I --max-time 3 http://10.20.20.20:8080
sudo ip netns exec ns-pc10 ping -c 2 -W 1 10.20.20.20 || echo "Ping bloccato correttamente dal Firewall!"
```

---

## Parte 4 — Esercizi di Fault Injection & Troubleshooting (Simulazione PBQ)

### Guasto 1: VLAN mancante sul Trunk (Allowed VLAN Mismatch)
```bash
# Inietta il guasto: rimuovi la VLAN 20 dal trunk sw-rtr
sudo bridge vlan del dev sw-rtr vid 20

# Sintomo: curl verso 10.20.20.20:8080 va in timeout, ma ping al proprio gateway 10.20.10.1 funziona!
# Diagnostica con:
bridge vlan show dev sw-rtr
# Fix:
sudo bridge vlan add dev sw-rtr vid 20
```

### Guasto 2: MTU Mismatch / PMTUD Blackhole
```bash
# Consenti temporaneamente ICMP per testare MTU:
sudo ip netns exec ns-rtr iptables -I FORWARD 1 -p icmp -j ACCEPT

# Inietta il guasto: abbassa la MTU sul ramo DMZ del router a 1400 byte
sudo ip netns exec ns-rtr ip link set dev veth-rtr.20 mtu 1400

# Diagnostica con ping Don't Fragment (-M do):
sudo ip netns exec ns-pc10 ping -M do -s 1472 -c 2 10.20.20.20
# Risultato atteso: "Frag needed and DF set (mtu = 1400)"!
# Test che passa (1400 - 28 = 1372):
sudo ip netns exec ns-pc10 ping -M do -s 1372 -c 2 10.20.20.20

# Fix:
sudo ip netns exec ns-rtr ip link set dev veth-rtr.20 mtu 1500
```

---

## Parte 5 — Cleanup dell'Ambiente

```bash
sudo pkill -f "http.server 8080" 2>/dev/null || true
sudo ip netns del ns-pc10 2>/dev/null || true
sudo ip netns del ns-srv20 2>/dev/null || true
sudo ip netns del ns-rtr 2>/dev/null || true
sudo ip link del br-sw0 2>/dev/null || true
rm -rf /tmp/netplus_lab04
```

---

## Checklist di Verifica Finale (Auto-Valutazione)

- [ ] Hai identificato i 2 eventi con severità $\le 3$ (`%DAI-3-ARP_INVALID` e `%ENV-2-PSU_FAIL`) in `/tmp/netplus_lab04/network_syslog.log`?
- [ ] Hai individuato il MAC duplicato `de:ad:be:ef:00:99` associato sia al Gateway (`10.20.10.1`) sia a `10.20.10.42`?
- [ ] Hai riconosciuto che `CRC/FCS` + `late-collisions` + `Duplex: Half` indicano un **Duplex Mismatch**?
- [ ] Hai osservato i tag `ethertype 802.1Q (0x8100)` per VLAN 10 e VLAN 20 su `sw-rtr` con `tcpdump -e`?
- [ ] Hai verificato che la regola `ESTABLISHED,RELATED` consente il traffico di ritorno TCP senza dover aprire manualmente tutte le porte effimere in ingresso?
- [ ] Hai misurato la soglia esatta della MTU (`1372 + 28 = 1400`) con `ping -M do -s`?
