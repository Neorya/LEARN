# Lab 01 — Analisi Passiva di Traffico Industriale (Modbus TCP) e Baseline di Rete

## Obiettivo
Simulare un ambiente di monitoraggio passivo OT su Linux (`/tmp/gicsp_lab01`), generare un campione realistico di traffico **Modbus TCP** (letture regolari dall'HMI + un comando di scrittura anomalo da un IP non autorizzato), ispezionare la struttura binaria **MBAP + PDU** e costruire una baseline difensiva per individuare scritture non autorizzate senza inviare traffico attivo verso i PLC.

## Domini GICSP Coperti
- **Dominio 02**: Protocolli industriali (Modbus TCP, MBAP Header, Function Codes), monitoraggio passivo (TAP/SPAN).
- **Dominio 05**: Identificazione anomalie di rete e correlazione baseline OT.

## Prerequisiti
- Linux con `python3` (libreria standard) e opzionalmente `tcpdump` o `tshark`.
- Permessi di scrittura in `/tmp`.

---

## Step 1 — Preparazione Ambiente di Lavoro

```bash
mkdir -p /tmp/gicsp_lab01
cd /tmp/gicsp_lab01
```

## Step 2 — Creazione di un Generatore di Frame Modbus TCP (Simulazione PCAP Locale)

Creiamo uno script Python che costruisce un file PCAP standard (`modbus_sample.pcap`) contenente:
- Pacchetto 1: HMI autorizzato (`10.20.2.10`) -> PLC (`10.20.1.50`), **FC 03** (*Read Holding Registers*, indirizzo 40001).
- Pacchetto 2: HMI autorizzato (`10.20.2.10`) -> PLC (`10.20.1.50`), **FC 01** (*Read Coils*).
- Pacchetto 3: Workstation anomala (`10.20.3.99`) -> PLC (`10.20.1.50`), **FC 06** (*Write Single Register*, modifica setpoint).

```bash
cat << 'EOF' > /tmp/gicsp_lab01/gen_modbus_pcap.py
import struct, socket, time

def build_ipv4_tcp_packet(src_ip, dst_ip, src_port, dst_port, payload):
    # Ethernet Header (14 bytes)
    eth = b'\x00\x11\x22\x33\x44\x55\x66\x77\x88\x99\xaa\xbb\x08\x00'
    # TCP Header (20 bytes, minimal valid header)
    tcp = struct.pack('!HHIIBBHHH', src_port, dst_port, 1000, 1, (5 << 4), 0x18, 64240, 0, 0)
    # IPv4 Header (20 bytes)
    total_len = 20 + len(tcp) + len(payload)
    ip = struct.pack('!BBHHHBBH4s4s', 0x45, 0, total_len, 1234, 0, 64, 6, 0,
                     socket.inet_aton(src_ip), socket.inet_aton(dst_ip))
    return eth + ip + tcp + payload

def modbus_mbap(tx_id, unit_id, pdu):
    # MBAP: Transaction ID (2B), Protocol ID (2B=0), Length (2B), Unit ID (1B)
    return struct.pack('!HHHB', tx_id, 0x0000, len(pdu) + 1, unit_id) + pdu

packets = [
    # 1. HMI -> PLC: FC 03 Read Holding Registers (Start=0, Qty=10)
    build_ipv4_tcp_packet("10.20.2.10", "10.20.1.50", 51001, 502,
                          modbus_mbap(1, 1, struct.pack('!BHH', 3, 0, 10))),
    # 2. HMI -> PLC: FC 01 Read Coils (Start=0, Qty=8)
    build_ipv4_tcp_packet("10.20.2.10", "10.20.1.50", 51002, 502,
                          modbus_mbap(2, 1, struct.pack('!BHH', 1, 0, 8))),
    # 3. Host non autorizzato -> PLC: FC 06 Write Single Register (Reg=10, Val=999)
    build_ipv4_tcp_packet("10.20.3.99", "10.20.1.50", 51003, 502,
                          modbus_mbap(3, 1, struct.pack('!BHH', 6, 10, 999))),
]

with open("/tmp/gicsp_lab01/modbus_sample.pcap", "wb") as f:
    # PCAP Global Header (Little Endian, Linktype Ethernet=1)
    f.write(struct.pack('<IHHiIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1))
    now = int(time.time())
    for i, pkt in enumerate(packets):
        f.write(struct.pack('<IIII', now + i, 0, len(pkt), len(pkt)))
        f.write(pkt)

print("Generato /tmp/gicsp_lab01/modbus_sample.pcap con", len(packets), "pacchetti Modbus TCP.")
EOF

python3 /tmp/gicsp_lab01/gen_modbus_pcap.py
```

**Output atteso**:
```text
Generato /tmp/gicsp_lab01/modbus_sample.pcap con 3 pacchetti Modbus TCP.
```

---

## Step 3 — Analizzatore Passivo Modbus TCP (Parsing MBAP + Alert Baseline)

Scriviamo un analizzatore passivo che legge il PCAP (simulando un sensore IDS collegato a un Network TAP), verifica che solo gli IP nella lista `AUTHORIZED_WRITERS` eseguano Function Code di scrittura (`5, 6, 15, 16`) e genera un alert per ogni anomalia.

```bash
cat << 'EOF' > /tmp/gicsp_lab01/passive_modbus_ids.py
import struct, socket

AUTHORIZED_HMI = {"10.20.2.10"}
WRITE_FCS = {5: "Write Single Coil", 6: "Write Single Register",
             15: "Write Multiple Coils", 16: "Write Multiple Registers"}
READ_FCS = {1: "Read Coils", 2: "Read Discrete Inputs",
            3: "Read Holding Registers", 4: "Read Input Registers"}

with open("/tmp/gicsp_lab01/modbus_sample.pcap", "rb") as f:
    f.read(24)  # Salta Global Header
    idx = 0
    alerts = 0
    while True:
        hdr = f.read(16)
        if not hdr:
            break
        _, _, incl_len, _ = struct.unpack('<IIII', hdr)
        pkt = f.read(incl_len)
        idx += 1
        # Estrai IPv4 (offset 14) e TCP (offset 34), payload Modbus a offset 54
        src_ip = socket.inet_ntoa(pkt[26:30])
        dst_ip = socket.inet_ntoa(pkt[30:34])
        dst_port = struct.unpack('!H', pkt[36:38])[0]
        if dst_port == 502 and len(pkt) >= 62:
            tx_id, proto_id, length, unit_id = struct.unpack('!HHHB', pkt[54:61])
            fc = pkt[61]
            fc_name = WRITE_FCS.get(fc, READ_FCS.get(fc, f"Other (FC {fc})"))
            print(f"[PKT {idx}] {src_ip} -> {dst_ip}:502 | Tx={tx_id} Proto={proto_id} Unit={unit_id} | FC={fc:02d} ({fc_name})")
            if fc in WRITE_FCS and src_ip not in AUTHORIZED_HMI:
                alerts += 1
                print(f"  >>> [ALERT OT-IDS] Scrittura Modbus NON AUTORIZZATA da {src_ip} verso PLC {dst_ip} (FC {fc:02d})!")
    print(f"\nRiepilogo: {idx} pacchetti analizzati, {alerts} alert critici generati.")
EOF

python3 /tmp/gicsp_lab01/passive_modbus_ids.py
```

**Output atteso**:
```text
[PKT 1] 10.20.2.10 -> 10.20.1.50:502 | Tx=1 Proto=0 Unit=1 | FC=03 (Read Holding Registers)
[PKT 2] 10.20.2.10 -> 10.20.1.50:502 | Tx=2 Proto=0 Unit=1 | FC=01 (Read Coils)
[PKT 3] 10.20.3.99 -> 10.20.1.50:502 | Tx=3 Proto=0 Unit=1 | FC=06 (Write Single Register)
  >>> [ALERT OT-IDS] Scrittura Modbus NON AUTORIZZATA da 10.20.3.99 verso PLC 10.20.1.50 (FC 06)!

Riepilogo: 3 pacchetti analizzati, 1 alert critici generati.
```

---

## Step 4 — Ispezione Opzionale con `tcpdump` / `tshark`

Se `tcpdump` o `tshark` sono installati nel sistema, verifica il PCAP generato con gli strumenti standard d'esame:

```bash
# Verifica rapida con tcpdump (se presente)
command -v tcpdump >/dev/null && tcpdump -nn -r /tmp/gicsp_lab01/modbus_sample.pcap -X

# Verifica decodifica Modbus con tshark (se presente)
command -v tshark >/dev/null && tshark -r /tmp/gicsp_lab01/modbus_sample.pcap -Y "modbus" \
  -T fields -e ip.src -e ip.dst -e modbus.func_code
```

---

## Verifica Finale
1. Il file `/tmp/gicsp_lab01/modbus_sample.pcap` è stato generato e contiene 3 pacchetti validi su porta `TCP/502`.
2. Lo script passivo ha decodificato correttamente l'header MBAP (`Protocol ID = 0x0000`) e identificato il pacchetto anomalo (`10.20.3.99` -> `FC 06`).
3. **Domanda di consolidamento**: Perché in OT si esegue questa analisi su un Network TAP passivo invece di inserire un IPS inline tra HMI e PLC? *(Risposta: per evitare che falsi positivi o guasti del dispositivo di sicurezza interrompano il controllo deterministico del processo fisico).*
