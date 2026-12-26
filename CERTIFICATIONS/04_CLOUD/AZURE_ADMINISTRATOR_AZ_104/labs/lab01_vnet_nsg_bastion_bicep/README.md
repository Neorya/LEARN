# Lab 01 — Rete Sicura Azure (VNet, NSG, ASG, UDR e Azure Bastion) con Bicep e Azure CLI

> **Obiettivo**: Progettare e validare un'infrastruttura di rete Azure sicura (Dominio 4 — 15–20% di AZ-104) usando **Azure Bicep** e **Azure CLI**, applicando tutte le best practice d'esame: subnet dedicate (`AzureBastionSubnet`), **Application Security Groups (ASG)**, **NSG** e verifica con `what-if`.

---

## Architettura Target

```mermaid
graph TB
    Admin((Admin via Portale HTTPS)) --> Bastion[Azure Bastion\nAzureBastionSubnet /26]
    subgraph VNet [VNet 10.20.0.0/16]
        Bastion -->|SSH 22 / RDP 3389| Web[Web Subnet 10.20.1.0/24\nASG-Web + NSG-Web]
        Web -->|TCP 1433 Only| DB[DB Subnet 10.20.2.0/24\nASG-DB + NSG-DB]
    end
```

## Prerequisiti
- Azure CLI (`az version`) con Bicep integrato (`az bicep version`).

---

## Passo 1 — Template Azure Bicep (`network.bicep`)

Crea il file `network.bicep`:

```bicep
param location string = resourceGroup().location

// Application Security Groups (raggruppamenti logici nella stessa VNet)
resource asgWeb 'Microsoft.Network/applicationSecurityGroups@2023-09-01' = {
  name: 'asg-web-tier'
  location: location
}

resource asgDb 'Microsoft.Network/applicationSecurityGroups@2023-09-01' = {
  name: 'asg-db-tier'
  location: location
}

// NSG per il tier Database: accetta TCP 1433 SOLO da ASG-Web!
resource nsgDb 'Microsoft.Network/networkSecurityGroups@2023-09-01' = {
  name: 'nsg-db-subnet'
  location: location
  properties: {
    securityRules: [
      {
        name: 'Allow-SQL-From-Web-ASG'
        properties: {
          priority: 100
          direction: 'Inbound'
          access: 'Allow'
          protocol: 'Tcp'
          sourcePortRange: '*'
          destinationPortRange: '1433'
          sourceApplicationSecurityGroups: [{ id: asgWeb.id }]
          destinationApplicationSecurityGroups: [{ id: asgDb.id }]
        }
      }
      {
        name: 'Deny-All-Other-VNet-Inbound'
        properties: {
          priority: 4000
          direction: 'Inbound'
          access: 'Deny'
          protocol: '*'
          sourcePortRange: '*'
          destinationPortRange: '*'
          sourceAddressPrefix: 'VirtualNetwork'
          destinationAddressPrefix: '*'
        }
      }
    ]
  }
}

// VNet con 3 subnet inclusa AzureBastionSubnet (/26 minimo obbligatorio!)
resource vnet 'Microsoft.Network/virtualNetworks@2023-09-01' = {
  name: 'vnet-az104-lab01'
  location: location
  properties: {
    addressSpace: {
      addressPrefixes: ['10.20.0.0/16']
    }
    subnets: [
      {
        name: 'AzureBastionSubnet'
        properties: {
          addressPrefix: '10.20.0.0/26'
        }
      }
      {
        name: 'snet-web'
        properties: {
          addressPrefix: '10.20.1.0/24'
        }
      }
      {
        name: 'snet-db'
        properties: {
          addressPrefix: '10.20.2.0/24'
          networkSecurityGroup: { id: nsgDb.id }
        }
      }
    ]
  }
}

output vnetId string = vnet.id
```

---

## Passo 2 — Compilazione Bicep, Anteprima `what-if` e Deploy

```bash
# 1. Valida e compila il file Bicep in ARM JSON (funziona anche offline!)
az bicep build --file network.bicep

# 2. Crea Resource Group in westeurope
az group create --name rg-az104-lab01 --location westeurope

# 3. Anteprima sicura delle modifiche (best practice d'esame!)
az deployment group what-if \
  --resource-group rg-az104-lab01 \
  --template-file network.bicep

# 4. Esegui il deployment in modalità Incremental (default sicura)
az deployment group create \
  --resource-group rg-az104-lab01 \
  --template-file network.bicep \
  --mode Incremental
```

---

## Passo 3 — Verifica con Network Watcher e Cleanup

```bash
# Verifica le regole NSG applicate
az network nsg rule list \
  --resource-group rg-az104-lab01 \
  --nsg-name nsg-db-subnet -o table

# Cleanup completo del Resource Group
az group delete --name rg-az104-lab01 --yes --no-wait
```

## Domande di Autoverifica (Stile Esame)
1. Perché abbiamo aggiunto la regola `Deny-All-Other-VNet-Inbound` a priorità 4000 su `nsg-db-subnet`? *(Risposta: perché la regola di default `AllowVnetInBound` a priorità 65000 consentirebbe altrimenti a qualsiasi VM nella VNet di raggiungere la subnet DB).*
2. Quanti IP utilizzabili ci sono in `AzureBastionSubnet` (`10.20.0.0/26`)? *(Risposta: 64 - 5 riservati da Azure = 59 IP utilizzabili).*
