# Lab 02 — Segmentazione Purdue Model, Policy IDMZ e Simulazione Data Diode

## Obiettivo
Progettare e validare una configurazione firewall **Purdue Model (Livello 4 <-> IDMZ Livello 3.5 <-> Livello 3)** che impedisca il pass-through diretto tra IT e OT, e simulare il comportamento di un **Data Diode (trasferimento unidirezionale UDP)** per esportare telemetria dall'Historian OT verso l'Historian Mirror senza percorso di ritorno.

## Domini GICSP Coperti
- **Dominio 01**: Purdue Model (Livelli 3, 3.5, 4), IEC 62443 Zones & Conduits (FR 5 — Restricted Data Flow).
- **Dominio 02**: Architettura IDMZ, firewall stateful, Data Diodes.

## Prerequisiti
- Linux con `python3` (libreria standard).
- Opzionale: `nft` (`nftables`) per validazione sintattica offline (`nft -c -f`).

---

## Step 1 — Creazione Directory e Policy Firewall IDMZ (`nftables`)

Definiamo la matrice dei flussi autorizzati secondo il Purdue Model:
- **IT (Livello 4)**: `192.168.40.0/24`
- **IDMZ (Livello 3.5)**: `10.35.0.0/24` (Historian Mirror `10.35.0.20`, Jump Host `10.35.0.10`)
- **OT (Livello 3)**: `10.20.3.0/24` (Historian Primario `10.20.3.20`, EWS `10.20.3.15`)
- **Regola d'oro**: `DROP` esplicito su qualsiasi traffico diretto `192.168.40.0/24 <-> 10.20.3.0/24`.

```bash
mkdir -p /tmp/gicsp_lab02
cat << 'EOF' > /tmp/gicsp_lab02/idmz_firewall.nft
#!/usr/sbin/nft -f
# Policy di riferimento GIAC GICSP — Dual-Conduit IDMZ (Purdue Level 3.5)

table inet idmz_filter {
    chain forward {
        type filter hook forward priority 0; policy drop;

        # Consenti connessioni già stabilite (stateful)
        ct state established,related accept
        ct state invalid drop

        # BLOCCO ESPLICITO PASS-THROUGH IT (L4) <-> OT (L3)
        ip saddr 192.168.40.0/24 ip daddr 10.20.3.0/24 log prefix "DENY-DIRECT-IT-TO-OT: " drop
        ip saddr 10.20.3.0/24 ip daddr 192.168.40.0/24 log prefix "DENY-DIRECT-OT-TO-IT: " drop

        # CONDUIT 1 (IT -> IDMZ): Utenti IT leggono Historian Mirror (HTTPS/443)
        ip saddr 192.168.40.0/24 ip daddr 10.35.0.20 tcp dport 443 accept

        # CONDUIT 2 (IT -> IDMZ): Manutenzione autenticata verso Jump Host (SSH/22)
        ip saddr 192.168.40.50 ip daddr 10.35.0.10 tcp dport 22 accept

        # CONDUIT 3 (OT -> IDMZ): Historian Primario spinge dati al Mirror (TLS/5450)
        ip saddr 10.20.3.20 ip daddr 10.35.0.20 tcp dport 5450 accept

        # CONDUIT 4 (IDMZ -> OT): Solo Jump Host autorizzato verso EWS (RDP/3389 o SSH/22)
        ip saddr 10.35.0.10 ip daddr 10.20.3.15 tcp dport 22 accept

        # Default Deny con logging
        log prefix "IDMZ-DEFAULT-DROP: " drop
    }
}
EOF

echo "Policy creata in /tmp/gicsp_lab02/idmz_firewall.nft"
```

---

## Step 2 — Validazione Automatica delle Regole di Segmentazione

Scriviamo un validatore Python che verifica la logica di segmentazione su 5 scenari di traffico tipici dell'esame GICSP (senza modificare le regole firewall reali dell'host).

```bash
cat << 'EOF' > /tmp/gicsp_lab02/verify_segmentation.py
import ipaddress

RULES = [
    ("DENY",  "192.168.40.0/24", "10.20.3.0/24",  None, "Divieto pass-through IT -> OT"),
    ("DENY",  "10.20.3.0/24",    "192.168.40.0/24", None, "Divieto pass-through OT -> IT"),
    ("ALLOW", "192.168.40.0/24", "10.35.0.20/32", 443,  "IT -> IDMZ Historian Mirror"),
    ("ALLOW", "192.168.40.50/32","10.35.0.10/32", 22,   "Admin IT -> IDMZ Jump Host"),
    ("ALLOW", "10.20.3.20/32",   "10.35.0.20/32", 5450, "OT Historian -> IDMZ Mirror"),
    ("ALLOW", "10.35.0.10/32",   "10.20.3.15/32", 22,   "IDMZ Jump Host -> OT EWS"),
]

def evaluate(src, dst, port):
    s, d = ipaddress.ip_address(src), ipaddress.ip_address(dst)
    for action, snet, dnet, rport, desc in RULES:
        if s in ipaddress.ip_network(snet) and d in ipaddress.ip_network(dnet):
            if rport is None or rport == port:
                return action, desc
    return "DENY", "Default Deny (IEC 62443 FR 5)"

tests = [
    ("192.168.40.100", "10.20.3.20", 5450),  # IT diretto a OT Historian -> DEVE ESSERE DENY
    ("192.168.40.100", "10.35.0.20", 443),   # IT a IDMZ Mirror -> ALLOW
    ("10.20.3.20",     "10.35.0.20", 5450),  # OT Historian a IDMZ Mirror -> ALLOW
    ("10.35.0.10",     "10.20.3.15", 22),    # IDMZ Jump Host a OT EWS -> ALLOW
    ("10.35.0.10",     "10.20.1.50", 502),   # IDMZ diretto a PLC L1 -> DEVE ESSERE DENY
]

for src, dst, port in tests:
    act, reason = evaluate(src, dst, port)
    print(f"{act:5s} | {src:15s} -> {dst:15s}:{port:<5d} | {reason}")
EOF

python3 /tmp/gicsp_lab02/verify_segmentation.py
```

**Output atteso**:
```text
DENY  | 192.168.40.100  -> 10.20.3.20     :5450  | Divieto pass-through IT -> OT
ALLOW | 192.168.40.100  -> 10.35.0.20     :443   | IT -> IDMZ Historian Mirror
ALLOW | 10.20.3.20      -> 10.35.0.20     :5450  | OT Historian -> IDMZ Mirror
ALLOW | 10.35.0.10      -> 10.20.3.15     :22    | IDMZ Jump Host -> OT EWS
DENY  | 10.35.0.10      -> 10.20.1.50     :502   | Default Deny (IEC 62443 FR 5)
```

---

## Step 3 — Simulazione di un Data Diode Unidirezionale (UDP Proxy TX -> RX)

Un Data Diode hardware non consente pacchetti di ritorno (nessun ACK TCP). Simuliamo il meccanismo **UDP unidirezionale con integrità SHA-256** tra il Proxy TX (lato OT) e il Proxy RX (lato IT/IDMZ) su `127.0.0.1:15555`.

```bash
cat << 'EOF' > /tmp/gicsp_lab02/datadiode_sim.py
import socket, threading, json, hashlib, time

PORT = 15555
received_records = []

def rx_it_proxy():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", PORT))
    sock.settimeout(3.0)
    try:
        while len(received_records) < 3:
            data, _ = sock.recvfrom(4096)
            msg = json.loads(data.decode())
            payload_str = json.dumps(msg["telemetry"], sort_keys=True)
            calc_hash = hashlib.sha256(payload_str.encode()).hexdigest()[:16]
            valid = (calc_hash == msg["checksum"])
            received_records.append((msg["telemetry"], valid))
            print(f"[RX-IT Data Diode] Ricevuto tag={msg['telemetry']['tag']} val={msg['telemetry']['value']} | Integrità={'OK' if valid else 'ERRORE'}")
    finally:
        sock.close()

def tx_ot_proxy():
    time.sleep(0.3)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    samples = [
        {"tag": "PT-101_PRESSURE_BAR", "value": 14.2},
        {"tag": "TT-204_TEMP_C", "value": 87.5},
        {"tag": "FT-309_FLOW_M3H", "value": 210.0},
    ]
    for sample in samples:
        payload_str = json.dumps(sample, sort_keys=True)
        packet = {
            "telemetry": sample,
            "checksum": hashlib.sha256(payload_str.encode()).hexdigest()[:16]
        }
        # Invio strettamente unidirezionale: nessun socket di ascolto in ritorno
        sock.sendto(json.dumps(packet).encode(), ("127.0.0.1", PORT))
        time.sleep(0.1)
    sock.close()

t_rx = threading.Thread(target=rx_it_proxy)
t_rx.start()
tx_ot_proxy()
t_rx.join()
print(f"\nTrasferimento unidirezionale completato: {len(received_records)}/3 record verificati.")
EOF

python3 /tmp/gicsp_lab02/datadiode_sim.py
```

**Output atteso**:
```text
[RX-IT Data Diode] Ricevuto tag=PT-101_PRESSURE_BAR val=14.2 | Integrità=OK
[RX-IT Data Diode] Ricevuto tag=TT-204_TEMP_C val=87.5 | Integrità=OK
[RX-IT Data Diode] Ricevuto tag=FT-309_FLOW_M3H val=210.0 | Integrità=OK

Trasferimento unidirezionale completato: 3/3 record verificati.
```

---

## Verifica Finale
1. Hai verificato che ogni flusso diretto `IT (L4) <-> OT (L3)` e `IDMZ (L3.5) -> PLC (L1)` viene bloccato (`DENY`).
2. Hai simulato il trasferimento di telemetria su canale unidirezionale UDP senza canale di ritorno, verificando l'integrità dei record lato ricezione.
