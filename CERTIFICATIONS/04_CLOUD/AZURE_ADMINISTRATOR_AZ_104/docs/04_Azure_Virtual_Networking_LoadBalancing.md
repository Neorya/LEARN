# Capitolo 04 — Virtual Networking, Sicurezza di Rete e Load Balancing

> **Dominio coperto**: Dominio 4 – *Implement and Manage Virtual Networking* (**15–20%** dell'esame).

---

## 1. Virtual Networks (VNet), Subnet e VNet Peering

Una **Azure VNet** è isolata in una singola Region e Subscription (può estendersi su tutte le Availability Zones della Region).
> **Regola degli IP riservati Azure**: Anche Azure riserva **5 indirizzi IP per ogni subnet**: `.0` (rete), `.1` (gateway), `.2` e `.3` (Azure DNS), `.255` (broadcast). Una `/24` ha quindi **251 IP utilizzabili**; una `/29` ha solo **3 IP utilizzabili**.

### VNet Peering (Regionale e Global)
- Collega due VNet direttamente sulla backbone Microsoft (anche cross-region e cross-subscription) a bassa latenza.
- **Regole d'esame critiche**:
  1. Gli spazi IP (CIDR) **NON possono sovrapporsi**.
  2. Il peering va configurato in **entrambe le direzioni** (da VNet A→B e da VNet B→A) finché lo stato diventa `Connected`.
  3. **NON è transitivo**! Se A è in peering con B e B è in peering con C, A *non* vede C. Per abilitare topologie *Hub-and-Spoke* (dove gli spoke usano il VPN/ExpressRoute Gateway dell'Hub), abilita **`Allow Gateway Transit`** sull'Hub e **`Use Remote Gateways`** sugli Spoke (oppure instrada via Azure Firewall/NVA con UDR).

---

## 2. Sicurezza di Rete: NSG, ASG, UDR e Azure Bastion

### Network Security Groups (NSG) & Application Security Groups (ASG)
- **NSG**: Firewall **stateful** Layer 3/4 applicabile a **Subnet** e/o **NIC** (Network Interface).
  - Priorità regole: da **100 a 4096** (il numero più basso vince!).
  - Regole di default (65000–65500): consentono traffico intra-VNet, verso Azure Load Balancer e outbound verso Internet; negano tutto il resto (`DenyAllInBound`).
  - **Valutazione combinata**: Per il traffico **Inbound** viene valutato prima l'NSG della **Subnet**, poi quello della **NIC** (entrambi devono consentire!). Per **Outbound**, prima NIC poi Subnet.
- **ASG (Application Security Group)**: Raggruppamento logico di NIC (es. `ASG-Web`, `ASG-DB`) che permette di scrivere regole NSG pulite senza elencare manualmente decine di IP. *Regola*: tutte le NIC in un ASG devono trovarsi nella **stessa VNet**.

### User-Defined Routes (UDR) e System Routes
Azure crea automaticamente *System Routes*. Per forzare tutto il traffico di una subnet a passare da una **Network Virtual Appliance (NVA)** o da **Azure Firewall**, crei una **Route Table** personalizzata (`0.0.0.0/0 -> Next Hop: Virtual Appliance -> IP Firewall`) e abiliti **IP Forwarding** sulla NIC della NVA!
- **Ordine di precedenza routing Azure**: **1. UDR** → **2. BGP** (VPN/ExpressRoute) → **3. System Routes**. A parità di tipo vince il **Longest Prefix Match** (es. `/24` batte `/16`).

### Azure Bastion
Accesso **RDP (3389)** e **SSH (22)** alle VM private direttamente dal portale Azure via **HTTPS (443)** senza assegnare alcun IP pubblico alle VM!
- **Requisito obbligatorio d'esame**: Richiede una subnet dedicata chiamata esattamente **`AzureBastionSubnet`** con prefisso minimo **`/26`** (64 IP) nella stessa VNet (o in una VNet in peering con SKU Standard).

---

## 3. Service Endpoints vs Private Endpoints e Connettività Ibrida

| Aspetto | Service Endpoint | Private Endpoint (Private Link) |
| :--- | :--- | :--- |
| **IP del servizio PaaS (es. Storage/SQL)** | Rimane **pubblico** (ma instradato sulla backbone Azure) | Ottiene un **IP privato della tua VNet** |
| **Raggiungibile da On-Premises (VPN/ER)?** | **No** | **Sì** (pieno accesso privato da on-premises) |
| **Protezione Data Exfiltration** | Limitata | **Massima** (legato a una singola risorsa specifica) |
| **Costo** | Gratuito | A pagamento (orario + GB) |

### VPN Gateway vs ExpressRoute
- **Azure VPN Gateway**: Tunnel IPsec cifrato su Internet pubblico. Richiede subnet dedicata **`GatewaySubnet`** (consigliato `/27`). Supporta Site-to-Site (S2S) e Point-to-Site (P2S).
- **Azure ExpressRoute**: Connessione fisica privata dedicata tramite provider (non passa su Internet), bassa latenza, fino a 100 Gbps. *Non cifrato di default* (usa VPN over ExpressRoute o MACsec se serve crittografia).

---

## 4. Load Balancing e DNS su Azure

### Matrice Decisionale Load Balancing (Fondamentale!)

```mermaid
flowchart TD
    LB{Tipo di Traffico e Scope?} -->|Globale HTTP/S + WAF + CDN| AFD[Azure Front Door]
    LB -->|Globale Non-HTTP / DNS Routing| ATM[Azure Traffic Manager]
    LB -->|Regionale HTTP/S L7\nPath/Host Routing + SSL + WAF| AGW[Application Gateway]
    LB -->|Regionale TCP/UDP L4\nBassa Latenza| ALB[Azure Load Balancer]
```

| Servizio | Livello OSI | Scope | Caratteristiche Chiave d'Esame |
| :--- | :---: | :---: | :--- |
| **Azure Load Balancer (Standard)** | **Layer 4** (TCP/UDP) | Regionale | Zone-redundant, supporta Backend Pool fino a 1000 istanze, **richiede NSG esplicito** (secure by default!), HA Ports. (*Basic SKU è deprecato/senza SLA*). |
| **Azure Application Gateway** | **Layer 7** (HTTP/HTTPS) | Regionale | Path-based routing (`/video/*`), Multi-site hosting, SSL Offloading, Cookie-based affinity, **WAF integrato**, autoscaling (v2). Richiede subnet dedicata. |
| **Azure Front Door** | **Layer 7** (HTTP/HTTPS) | **Globale** | Anycast Edge, failover istantaneo globale, caching CDN + WAF globale. |
| **Azure Traffic Manager** | **DNS** | **Globale** | Routing DNS (*Priority, Weighted, Performance, Geographic, Multivalue, Subnet*). Non vede il traffico dati (proxy-less). |

### Azure DNS e Network Watcher
- **Azure Private DNS Zones**: Risoluzione nomi interna alla VNet (`app.internal.local`). Con **Virtual Network Link** puoi abilitare **Auto-registration** delle VM nella VNet (una VNet può avere auto-registration solo verso *una* Private DNS Zone).
- **Azure Network Watcher**: Suite diagnostica di rete:
  - **IP Flow Verify**: Verifica istantaneamente se un pacchetto è consentito/bloccato da un NSG.
  - **Next Hop**: Mostra il prossimo hop di routing effettivo (UDR vs System Route).
  - **Connection Troubleshoot**: Verifica connettività TCP/ICMP live tra due endpoint.
  - **NSG Flow Logs / VNet Flow Logs**: Log del traffico IP archiviati su Storage Account e analizzabili con **Traffic Analytics**.

---

## 5. Comandi CLI, Internals di Routing e Trappole d'Esame (Dominio 4)

### Comandi Operativi Azure CLI (Peering, UDR, Network Watcher)
```bash
# 1. VNet Peering bidirezionale Hub <-> Spoke con Gateway Transit
az network vnet peering create \
  --name hub-to-spoke1 --resource-group rg-hub --vnet-name vnet-hub \
  --remote-vnet "/subscriptions/<SUB>/resourceGroups/rg-spoke1/providers/Microsoft.Network/virtualNetworks/vnet-spoke1" \
  --allow-vnet-access --allow-forwarded-traffic --allow-gateway-transit

az network vnet peering create \
  --name spoke1-to-hub --resource-group rg-spoke1 --vnet-name vnet-spoke1 \
  --remote-vnet "/subscriptions/<SUB>/resourceGroups/rg-hub/providers/Microsoft.Network/virtualNetworks/vnet-hub" \
  --allow-vnet-access --allow-forwarded-traffic --use-remote-gateways

# 2. Creare una Route Table (UDR) per forzare il traffico verso Azure Firewall nell'Hub
az network route-table create --name rt-spoke1-to-fw --resource-group rg-spoke1 --disable-bgp-route-propagation true
az network route-table route create \
  --resource-group rg-spoke1 --route-table-name rt-spoke1-to-fw \
  --name DefaultToFirewall --address-prefix 0.0.0.0/0 \
  --next-hop-type VirtualAppliance --next-hop-ip-address 10.0.1.4
az network vnet subnet update \
  --resource-group rg-spoke1 --vnet-name vnet-spoke1 --name snet-app \
  --route-table rt-spoke1-to-fw

# 3. Diagnostica live con Network Watcher (IP Flow Verify, Next Hop, Effective Routes)
az network watcher test-ip-flow \
  --direction Outbound --protocol TCP \
  --local 10.20.1.4:50000 --remote 10.20.2.4:1433 \
  --vm vm-web-01 --resource-group rg-app

az network watcher show-next-hop \
  --resource-group rg-app --vm vm-web-01 \
  --source-ip 10.20.1.4 --dest-ip 10.30.1.4

az network nic show-effective-route-table --resource-group rg-app --name nic-vm-web-01 -o table
az network nic list-effective-nsg --resource-group rg-app --name nic-vm-web-01
```

### Flusso di Valutazione Pacchetto (NSG + Routing)
```text
Pacchetto INBOUND verso VM:
  Internet/VNet ──► [NSG Subnet (100..65500)] ──► [NSG NIC (100..65500)] ──► Guest OS Firewall
                    (entrambi devono fare ALLOW!)

Pacchetto OUTBOUND dalla VM:
  Guest OS ──► [NSG NIC] ──► [NSG Subnet] ──► [Route Table: Longest Prefix Match]
                                               (a parità di prefisso: UDR > BGP > System Route)
```

### Trappole d'Esame Frequenti (Dominio 4)

1. **Nomi esatti delle subnet riservate**: `GatewaySubnet` (VPN/ER), `AzureBastionSubnet` (min `/26`), `AzureFirewallSubnet` (min `/26`), `AzureFirewallManagementSubnet` (min `/26` per Forced Tunneling). Un nome errato impedisce il deploy!
2. **Standard Load Balancer non fa passare traffico**: Lo SKU Standard è *secure by default* (chiude tutto): devi associare un **NSG** alle VM/subnet backend che consenta esplicitamente il traffico in ingresso! Inoltre, tutte le VM nel backend pool devono usare **Standard Public IP** (o nessun Public IP), mai Basic Public IP.
3. **Peering transitivo**: VNet A ↔ Hub ↔ VNet B **non** permette ad A di parlare con B solo con il peering: serve un **UDR** che punti ad Azure Firewall / NVA nell'Hub con **IP Forwarding** abilitato sulla NIC della NVA (e anche nel Guest OS della NVA, es. `net.ipv4.ip_forward=1`).
4. **Effective Security Rules / Effective Routes**: Per risolvere conflitti complessi tra NSG di Subnet e NIC o tra UDR e BGP, controlla sempre **Effective security rules** ed **Effective routes** direttamente sulla **NIC della VM**.
5. **Private DNS Zone Auto-Registration**: Una singola VNet può avere **Auto-registration** abilitata verso **una sola** Private DNS Zone (mentre può avere *Resolution* linkata a fino a 1.000 Private DNS Zones).
6. **Routing Asimmetrico con NVA**: Se una subnet ha UDR `0.0.0.0/0 -> NVA` ma la subnet di destinazione risponde direttamente via System Route senza passare dalla NVA, il firewall stateful droppa il traffico! Applica UDR coerenti su **entrambe** le direzioni (o usa SNAT sulla NVA).
