# Dominio 6: Automation and Programmability (10%)

Il Dominio 6 riflette la trasformazione delle reti moderne verso il **Software-Defined Networking (SDN)**, le API REST, i formati di serializzazione dati (JSON) e gli strumenti di gestione della configurazione (Ansible, Puppet, Chef, Terraform).

---

## 1. Reti Tradizionali vs Controller-Based (SDN)

### I 3 Piani di un Dispositivo di Rete
1. **Data Plane (Forwarding Plane):** Inoltra fisicamente i pacchetti/frame da un'interfaccia all'altra usando tabelle hardware (CAM Table, CEF/FIB).
2. **Control Plane:** Il "cervello" che costruisce le tabelle di inoltro (OSPF, BGP, STP, ARP).
3. **Management Plane:** Gestione e monitoraggio del dispositivo (SSH, SNMP, Syslog, RESTCONF, NETCONF).

### Confronto Architetturale

| Aspetto | Rete Tradizionale (Distribuita) | Rete SDN / Controller-Based (Centralizzata) |
| :--- | :--- | :--- |
| **Control Plane** | Distribuito su ogni singolo router/switch | **Centralizzato** (o coordinato) nel **Controller SDN** |
| **Configurazione** | Dispositivo per dispositivo via CLI SSH | Policy centralizzate via GUI o **API** |
| **Errori Umani / Coerenza** | Elevato rischio di configuration drift | Uniforme, automatizzata e ripetibile |
| **Esempi Cisco** | IOS / IOS-XE gestiti manualmente | **Cisco Catalyst Center (DNA Center)** (Campus SD-Access), **Cisco ACI** (Data Center), **Cisco SD-WAN** |

### Northbound Interface (NBI) vs Southbound Interface (SBI)
- **Northbound API (NBI):** Tra il Controller SDN e le applicazioni esterne / script / utenti (quasi sempre **REST API** su HTTPS con payload **JSON**).
- **Southbound API (SBI):** Tra il Controller SDN e i dispositivi di rete sottostanti (es. **OpenFlow**, **NETCONF**, **RESTCONF**, **OpFlex**, SSH/CLI).

### Overlay, Underlay e Fabric (Cisco SD-Access / Catalyst Center)
- **Underlay:** La rete fisica reale (switch, router, cavi, OSPF/IS-IS) che fornisce connettività IP tra i nodi.
- **Overlay:** La rete virtuale logica costruita sopra l'underlay tramite tunnel (**VXLAN** per il Data Plane, **LISP** per il Control Plane, **Cisco TrustSec / SGT** per la micro-segmentazione).
- **Fabric:** L'insieme integrato di Underlay + Overlay gestito da **Cisco Catalyst Center** (che offre Design, Policy, Provision e **Assurance** con telemetria e AI/ML).

---

## 2. REST API, HTTP e Codifica Dati (JSON, YAML, XML)

### Caratteristiche delle REST API (Representational State Transfer)
Architettura Client-Server, **Stateless** (ogni richiesta contiene tutte le informazioni necessarie, inclusi token/credenziali), Cacheable, Uniform Interface tramite **URI** e verbi **HTTP/HTTPS**.

### Verbi HTTP vs Operazioni CRUD

| Operazione CRUD | Verbo HTTP | Comportamento |
| :--- | :---: | :--- |
| **Create** | `POST` | Crea una nuova risorsa |
| **Read** | `GET` | Recupera lo stato o la configurazione (sola lettura) |
| **Update (Replace)** | `PUT` | Sostituisce completamente una risorsa esistente |
| **Update (Partial)** | `PATCH` | Modifica solo alcuni campi di una risorsa |
| **Delete** | `DELETE` | Elimina una risorsa |

### Codici di Stato HTTP da Conoscere all'Esame
- **`200 OK` / `201 Created`:** Richiesta riuscita (201 = risorsa creata con POST).
- **`400 Bad Request`:** Sintassi JSON o parametri errati nella richiesta del client.
- **`401 Unauthorized`:** Autenticazione mancante o token/password errati.
- **`403 Forbidden`:** Autenticato, ma privo dei permessi necessari.
- **`404 Not Found`:** URI o risorsa inesistente.
- **`500 Internal Server Error` / `503 Service Unavailable`:** Errore lato server.

### Interpretare JSON (JavaScript Object Notation)
Formato leggero e standard per le API REST. Regole sintattiche fondamentali:
- **Oggetti:** Racchiusi tra parentesi graffe `{ "chiave": valore }`.
- **Array (Liste):** Racchiusi tra parentesi quadre `[ elemento1, elemento2 ]`.
- **Tipi di valore:** Stringhe (sempre tra doppi apici `"GigabitEthernet0/0"`), Numeri (`1000` senza apici), Booleani (`true`/`false` minuscoli), `null`, oggetti nidificati, array.

```json
{
  "device": {
    "hostname": "R1-CORE",
    "uptime_seconds": 86400,
    "ospf_enabled": true,
    "interfaces": [
      {
        "name": "GigabitEthernet0/0",
        "ip": "10.0.12.1",
        "mask": "255.255.255.252",
        "up": true
      },
      {
        "name": "Loopback0",
        "ip": "1.1.1.1",
        "mask": "255.255.255.255",
        "up": true
      }
    ]
  }
}
```
- **XML:** Usa tag di apertura e chiusura (`<hostname>R1-CORE</hostname>`), più verboso (usato da NETCONF).
- **YAML:** Basato su indentazione con spazi (niente parentesi graffe, usato dai Playbook **Ansible**).

---

## 3. Strumenti di Configuration Management: Ansible, Puppet, Chef, Terraform

Tabella comparativa **tra le più chieste in assoluto nel Dominio 6 del CCNA**:

| Caratteristica | **Ansible** | **Puppet** | **Chef** | **Terraform** |
| :--- | :--- | :--- | :--- | :--- |
| **Architettura** | **Agentless** | Agent-based (Puppet Agent) | Agent-based (Chef Client) | **Agentless** |
| **Modello** | **Push** | **Pull** | **Pull** | **Push** |
| **Protocollo** | **SSH** / NETCONF / REST | TCP 8140 (HTTPS/REST) | HTTPS/REST | API Cloud / Provider |
| **Linguaggio Config** | **YAML** (Playbook) | Puppet DSL (Manifest) | **Ruby** (Recipe / Cookbook) | **HCL** (HashiCorp Config Lang) |
| **Scritto in** | Python | Ruby | Ruby | Go |
| **Focus Principale** | Automazione & Config Mgmt | Configuration Management | Configuration Management | **IaC Provisioning** (Cloud/Infra) |

> **Nota chiave CCNA:** **Ansible** è lo strumento preferito per dispositivi di rete Cisco perché è **Agentless** (non richiede l'installazione di alcun software agente su router/switch) e usa **SSH** e **YAML** (*Playbook* + *Inventory* + *Templates Jinja2*).

### NETCONF vs RESTCONF
- **NETCONF (RFC 6241):** Usa **SSH (TCP 830)** e dati codificati in **XML**, modellati con **YANG** (Yet Another Next Generation).
- **RESTCONF (RFC 8040):** Versione RESTful su **HTTPS (TCP 443)** che usa modelli **YANG** e dati in **JSON** (o XML).

---

## 4. AI (Intelligenza Artificiale) e Machine Learning nelle Operazioni di Rete (CCNA v1.1)

L'aggiornamento **CCNA 200-301 v1.1** introduce i concetti di **AI/ML (AIOps)**:
- **Predictive AI / Machine Learning:** Analizza la telemetria storica (baseline) per rilevare anomalie prima che causino disservizi (es. degrado progressivo di un AP Wi-Fi o saturazione di un link WAN in Cisco Catalyst Center Assurance).
- **Generative AI (GenAI):** Assistenti conversazionali per generare configurazioni, analizzare log, scrivere script Python/Ansible e accelerare il troubleshooting (richiede sempre validazione umana per prevenire allucinazioni o errori di sicurezza).

---

## Riepilogo Rapido per l'Esame (Dominio 6)
- **Control Plane** = decisioni di routing/switching; **Data Plane** = inoltro pacchetti; **Management Plane** = SSH/SNMP/API.
- **NBI** = tra Controller e App (REST/JSON); **SBI** = tra Controller e Dispositivi (OpenFlow, NETCONF, OpFlex).
- **REST HTTP:** `GET` (leggi), `POST` (crea), `PUT` (sostituisci), `PATCH` (aggiorna parzialmente), `DELETE` (elimina). `401` = non autenticato; `403` = vietato.
- **Ansible** = Agentless, Push, SSH, YAML. **Puppet** = Agent, Pull, Manifest. **Chef** = Agent, Pull, Ruby/Cookbook. **Terraform** = Agentless, HCL, Provisioning IaC.
