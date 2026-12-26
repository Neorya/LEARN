# Microsoft Certified: Azure Administrator Associate (AZ-104)

Corso completo, approfondito e autosufficiente in italiano per la preparazione all'esame **Microsoft Certified: Azure Administrator Associate (AZ-104)**. Copre in modo esaustivo tutti i 5 domini ufficiali Microsoft Learn con diagrammi Mermaid e ASCII, sintassi Azure CLI/Bicep/JSON reale, matrici decisionali, playbook di troubleshooting, trappole d'esame, 26 domande a scenario commentate, 3 laboratori pratici Bicep/Azure CLI e guida PDF stampabile.

---

## Blueprint Ufficiale d'Esame

| Caratteristica | Dettaglio |
| :--- | :--- |
| **Codice Esame** | `AZ-104` |
| **Livello** | Associate (Role-based) |
| **Durata** | 100 minuti (tempo d'esame) / ~120 minuti totali |
| **Formato** | 40–60 domande (Multiple Choice, Case Study, Drag & Drop, Build List, Hot Area, Yes/No Series — **Open Book** con accesso a Microsoft Learn durante l'esame!) |
| **Passing Score** | **700 / 1000** |
| **Validità** | 1 anno (rinnovo gratuito online su Microsoft Learn prima della scadenza) |
| **Costo Indicativo** | \$165 USD (o equivalente locale) |
| **Modalità** | Pearson VUE (in sede o online proctored) |

### Domini e Pesi Percentuali

| # | Dominio Ufficiale | Peso % | Capitoli di Riferimento |
| :-: | :--- | :-: | :--- |
| **1** | **Manage Azure Identities and Governance** | **20–25%** | [Cap. 01](docs/01_Entra_ID_RBAC_Governance.md) |
| **2** | **Implement and Manage Storage** | **15–20%** | [Cap. 02](docs/02_Azure_Storage_Sicurezza_Migrazione.md) |
| **3** | **Deploy and Manage Azure Compute Resources** | **20–25%** | [Cap. 03](docs/03_Azure_Compute_VM_AppService_Container.md) |
| **4** | **Implement and Manage Virtual Networking** | **15–20%** | [Cap. 04](docs/04_Azure_Virtual_Networking_LoadBalancing.md) |
| **5** | **Monitor and Maintain Azure Resources** | **10–15%** | [Cap. 05](docs/05_Azure_Monitor_Backup_SiteRecovery.md) |

---

## Indice del Corso

### Manuale Teorico (`docs/`)
1. [Capitolo 01 — Microsoft Entra ID, RBAC, Governance e Cost Management](docs/01_Entra_ID_RBAC_Governance.md)
   - Entra ID (Users, Groups, Dynamic Groups, B2B Guest, SSPR), RBAC vs Entra ID Roles, Gerarchia Management Groups/Subscriptions/Resource Groups, Azure Policy, Resource Locks, Managed Identities.
2. [Capitolo 02 — Azure Storage, Ridondanza, Sicurezza e Migrazione](docs/02_Azure_Storage_Sicurezza_Migrazione.md)
   - LRS/ZRS/GRS/RA-GRS/GZRS, Blob Access Tiers & Lifecycle, SAS (Account, Service, User Delegation) & Stored Access Policies, Azure Files & Azure File Sync, AzCopy, Private Endpoints.
3. [Capitolo 03 — Azure Compute: VM, VMSS, App Service, Container e IaC](docs/03_Azure_Compute_VM_AppService_Container.md)
   - Availability Sets vs Availability Zones, VM Scale Sets, Dischi gestiti, ARM/Bicep Templates, App Service Plans & Deployment Slots, ACI, Azure Container Apps, AKS.
4. [Capitolo 04 — Virtual Networking, Sicurezza di Rete e Load Balancing](docs/04_Azure_Virtual_Networking_LoadBalancing.md)
   - VNet, Peering, NSG vs ASG, User-Defined Routes (UDR), Azure Bastion, Service vs Private Endpoints, VPN Gateway vs ExpressRoute, Azure DNS, Load Balancer vs Application Gateway vs Front Door.
5. [Capitolo 05 — Azure Monitor, KQL, Backup e Site Recovery](docs/05_Azure_Monitor_Backup_SiteRecovery.md)
   - Azure Monitor Metrics/Logs/Alerts/Action Groups, Log Analytics & KQL, Azure Backup (Recovery Services Vault, MARS, Soft Delete), Azure Site Recovery (ASR), Azure Advisor.
6. [Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)
   - Architettura Enterprise Hub-and-Spoke ASCII, IMDS Managed Identity internals, Azure Policy JSON (`Modify`/`DINE`), anatomia SAS, precedenza Outbound/NAT Gateway, formula IP AKS Azure CNI, 5 matrici *"Quando usare X vs Y"*, 5 playbook di troubleshooting e tabella limiti numerici AZ-104.

### Verifica d'Esame (`exam_prep/`)
- [Mock Exam Completo con Soluzioni Commentate (26 scenari — inclusi 8 PBQ/Troubleshooting avanzati)](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — Rete Sicura Azure (VNet, NSG, ASG, UDR, Bastion) con Bicep e Azure CLI](labs/lab01_vnet_nsg_bastion_bicep/README.md)
- [Lab 02 — Governance RBAC/Policy, Storage SAS/Lifecycle e Query KQL di Azure Monitor](labs/lab02_storage_sas_rbac_monitor_kql/README.md)
- [Lab 03 — Architettura Enterprise Hub-and-Spoke, Private Endpoint DNS, Custom RBAC, App Service Slots e Backup/DR](labs/lab03_hub_spoke_firewall_vmss_backup_dr/README.md)

### Guida PDF Compilata
- [AZURE_ADMINISTRATOR_AZ_104_Study_Guide.pdf](AZURE_ADMINISTRATOR_AZ_104_Study_Guide.pdf) *(sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))*

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — Microsoft Entra ID, RBAC, Governance e Cost Management | [MD](./docs/01_Entra_ID_RBAC_Governance.md) | [Dispensa PDF](./lezioni/01_Entra_ID_RBAC_Governance/dispensa_01_Entra_ID_RBAC_Governance.pdf) | [Slide PDF](./lezioni/01_Entra_ID_RBAC_Governance/slide_01_Entra_ID_RBAC_Governance.pdf) |
| **02** | Capitolo 02 — Azure Storage, Ridondanza, Sicurezza e Migrazione | [MD](./docs/02_Azure_Storage_Sicurezza_Migrazione.md) | [Dispensa PDF](./lezioni/02_Azure_Storage_Sicurezza_Migrazione/dispensa_02_Azure_Storage_Sicurezza_Migrazione.pdf) | [Slide PDF](./lezioni/02_Azure_Storage_Sicurezza_Migrazione/slide_02_Azure_Storage_Sicurezza_Migrazione.pdf) |
| **03** | Capitolo 03 — Azure Compute: VM, VMSS, App Service, Container e IaC | [MD](./docs/03_Azure_Compute_VM_AppService_Container.md) | [Dispensa PDF](./lezioni/03_Azure_Compute_VM_AppService_Container/dispensa_03_Azure_Compute_VM_AppService_Container.pdf) | [Slide PDF](./lezioni/03_Azure_Compute_VM_AppService_Container/slide_03_Azure_Compute_VM_AppService_Container.pdf) |
| **04** | Capitolo 04 — Virtual Networking, Sicurezza di Rete e Load Balancing | [MD](./docs/04_Azure_Virtual_Networking_LoadBalancing.md) | [Dispensa PDF](./lezioni/04_Azure_Virtual_Networking_LoadBalancing/dispensa_04_Azure_Virtual_Networking_LoadBalancing.pdf) | [Slide PDF](./lezioni/04_Azure_Virtual_Networking_LoadBalancing/slide_04_Azure_Virtual_Networking_LoadBalancing.pdf) |
| **05** | Capitolo 05 — Azure Monitor, KQL, Backup e Site Recovery | [MD](./docs/05_Azure_Monitor_Backup_SiteRecovery.md) | [Dispensa PDF](./lezioni/05_Azure_Monitor_Backup_SiteRecovery/dispensa_05_Azure_Monitor_Backup_SiteRecovery.pdf) | [Slide PDF](./lezioni/05_Azure_Monitor_Backup_SiteRecovery/slide_05_Azure_Monitor_Backup_SiteRecovery.pdf) |
| **06** | Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting (AZ-104) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
