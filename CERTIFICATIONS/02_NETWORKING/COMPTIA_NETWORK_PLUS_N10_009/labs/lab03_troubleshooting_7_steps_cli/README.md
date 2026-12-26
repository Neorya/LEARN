# Lab 03 — Troubleshooting Guidato con Metodologia CompTIA 7 Passi (4 Scenari CLI)

**Obiettivi Network+ N10-009 coperti:** Dominio 5 (24%) — Metodologia 7 Passi, diagnosi L1/L2/L3/L7 con `ip`, `ping`, `traceroute`, `dig`, `ss`, `arp`, `tcpdump`.

Per ogni scenario applica mentalmente i 7 passi CompTIA: *(1) Identifica → (2) Teoria → (3) Testa → (4) Piano → (5) Implementa → (6) Verifica → (7) Documenta*.

---

## Scenario 1 — Utente Naviga Solo per IP, Mai per Nome Dominio

**Sintomo:** L'utente apre `https://www.wikipedia.org` e riceve `DNS_PROBE_FINISHED_NXDOMAIN`.
**Comandi diagnostici eseguiti:**
```bash
$ ping -c 2 8.8.8.8
64 bytes from 8.8.8.8: icmp_seq=1 ttl=117 time=11.4 ms

$ cat /etc/resolv.conf
nameserver 192.168.10.250

$ dig @192.168.10.250 wikipedia.org
;; connection timed out; no servers could be reached

$ dig @1.1.1.1 wikipedia.org +short
185.15.59.224
```
- **Diagnosi:** L1, L2, L3, Gateway e NAT funzionano (`ping 8.8.8.8` OK). Il server DNS interno configurato (`192.168.10.250`) non risponde (spento o porta UDP 53 bloccata), mentre un DNS pubblico (`1.1.1.1`) risolve istantaneamente.
- **Soluzione:** Ripristinare il servizio DNS su `192.168.10.250` e configurare un DNS secondario ridondante nello scope DHCP!

---

## Scenario 2 — PC con Indirizzo `169.254.x.x` (APIPA)

**Sintomo:** Un nuovo PC collegato alla presa a muro `P-42` non accede né alla LAN né a Internet.
```bash
$ ip addr show eth0
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 state UP
    inet 169.254.114.23/16 brd 169.254.255.255 scope link eth0
```
- **Diagnosi:** `LOWER_UP` conferma che il cavo fisico Layer 1 è collegato e il link è attivo. Tuttavia l'IP **`169.254.114.23/16`** è **APIPA**: il client non ha ricevuto alcuna `DHCP Offer`.
- **Verifica (Passo 3):** Controlla su quale VLAN è configurata la porta switch associata a `P-42`, verifica se lo scope DHCP è esaurito, oppure se manca il **DHCP Relay** verso il server DHCP.

---

## Scenario 3 — Servizio Web Locale Non Raggiungibile dall'Esterno

**Sintomo:** Hai avviato un web server sulla porta `8080`, ma gli altri host nella subnet `192.168.10.0/24` ottengono `Connection Refused` o timeout.
```bash
$ ss -tulnp | grep 8080
tcp   LISTEN  0  128  127.0.0.1:8080  0.0.0.0:*  users:(("python3",pid=4122,fd=3))
```
- **Diagnosi:** L'output di `ss -tulnp` rivela che il processo è in ascolto **solo su `127.0.0.1:8080` (Loopback)** invece che su `0.0.0.0:8080` (tutte le interfacce)!
- **Soluzione:** Riconfigurare il server per fare bind su `0.0.0.0:8080` (e verificare che il firewall locale `ufw`/`firewalld` consenta TCP `8080`).

---

## Scenario 4 — Pacchetti Grandi Bloccati su Tunnel VPN (MTU Mismatch)

**Sintomo:** Attraverso la VPN site-to-site, `ping` e sessioni `SSH` funzionano, ma i trasferimenti HTTPS e SMB si congelano subito dopo l'handshake.
```bash
# Test Path MTU Discovery con flag Don't Fragment (-M do) e payload 1472 byte (+28 header IP/ICMP = 1500):
$ ping -M do -s 1472 -c 2 10.50.0.10
ping: local error: message too long, mtu=1420

# Riducendo il payload a 1392 byte (1392 + 28 = 1420):
$ ping -M do -s 1392 -c 2 10.50.0.10
1400 bytes from 10.50.0.10: icmp_seq=1 ttl=63 time=24.1 ms
```
- **Diagnosi:** L'overhead IPsec riduce l'MTU effettiva del tunnel a `1420` byte e un firewall intermedio sta bloccando i messaggi **ICMP Fragmentation Needed (Type 3, Code 4)** (PMTUD Blackhole).
- **Soluzione:** Consentire ICMP Type 3 Code 4 sul firewall e configurare il **TCP MSS Clamping** (es. `1380` byte) sull'interfaccia tunnel del router.
