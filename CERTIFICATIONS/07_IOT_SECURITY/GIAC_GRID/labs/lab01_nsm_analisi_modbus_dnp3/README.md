# Lab 01 — NSM e Analisi Passiva di Protocolli Industriali (Modbus/TCP e DNP3)

## Obiettivo
Simulare un ambiente di monitoraggio passivo (NSM) per traffico industriale in `/tmp/grid_lab01`, generare un PCAP sintetico contenente comunicazioni baseline Modbus/TCP e una scrittura anomala da un host non autorizzato, analizzare i pacchetti con Python/`tshark` e produrre un report di baseline e alert.

## Domini Coperti
- **Dominio 3**: Network Security Monitoring (NSM) & Protocolli Industriali (Modbus/TCP, baseline deterministica).
- **Dominio 1**: Architettura ICS/OT (separazione tra SCADA Master, EWS e PLC).

## Prerequisiti
- Linux con `python3` (libreria standard, nessuna dipendenza esterna richiesta).
- Opzionale: `tshark` (per l'analisi aggiuntiva con filtri Wireshark).

---

## Procedura Passo-Passo

### Step 1 — Creare l'ambiente di lavoro
```bash
mkdir -p /tmp/grid_lab01
cd /tmp/grid_lab01
```

### Step 2 — Generare una cattura PCAP sintetica Modbus/TCP (Baseline + Anomalia)
Creiamo uno script Python che costruisce un file PCAP valido (`ot_traffic.pcap`) contenente:
- Letture regolari `FC 03` (Read Holding Registers) dallo SCADA Master `10.20.2.10` verso il PLC `10.20.1.50:502`.
- Una scrittura anomala `FC 06` (Write Single Register) da un host non autorizzato `10.20.4.99` (subnet IT) verso `10.20.1.50:502`.

```bash
cat << 'EOF' > /tmp/grid_lab01/gen_modbus_pcap.py
import socket, struct, time

def eth_ipv4_tcp_frame(src_ip, dst_ip, src_port, dst_port, payload):
    eth = b'\x00\x11\x22\x33\x44\x55\x66\x77\x88\x99\xaa\xbb\x08\x00'
    tcp_hdr = struct.pack('!HHLLBBHHH', src_port, dst_port, 1000, 1000, (5 << 4), 0x18, 65535, 0, 0)
    total_len = 20 + len(tcp_hdr) + len(payload)
    ip_hdr = struct.pack('!BBHHHBBH4s4s', 0x45, 0, total_len, 1, 0, 64, 6, 0,
                         socket.inet_aton(src_ip), socket.inet_aton(dst_ip))
    return eth + ip_hdr + tcp_hdr + payload

def modbus_pdu(tx_id, unit_id, func_code, data):
    pdu = struct.pack('!BB', unit_id, func_code) + data
    mbap = struct.pack('!HHH', tx_id, 0, len(pdu))
    return mbap + pdu

packets = []
# 5 letture legittime FC 03 (Read Holding Registers) dallo SCADA Master
for i in range(1, 6):
    p = modbus_pdu(i, 1, 3, struct.pack('!HH', 100, 10))
    packets.append(eth_ipv4_tcp_frame("10.20.2.10", "10.20.1.50", 49152 + i, 502, p))

# 1 scrittura anomala FC 06 (Write Single Register) da host IT non autorizzato
p_anom = modbus_pdu(99, 1, 6, struct.pack('!HH', 105, 9999))
packets.append(eth_ipv4_tcp_frame("10.20.4.99", "10.20.1.50", 51200, 502, p_anom))

with open("/tmp/grid_lab01/ot_traffic.pcap", "wb") as f:
    # Global PCAP header (Ethernet link-type = 1)
    f.write(struct.pack('<IHHiIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1))
    ts = int(time.time())
    for idx, pkt in enumerate(packets):
        f.write(struct.pack('<IIII', ts + idx, 0, len(pkt), len(pkt)))
        f.write(pkt)

print("Generato /tmp/grid_lab01/ot_traffic.pcap con", len(packets), "pacchetti Modbus/TCP.")
EOF

python3 /tmp/grid_lab01/gen_modbus_pcap.py
```

### Step 3 — Analisi passiva e rilevamento violazioni di baseline
Scriviamo un analizzatore NSM leggero in Python che legge il PCAP passivamente e segnala qualsiasi scrittura (`FC 5, 6, 15, 16`) o sorgente esterna alla whitelist SCADA (`10.20.2.10`).

```bash
cat << 'EOF' > /tmp/grid_lab01/nsm_analyzer.py
import socket, struct

AUTHORIZED_MASTERS = {"10.20.2.10"}
WRITE_FUNCS = {5, 6, 15, 16}

with open("/tmp/grid_lab01/ot_traffic.pcap", "rb") as f:
    f.read(24)  # skip global header
    idx = 0
    while True:
        hdr = f.read(16)
        if not hdr:
            break
        _, _, incl_len, _ = struct.unpack('<IIII', hdr)
        pkt = f.read(incl_len)
        idx += 1
        src_ip = socket.inet_ntoa(pkt[26:30])
        dst_ip = socket.inet_ntoa(pkt[30:34])
        dst_port = struct.unpack('!H', pkt[36:38])[0]
        if dst_port == 502:
            mbap_pdu = pkt[54:]
            tx_id, proto_id, length, unit_id, fc = struct.unpack('!HHHBB', mbap_pdu[:8])
            reg, val = struct.unpack('!HH', mbap_pdu[8:12])
            status = "OK (Baseline)"
            if src_ip not in AUTHORIZED_MASTERS or fc in WRITE_FUNCS:
                status = "ALERT: Unauthorized Master / Write Function!"
            print(f"[PKT {idx}] {src_ip} -> {dst_ip}:502 | FC={fc:02d} | Reg={reg} Val={val} | {status}")
EOF

python3 /tmp/grid_lab01/nsm_analyzer.py
```

### Step 4 — Verifica opzionale con `tshark` (se installato)
```bash
if command -v tshark >/dev/null 2>&1; then
  tshark -r /tmp/grid_lab01/ot_traffic.pcap -Y "modbus" \
    -T fields -e ip.src -e ip.dst -e modbus.func_code -e modbus.reference
fi
```

---

## Output Atteso
```text
[PKT 1] 10.20.2.10 -> 10.20.1.50:502 | FC=03 | Reg=100 Val=10 | OK (Baseline)
...
[PKT 5] 10.20.2.10 -> 10.20.1.50:502 | FC=03 | Reg=100 Val=10 | OK (Baseline)
[PKT 6] 10.20.4.99 -> 10.20.1.50:502 | FC=06 | Reg=105 Val=9999 | ALERT: Unauthorized Master / Write Function!
```

## Verifica Finale
- Il file `/tmp/grid_lab01/ot_traffic.pcap` è stato generato e analizzato senza iniettare traffico attivo.
- L'analizzatore ha identificato l'IP `10.20.4.99` (esterno alla whitelist Level 2) e la scrittura `FC=06` sul registro `105`.
- Pulizia opzionale: `rm -rf /tmp/grid_lab01`.
