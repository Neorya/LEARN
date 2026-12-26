# Capitolo 01 — Microsoft Entra ID, RBAC, Governance e Cost Management

> **Dominio coperto**: Dominio 1 – *Manage Azure Identities and Governance* (**20–25%** dell'esame).

---

## 1. Microsoft Entra ID (ex Azure Active Directory)

**Microsoft Entra ID** è il servizio di Identity & Access Management (IAM) cloud multi-tenant di Microsoft.

### Concetti e Licenze d'Esame
- **Tenant**: Istanza dedicata di Entra ID associata a un'organizzazione (es. `azienda.onmicrosoft.com`). Ogni Azure Subscription si fida di un solo Tenant Entra ID.
- **Tipi di Gruppi**:
  - **Security Groups**: Gestiscono accesso a risorse Azure (RBAC) e applicazioni.
  - **Microsoft 365 Groups**: Collaborazione (Teams, SharePoint, casella condivisa).
- **Membership Types**:
  - **Assigned**: Aggiunta manuale degli utenti.
  - **Dynamic User / Dynamic Device**: Appartenenza automatica basata su regole sugli attributi (es. `user.department -eq "Finance"`). **Richiede licenza Entra ID P1 o P2**!
- **External Identities (B2B Guest Users)**: Inviti utenti esterni (`#EXT#`) usando il loro account aziendale o Google/Microsoft. Puoi limitare chi può invitare guest in *External collaboration settings*.
- **Administrative Units (AU)**: Contenitori logici per delegare l'amministrazione di un sottoinsieme di utenti/gruppi (es. solo la filiale Italia) senza concedere permessi sull'intero Tenant.
- **Self-Service Password Reset (SSPR)**: Permette agli utenti di resettare la password; il **Password Writeback** verso Active Directory on-premises richiede **Entra ID P1/P2** + **Microsoft Entra Connect**.

---

## 2. Gerarchia di Governance Azure e Azure RBAC

```mermaid
flowchart TD
    TR[Tenant Root Group] --> MG1[Management Group\nProduzione]
    TR --> MG2[Management Group\nSviluppo]
    MG1 --> SUB1[Subscription\nProd-Core]
    SUB1 --> RG1[Resource Group\nrg-webapp-prod]
    RG1 --> R1[VM / Storage / VNet]
```

> **Ereditarietà**: RBAC, **Azure Policy** e **Resource Locks** assegnati a uno scope superiore vengono **ereditati** da tutti gli scope figli (Management Group → Subscription → Resource Group → Resource).

### Azure RBAC vs Microsoft Entra ID Roles (Trappola Classica!)
- **Azure RBAC Roles**: Controllano l'accesso alle **risorse Azure** (VM, Storage, VNet, SQL) tramite scope gerarchici.
  - **Owner**: Accesso completo a tutte le risorse **+ diritto di delegare accessi (assegnare ruoli RBAC)**.
  - **Contributor**: Crea e gestisce tutte le risorse, ma **NON può assegnare ruoli RBAC** né creare Blueprints/Azure Lighthouse.
  - **Reader**: Sola lettura.
  - **User Access Administrator**: Può gestire gli accessi RBAC degli utenti, ma non modificare le risorse stesse.
- **Microsoft Entra ID Roles**: Controllano gli oggetti nella **directory Entra ID** (Global Administrator, User Administrator, Billing Administrator, Application Administrator).

### Custom RBAC Roles
Un ruolo custom JSON ha 5 proprietà chiave: `Actions` (control plane), `NotActions`, `DataActions` (data plane, es. lettura blob), `NotDataActions` e `AssignableScopes`.
- **Limiti d'esame**: Massimo **5.000 ruoli custom** per Tenant Entra ID. Se `AssignableScopes` include un Management Group, puoi usare solo `Actions` / `NotActions` (**non** `DataActions` a livello di Management Group!).
- **Esempio JSON completo (VM Operator con sola lettura Blob)**:
```json
{
  "Name": "Custom VM Restart & Blob Reader",
  "IsCustom": true,
  "Description": "Riavvia VM e legge blob senza poter eliminare risorse",
  "Actions": [
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/restart/action",
    "Microsoft.Compute/virtualMachines/read",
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
    "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-prod"
  ]
}
```
```bash
# Creazione ruolo custom e assegnazione a un gruppo Entra ID
az role definition create --role-definition @custom-vm-role.json
az role assignment create \
  --assignee-object-id "<GROUP_OBJECT_ID>" \
  --assignee-principal-type Group \
  --role "Custom VM Restart & Blob Reader" \
  --scope "/subscriptions/<SUB_ID>/resourceGroups/rg-prod"
```

### Ordine di Valutazione Autorizzazioni Azure (Internals)
```text
Richiesta API ARM (Control/Data Plane)
   │
   ▼
[1] Deny Assignments (Azure Blueprints / Managed Apps) ──► Se Deny = BLOCCATO subito
   │
   ▼
[2] Azure RBAC (Allow additivo su MG -> Sub -> RG -> Res) ──► Nessun Allow = BLOCCATO (403)
   │
   ▼
[3] Resource Locks (ReadOnly / CanNotDelete) ──► Operazione vietata dal Lock = BLOCCATO (409)
   │
   ▼
[4] Azure Policy (Evaluate: Append -> Modify -> Deny -> Audit -> DINE) ──► Se Deny = BLOCCATO (403)
   │
   ▼
[5] Esecuzione sul Resource Provider (es. Microsoft.Compute)
```

### Comandi CLI/PowerShell Essenziali (Dominio 1)
```bash
# Verifica permessi effettivi di un utente su uno scope
az role assignment list --assignee user@azienda.com --scope "/subscriptions/<SUB_ID>" --include-inherited -o table

# Creare un Gruppo Dinamico (richiede Entra ID P1/P2) - Sintassi regola d'esame:
# (user.department -eq "Finance") -and (user.country -eq "Italy")
# (device.deviceOSType -eq "Windows") -and (device.isCompliant -eq true)

# Gestione Resource Locks e Policy Remediation
az lock create --name LockProdRG --lock-type CanNotDelete --resource-group rg-prod
az policy remediation create \
  --name remediate-tags \
  --policy-assignment "inherit-costcenter-tag" \
  --resource-group rg-prod \
  --resource-discovery-mode ReEvaluateCompliance
```

---

## 3. Azure Policy vs RBAC vs Resource Locks

| Meccanismo | Cosa Fa | Comportamento Chiave d'Esame |
| :--- | :--- | :--- |
| **Azure RBAC** | Controlla **chi** può fare **quali azioni** sulle risorse | Modello **additivo** (Allow); un utente con ruolo Owner può creare qualsiasi VM in qualsiasi Region |
| **Azure Policy** | Impone **standard e compliance** sulle proprietà delle risorse (es. "solo Region `westeurope`", "solo SKU VM `Standard_B2s`", "Tag `CostCenter` obbligatorio") | Si applica **anche agli Owner**! Effetti principali: `Deny`, `Audit`, `Modify`, `Append`, `DeployIfNotExists` (DINE) |
| **Resource Locks** | Protegge da eliminazioni o modifiche accidentali | Due livelli: **`CanNotDelete`** (puoi leggere/modificare, non eliminare) e **`ReadOnly`** (puoi solo leggere; **attenzione**: può rompere operazioni di backup o listing storage keys!). Solo **Owner** o **User Access Administrator** possono rimuovere un Lock. |

- **Policy Initiatives**: Raggruppano più Policy Definitions in un unico pacchetto gestibile (es. *ISO 27001* o *Azure Security Benchmark*).
- **Remediation Tasks**: Eseguono la correzione retroattiva su risorse già esistenti non conformi per policy con effetto `DeployIfNotExists` o `Modify` (richiede una **Managed Identity**).

---

## 4. Managed Identities (Zero Segreti nel Codice)

Una **Managed Identity** fornisce a una risorsa Azure (VM, App Service, AKS, Function) un'identità Entra ID gestita automaticamente per autenticarsi verso Key Vault, Storage o SQL **senza credenziali nel codice**.

| Tipo | Ciclo di Vita | Condivisione tra Risorse |
| :--- | :--- | :---: |
| **System-Assigned** | Creata con la risorsa; **eliminata automaticamente** quando la risorsa viene cancellata | **No** (1-a-1) |
| **User-Assigned** | Risorsa Azure indipendente con ciclo di vita autonomo | **Sì** (1-a-molti, es. un intero cluster di 20 VM) |

---

## 5. Spostamento Risorse, Tag e Cost Management

- **Spostamento Risorse (`Move`)**: Puoi spostare risorse tra Resource Group o tra Subscription nello stesso Tenant. *Regola*: durante il move sia il RG sorgente che il RG destinazione vengono temporaneamente bloccati. Le risorse dentro un RG possono trovarsi in **Region diverse** rispetto al RG stesso (il RG memorizza solo i metadati).
- **Tags**: Coppie chiave-valore per billing e automazione. **Trappola d'esame**: I tag assegnati a un Resource Group **NON vengono ereditati automaticamente** dalle risorse figlie! Per forzarli o ereditarli usa **Azure Policy** (`Inherit a tag from the resource group` / `Modify`).
- **Azure Cost Management**: Budgets con Action Groups/alert, Cost Analysis, Azure Reservations (1–3 anni) e **Azure Hybrid Benefit** (usa licenze Windows Server / SQL Server con Software Assurance per risparmiare fino al 40–85%).
