# Lab 02 — Governance (RBAC, Policy, Locks), Storage SAS/Lifecycle e Query KQL

> **Obiettivo**: Praticare i comandi operativi Azure CLI per **Governance** (Dominio 1), **Azure Storage** (Dominio 2) e **Azure Monitor / KQL** (Dominio 5), consolidando le procedure più richieste in AZ-104.

---

## Passo 1 — Resource Group, Azure Policy e Resource Lock

```bash
RG="rg-az104-lab02"
LOC="westeurope"
az group create --name "$RG" --location "$LOC"

# 1. Assegna Azure Policy built-in per impedire risorse fuori da westeurope/northeurope
POLICY_ID=$(az policy definition list --query "[?displayName=='Allowed locations'].id" -o tsv)

az policy assignment create \
  --name "only-eu-regions" \
  --resource-group "$RG" \
  --policy "$POLICY_ID" \
  --params '{"listOfAllowedLocations": {"value": ["westeurope", "northeurope"]}}'

# 2. Applica un Resource Lock CanNotDelete (protegge da cancellazione accidentale anche gli Owner)
az lock create \
  --name "lock-prevent-delete" \
  --resource-group "$RG" \
  --lock-type CanNotDelete \
  --notes "Protezione produzione"
```

---

## Passo 2 — Storage Account ZRS, Stored Access Policy, SAS e Lifecycle

```bash
ST_NAME="staz104lab$(date +%s | tail -c 6)"

# 1. Crea Storage Account con ridondanza ZRS (3 Availability Zones) e accesso pubblico bloccato
az storage account create \
  --name "$ST_NAME" \
  --resource-group "$RG" \
  --location "$LOC" \
  --sku Standard_ZRS \
  --kind StorageV2 \
  --allow-blob-public-access false \
  --min-tls-version TLS1_2

# 2. Crea container "invoices"
az storage container create \
  --name invoices \
  --account-name "$ST_NAME" \
  --auth-mode login

# 3. Crea una Stored Access Policy revocabile (validità 7 giorni, solo lettura)
EXPIRY=$(date -u -d "+7 days" '+%Y-%m-%dT%H:%MZ')
az storage container policy create \
  --container-name invoices \
  --name partner-read-policy \
  --permissions r \
  --expiry "$EXPIRY" \
  --account-name "$ST_NAME"

# 4. Genera un Service SAS legato alla Stored Access Policy
az storage container generate-sas \
  --name invoices \
  --policy-name partner-read-policy \
  --account-name "$ST_NAME" \
  --https-only -o tsv
```

### Regola Lifecycle Management (`lifecycle.json`)
Salva `lifecycle.json` per spostare i blob in **Cool** dopo 30 giorni e in **Archive** dopo 90 giorni:

```json
{
  "rules": [
    {
      "enabled": true,
      "name": "move-invoices-to-cool-and-archive",
      "type": "Lifecycle",
      "definition": {
        "actions": {
          "baseBlob": {
            "tierToCool": { "daysAfterModificationGreaterThan": 30 },
            "tierToArchive": { "daysAfterModificationGreaterThan": 90 },
            "delete": { "daysAfterModificationGreaterThan": 365 }
          }
        },
        "filters": {
          "blobTypes": ["blockBlob"],
          "prefixMatch": ["invoices/"]
        }
      }
    }
  ]
}
```

```bash
az storage account management-policy create \
  --account-name "$ST_NAME" \
  --resource-group "$RG" \
  --policy @lifecycle.json
```

---

## Passo 3 — Log Analytics Workspace, Diagnostic Settings e Query KQL

```bash
# 1. Crea Log Analytics Workspace
az monitor log-analytics workspace create \
  --resource-group "$RG" \
  --workspace-name law-az104-lab02 \
  --location "$LOC"

# 2. Esegui una query KQL direttamente da CLI per verificare gli errori di AzureActivity
LAW_ID=$(az monitor log-analytics workspace show \
  --resource-group "$RG" --workspace-name law-az104-lab02 \
  --query customerId -o tsv)

az monitor log-analytics query \
  --workspace "$LAW_ID" \
  --analytics-query "AzureActivity | where TimeGenerated > ago(24h) | summarize Count=count() by OperationNameValue, ActivityStatusValue | top 10 by Count desc" \
  -o table
```

---

## Passo 4 — Pulizia (Nota il Lock!)

```bash
# 1. Prima di eliminare il Resource Group, DEVI rimuovere il Resource Lock!
az lock delete --name "lock-prevent-delete" --resource-group "$RG"

# 2. Elimina il Resource Group
az group delete --name "$RG" --yes --no-wait
```

## Concetti d'Esame Consolidati
- Un **Resource Lock `CanNotDelete`** blocca anche gli `Owner` finché non viene esplicitamente rimosso.
- Un **Service SAS** legato a una **Stored Access Policy** può essere revocato istantaneamente con `az storage container policy delete`.
- `--auth-mode login` autentica i comandi Storage usando **Microsoft Entra ID RBAC** invece delle Account Keys (best practice Microsoft).
