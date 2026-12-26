# Lab 01 — NetFlow, PCAP Triage & Log Correlation

## Obiettivo
Simulare uno scenario SOC Tier 1/2 completo in `/tmp/cbrops_lab01`: generare un PCAP sintetico realistico contenente traffico benigno, un **TCP SYN port scan**, **DNS Tunneling** e una transazione **HTTP C2**, quindi eseguire analisi di sessione (stile NetFlow/IPFIX), ispezione pacchetti (`tcpdump` / `tshark`) e correlazione con log Proxy/Firewall.

## Domini Coperti
- **200-201 CBROPS — Domain 1 & 2**: Security Concepts & Security Monitoring (45%)
- **200-201 CBROPS — Domain 4**: Network Intrusion Analysis (estrazione artefatti PCAP)

## Prerequisiti
- Ambiente Linux con `python3`, `tcpdump` (opzionale `tshark` / `wireshark-cli`), `awk`, `grep`.

---

## Step 1 — Creare la Directory di Lavoro e i Log Simulati (Firewall + Proxy)

```bash
mkdir -p /tmp/cbrops_lab01
cd /tmp/cbrops_lab01

# 1. Simulazione log Firewall Cisco ASA
cat << 'EOF' > asa_firewall.log
2026-12-03T09:10:01Z %ASA-6-302013: Built outbound TCP connection 1001 for outside:93.184.216.34/443 to inside:10.10.20.15/51002
2026-12-03T09:11:12Z %ASA-4-106023: Deny tcp src outside:198.51.100.77/44120 dst dmz:192.0.2.10/22 by access-group "OUTSIDE_IN"
2026-12-03T09:11:13Z %ASA-4-106023: Deny tcp src outside:198.51.100.77/44121 dst dmz:192.0.2.10/445 by access-group "OUTSIDE_IN"
2026-12-03T09:11:14Z %ASA-4-106023: Deny tcp src outside:198.51.100.77/44122 dst dmz:192.0.2.10/3389 by access-group "OUTSIDE_IN"
2026-12-03T09:12:05Z %ASA-6-302013: Built outbound TCP connection 1002 for outside:203.0.113.88/8080 to inside:10.10.20.45/49910
EOF

# 2. Simulazione log Web Proxy (Squid / Cisco WSA style)
cat << 'EOF' > proxy_access.log
1796289001.102   115 10.10.20.15 TCP_MISS/200 4520 GET https://www.cisco.com/index.html - HIER_DIRECT/93.184.216.34 text/html
1796289125.440   280 10.10.20.45 TCP_MISS/200 68412 GET http://203.0.113.88:8080/api/update.jpg - HIER_DIRECT/203.0.113.88 application/x-dosexec
1796289185.510    42 10.10.20.45 TCP_MISS/200 128 POST http://203.0.113.88:8080/beacon?id=host45 - HIER_DIRECT/203.0.113.88 text/plain
1796289245.512    41 10.10.20.45 TCP_MISS/200 128 POST http://203.0.113.88:8080/beacon?id=host45 - HIER_DIRECT/203.0.113.88 text/plain
EOF
```

---

## Step 2 — Generare un PCAP Reale Multi-Protocollo (senza dipendenze esterne)

Lo script Python seguente genera un file `soc_triage.pcap` valido (formato libpcap standard) contenente pacchetti IP/TCP (SYN scan + richiesta HTTP sospetta) e IP/UDP (query DNS tunneling):

```bash
cat << 'EOF' > gen_pcap.py
import struct, time

def write_pcap(filename, packets):
    with open(filename, 'wb') as f:
        # Global Header: magic, major=2, minor=4, thiszone=0, sigfigs=0, snaplen=65535, network=1 (Ethernet)
        f.write(struct.pack('<IHHiIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1))
        ts = int(time.time())
        for i, pkt in enumerate(packets):
            f.write(struct.pack('<IIII', ts + i, 0, len(pkt), len(pkt)))
            f.write(pkt)

def eth_ipv4_tcp(src_ip, dst_ip, sport, dport, flags, payload=b''):
    eth = b'\x00\x11\x22\x33\x44\x55\x66\x77\x88\x99\xaa\xbb\x08\x00'
    src = bytes(map(int, src_ip.split('.')))
    dst = bytes(map(int, dst_ip.split('.')))
    tcp_hdr = struct.pack('!HHIIBBHHH', sport, dport, 1000, 0, 5 << 4, flags, 64240, 0, 0)
    ip_len = 20 + len(tcp_hdr) + len(payload)
    ip_hdr = struct.pack('!BBHHHBBH4s4s', 0x45, 0, ip_len, 1, 0, 64, 6, 0, src, dst)
    return eth + ip_hdr + tcp_hdr + payload

def eth_ipv4_udp_dns(src_ip, dst_ip, qname):
    eth = b'\x00\x11\x22\x33\x44\x55\x66\x77\x88\x99\xaa\xbb\x08\x00'
    src = bytes(map(int, src_ip.split('.')))
    dst = bytes(map(int, dst_ip.split('.')))
    labels = b''.join(bytes([len(p)]) + p.encode() for p in qname.split('.')) + b'\x00'
    dns = struct.pack('!HHHHHH', 0x1337, 0x0100, 1, 0, 0, 0) + labels + struct.pack('!HH', 16, 1) # TXT query
    udp_hdr = struct.pack('!HHHH', 53001, 53, 8 + len(dns), 0)
    ip_len = 20 + len(udp_hdr) + len(dns)
    ip_hdr = struct.pack('!BBHHHBBH4s4s', 0x45, 0, ip_len, 2, 0, 64, 17, 0, src, dst)
    return eth + ip_hdr + udp_hdr + dns

pkts = []
# 1. SYN Scan da 198.51.100.77 verso 192.0.2.10 su porte 22, 80, 445, 3389
for port in [22, 80, 445, 3389]:
    pkts.append(eth_ipv4_tcp('198.51.100.77', '192.0.2.10', 44120 + port % 10, port, 0x02))

# 2. HTTP C2 Beacon da 10.10.20.45 verso 203.0.113.88:8080
http_req = b"GET /api/update.jpg HTTP/1.1\r\nHost: 203.0.113.88:8080\r\nUser-Agent: Mozilla/4.0 (compatible; MSIE 6.0)\r\n\r\n"
pkts.append(eth_ipv4_tcp('10.10.20.45', '203.0.113.88', 49910, 8080, 0x18, http_req))

# 3. DNS Tunneling (sottodominio hex ad alta entropia, query TXT)
for chunk in ["4a7f9c2e8b1d00ff12aa", "9e8d7c6b5a4f3e2d1c0b"]:
    pkts.append(eth_ipv4_udp_dns('10.10.20.45', '8.8.8.8', f"{chunk}.exfil.bad-domain.xyz"))

write_pcap('soc_triage.pcap', pkts)
print("Generato soc_triage.pcap con", len(pkts), "pacchetti.")
EOF
python3 gen_pcap.py
```

---

## Step 3 — Analisi PCAP e Correlazione Log (Triage SOC)

```bash
# 1. Ispezione pacchetti SYN (rilevamento port scan) con tcpdump
tcpdump -r soc_triage.pcap -nn 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'

# 2. Ispezione payload HTTP in ASCII
tcpdump -r soc_triage.pcap -nn -A 'tcp port 8080'

# 3. Ispezione query DNS sospette (record TXT ad alta entropia)
tcpdump -r soc_triage.pcap -nn -v 'udp port 53'

# 4. Correlazione Proxy Log: individua file con estensione .jpg ma MIME eseguibile!
grep -E "application/x-dosexec|octet-stream" proxy_access.log

# 5. Estrazione riepilogo stile NetFlow (5-tuple + conteggio pacchetti)
tcpdump -r soc_triage.pcap -nn -q | awk '{print $2, $3, $4, $5}' | sort | uniq -c | sort -rn
```

---

## Output Attesi & Verifica Finale

1. **Port Scan rilevato**: `198.51.100.77` invia 4 pacchetti TCP `SYN` consecutivi verso `192.0.2.10` sulle porte `22, 80, 445, 3389`, confermato dai log `%ASA-4-106023` (Deny).
2. **Host Interno Compromesso**: `10.10.20.45` ha:
   - Scaricato un eseguibile camuffato da immagine (`update.jpg` con MIME `application/x-dosexec`) da `203.0.113.88:8080`.
   - Inviato beacon HTTP periodici ogni 60 secondi (`POST /beacon?id=host45`).
   - Eseguito query DNS `TXT` verso `*.exfil.bad-domain.xyz` con sottodomini esadecimali (indicatore di **DNS Tunneling**).
3. **Pulizia opzionale**: `rm -rf /tmp/cbrops_lab01`.
