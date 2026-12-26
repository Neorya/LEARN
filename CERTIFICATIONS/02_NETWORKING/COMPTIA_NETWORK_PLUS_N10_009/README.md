# CompTIA Network+ (N10-009) — Corso Completo e Autosufficiente

Benvenuto nel corso completo in italiano per la certificazione vendor-neutral **CompTIA Network+ (N10-009)**. Questo manuale è progettato per essere completamente autosufficiente e copre in profondità tutti i 5 domini ufficiali dell'esame: dai fondamenti OSI e cablaggi rame/fibra, all'implementazione di routing, switching e wireless, fino a operations, disaster recovery, sicurezza di rete e metodologia ufficiale di troubleshooting in 7 passi.

---

## Blueprint Ufficiale dell'Esame (CompTIA Network+ N10-009)

| Caratteristica | Dettaglio |
| :--- | :--- |
| **Codice Esame** | `N10-009` (rilasciato nel 2024, versione corrente) |
| **Durata** | 90 minuti |
| **Numero di Domande** | Massimo **90 domande** (scelta multipla singola/multipla + **PBQ — Performance-Based Questions**) |
| **Punteggio Minimo (Passing Score)** | **720 / 900** (scala 100–900) |
| **Validità Certificazione** | 3 anni (rinnovabile tramite 30 CEU o certificazione superiore) |
| **Esperienza Consigliata** | 9–12 mesi di esperienza in supporto o amministrazione di rete (o CompTIA A+) |
| **Costo Indicativo** | \$369 USD (+ IVA locale) tramite Pearson VUE |

### Peso dei Domini Ufficiali

| # | Dominio Ufficiale | Peso % | Modulo del Corso |
| :-: | :--- | :-: | :--- |
| 1 | **Networking Concepts** | **23%** | [01_NETWORKING_CONCEPTS.md](docs/01_NETWORKING_CONCEPTS.md) |
| 2 | **Network Implementation** | **20%** | [02_NETWORK_IMPLEMENTATION.md](docs/02_NETWORK_IMPLEMENTATION.md) |
| 3 | **Network Operations** | **19%** | [03_NETWORK_OPERATIONS.md](docs/03_NETWORK_OPERATIONS.md) |
| 4 | **Network Security** | **14%** | [04_NETWORK_SECURITY.md](docs/04_NETWORK_SECURITY.md) |
| 5 | **Network Troubleshooting** | **24%** | [05_NETWORK_TROUBLESHOOTING.md](docs/05_NETWORK_TROUBLESHOOTING.md) |

---

## Indice del Corso

### Manuale Teorico (`docs/`)
1. **[Dominio 1 — Networking Concepts (23%)](docs/01_NETWORKING_CONCEPTS.md)**
   Modello OSI 7 livelli, incapsulamento, dispositivi L1–L7, porte e protocolli comuni, cablaggi rame (Cat5e/6/6A/7/8, T568A/B), fibra ottica (SMF vs MMF, connettori LC/SC/ST/MPO, transceiver SFP/QSFP), architetture cloud/SD-WAN/SASE, subnetting binario + Magic Number + VLSM, IPv6, DNS, DHCP, NTP e IPAM.
2. **[Dominio 2 — Network Implementation (20%)](docs/02_NETWORK_IMPLEMENTATION.md)**
   Routing statico e dinamico (OSPF, BGP, EIGRP, RIP), FHRP (VRRP/HSRP), NAT/PAT, Switching (VLAN 802.1Q, STP/RSTP, LACP, PoE, Jumbo Frames, SPAN), Wireless 802.11a/b/g/n/ac/ax/be (bande 2.4/5/6 GHz, canali, RSSI/SNR, antenne, WPA3, Captive Portal), installazioni fisiche MDF/IDF/rack/UPS/HVAC.
3. **[Dominio 3 — Network Operations (19%)](docs/03_NETWORK_OPERATIONS.md)**
   Documentazione fisica/logica, Change Management, SLA/MTTR/MTBF/RPO/RTO, Monitoraggio (SNMPv3, Syslog, NetFlow/sFlow/IPFIX, SIEM, Packet Capture, Baseline), Alta Disponibilità e Disaster Recovery (Active-Active/Passive, Cold/Warm/Hot Site, Load Balancing, NIC Teaming), accesso remoto (SSH, VPN, Jump Host, OOB).
4. **[Dominio 4 — Network Security (14%)](docs/04_NETWORK_SECURITY.md)**
   Triade CIA, Defense in Depth, Zero Trust Architecture, AAA (RADIUS/TACACS+), 802.1X, NAC, PKI, sicurezza Layer 2/3 (Port Security, DHCP Snooping, DAI, ACL, NGFW, IDS/IPS, DMZ/Screened Subnet), attacchi di rete (DoS/DDoS, ARP/DNS Poisoning, VLAN Hopping, Evil Twin, MitM) e hardening.
5. **[Dominio 5 — Network Troubleshooting (24%)](docs/05_NETWORK_TROUBLESHOOTING.md)**
   Metodologia ufficiale CompTIA in 7 passi, troubleshooting Layer 1 (rame/fibra, attenuazione, crosstalk, duplex mismatch, TDR/OTDR/Tone Generator), Layer 2/3 (switching loops, VLAN, IP, DHCP, DNS, routing, NAT, ACL), Wireless, contatori errori interfaccia, livelli Syslog 0–7 e guida completa ai comandi diagnostici Linux e Windows (`ping`, `traceroute`, `mtr`, `dig`, `nslookup`, `ip`, `arp`, `ss`/`netstat`, `tcpdump`, `iperf3`, `nmap`).
6. **[Deep Dive Tecnico & Scenari d'Esame (Internals, CLI, Config, Matrici e Trappole)](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)**
   Incapsulamento 802.1Q byte-level, Spine-Leaf, flusso 802.1X/RADIUS/NAC, IPsec AH vs ESP, OSPF vs BGP internals, sintassi CLI reale (`tcpdump`, `dig`, `ethtool`, `mtr`, `openssl`), file di configurazione completi (`dhcpd.conf`, `rsyslog`, `chrony`, hardening switch L2), matrici decisionali, Top 15 Trappole d'Esame e playbook operativi.

### Laboratori Pratici *Learn by Doing* (`labs/`)
- **[Lab 01 — Subnetting VLSM, Configurazione IP Linux, Analisi DHCP DORA e DNS con `dig` e `tcpdump`](labs/lab01_subnetting_dns_dhcp_linux/README.md)**
- **[Lab 02 — Monitoraggio di Rete (Syslog, SNMPv3, `iperf3`) e Piano di Alta Disponibilità / Disaster Recovery](labs/lab02_monitoring_snmp_syslog_ha/README.md)**
- **[Lab 03 — Troubleshooting Guidato con Metodologia CompTIA 7 Passi (4 Scenari Reali da CLI)](labs/lab03_troubleshooting_7_steps_cli/README.md)**
- **[Lab 04 (Avanzato) — Topologia Multi-VLAN 802.1Q (`ip netns`), Inter-VLAN Routing, Firewall Stateful, Fault Injection & Analisi PCAP/Log](labs/lab04_netns_vlan_routing_firewall_pcap/README.md)**

### Preparazione Esame (`exam_prep/`)
- **[Mock Exam Ufficiale — 28 Domande Realistiche N10-009 (incl. 8 Scenari Avanzati & PBQ) con Soluzioni e Analisi Distrattori](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)**

### Guida Stampabile PDF
- **[COMPTIA_NETWORK_PLUS_Study_Guide.pdf](COMPTIA_NETWORK_PLUS_Study_Guide.pdf)** (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

## Strategia di Studio Consigliata

1. **Memorizza porte, protocolli e standard di cablaggio (Dominio 1):** sono trasversali a tutto l'esame, incluse le domande PBQ.
2. **Padroneggia la Metodologia di Troubleshooting in 7 Passi (Dominio 5 = 24%):** è il dominio più pesante; CompTIA chiede spesso *"Qual è il PROSSIMO passo da compiere?"* in uno scenario reale.
3. **Usa sempre un approccio vendor-neutral:** a differenza del CCNA, Network+ non testa la sintassi proprietaria di un singolo vendor ma la comprensione architetturale, operativa e diagnostica universale (Linux, Windows, standard IEEE/IETF).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1: Networking Concepts (23%) | [MD](./docs/01_NETWORKING_CONCEPTS.md) | [Dispensa PDF](./lezioni/01_NETWORKING_CONCEPTS/dispensa_01_NETWORKING_CONCEPTS.pdf) | [Slide PDF](./lezioni/01_NETWORKING_CONCEPTS/slide_01_NETWORKING_CONCEPTS.pdf) |
| **02** | Dominio 2: Network Implementation (20%) | [MD](./docs/02_NETWORK_IMPLEMENTATION.md) | [Dispensa PDF](./lezioni/02_NETWORK_IMPLEMENTATION/dispensa_02_NETWORK_IMPLEMENTATION.pdf) | [Slide PDF](./lezioni/02_NETWORK_IMPLEMENTATION/slide_02_NETWORK_IMPLEMENTATION.pdf) |
| **03** | Dominio 3: Network Operations (19%) | [MD](./docs/03_NETWORK_OPERATIONS.md) | [Dispensa PDF](./lezioni/03_NETWORK_OPERATIONS/dispensa_03_NETWORK_OPERATIONS.pdf) | [Slide PDF](./lezioni/03_NETWORK_OPERATIONS/slide_03_NETWORK_OPERATIONS.pdf) |
| **04** | Dominio 4: Network Security (14%) | [MD](./docs/04_NETWORK_SECURITY.md) | [Dispensa PDF](./lezioni/04_NETWORK_SECURITY/dispensa_04_NETWORK_SECURITY.pdf) | [Slide PDF](./lezioni/04_NETWORK_SECURITY/slide_04_NETWORK_SECURITY.pdf) |
| **05** | Dominio 5: Network Troubleshooting (24%) | [MD](./docs/05_NETWORK_TROUBLESHOOTING.md) | [Dispensa PDF](./lezioni/05_NETWORK_TROUBLESHOOTING/dispensa_05_NETWORK_TROUBLESHOOTING.pdf) | [Slide PDF](./lezioni/05_NETWORK_TROUBLESHOOTING/slide_05_NETWORK_TROUBLESHOOTING.pdf) |
| **06** | Deep Dive Tecnico & Scenari d'Esame — CompTIA Network+ (N10-009) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
