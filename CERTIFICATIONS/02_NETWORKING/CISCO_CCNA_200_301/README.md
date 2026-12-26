# Cisco CCNA 200-301 — Corso Completo e Autosufficiente

Benvenuto nel corso completo in italiano per la certificazione **Cisco Certified Network Associate (CCNA 200-301 v1.1)**. Questo percorso è progettato come un vero manuale di riferimento autosufficiente: copre in profondità tutti i 6 domini ufficiali dell'esame, integrando teoria di rete, calcoli binari passo-passo, sintassi Cisco IOS CLI, deep dive su internals/trappole d'esame, 4 laboratori pratici *Learn by Doing*, simulazione d'esame con 28 domande commentate (incl. PBQ) e guida PDF stampabile.

---

## Blueprint Ufficiale dell'Esame (CCNA 200-301 v1.1)

| Caratteristica | Dettaglio |
| :--- | :--- |
| **Codice Esame** | `200-301` (CCNA v1.1) |
| **Durata** | 120 minuti (+30 min per candidati non madrelingua inglese in paesi non anglofoni) |
| **Numero di Domande** | Circa 100–120 domande (scelta multipla singola/multipla, drag-and-drop, **performance-based labs** su CLI Cisco IOS) |
| **Punteggio Minimo (Passing Score)** | Variabile tra **800 e 850 / 1000** (scala 300–1000, non pubblicato ufficialmente in modo fisso) |
| **Validità Certificazione** | 3 anni (rinnovabile tramite esame o 30 crediti Continuing Education) |
| **Lingue Disponibili** | Inglese, Giapponese |
| **Costo Indicativo** | \$300 USD (+ IVA locale) tramite Pearson VUE |

### Peso dei Domini Ufficiali

| # | Dominio Ufficiale | Peso % | Modulo del Corso |
| :-: | :--- | :-: | :--- |
| 1 | **Network Fundamentals** | **20%** | [01_NETWORK_FUNDAMENTALS.md](docs/01_NETWORK_FUNDAMENTALS.md) |
| 2 | **Network Access** | **20%** | [02_NETWORK_ACCESS.md](docs/02_NETWORK_ACCESS.md) |
| 3 | **IP Connectivity** | **25%** | [03_IP_CONNECTIVITY.md](docs/03_IP_CONNECTIVITY.md) |
| 4 | **IP Services** | **10%** | [04_IP_SERVICES.md](docs/04_IP_SERVICES.md) |
| 5 | **Security Fundamentals** | **15%** | [05_SECURITY_FUNDAMENTALS.md](docs/05_SECURITY_FUNDAMENTALS.md) |
| 6 | **Automation and Programmability** | **10%** | [06_AUTOMATION_PROGRAMMABILITY.md](docs/06_AUTOMATION_PROGRAMMABILITY.md) |

---

## Indice del Corso

### Manuale Teorico (`docs/`)
1. **[Dominio 1 — Network Fundamentals (20%)](docs/01_NETWORK_FUNDAMENTALS.md)**
   Modelli OSI e TCP/IP, incapsulamento, dispositivi di rete, topologie 2-Tier/3-Tier/Spine-Leaf, PoE, cablaggi rame e fibra, TCP vs UDP, Subnetting binario, Magic Number, VLSM, Route Summarization, IPv6 (SLAAC, NDP, EUI-64).
2. **[Dominio 2 — Network Access (20%)](docs/02_NETWORK_ACCESS.md)**
   VLAN, 802.1Q Trunking, Native VLAN, DTP, Inter-VLAN Routing (ROAS e SVI), CDP/LLDP, EtherChannel (LACP/PAgP), STP 802.1D e RSTP 802.1w, PortFast/BPDU Guard, architetture Wireless, CAPWAP e WLC.
3. **[Dominio 3 — IP Connectivity (25%)](docs/03_IP_CONNECTIVITY.md)**
   Tabella di routing, Longest Prefix Match, Administrative Distance, Static & Floating Static Routing IPv4/IPv6, OSPFv2 Single-Area (7 stati, LSA, DR/BDR, Costo, tipi di rete), FHRP (HSRP, VRRP, GLBP).
4. **[Dominio 4 — IP Services (10%)](docs/04_IP_SERVICES.md)**
   NAT Statico, Dinamico e PAT/Overload, NTP, DHCP Server/Client/Relay, DNS, SNMPv2c/v3, Syslog (livelli 0–7), fondamenti di QoS (DSCP, CoS, Queuing, Policing vs Shaping), SSH, TFTP/FTP.
5. **[Dominio 5 — Security Fundamentals (15%)](docs/05_SECURITY_FUNDAMENTALS.md)**
   Minacce e mitigazioni, AAA (TACACS+ vs RADIUS), VPN IPsec Site-to-Site e Remote Access, ACL Standard ed Extended con Wildcard Mask, Layer 2 Security (Port Security, DHCP Snooping, DAI), Wireless Security (WPA2/WPA3, 802.1X).
6. **[Dominio 6 — Automation and Programmability (10%)](docs/06_AUTOMATION_PROGRAMMABILITY.md)**
   SDN e architetture Controller-Based, Control/Data/Management Plane, Cisco Catalyst Center (DNA Center), REST API, HTTP, JSON/YAML/XML, Ansible, Puppet, Chef, Terraform, AI/ML nelle reti moderne.
7. **[Deep Dive Tecnico, Internals, Trappole d'Esame e Playbook Troubleshooting](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)**
   Anatomia 802.1Q/CAPWAP, ordine operazioni NAT/ACL, FSM OSPF, matrici decisionali (ROAS vs SVI, Broadcast vs P2P, HSRP/VRRP/GLBP, Policing vs Shaping, NETCONF/RESTCONF/Ansible/Terraform), Top 12 Exam Traps e playbook di diagnostica passo-passo.

### Laboratori Pratici *Learn by Doing* (`labs/`)
- **[Lab 01 — VLAN, 802.1Q Trunking, EtherChannel LACP, RSTP e Inter-VLAN Routing](labs/lab01_vlan_trunking_stp_lacp/README.md)**
- **[Lab 02 — OSPFv2 Single-Area, HSRP, NAT/PAT e Extended ACL](labs/lab02_ospf_hsrp_nat_acl/README.md)**
- **[Lab 03 — Layer 2 Security (Port Security, DHCP Snooping, DAI), SSHv2 e RESTCONF/JSON](labs/lab03_l2_security_dhcp_ssh_rest/README.md)**
- **[Lab 04 — Troubleshooting Multi-Dominio (OSPFv2, IPv6, NAT/ACL, EtherChannel) & Automazione Ansible/RESTCONF (riproducibile in `/tmp/`)](labs/lab04_troubleshooting_ipv6_ospf_nat_ansible/README.md)**

### Preparazione Esame (`exam_prep/`)
- **[Mock Exam Ufficiale — 28 Domande Realistiche e Scenari PBQ con Soluzioni Commentate](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)**

### Guida Stampabile PDF
- **[CISCO_CCNA_200_301_Study_Guide.pdf](CISCO_CCNA_200_301_Study_Guide.pdf)** (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

## Strategia di Studio Consigliata

1. **Leggi i 6 moduli in ordine sequenziale**: ogni capitolo costruisce concetti propedeutici al successivo (es. il subnetting del Dominio 1 è indispensabile per OSPF e ACL nei Domini 3 e 5).
2. **Esercitati sul subnetting a mano ogni giorno**: all'esame CCNA non è consentita la calcolatrice; padroneggiare il metodo del *Magic Number* permette di risolvere qualsiasi domanda in meno di 30 secondi.
3. **Esegui i 4 laboratori** su Cisco Packet Tracer, CML (Cisco Modeling Labs), GNS3/EVE-NG o in locale Linux (`/tmp/ccna_lab04` per il Lab 04): l'esame include 3–4 laboratori pratici CLI da completare senza dimenticare `copy running-config startup-config` (`wr`).
4. **Svolgi il Mock Exam** senza consultare gli appunti e rileggi le spiegazioni dettagliate per ogni errore.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1: Network Fundamentals (20%) | [MD](./docs/01_NETWORK_FUNDAMENTALS.md) | [Dispensa PDF](./lezioni/01_NETWORK_FUNDAMENTALS/dispensa_01_NETWORK_FUNDAMENTALS.pdf) | [Slide PDF](./lezioni/01_NETWORK_FUNDAMENTALS/slide_01_NETWORK_FUNDAMENTALS.pdf) |
| **02** | Dominio 2: Network Access (20%) | [MD](./docs/02_NETWORK_ACCESS.md) | [Dispensa PDF](./lezioni/02_NETWORK_ACCESS/dispensa_02_NETWORK_ACCESS.pdf) | [Slide PDF](./lezioni/02_NETWORK_ACCESS/slide_02_NETWORK_ACCESS.pdf) |
| **03** | Dominio 3: IP Connectivity (25%) | [MD](./docs/03_IP_CONNECTIVITY.md) | [Dispensa PDF](./lezioni/03_IP_CONNECTIVITY/dispensa_03_IP_CONNECTIVITY.pdf) | [Slide PDF](./lezioni/03_IP_CONNECTIVITY/slide_03_IP_CONNECTIVITY.pdf) |
| **04** | Dominio 4: IP Services (10%) | [MD](./docs/04_IP_SERVICES.md) | [Dispensa PDF](./lezioni/04_IP_SERVICES/dispensa_04_IP_SERVICES.pdf) | [Slide PDF](./lezioni/04_IP_SERVICES/slide_04_IP_SERVICES.pdf) |
| **05** | Dominio 5: Security Fundamentals (15%) | [MD](./docs/05_SECURITY_FUNDAMENTALS.md) | [Dispensa PDF](./lezioni/05_SECURITY_FUNDAMENTALS/dispensa_05_SECURITY_FUNDAMENTALS.pdf) | [Slide PDF](./lezioni/05_SECURITY_FUNDAMENTALS/slide_05_SECURITY_FUNDAMENTALS.pdf) |
| **06** | Dominio 6: Automation and Programmability (10%) | [MD](./docs/06_AUTOMATION_PROGRAMMABILITY.md) | [Dispensa PDF](./lezioni/06_AUTOMATION_PROGRAMMABILITY/dispensa_06_AUTOMATION_PROGRAMMABILITY.pdf) | [Slide PDF](./lezioni/06_AUTOMATION_PROGRAMMABILITY/slide_06_AUTOMATION_PROGRAMMABILITY.pdf) |
| **07** | Deep Dive Tecnico, Internals e Scenari d'Esame — Cisco CCNA 200-301 v1.1 | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
