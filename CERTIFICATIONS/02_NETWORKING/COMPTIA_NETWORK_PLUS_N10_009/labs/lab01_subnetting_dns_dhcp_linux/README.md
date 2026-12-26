# Lab 01 — Subnetting VLSM, Configurazione Rete Linux, DHCP DORA e Analisi DNS

**Obiettivi Network+ N10-009 coperti:** Dominio 1 (Subnetting VLSM, IPv4/IPv6, DHCP DORA, DNS Record A/AAAA/MX/TXT/PTR), Dominio 5 (Comandi `ip`, `dig`, `tcpdump`).
**Ambiente:** Qualsiasi macchina Linux (o container Docker / VM Ubuntu/Debian/Fedora).

---

## Parte A — Piano di Indirizzamento VLSM

**Scenario:** Hai ricevuto il blocco `172.20.0.0/22` (1024 indirizzi totali). Devi allocare 4 sottoreti minimizzando gli sprechi:
1. **LAN Uffici:** 400 host
2. **LAN Wi-Fi Ospiti:** 200 host
3. **DMZ Server:** 50 host
4. **Link Firewall–Router:** 2 host

### Soluzione Passo-Passo (Ordina sempre dalla più grande!)
1. **LAN Uffici (400 host):** $2^9 - 2 = 510 \ge 400 \Rightarrow$ **`/23`** (`255.255.254.0`, block size 2 sul 3° ottetto).
   - Subnet: `172.20.0.0/23` | Host: `172.20.0.1` – `172.20.1.254` | Broadcast: `172.20.1.255`
2. **LAN Wi-Fi Ospiti (200 host):** $2^8 - 2 = 254 \ge 200 \Rightarrow$ **`/24`** (`255.255.255.0`).
   - Subnet: `172.20.2.0/24` | Host: `172.20.2.1` – `172.20.2.254` | Broadcast: `172.20.2.255`
3. **DMZ Server (50 host):** $2^6 - 2 = 62 \ge 50 \Rightarrow$ **`/26`** (`255.255.255.192`).
   - Subnet: `172.20.3.0/26` | Host: `172.20.3.1` – `172.20.3.62` | Broadcast: `172.20.3.63`
4. **Link Firewall–Router (2 host):** $2^2 - 2 = 2 \Rightarrow$ **`/30`** (`255.255.255.252`).
   - Subnet: `172.20.3.64/30` | Host: `172.20.3.65` – `172.20.3.66` | Broadcast: `172.20.3.67`

---

## Parte B — Ispezione e Configurazione Interfacce Linux (`ip`)

```bash
# 1. Visualizza interfacce, indirizzi IPv4/IPv6 e MAC address:
ip -c addr show

# 2. Visualizza tabella di routing e Default Gateway:
ip -c route show

# 3. Visualizza tabella ARP / NDP (IP <-> MAC nella LAN):
ip neigh show

# 4. Esempio di aggiunta temporanea di un IP secondario su eth0 (solo in lab):
sudo ip addr add 172.20.3.10/26 dev eth0
# Rimozione:
sudo ip addr del 172.20.3.10/26 dev eth0
```

---

## Parte C — Cattura del Processo DHCP (DORA) con `tcpdump`

In un terminale avvia la cattura dei pacchetti DHCP (porte UDP `67` e `68`):
```bash
sudo tcpdump -i any -n -v port 67 or port 68
```
In un secondo terminale rinnova il lease DHCP (su una VM di test):
```bash
sudo dhclient -r && sudo dhclient -v
```
**Osserva nell'output `tcpdump` i 4 pacchetti:**
1. `DHCP-Message: Discover` (`0.0.0.0.68 -> 255.255.255.255.67`)
2. `DHCP-Message: Offer` (Server IP -> Client, con Subnet Mask, Router, DNS, Lease Time)
3. `DHCP-Message: Request`
4. `DHCP-Message: ACK`

---

## Parte D — Interrogazione Record DNS con `dig`

```bash
# Record A (IPv4) e AAAA (IPv6):
dig +short google.com A
dig +short google.com AAAA

# Record MX (Server di posta con priorità):
dig +short google.com MX

# Record TXT (SPF / verifica dominio):
dig +short google.com TXT

# Record PTR (Reverse DNS Lookup da IP a nome):
dig -x 8.8.8.8 +short

# Traccia completa della risoluzione ricorsiva dai Root Server (.):
dig +trace example.com
```
