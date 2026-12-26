# Lab 03 — Architettura Enterprise Hub-and-Spoke, Private Endpoint DNS, Custom RBAC, App Service Slots e Backup/DR

> **Obiettivo**: Realizzare e validare uno scenario multi-dominio di livello avanzato (Domini 1, 2, 3, 4 e 5 di AZ-104) che integra **VNet Peering Hub-and-Spoke con UDR**, **Storage Account con Private Endpoint + Private DNS Zone**, **Custom RBAC Role JSON**, **App Service Deployment Slots con Slot Settings** e **Recovery Services Vault (GRS + Cross-Region Restore + Soft Delete)**. Tutti i file di configurazione e i dataset di audit sono generabili in `/tmp/az104-lab03/` e validabili anche offline prima del deploy reale su Azure.

---

## Architettura Target

```text
+-------------------------------------------------------------------+
|  VNet-Hub (10.50.0.0/16) — rg-az104-lab03                         |
|  ├─ AzureFirewallSubnet (10.50.1.0/26)  -> NVA/Firewall 10.50.1.4 |
|  └─ AzureBastionSubnet  (10.50.2.0/26)                            |
+------------------------------+------------------------------------+
                               │ VNet Peering (AllowForwardedTraffic)
                 ┌─────────────┴─────────────┐
                 ▼                           ▼
+--------------------------------+  +----------------------------------+
| VNet-Spoke-App (10.51.0.0/16)  |  | VNet-Spoke-Data (10.52.0.0/16)   |
| ├─ snet-web (10.51.1.0/24)     |  | ├─ snet-pe (10.52.1.0/24)        |
| │   UDR: 10.52.0.0/16->10.50.1.4  | │   └─ Private Endpoint Storage  |
| └─ snet-appsvc (10.51.2.0/24)  |  | └─ Private DNS Zone:             |
|     (Delegated: ServerFarms)   |  |    privatelink.blob.core.windows |
+--------------------------------+  +----------------------------------+
```

---

## Prerequisiti
- Shell Linux/macOS/WSL con `bash`, `jq` e `python3` (per la generazione e validazione locale in `/tmp/az104-lab03/`).
- Per il deploy live su Azure: Azure CLI (`az login`) con Bicep integrato (`az bicep version`).

---

## Passo 1 — Generazione Workspace, Configurazioni e Dataset in `/tmp/az104-lab03/`

Esegui questo blocco per creare la directory di lavoro in `/tmp/az104-lab03/` con il template Bicep Hub-and-Spoke, il ruolo Custom RBAC JSON, la Policy JSON e un dataset simulato di audit `activity_logs.json` per esercitarti nell'analisi troubleshooting.

```bash
mkdir -p /tmp/az104-lab03
cd /tmp/az104-lab03

# 1. Template Bicep: Hub-and-Spoke + Peering + UDR + Private DNS Zone
cat << 'EOF' > /tmp/az104-lab03/hub-spoke-pe.bicep
param location string = resourceGroup().location
param firewallPrivateIp string = '10.50.1.4'

resource vnetHub 'Microsoft.Network/virtualNetworks@2023-09-01' = {
  name: 'vnet-hub-lab03'
  location: location
  properties: {
    addressSpace: { addressPrefixes: ['10.50.0.0/16'] }
    subnets: [
      { name: 'AzureFirewallSubnet', properties: { addressPrefix: '10.50.1.0/26' } }
      { name: 'AzureBastionSubnet',  properties: { addressPrefix: '10.50.2.0/26' } }
    ]
  }
}

resource rtSpokeApp 'Microsoft.Network/routeTables@2023-09-01' = {
  name: 'rt-spoke-app-to-fw'
  location: location
  properties: {
    disableBgpRoutePropagation: true
    routes: [
      {
        name: 'Route-To-SpokeData-Via-HubFW'
        properties: {
          addressPrefix: '10.52.0.0/16'
          nextHopType: 'VirtualAppliance'
          nextHopIpAddress: firewallPrivateIp
        }
      }
    ]
  }
}

resource vnetSpokeApp 'Microsoft.Network/virtualNetworks@2023-09-01' = {
  name: 'vnet-spoke-app-lab03'
  location: location
  properties: {
    addressSpace: { addressPrefixes: ['10.51.0.0/16'] }
    subnets: [
      {
        name: 'snet-web'
        properties: {
          addressPrefix: '10.51.1.0/24'
          routeTable: { id: rtSpokeApp.id }
        }
      }
      {
        name: 'snet-appsvc'
        properties: {
          addressPrefix: '10.51.2.0/24'
          delegations: [
            {
              name: 'delegation-appsvc'
              properties: { serviceName: 'Microsoft.Web/serverFarms' }
            }
          ]
        }
      }
    ]
  }
}

resource vnetSpokeData 'Microsoft.Network/virtualNetworks@2023-09-01' = {
  name: 'vnet-spoke-data-lab03'
  location: location
  properties: {
    addressSpace: { addressPrefixes: ['10.52.0.0/16'] }
    subnets: [
      {
        name: 'snet-pe'
        properties: {
          addressPrefix: '10.52.1.0/24'
          privateEndpointNetworkPolicies: 'Enabled'
        }
      }
    ]
  }
}

// Peering bidirezionali Hub <-> SpokeApp e Hub <-> SpokeData
resource peerHubToApp 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2023-09-01' = {
  parent: vnetHub
  name: 'hub-to-spoke-app'
  properties: {
    remoteVirtualNetwork: { id: vnetSpokeApp.id }
    allowVirtualNetworkAccess: true
    allowForwardedTraffic: true
  }
}

resource peerAppToHub 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2023-09-01' = {
  parent: vnetSpokeApp
  name: 'spoke-app-to-hub'
  properties: {
    remoteVirtualNetwork: { id: vnetHub.id }
    allowVirtualNetworkAccess: true
    allowForwardedTraffic: true
  }
}

resource peerHubToData 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2023-09-01' = {
  parent: vnetHub
  name: 'hub-to-spoke-data'
  properties: {
    remoteVirtualNetwork: { id: vnetSpokeData.id }
    allowVirtualNetworkAccess: true
    allowForwardedTraffic: true
  }
}

resource peerDataToHub 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2023-09-01' = {
  parent: vnetSpokeData
  name: 'spoke-data-to-hub'
  properties: {
    remoteVirtualNetwork: { id: vnetHub.id }
    allowVirtualNetworkAccess: true
    allowForwardedTraffic: true
  }
}

// Private DNS Zone per Blob Storage collegata sia a SpokeApp che a SpokeData
resource privateDnsBlob 'Microsoft.Network/privateDnsZones@2020-06-01' = {
  name: 'privatelink.blob.core.windows.net'
  location: 'global'
}

resource linkApp 'Microsoft.Network/privateDnsZones/virtualNetworkLinks@2020-06-01' = {
  parent: privateDnsBlob
  name: 'link-spoke-app'
  location: 'global'
  properties: {
    virtualNetwork: { id: vnetSpokeApp.id }
    registrationEnabled: false
  }
}

resource linkData 'Microsoft.Network/privateDnsZones/virtualNetworkLinks@2020-06-01' = {
  parent: privateDnsBlob
  name: 'link-spoke-data'
  location: 'global'
  properties: {
    virtualNetwork: { id: vnetSpokeData.id }
    registrationEnabled: false
  }
}

output privateDnsZoneId string = privateDnsBlob.id
output spokeDataPeSubnetId string = vnetSpokeData.properties.subnets[0].id
EOF

# 2. Custom RBAC Role JSON (Storage Blob Data Reader + VM Restart, senza Delete)
cat << 'EOF' > /tmp/az104-lab03/custom-ops-role.json
{
  "Name": "AZ104 Lab03 Ops Operator",
  "IsCustom": true,
  "Description": "Consente start/restart VM e lettura Blob via Entra ID senza permessi di delete",
  "Actions": [
    "Microsoft.Compute/virtualMachines/read",
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/restart/action",
    "Microsoft.Resources/subscriptions/resourceGroups/read"
  ],
  "NotActions": [
    "Microsoft.Compute/virtualMachines/delete"
  ],
  "DataActions": [
    "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read"
  ],
  "NotDataActions": [],
  "AssignableScopes": [
    "/subscriptions/00000000-0000-0000-0000-000000000000"
  ]
}
EOF

# 3. Dataset di troubleshooting simulato (NSG/Routing/RBAC audit) in /tmp/az104-lab03/
cat << 'EOF' > /tmp/az104-lab03/audit_events.json
[
  {"ts":"2026-12-03T10:01:00Z","caller":"dev1@contoso.com","op":"Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read","status":"Failed","code":"AuthorizationPermissionMismatch","note":"Utente ha ruolo Contributor ma manca DataAction"},
  {"ts":"2026-12-03T10:05:12Z","caller":"ops@contoso.com","op":"Microsoft.Web/sites/slots/write","status":"Failed","code":"SkuNotSupported","note":"App Service Plan su tier B1 invece di S1"},
  {"ts":"2026-12-03T10:12:44Z","caller":"sec@contoso.com","op":"Microsoft.RecoveryServices/vaults/backupconfig/write","status":"Failed","code":"VaultRedundancyImmutable","note":"Tentativo cambio GRS->LRS dopo registrazione VM"},
  {"ts":"2026-12-03T10:20:05Z","caller":"net@contoso.com","op":"Microsoft.Network/virtualNetworks/subnets/write","status":"Failed","code":"InvalidSubnetSize","note":"AzureBastionSubnet /27 non valida, richiesto min /26"}
]
EOF
```

---

## Passo 2 — Validazione Locale Offline (Bicep, JSON, CIDR & Audit Analysis)

Prima di spendere crediti Azure (o se lavori offline), valida sintassi, CIDR non sovrapposti e analizza il dataset di errori:

```bash
# 1. Valida sintassi JSON del Custom Role e controlla che non ci siano DataActions vietate su MG
jq -e '.Actions and .DataActions and (.AssignableScopes | length > 0)' /tmp/az104-lab03/custom-ops-role.json

# 2. Analizza il dataset di troubleshooting simulato con jq
jq -r '.[] | "\(.ts) | \(.code) | \(.note)"' /tmp/az104-lab03/audit_events.json

# 3. Verifica con Python che i 3 CIDR Hub/Spoke non si sovrappongano e calcola gli IP utilizzabili (regola -5 Azure)
python3 - << 'PYEOF'
import ipaddress
vnets = {
    "vnet-hub": ipaddress.ip_network("10.50.0.0/16"),
    "vnet-spoke-app": ipaddress.ip_network("10.51.0.0/16"),
    "vnet-spoke-data": ipaddress.ip_network("10.52.0.0/16"),
}
subnets = {
    "AzureFirewallSubnet": ipaddress.ip_network("10.50.1.0/26"),
    "AzureBastionSubnet": ipaddress.ip_network("10.50.2.0/26"),
    "snet-web": ipaddress.ip_network("10.51.1.0/24"),
    "snet-pe": ipaddress.ip_network("10.52.1.0/24"),
}
names = list(vnets.keys())
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        assert not vnets[names[i]].overlaps(vnets[names[j]]), "CIDR overlap!"
print("[OK] Nessuna sovrapposizione CIDR tra Hub e Spoke.")
for name, net in subnets.items():
    usable = net.num_addresses - 5
    print(f" - {name:20s} {str(net):15s} -> {usable} IP utilizzabili (tot {net.num_addresses} - 5 riservati Azure)")
PYEOF

# 4. (Se Azure CLI è installato) Compila il template Bicep in ARM JSON
az bicep build --file /tmp/az104-lab03/hub-spoke-pe.bicep
```

---

## Passo 3 — Deploy su Azure: Rete Hub-Spoke, Storage Private Endpoint, App Service Slot e Backup Vault

```bash
RG="rg-az104-lab03"
LOC="westeurope"
SUB_ID=$(az account show --query id -o tsv)
ST_NAME="staz104pe$(date +%s | tail -c 6)"
WEB_NAME="webapp-az104-lab03-$(date +%s | tail -c 5)"

# 1. Crea Resource Group e valida/distribuisci la rete Hub-and-Spoke in modalità Incremental
az group create --name "$RG" --location "$LOC"
az deployment group what-if --resource-group "$RG" --template-file /tmp/az104-lab03/hub-spoke-pe.bicep
az deployment group create --resource-group "$RG" --template-file /tmp/az104-lab03/hub-spoke-pe.bicep --mode Incremental

# 2. Crea Storage Account chiuso al traffico pubblico + Private Endpoint + Private DNS Zone Group
az storage account create \
  --name "$ST_NAME" --resource-group "$RG" --location "$LOC" \
  --sku Standard_ZRS --kind StorageV2 \
  --public-network-access Disabled --allow-blob-public-access false --min-tls-version TLS1_2

ST_ID=$(az storage account show --name "$ST_NAME" --resource-group "$RG" --query id -o tsv)
PE_SUBNET_ID=$(az network vnet subnet show --resource-group "$RG" --vnet-name vnet-spoke-data-lab03 --name snet-pe --query id -o tsv)

az network private-endpoint create \
  --name "pe-${ST_NAME}-blob" --resource-group "$RG" --location "$LOC" \
  --subnet "$PE_SUBNET_ID" \
  --private-connection-resource-id "$ST_ID" \
  --group-id blob \
  --connection-name "conn-${ST_NAME}-blob"

az network private-endpoint dns-zone-group create \
  --resource-group "$RG" --endpoint-name "pe-${ST_NAME}-blob" \
  --name default --private-dns-zone privatelink.blob.core.windows.net --zone-name blob

# 3. Crea App Service Plan Standard (S1, minimo per Deployment Slots!), Web App, Slot staging e Slot Setting
az appservice plan create --name asp-lab03 --resource-group "$RG" --location "$LOC" --sku S1 --is-linux
az webapp create --name "$WEB_NAME" --resource-group "$RG" --plan asp-lab03 --runtime "PYTHON:3.11"
az webapp deployment slot create --name "$WEB_NAME" --resource-group "$RG" --slot staging
az webapp config appsettings set --name "$WEB_NAME" --resource-group "$RG" \
  --slot staging --slot-settings "ENVIRONMENT=STAGING" "DB_TARGET=db-staging.internal"
az webapp config appsettings set --name "$WEB_NAME" --resource-group "$RG" \
  --slot-settings "ENVIRONMENT=PRODUCTION" "DB_TARGET=db-prod.internal"

# 4. Crea Recovery Services Vault con GRS + Cross-Region Restore (PRIMA di proteggere qualsiasi item!)
az backup vault create --name rsv-az104-lab03 --resource-group "$RG" --location "$LOC"
az backup vault backup-properties set \
  --name rsv-az104-lab03 --resource-group "$RG" \
  --backup-storage-redundancy GeoRedundant \
  --cross-region-restore-flag true

# 5. Aggiorna lo scope del Custom RBAC Role e crealo nella Subscription
sed -i "s|00000000-0000-0000-0000-000000000000|${SUB_ID}|g" /tmp/az104-lab03/custom-ops-role.json
az role definition create --role-definition @/tmp/az104-lab03/custom-ops-role.json
```

---

## Passo 4 — Checklist di Verifica e Pulizia

### Checklist Operativa
- [ ] **CIDR & Subnet**: `AzureFirewallSubnet` e `AzureBastionSubnet` sono almeno `/26` (59 IP utilizzabili) e nessuno spazio VNet si sovrappone.
- [ ] **Peering State**: `az network vnet peering list -g rg-az104-lab03 --vnet-name vnet-hub-lab03 -o table` mostra `peeringState = Connected` per entrambi gli Spoke.
- [ ] **Private DNS Record**: `az network private-dns record-set a list -g rg-az104-lab03 -z privatelink.blob.core.windows.net -o table` contiene il record `A` che punta all'IP privato `10.52.1.x` del Private Endpoint.
- [ ] **App Service Slot Settings**: `az webapp config appsettings list -g rg-az104-lab03 -n "$WEB_NAME" --slot staging` mostra `"slotSetting": true` per `ENVIRONMENT` e `DB_TARGET` (resteranno ancorati allo slot anche dopo uno `swap`).
- [ ] **Vault Redundancy**: `az backup vault backup-properties show -g rg-az104-lab03 -n rsv-az104-lab03` conferma `storageModelType = GeoRedundant`, `crossRegionRestoreFlag = true` e `softDeleteFeatureState = Enabled`.

### Pulizia Completa
```bash
# Rimuove tutte le risorse Azure e la directory temporanea locale
az role definition delete --name "AZ104 Lab03 Ops Operator"
az group delete --name rg-az104-lab03 --yes --no-wait
rm -rf /tmp/az104-lab03
```

---

## Domande di Autoverifica (Stile Esame)
1. Perché abbiamo impostato `disableBgpRoutePropagation: true` sulla Route Table `rt-spoke-app-to-fw`? *(Risposta: per impedire che eventuali rotte apprese via BGP da VPN/ExpressRoute bypassino l'Azure Firewall nell'Hub).*
2. Cosa succederebbe se collegassimo `snet-pe` con `public-network-access Disabled` ma dimenticassimo il `virtualNetworkLink` della Private DNS Zone verso `vnet-spoke-app-lab03`? *(Risposta: le VM in SpokeApp risolverebbero l'IP pubblico dello Storage Account e riceverebbero HTTP 403 perché l'accesso pubblico è disabilitato).*
3. Perché abbiamo configurato `--backup-storage-redundancy GeoRedundant` e `--cross-region-restore-flag true` subito dopo la creazione del Vault? *(Risposta: perché la ridondanza del Recovery Services Vault diventa immutabile appena viene registrato il primo elemento di backup).*
