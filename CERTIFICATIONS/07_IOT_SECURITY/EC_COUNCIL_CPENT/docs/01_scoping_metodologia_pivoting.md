# 01 — Scoping, Metodologia & Multi-Zone Pivoting

## 1. Obiettivi del Dominio CPENT

Il primo dominio dell'esame **CPENT (Certified Penetration Testing Professional)** valuta la capacità di pianificare un'attività di valutazione della sicurezza in ambienti aziendali complessi e multi-rete, rispettando i limiti contrattuali (Rules of Engagement) e navigando correttamente tra zone segmentate (DMZ, reti interne, VLAN di gestione, segmenti OT).

---

## 2. Scoping, Rules of Engagement (RoE) e Metodologia

Prima di eseguire qualsiasi attività tecnica su un'infrastruttura, il professionista deve definire in modo inequivocabile il perimetro e i vincoli operativi.

### Elementi Essenziali delle Rules of Engagement (RoE)
- **Scope & Out-of-Scope**: indirizzi IP, subnet CIDR, domini, applicazioni e sistemi esplicitamente esclusi (es. sistemi critici di produzione o dispositivi di sicurezza fisica).
- **Tipologia di test**: Black-Box, Gray-Box o White-Box, in base al livello di conoscenza condiviso dal committente.
- **Finestre operative e contatti di emergenza**: fasce orarie consentite, procedure di escalation e canale di comunicazione diretto con il SOC/NOC.
- **Gestione dei dati sensibili**: cifratura delle evidenze raccolte, periodo di conservazione (retention) e distruzione sicura a fine ingaggio.

### Fasi della Metodologia Operativa

```text
+-----------------+     +--------------------+     +--------------------+
| 1. Pre-Engagement| --> | 2. Discovery &     | --> | 3. Assessment &    |
| (Scoping / RoE) |     |    Architecture Map|     |    Validation      |
+-----------------+     +--------------------+     +--------------------+
                                                            |
+-----------------+     +--------------------+              v
| 5. Remediation  | <-- | 4. Executive &     | <------------+
|    & Retest     |     |    Technical Report|
+-----------------+     +--------------------+
```

---

## 3. Architettura Multi-Zone e Segmentazione di Rete

Nel cyber range CPENT le reti sono suddivise in più livelli isolati da firewall stateful, router e dispositivi NAT. Un host dual-homed (dotato di due o più interfacce di rete) funge spesso da punto di transizione tra una zona esterna e una rete interna non instradabile direttamente.

```text
[Workstation Analista]
        |
   (Zona Esterna / VPN)
        |
  +-----+------+
  | Jump Host 1|  eth0: 10.10.0.10  |  eth1: 172.16.10.5
  +-----+------+
        |
   (Zona Interna A - 172.16.10.0/24)
        |
  +-----+------+
  | Jump Host 2|  eth0: 172.16.10.20 |  eth1: 192.168.50.2
  +-----+------+
        |
   (Zona Segregata B - 192.168.50.0/24 - es. Management / OT)
        |
  [Target Finale: 192.168.50.100]
```

### Verifica della Topologia Locale (Comandi Standard di Diagnostica)

Su un host autorizzato, la comprensione della topologia di rete parte dall'ispezione delle interfacce, della tabella di routing e delle porte in ascolto:

```bash
# Visualizzare interfacce di rete e indirizzi IP assegnati
ip -br addr show

# Ispezionare la tabella di routing e i gateway predefiniti
ip route show

# Verificare i socket TCP/UDP attivi e i servizi locali in ascolto
ss -tulpn

# Controllare la tabella ARP (vicini raggiungibili sul segmento L2)
ip neigh show
```

---

## 4. Concetti di Multi-Zone Pivoting e Tunneling

Il **pivoting** consiste nell'utilizzare un nodo intermedio autorizzato per raggiungere segmenti di rete non direttamente accessibili dalla workstation di partenza. Quando sono presenti più barriere di segmentazione consecutive si parla di **double pivoting** o **triple pivoting**.

### Tipologie Principali di Tunneling

1. **Local Port Forwarding (SSH `-L`)**: espone una porta locale sulla workstation dell'analista inoltrando il traffico verso un servizio raggiungibile dall'host intermedio.
2. **Remote Port Forwarding (SSH `-R`)**: espone una porta sull'host remoto inoltrando il traffico verso la workstation locale (utile quando il firewall consente solo connessioni in uscita).
3. **Dynamic Port Forwarding (SSH `-D`)**: crea un proxy SOCKS5 locale per instradare dinamicamente più connessioni applicative attraverso il tunnel.
4. **ProxyJump (SSH `-J`)**: permette di concatenare più hop SSH in modo nativo e trasparente.
5. **Tunneling Layer 3 (es. Ligolo-ng)**: crea un'interfaccia virtuale `tun` lato analista, consentendo l'uso di strumenti di rete standard senza wrapper SOCKS.
6. **Tunneling HTTP/WebSocket (es. Chisel)**: incapsula il traffico di tunneling su protocolli HTTP/HTTPS per attraversare proxy applicativi e firewall restrittivi.

### Esempi di Configurazione SSH Standard

```bash
# Local Port Forwarding: mappa la porta locale 8443 verso 172.16.10.50:443 tramite jump1
ssh -N -L 127.0.0.1:8443:172.16.10.50:443 analyst@10.10.0.10

# Dynamic SOCKS5 Proxy sulla porta locale 1080
ssh -N -D 127.0.0.1:1080 analyst@10.10.0.10

# Multi-hop trasparente con ProxyJump (double jump)
ssh -J analyst@10.10.0.10,analyst@172.16.10.20 analyst@192.168.50.100
```

### Esempio di Configurazione `~/.ssh/config` per Multi-Hop

```text
Host jump1
    HostName 10.10.0.10
    User analyst

Host jump2
    HostName 172.16.10.20
    User analyst
    ProxyJump jump1

Host internal-target
    HostName 192.168.50.100
    User analyst
    ProxyJump jump2
```

---

## 5. Tabella Comparativa: Quando Usare SSH vs Chisel vs Ligolo-ng

| Criterio | SSH Tunneling (`-L/-D/-J`) | Chisel (HTTP/WS Tunnel) | Ligolo-ng (TUN Interface) |
| :--- | :--- | :--- | :--- |
| **Livello Operativo** | Applicativo / SOCKS5 | Applicativo / SOCKS5 su HTTP | Layer 3 (Interfaccia `tun`) |
| **Dipendenze sull'Host** | Demone/client SSH disponibile | Binario standalone statico | Agente leggero senza privilegi root sul target |
| **Supporto ICMP / UDP** | No (solo TCP via SOCKS) | Limitato (principalmente TCP) | Supporto nativo di instradamento IP (TCP/UDP/ICMP) |
| **Attraversamento Proxy HTTP** | Richiede configurazioni aggiuntive | Nativo tramite WebSocket/HTTP | Ottimizzato su TLS |
| **Caso d'Uso Ideale** | Accesso amministrativo rapido e multi-hop standard | Reti con egress filtering severo su porte 80/443 | Scansioni e verifiche multi-subnet complesse (double/triple pivot) |

---

## 6. Gestione Firewall, NAT e Controlli Difensivi

Nel valutare architetture segmentate è essenziale comprendere sia i meccanismi di filtraggio sia le mitigazioni architetturali:

- **Stateful Packet Inspection**: il firewall traccia lo stato delle sessioni TCP/UDP; le connessioni in ingresso non richieste vengono scartate, mentre il traffico di ritorno di una sessione autorizzata viene consentito.
- **NAT / PAT (Network/Port Address Translation)**: maschera gli indirizzi privati interni dietro un indirizzo pubblico o di transito, rendendo necessaria una mappatura accurata degli endpoint interni.
- **Hardening e Difesa**:
  - Implementare **egress filtering** rigoroso (whitelist di porte e destinazioni consentite in uscita).
  - Applicare **micro-segmentazione** e autenticazione reciproca (mTLS) tra servizi interni.
  - Monitorare anomalie di rete (sessioni SSH prolungate, traffico TLS atipico verso porte non standard, connessioni da jump host verso subnet non previste).

> **Trappola d'esame**: Un errore frequente nel multi-zone pivoting è dimenticare che un proxy **SOCKS5** instrada tipicamente solo traffico **TCP** (non ICMP `ping` né scansioni SYN raw). Se si tenta di verificare la raggiungibilità di un host in una zona interna tramite `ping` attraverso un proxy SOCKS, il test fallirà anche se l'host è attivo. Inoltre, nel double pivoting, occorre sempre verificare la tabella di routing locale per evitare sovrapposizioni di subnet (IP overlapping) tra la rete della workstation e le zone interne del cyber range.

---

## 7. Checklist Rapida del Capitolo

- [ ] Verificare perimetro, esclusioni e finestra operativa nelle RoE prima di iniziare.
- [ ] Mappare tutte le interfacce (`ip -br addr`) e le rotte (`ip route`) su ogni nodo di transizione.
- [ ] Scegliere il meccanismo di tunneling più adatto (SSH ProxyJump, SOCKS5, o interfaccia TUN).
- [ ] Documentare la topologia scoperta con indirizzi, porte e relazioni tra zone per il report finale.
