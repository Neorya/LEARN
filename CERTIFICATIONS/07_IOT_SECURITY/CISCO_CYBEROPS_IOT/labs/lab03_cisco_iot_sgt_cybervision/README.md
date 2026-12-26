# Lab 03 — Cisco IoT/OT Security: Cyber Vision DPI, TrustSec SGT & ISE pxGrid

## Obiettivo
Simulare in `/tmp/cbrops_lab03` l'analisi passiva del traffico industriale **Modbus/TCP (porta 502)** in stile **Cisco Cyber Vision**, rilevare un comando di scrittura non autorizzato verso un PLC, generare la matrice di microsegmentazione **Cisco TrustSec (SGT / SGACL)** integrata con **Cisco ISE (pxGrid)** e validare la configurazione di hardening per switch **Catalyst IE3400** e router **IR1101**.

## Domini Coperti
- **Cisco IoT & OT Security Architecture**: Purdue Model, Cisco Cyber Vision DPI, Cisco TrustSec SGT/SGACL, Cisco ISE pxGrid, Catalyst IE & IR1101 Secure Remote Access.

## Prerequisiti
- Ambiente Linux con `python3`, `tcpdump`, `grep`.

---

## Step 1 — Generare Traffico Industriale Modbus/TCP (Lettura Legittima vs Scrittura Anomala)

Nel protocollo **Modbus/TCP (TCP porta 502)**:
- Function Code `0x03` = *Read Holding Registers* (operazione di monitoraggio normale da HMI).
- Function Code `0x06` = *Write Single Register* (modifica parametri PLC — critica se proviene da un IP non autorizzato!).

```bash
mkdir -p /tmp/cbrops_lab03
cd /tmp/cbrops_lab03

cat << 'EOF' > gen_modbus_pcap.py
import struct, time

def eth_ipv4_tcp(src_ip, dst_ip, sport, dport, payload):
    eth = b'\x00\x11\x22\x33\x44\x55\x66\x77\x88\x99\xaa\xbb\x08\x00'
    src = bytes(map(int, src_ip.split('.')))
    dst = bytes(map(int, dst_ip.split('.')))
    tcp_hdr = struct.pack('!HHIIBBHHH', sport, dport, 2000, 1, 5 << 4, 0x18, 64240, 0, 0)
    ip_len = 20 + len(tcp_hdr) + len(payload)
    ip_hdr = struct.pack('!BBHHHBBH4s4s', 0x45, 0, ip_len, 10, 0, 64, 6, 0, src, dst)
    return eth + ip_hdr + tcp_hdr + payload

# MBAP Header (7 bytes): TransID(2), ProtoID=0(2), Length(2), UnitID(1) + PDU (FuncCode(1), RegAddr(2), Value/Qty(2))
# 1. HMI (10.50.20.10) -> PLC (10.50.10.5): Read Holding Registers (FC 0x03), Addr 0x0001, Qty 4
modbus_read  = struct.pack('!HHHBBHH', 1, 0, 6, 1, 0x03, 0x0001, 0x0004)
# 2. Rogue IT Host (10.99.50.88) -> PLC (10.50.10.5): Write Single Register (FC 0x06), Addr 0x0001, Val 9999
modbus_write = struct.pack('!HHHBBHH', 2, 0, 6, 1, 0x06, 0x0001, 9999)

pkts = [
    eth_ipv4_tcp('10.50.20.10', '10.50.10.5', 51200, 502, modbus_read),
    eth_ipv4_tcp('10.99.50.88', '10.50.10.5', 51201, 502, modbus_write),
]

with open('ot_modbus.pcap', 'wb') as f:
    f.write(struct.pack('<IHHiIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1))
    ts = int(time.time())
    for i, p in enumerate(pkts):
        f.write(struct.pack('<IIII', ts + i, 0, len(p), len(p)))
        f.write(p)
print("Generato ot_modbus.pcap con 2 frame Modbus/TCP.")
EOF
python3 gen_modbus_pcap.py
```

---

## Step 2 — Simulazione Motore DPI Passivo (Stile Cisco Cyber Vision Sensor)

```bash
cat << 'EOF' > cybervision_dpi_sim.py
import struct, socket

AUTHORIZED_WRITERS = {"10.50.15.20"} # Solo Engineering Workstation
SGT_MAP = {
    "10.50.10.5":  ("SGT 10", "PLC_Line1"),
    "10.50.20.10": ("SGT 20", "HMI_Operators"),
    "10.99.50.88": ("SGT 50", "Enterprise_IT"),
}
FC_NAMES = {0x03: "Read Holding Registers", 0x06: "Write Single Register"}

with open("ot_modbus.pcap", "rb") as f:
    f.read(24) # skip global pcap header
    while True:
        hdr = f.read(16)
        if not hdr: break
        _, _, incl_len, _ = struct.unpack("<IIII", hdr)
        pkt = f.read(incl_len)
        src_ip = socket.inet_ntoa(pkt[26:30])
        dst_ip = socket.inet_ntoa(pkt[30:34])
        dport = struct.unpack("!H", pkt[36:38])[0]
        if dport == 502:
            modbus = pkt[54:]
            fc = modbus[7]
            reg, val = struct.unpack("!HH", modbus[8:12])
            s_sgt = SGT_MAP.get(src_ip, ("SGT ?", "Unknown"))
            d_sgt = SGT_MAP.get(dst_ip, ("SGT ?", "Unknown"))
            status = "OK"
            if fc == 0x06 and src_ip not in AUTHORIZED_WRITERS:
                status = "CRITICAL ALERT -> Unauthorized PLC Write! Enforce SGACL DENY (SGT 50 -> SGT 10)"
            print(f"[DPI] {src_ip} ({s_sgt[0]}:{s_sgt[1]}) -> {dst_ip} ({d_sgt[0]}:{d_sgt[1]}) | FC=0x{fc:02x} ({FC_NAMES.get(fc)}) Reg={reg} Val={val} | {status}")
EOF
python3 cybervision_dpi_sim.py
```

---

## Step 3 — Generazione Policy TrustSec SGACL & Checklist Hardening IE3400 / IR1101

```bash
cat << 'EOF' > ie3400_trustsec_policy.cfg
! Configurazione Cisco Catalyst IE3400 - TrustSec Enforcement (da Cisco ISE via pxGrid)
cts authorization list ISE-CTS
cts role-based enforcement
cts role-based enforcement vlan-list 10,20,50

ip access-list role-based SGACL-HMI-TO-PLC
 permit tcp dst eq 502
 deny ip log

ip access-list role-based SGACL-DENY-ALL
 deny ip log

! Matrice SGT: HMI (20) -> PLC (10) permesso solo Modbus; IT (50) -> PLC (10) bloccato
cts role-based permissions from 20 to 10 SGACL-HMI-TO-PLC
cts role-based permissions from 50 to 10 SGACL-DENY-ALL

! Hardening L2 su porta PLC (Gi1/1)
interface GigabitEthernet1/1
 switchport mode access
 switchport access vlan 10
 switchport port-security
 switchport port-security maximum 1
 spanning-tree bpduguard enable
 no cdp enable
EOF

# Verifica rapida sintassi delle direttive critiche nella configurazione generata
grep -E "cts role-based permissions|bpduguard|port-security" ie3400_trustsec_policy.cfg
```

---

## Output Attesi & Verifica Finale

1. **Rilevamento DPI Passivo**: lo script `cybervision_dpi_sim.py` mostra:
   - `10.50.20.10 (SGT 20:HMI_Operators) -> 10.50.10.5 (SGT 10:PLC_Line1) | FC=0x03 (Read Holding Registers) | OK`
   - `10.99.50.88 (SGT 50:Enterprise_IT) -> 10.50.10.5 (SGT 10:PLC_Line1) | FC=0x06 (Write Single Register) Reg=1 Val=9999 | CRITICAL ALERT`
2. **Microsegmentazione TrustSec**: `ie3400_trustsec_policy.cfg` applica `SGACL-DENY-ALL` da `SGT 50` a `SGT 10`, impedendo all'host IT di raggiungere il PLC indipendentemente dall'indirizzo IP.
3. **Pulizia opzionale**: `rm -rf /tmp/cbrops_lab03`.
