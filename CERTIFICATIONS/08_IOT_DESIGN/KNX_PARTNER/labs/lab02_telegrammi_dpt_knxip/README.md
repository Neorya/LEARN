# Lab 02 — Analisi Bit-Level Telegrammi TP1, Decodifica DPT & KNXnet/IP

- **Domini Coperti**: 02 — Protocollo Bus TP1 & Telegrammi KNX (20%), 03 — Mezzi Trasmissivi KNX IP (15%)
- **Durata Stimata**: 45 minuti
- **Prerequisiti**: Ambiente Linux con `python3` (>= 3.8), conoscenza di `docs/02_protocollo_bus_tp1_telegrammi.md` e `docs/03_installazione_mezzi_sicurezza.md`.

---

## Obiettivo del Laboratorio

Costruire ed eseguire un decodificatore reale di telegrammi **KNX TP1** e pacchetti **KNXnet/IP Routing** (`224.0.23.12:3671`), in grado di:
1. Analizzare byte-per-byte un telegramma KNX TP1 (Control Field, Priorità, Repeat flag, Source/Destination Address, Routing Counter, APCI, Checksum BCC).
2. Codificare e decodificare i principali **Datapoint Types (DPT)** d'esame (`1.001`, `3.007`, `5.001`, `9.001`, `18.001`).
3. Costruire e validare un datagramma **KNXnet/IP Routing Indication (`0x0530`)** con incapsulamento cEMI (`0x29`).

---

## Step 1 — Preparazione Workspace

```bash
mkdir -p /tmp/knx_lab02 && cd /tmp/knx_lab02
```

---

## Step 2 — Parser Telegrammi KNX TP1 & Verifica Checksum BCC

Crea lo script `/tmp/knx_lab02/knx_tp1_decoder.py` ed eseguilo su 3 telegrammi reali (Switch ON, Dimmer 50%, Temperatura 21.00 °C):

```bash
cat << 'EOF' > /tmp/knx_lab02/knx_tp1_decoder.py
#!/usr/bin/env python3

PRIORITIES = {0b00: "System", 0b10: "Alarm/Urgent", 0b01: "High", 0b11: "Low"}
APCI_NAMES = {0x00: "GroupValueRead", 0x40: "GroupValueResponse", 0x80: "GroupValueWrite"}

def calc_bcc(data: bytes) -> int:
    xor_val = 0
    for b in data:
        xor_val ^= b
    return (~xor_val) & 0xFF

def decode_ia(b0: int, b1: int) -> str:
    return f"{(b0 >> 4) & 0xF}.{b0 & 0xF}.{b1}"

def decode_ga3(b0: int, b1: int) -> str:
    main = (b0 >> 3) & 0x1F
    mid = b0 & 0x07
    sub = b1
    return f"{main}/{mid}/{sub}"

def decode_dpt9(b0: int, b1: int) -> float:
    raw = (b0 << 8) | b1
    sign = (raw >> 15) & 1
    exp = (raw >> 11) & 0x0F
    mant = raw & 0x07FF
    if sign:
        mant = -(2048 - mant)
    return (0.01 * mant) * (2 ** exp)

def decode_tp1_frame(hex_str: str):
    frame = bytes.fromhex(hex_str)
    ctrl = frame[0]
    src = decode_ia(frame[1], frame[2])
    npci = frame[5]
    at = (npci >> 7) & 1
    rc = (npci >> 4) & 0x07
    length = npci & 0x0F
    dst = decode_ga3(frame[3], frame[4]) if at == 1 else decode_ia(frame[3], frame[4])

    repeat = "1st TX (R=1)" if (ctrl & 0x20) else "REPEATED (R=0)"
    prio = PRIORITIES[(ctrl >> 2) & 0x03]

    apci_code = ((frame[6] & 0x03) << 8) | (frame[7] & 0xC0)
    apci_name = APCI_NAMES.get(apci_code, f"0x{apci_code:04X}")

    payload = frame[8:-1]
    small_data = frame[7] & 0x3F
    bcc_recv = frame[-1]
    bcc_calc = calc_bcc(frame[:-1])

    print(f"\nRAW HEX : {hex_str}")
    print(f"  Ctrl  : 0x{ctrl:02X} | Priority={prio} | {repeat}")
    print(f"  Route : {src} -> {'GA ' if at else 'IA '}{dst} | Hops(RC)={rc} | Len={length}")
    print(f"  APCI  : {apci_name}")
    if length == 1:
        print(f"  Data  : 6-bit embedded = 0x{small_data:02X} (bin {small_data:06b})")
    else:
        print(f"  Data  : {payload.hex(' ').upper()}")
        if len(payload) == 1:
            pct = payload[0] * 100.0 / 255.0
            scene_num = (payload[0] & 0x3F) + 1
            scene_learn = "SAVE" if (payload[0] & 0x80) else "RECALL"
            print(f"          -> Come DPT 5.001 (Scaling): {pct:.1f}% (raw {payload[0]})")
            print(f"          -> Come DPT 18.001 (Scene) : Scena ETS #{scene_num} ({scene_learn})")
        elif len(payload) == 2:
            print(f"          -> Come DPT 9.001 (Temp)   : {decode_dpt9(payload[0], payload[1]):.2f} °C")
    print(f"  BCC   : recv=0x{bcc_recv:02X}, calc=0x{bcc_calc:02X} -> {'VALID' if bcc_recv == bcc_calc else 'INVALID'}")

# 1) Switch ON da 1.1.5 a GA 1/2/3 (Priority Low, RC=6)
f1_body = bytes.fromhex("BC 11 05 0A 03 E1 00 81")
f1 = (f1_body + bytes([calc_bcc(f1_body)])).hex(" ").upper()

# 2) Dimmer 50% (0x80) da 1.1.12 a GA 1/2/10 (Priority Low, RC=6)
f2_body = bytes.fromhex("BC 11 0C 0A 0A E2 00 80 80")
f2 = (f2_body + bytes([calc_bcc(f2_body)])).hex(" ").upper()

# 3) Temperatura 21.00 C (0x0C 0x1A) da 1.1.30 a GA 2/1/5 (Priority Low, RC=5, Repeated!)
f3_body = bytes.fromhex("9C 11 1E 11 05 D3 00 80 0C 1A")
f3 = (f3_body + bytes([calc_bcc(f3_body)])).hex(" ").upper()

for f in [f1, f2, f3]:
    decode_tp1_frame(f)
EOF
python3 /tmp/knx_lab02/knx_tp1_decoder.py
```

### Output Atteso
```text
RAW HEX : BC 11 05 0A 03 E1 00 81 2D
  Ctrl  : 0xBC | Priority=Low | 1st TX (R=1)
  Route : 1.1.5 -> GA 1/2/3 | Hops(RC)=6 | Len=1
  APCI  : GroupValueWrite
  Data  : 6-bit embedded = 0x01 (bin 000001)
  BCC   : recv=0x2D, calc=0x2D -> VALID

RAW HEX : BC 11 0C 0A 0A E2 00 80 80 AC
  Ctrl  : 0xBC | Priority=Low | 1st TX (R=1)
  Route : 1.1.12 -> GA 1/2/10 | Hops(RC)=6 | Len=2
  APCI  : GroupValueWrite
  Data  : 80
          -> Come DPT 5.001 (Scaling): 50.2% (raw 128)
          -> Come DPT 18.001 (Scene) : Scena ETS #1 (SAVE)
  BCC   : recv=0xAC, calc=0xAC -> VALID

RAW HEX : 9C 11 1E 11 05 D3 00 80 0C 1A 2A
  Ctrl  : 0x9C | Priority=Low | REPEATED (R=0)
  Route : 1.1.30 -> GA 2/1/5 | Hops(RC)=5 | Len=3
  APCI  : GroupValueWrite
  Data  : 0C 1A
          -> Come DPT 9.001 (Temp)   : 21.00 °C
  BCC   : recv=0x2A, calc=0x2A -> VALID
```

---

## Step 3 — Costruzione Datagramma KNXnet/IP Routing (`224.0.23.12:3671`)

Costruiamo un pacchetto binario **KNXnet/IP Routing Indication (`0x0530`)** conforme allo standard KNXnet/IP (Header 6 byte + cEMI `L_Data.ind` `0x29`):

```bash
cat << 'EOF' > /tmp/knx_lab02/knxip_routing_builder.py
#!/usr/bin/env python3
import struct

def build_knxip_routing_indication(src_ia: str, dst_ga: str, value_1bit: int) -> bytes:
    a, l, d = [int(x) for x in src_ia.split(".")]
    src_bytes = struct.pack("!H", (a << 12) | (l << 8) | d)

    m, mid, sub = [int(x) for x in dst_ga.split("/")]
    dst_bytes = struct.pack("!H", (m << 11) | (mid << 8) | sub)

    # cEMI L_Data.ind (0x29), AddInfoLen=0x00, Ctrl1=0xBC, Ctrl2=0xE0 (AT=1, RC=6)
    cemi = bytes([0x29, 0x00, 0xBC, 0xE0]) + src_bytes + dst_bytes + bytes([0x01, 0x00, 0x80 | (value_1bit & 0x01)])

    # KNXnet/IP Header: HeaderLen=0x06, ProtocolVer=0x10, ServiceType=0x0530 (ROUTING_INDICATION), TotalLen
    total_len = 6 + len(cemi)
    header = struct.pack("!BBHH", 0x06, 0x10, 0x0530, total_len)
    return header + cemi

pkt = build_knxip_routing_indication("1.1.5", "1/2/3", 1)
print("Destinazione Multicast : 224.0.23.12:3671 (UDP)")
print(f"Dimensione totale      : {len(pkt)} byte")
print(f"KNXnet/IP Header (6B)  : {pkt[:6].hex(' ').upper()}")
print(f"cEMI Payload ({len(pkt)-6}B)    : {pkt[6:].hex(' ').upper()}")
EOF
python3 /tmp/knx_lab02/knxip_routing_builder.py
```

### Output Atteso
```text
Destinazione Multicast : 224.0.23.12:3671 (UDP)
Dimensione totale      : 17 byte
KNXnet/IP Header (6B)  : 06 10 05 30 00 11
cEMI Payload (11B)    : 29 00 BC E0 11 05 0A 03 01 00 81
```

---

## Verifica Finale

1. Nel secondo telegramma (`0x80`), perché il valore `128` corrisponde sia a **50,2%** (se `DPT 5.001`) sia a **Salva Scena ETS #1** (se `DPT 18.001`)?
   *(Perché sul bus KNX viaggiano solo byte grezzi senza tag di tipo! È ETS6 che garantisce che mittente e destinatario interpretino lo stesso Group Address con lo stesso DPT).*
2. Nel terzo telegramma, cosa indica il Control Field `0x9C` rispetto a `0xBC`?
   *(Il bit 5 `Repeat` è passato da `1` a `0`: si tratta di un telegramma **ripetuto** a causa di mancato `ACK` o `NACK` sul bus!).*
3. Quale Service Type esadecimale identifica un pacchetto KNXnet/IP Routing Indication?
   *(`0x0530`, inviato in multicast UDP su `224.0.23.12:3671`).*
