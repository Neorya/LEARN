# Microsoft Certified: Windows Server Hybrid Administrator Associate (AZ-800 & AZ-801)

Manuale tecnico completo, indipendente e autosufficiente in italiano per la preparazione integrale agli esami **AZ-800 (Administering Windows Server Hybrid Core Infrastructure)** e **AZ-801 (Configuring Windows Server Hybrid Advanced Services)**, richiesti congiuntamente per conseguire la certificazione **Microsoft Certified: Windows Server Hybrid Administrator Associate**.

---

## Blueprint Ufficiale degli Esami

Per ottenere la certificazione *Windows Server Hybrid Administrator Associate* è obbligatorio superare **entrambi** gli esami (**AZ-800** e **AZ-801**). Non esiste un ordine vincolante, sebbene il percorso raccomandato preveda di consolidare prima le fondamenta infrastrutturali (AZ-800) e successivamente affrontare sicurezza avanzata, alta disponibilità, disaster recovery, migrazioni e troubleshooting (AZ-801).

### Esame AZ-800 — Administering Windows Server Hybrid Core Infrastructure

| Parametro d'Esame | Specifica Ufficiale Microsoft |
| :--- | :--- |
| **Codice Esame** | AZ-800 |
| **Durata Totale** | 100 minuti (tempo d'esame effettivo; ~120 minuti totali con NDA e sondaggio) |
| **Numero di Domande** | ~40–60 domande |
| **Tipologie di Domande** | Case study aziendali, Multiple Choice (singola/multipla), Drag-and-Drop (sequenze e abbinamenti), Hot Area, Active Screen, completamento cmdlet PowerShell / CLI, domande Yes/No non rivedibili |
| **Punteggio Minimo (Passing Score)** | **700 / 1000** (punteggio scalato) |
| **Lingue Disponibili** | Inglese (principale), Giapponese, Cinese, Coreano, Tedesco, Francese, Spagnolo, Portoghese, ecc. |
| **Risorsa Open-Book** | Accesso integrato a Microsoft Learn durante l'esame (senza estensione del timer) |

#### Domini e Pesi Percentuali Ufficiali (AZ-800)

| # | Dominio Ufficiale AZ-800 | Peso % | Capitolo di Riferimento |
| :-: | :--- | :-: | :--- |
| **1** | **Deploy and manage Active Directory Domain Services (AD DS) in on-premises and cloud environments** | **30–35%** | [Capitolo 01](./docs/01_az800_ad_ds_identita_ibrida_e_entra_id.md) |
| **2** | **Manage Windows Servers and workloads in a hybrid environment** | **10–15%** | [Capitolo 01](./docs/01_az800_ad_ds_identita_ibrida_e_entra_id.md) |
| **3** | **Manage virtual machines and containers** | **15–20%** | [Capitolo 02](./docs/02_az800_hyperv_networking_ibrido_e_storage.md) |
| **4** | **Implement and manage an on-premises and hybrid networking infrastructure** | **10–15%** | [Capitolo 02](./docs/02_az800_hyperv_networking_ibrido_e_storage.md) |
| **5** | **Manage storage and file services** | **15–20%** | [Capitolo 02](./docs/02_az800_hyperv_networking_ibrido_e_storage.md) |

---

### Esame AZ-801 — Configuring Windows Server Hybrid Advanced Services

| Parametro d'Esame | Specifica Ufficiale Microsoft |
| :--- | :--- |
| **Codice Esame** | AZ-801 |
| **Durata Totale** | 100 minuti (tempo d'esame effettivo; ~120 minuti totali con NDA e sondaggio) |
| **Numero di Domande** | ~40–60 domande |
| **Tipologie di Domande** | Case study complessi multi-sito, Multiple Choice, Drag-and-Drop, Build List, completamento cmdlet PowerShell / KQL / CLI, scenari di troubleshooting |
| **Punteggio Minimo (Passing Score)** | **700 / 1000** (punteggio scalato) |
| **Rinnovo Certificazione** | Annuale gratuito online su Microsoft Learn (valutazione open-book senza proctoring) |

#### Domini e Pesi Percentuali Ufficiali (AZ-801)

| # | Dominio Ufficiale AZ-801 | Peso % | Capitolo di Riferimento |
| :-: | :--- | :-: | :--- |
| **1** | **Secure Windows Server on-premises and hybrid infrastructures** | **25–30%** | [Capitolo 03](./docs/03_az801_sicurezza_hardening_e_defender.md) |
| **2** | **Implement and manage Windows Server high availability** | **10–15%** | [Capitolo 04](./docs/04_az801_alta_disponibilita_e_disaster_recovery.md) |
| **3** | **Implement disaster recovery** | **10–15%** | [Capitolo 04](./docs/04_az801_alta_disponibilita_e_disaster_recovery.md) |
| **4** | **Migrate servers and workloads in on-premises and hybrid environments** | **20–25%** | [Capitolo 05](./docs/05_az801_migrazione_monitoraggio_e_troubleshooting.md) |
| **5** | **Monitor and troubleshoot Windows Server environments** | **20–25%** | [Capitolo 05](./docs/05_az801_migrazione_monitoraggio_e_troubleshooting.md) |

---

## Indice del Corso

### Manuale Teorico e Architetturale (`docs/`)

1. **[Capitolo 01 — AZ-800: Active Directory Domain Services, Identità Ibrida e Microsoft Entra ID](./docs/01_az800_ad_ds_identita_ibrida_e_entra_id.md)**
   - Architettura AD DS (Forest, Tree, Domain, OU, Sites & Services, Global Catalog), 5 ruoli FSMO (`ntdsutil`, `Move-ADDirectoryServerOperationMasterRole`), RODC e PRP, gMSA/sMSA, Group Policy (LSDOU, WMI Filtering, Loopback Processing, AGDLP/IGDLA), Microsoft Entra Connect (PHS vs PTA vs AD FS, Seamless SSO), Microsoft Entra Domain Services, Azure Arc per Windows Server, Windows Admin Center (WAC).
2. **[Capitolo 02 — AZ-800: Hyper-V, Container, Networking Ibrido e Storage/File Services](./docs/02_az800_hyperv_networking_ibrido_e_storage.md)**
   - Hyper-V su Windows Server 2022 (Gen 1 vs Gen 2, Nested Virtualization, Dynamic Memory, Virtual Switch External/Internal/Private, SET, Hyper-V Replica), Windows Containers (Process vs Hyper-V isolation), Networking Ibrido (DNS AD-Integrated, DNS Policies, DHCP Failover Load Balance vs Hot Standby, IPAM, Azure VNet, S2S VPN, Azure Extended Network), Storage Spaces Direct (S2D), Data Deduplication, DFS-N/DFS-R, Azure File Sync (Cloud Tiering, Sync Groups, Server Endpoints).
3. **[Capitolo 03 — AZ-801: Sicurezza, Hardening OS, AD DS Security e Microsoft Defender](./docs/03_az801_sicurezza_hardening_e_defender.md)**
   - Hardening OS (Credential Guard, Exploit Guard, WDAC vs AppLocker, JEA, JIT VM Access, PAW), AD DS Security (Protected Users, Authentication Policies & Silos, Windows LAPS, Tiering Model, Kerberos Constrained & Resource-Based Constrained Delegation), Windows Defender Firewall con IPsec Connection Security Rules e Domain Isolation, Microsoft Defender for Cloud e Microsoft Sentinel via Azure Arc, BitLocker e Shielded VMs.
4. **[Capitolo 04 — AZ-801: Alta Disponibilità (WSFC) e Disaster Recovery Ibrido](./docs/04_az801_alta_disponibilita_e_disaster_recovery.md)**
   - Architettura Windows Server Failover Clustering (WSFC), Quorum Modes (Node Majority, Disk Witness, File Share Witness, Cloud Witness, Dynamic Quorum/Witness), Cluster Shared Volumes (CSV), Stretch Clusters con Storage Replica (sincrona vs asincrona), Scale-Out File Server (SOFS), Cluster-Aware Updating (CAU), Azure Backup (MARS, MABS, Azure Backup Server), Azure Site Recovery (ASR) per Hyper-V e VMware verso Azure (RPO/RTO, Recovery Plans, Test Failover).
5. **[Capitolo 05 — AZ-801: Migrazione Workloads, Monitoraggio Ibrido e Troubleshooting Avanzato](./docs/05_az801_migrazione_monitoraggio_e_troubleshooting.md)**
   - Migrazione Workloads (Storage Migration Service SMS, ADMT, migrazione FSMO/DC e upgrade in-place vs migrazione pulita, Azure Migrate discovery/assessment/replication, IIS Web Deploy), Monitoraggio Ibrido (PerfMon, Data Collector Sets, Windows Event Forwarding WEF, Azure Monitor Agent AMA, Data Collection Rules DCR, VM Insights, Log Analytics KQL), Troubleshooting (boot/WinRE/BCD `bcdedit`, replica AD `repadmin`/`dcdiag`, GPO `gpresult`, WSFC `Get-ClusterLog`, rete e Hyper-V).
6. **[Deep Dive Tecnico Avanzato e Scenari d'Esame (AZ-800 & AZ-801)](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)**
   - Internals di protocollo con diagrammi ASCII (DC Locator, USN/UTDV, Kerberos S4U2Proxy/RBCD, catena crittografica PHS, Storage Replica write-path, AMA/DCR pipeline), configurazioni complete (DCR JSON con XPath, Windows LAPS + DSRM, WDAC XML/CIP, Storage Replica), matrici decisionali definitive ("Quando usare X vs Y"), edge-case d'esame e 5 playbook operativi di troubleshooting.

### Laboratori Pratici *Learn by Doing* (`labs/`)

- **[Lab 01 — AD DS, Ruoli FSMO, gMSA, GPO Loopback, DFS-N e Azure File Sync](./labs/lab01_ad_ds_gpo_e_azure_file_sync_hybrid/README.md)**
  - Promozione Domain Controller, ispezione e trasferimento ruoli FSMO, creazione KDS Root Key e gMSA, configurazione GPO con Loopback Processing, deployment DFS Namespace e integrazione di un File Server con Azure File Sync e Cloud Tiering.
- **[Lab 02 — Failover Clustering (WSFC) con Cloud Witness, Hardening JEA/IPsec e Troubleshooting AD/Cluster](./labs/lab02_wsfc_ha_hardening_e_troubleshooting/README.md)**
  - Validazione e creazione di un Failover Cluster con Cloud Witness e CSV, configurazione di un endpoint Just Enough Administration (JEA) e regole IPsec Connection Security, diagnostica completa di replica AD (`repadmin`/`dcdiag`) e raccolta/analisi dei log del cluster (`Get-ClusterLog`).
- **[Lab 03 — Monitoraggio Ibrido (AMA/DCR), Windows LAPS & RBCD, Storage Replica e Incident Troubleshooting](./labs/lab03_hybrid_monitoring_dcr_laps_storage_replica_e_troubleshooting/README.md)**
  - Laboratorio avanzato riproducibile con generazione configurazioni/dataset in `/tmp/az800_az801_lab03`, validazione DCR JSON/XPath e query KQL su `SecurityEvent`, Windows LAPS + DSRM + RBCD, Storage Replica sincrona e triage di incidenti reali su `Cluster.log` e `repadmin` (Error 8614 / 1722).

### Simulazione d'Esame e Guida PDF

- **[Mock Exam Completo AZ-800 & AZ-801 con Soluzioni Commentate (23 Scenari)](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)**
  - 11 scenari d'esame AZ-800 + 12 scenari d'esame AZ-801 (inclusa sezione dedicata PBQ, sequenze operative e troubleshooting avanzato) con soluzioni motivate e analisi dei distrattori.
- **[Guida di Studio Compatta in PDF (AZ-800 & AZ-801)](./WINDOWS_SERVER_HYBRID_AZ800_AZ801_Study_Guide.pdf)**
  - Compendio stampabile con tabelle comparative, cmdlet PowerShell essenziali e box dedicati alle trappole d'esame (sorgente LaTeX in `./src_pdf/study_guide.tex`).

---

## Metodologia di Studio Consigliata

1. **Fase 1 — Core Infrastructure (AZ-800):** Studiare approfonditamente i Capitoli 01 e 02, eseguire passo-passo il Lab 01 su un ambiente Hyper-V o Azure Lab Services, e affrontare le domande 1–7 del Mock Exam.
2. **Fase 2 — Advanced Services (AZ-801):** Studiare i Capitoli 03, 04 e 05 con particolare attenzione a sicurezza AD, WSFC/Quorum, Storage Replica, ASR, Azure Migrate e comandi di troubleshooting; completare il Lab 02 e le domande 8–15 del Mock Exam.
3. **Fase 3 — Ripasso Pre-Esame:** Rivedere il [Deep Dive Tecnico Avanzato](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md), completare il **Lab 03** e le **domande 16–23 (PBQ e Troubleshooting)** del Mock Exam, e consolidare con la Guida PDF le differenze architetturali chiave (es. PHS vs PTA vs AD FS, WDAC vs AppLocker, SMS vs Azure File Sync, Storage Replica Sync vs Async, Cloud Witness vs File Share Witness).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — AZ-800: Active Directory Domain Services, Identità Ibrida e Microsoft Entra ID | [MD](./docs/01_az800_ad_ds_identita_ibrida_e_entra_id.md) | [Dispensa PDF](./lezioni/01_az800_ad_ds_identita_ibrida_e_entra_id/dispensa_01_az800_ad_ds_identita_ibrida_e_entra_id.pdf) | [Slide PDF](./lezioni/01_az800_ad_ds_identita_ibrida_e_entra_id/slide_01_az800_ad_ds_identita_ibrida_e_entra_id.pdf) |
| **02** | Capitolo 02 — AZ-800: Hyper-V, Container, Networking Ibrido e Storage/File Services | [MD](./docs/02_az800_hyperv_networking_ibrido_e_storage.md) | [Dispensa PDF](./lezioni/02_az800_hyperv_networking_ibrido_e_storage/dispensa_02_az800_hyperv_networking_ibrido_e_storage.pdf) | [Slide PDF](./lezioni/02_az800_hyperv_networking_ibrido_e_storage/slide_02_az800_hyperv_networking_ibrido_e_storage.pdf) |
| **03** | Capitolo 03 — AZ-801: Sicurezza, Hardening OS, AD DS Security e Microsoft Defender | [MD](./docs/03_az801_sicurezza_hardening_e_defender.md) | [Dispensa PDF](./lezioni/03_az801_sicurezza_hardening_e_defender/dispensa_03_az801_sicurezza_hardening_e_defender.pdf) | [Slide PDF](./lezioni/03_az801_sicurezza_hardening_e_defender/slide_03_az801_sicurezza_hardening_e_defender.pdf) |
| **04** | Capitolo 04 — AZ-801: Alta Disponibilità (WSFC) e Disaster Recovery Ibrido | [MD](./docs/04_az801_alta_disponibilita_e_disaster_recovery.md) | [Dispensa PDF](./lezioni/04_az801_alta_disponibilita_e_disaster_recovery/dispensa_04_az801_alta_disponibilita_e_disaster_recovery.pdf) | [Slide PDF](./lezioni/04_az801_alta_disponibilita_e_disaster_recovery/slide_04_az801_alta_disponibilita_e_disaster_recovery.pdf) |
| **05** | Capitolo 05 — AZ-801: Migrazione Workloads, Monitoraggio Ibrido e Troubleshooting Avanzato | [MD](./docs/05_az801_migrazione_monitoraggio_e_troubleshooting.md) | [Dispensa PDF](./lezioni/05_az801_migrazione_monitoraggio_e_troubleshooting/dispensa_05_az801_migrazione_monitoraggio_e_troubleshooting.pdf) | [Slide PDF](./lezioni/05_az801_migrazione_monitoraggio_e_troubleshooting/slide_05_az801_migrazione_monitoraggio_e_troubleshooting.pdf) |
| **06** | Deep Dive Tecnico Avanzato e Scenari d'Esame — AZ-800 & AZ-801 | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
