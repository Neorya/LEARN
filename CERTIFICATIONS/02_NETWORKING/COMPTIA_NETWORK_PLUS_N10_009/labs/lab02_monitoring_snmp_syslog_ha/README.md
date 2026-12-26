# Lab 02 — Monitoraggio di Rete (Syslog, SNMPv3, `iperf3`) e Piano HA/DR

**Obiettivi Network+ N10-009 coperti:** Dominio 3 (Syslog, SNMPv3, Baseline/Throughput con `iperf3`, Alta Disponibilità, Disaster Recovery RPO/RTO).

---

## Parte A — Test di Baseline e Throughput con `iperf3`

Per stabilire una **Baseline** delle prestazioni di rete tra due host Linux (Server `10.0.1.10` e Client `10.0.1.20`):

1. **Sul nodo Server** (ascolta sulla porta TCP/UDP `5201`):
   ```bash
   iperf3 -s
   ```
2. **Sul nodo Client — Test TCP (10 secondi, 4 flussi paralleli):**
   ```bash
   iperf3 -c 10.0.1.10 -t 10 -P 4
   ```
3. **Sul nodo Client — Test UDP (misura Jitter e Packet Loss per VoIP):**
   ```bash
   iperf3 -c 10.0.1.10 -u -b 100M -t 10
   ```
**Valori da registrare nella Baseline:** Bitrate (Mbps/Gbps), numero di ritrasmissioni TCP (`Retr`), Jitter (`ms`) e Packet Loss (`%`).

---

## Parte B — Logging Centralizzato con Syslog (`logger` e `rsyslog`)

1. Verifica che il demone `rsyslog` (o `systemd-journald`) sia attivo:
   ```bash
   systemctl status rsyslog
   ```
2. Genera un messaggio di test con severità **Warning (livello 4)** e facility `local0`:
   ```bash
   logger -p local0.warning -t NET_LAB "Test soglia CPU switch superata: 85%"
   ```
3. Verifica la registrazione nei log di sistema:
   ```bash
   journalctl -t NET_LAB -n 5
   ```
4. Per inoltrare i log a un server Syslog centrale (`10.0.100.50`) su UDP 514 (o TCP 6514 con TLS), aggiungi in `/etc/rsyslog.d/99-remote.conf`:
   ```text
   *.* @10.0.100.50:514    # @ = UDP 514 | @@ = TCP 514
   ```

---

## Parte C — Interrogazione SNMPv3 Sicura (`authPriv`)

Mai usare SNMPv2c (`-v 2c -c public`) in produzione! Esegui una query sicura **SNMPv3** con autenticazione `SHA` e cifratura `AES`:

```bash
# Lettura sysDescr (OID 1.3.6.1.2.1.1.1.0) e uptime (1.3.6.1.2.1.1.3.0):
snmpget -v3 -l authPriv \
  -u netmonitor \
  -a SHA -A "AuthPass2026!" \
  -x AES -X "PrivPass2026!" \
  10.0.1.1 1.3.6.1.2.1.1.1.0

# Scansione completa dell'albero interfacce (IF-MIB):
snmpwalk -v3 -l authPriv \
  -u netmonitor \
  -a SHA -A "AuthPass2026!" \
  -x AES -X "PrivPass2026!" \
  10.0.1.1 1.3.6.1.2.1.2.2.1.2
```

---

## Parte D — Esercizio Pratico di Progettazione HA & Disaster Recovery

Compila la seguente matrice decisionale per un e-commerce critico che richiede **SLA 99.95%**, **RPO $\le$ 5 minuti**, **RTO $\le$ 15 minuti**:

| Componente | Singolo Punto di Guasto (SPOF) | Soluzione HA / DR Raccomandata |
| :--- | :--- | :--- |
| **Default Gateway LAN** | 1 solo Router | Coppia di Router con **VRRP** (Active/Standby) |
| **Connettività Internet** | 1 solo ISP | **Dual-Homed** (2 ISP su percorsi fisici diversi + BGP / SD-WAN) |
| **Switch Core** | 1 solo Switch | Stack / **MC-LAG** con **LACP** verso gli switch di accesso |
| **Alimentazione Rack** | 1 sola linea elettrica | Doppi alimentatori collegati a 2 **PDU/UPS** separati |
| **Sito DR (RTO 15 min, RPO 5 min)** | Cold Site (troppo lento!) | **Hot Site** con replica asincrona continua (< 5 min) e failover DNS/BGP automatico |
