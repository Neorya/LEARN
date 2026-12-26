# HashiCorp Certified: Terraform Associate (003) — Corso Completo e Autosufficiente

Benvenuto nel percorso di preparazione **completo, indipendente e autosufficiente** per la certificazione **HashiCorp Certified: Terraform Associate (003)**. Questo manuale è progettato per accompagnarti dalla teoria fondamentale dell'Infrastructure as Code (IaC) fino alla padronanza operativa di Terraform 1.x, State Management, Moduli, HCL avanzato e HCP Terraform (ex Terraform Cloud), integrando laboratori pratici 100% locali e una simulazione d'esame completa.

---

## 1. Blueprint Ufficiale d'Esame (Codice 003)

| Parametro | Dettaglio Ufficiale |
| :--- | :--- |
| **Nome Certificazione** | HashiCorp Certified: Terraform Associate (003) |
| **Codice Esame** | `003` |
| **Durata** | 1 ora (60 minuti) |
| **Numero di Domande** | 57 domande |
| **Tipologie di Domande** | Multiple Choice (risposta singola), Multiple Answer (seleziona N risposte), True/False, Fill-in-the-blank (Text Match) |
| **Passing Score** | ~70% (HashiCorp utilizza scoring scalato; 70% è la soglia di riferimento ufficiale) |
| **Validità** | 2 anni |
| **Versione di Riferimento** | Terraform 1.x (con copertura aggiornata a Terraform 1.5+ / 1.6+ / 1.7+: blocchi `import`, `moved`, `removed`, `check`, `-replace`, `-refresh-only`) |
| **Modalità** | Online Proctored (senza accesso a documentazione o terminale) |
| **Costo indicativo** | \$70.50 USD (+ tasse locali) |

---

## 2. Mappa Ufficiale dei 9 Domini d'Esame HashiCorp

L'esame **Terraform Associate (003)** valuta 9 domini ufficiali. Ogni dominio è coperto in modo approfondito nei capitoli teorici, consolidato nei laboratori pratici e verificato nel Mock Exam.

| # | Dominio Ufficiale HashiCorp | Argomenti Chiave | Copertura nel Corso |
| :-: | :--- | :--- | :--- |
| **1** | **Understand Infrastructure as Code (IaC) concepts** | Cos'è IaC, vantaggi (riproducibilità, versioning, riduzione errori umani), approccio dichiarativo vs imperativo, idempotenza, infrastruttura immutabile vs mutabile, drift. | [Capitolo 01](./docs/01_iac_concetti_terraform_basics_providers.md) |
| **2** | **Understand the purpose of Terraform (vs other IaC)** | Multi-cloud e platform-agnostic, confronto con CloudFormation, ARM/Bicep, Ansible, Pulumi, gestione stato centralizzato e workflow unificato. | [Capitolo 01](./docs/01_iac_concetti_terraform_basics_providers.md) |
| **3** | **Understand Terraform basics** | Architettura Core vs Provider Plugins (gRPC), blocco `terraform`, `required_version`, `required_providers`, version constraints (`~>`), `.terraform.lock.hcl`, provider `alias` e plugin cache. | [Capitolo 01](./docs/01_iac_concetti_terraform_basics_providers.md) · [Lab 01](./labs/lab01_core_workflow_variabili_expressions/README.md) |
| **4** | **Use Terraform outside of core workflow** | `terraform import` CLI e blocco `import` (1.5+), `-generate-config-out`, `terraform state` (`list`, `show`, `mv`, `rm`, `pull`, `push`), `taint` (deprecato) vs `-replace`, `refresh` (deprecato) vs `-refresh-only`, `TF_LOG*` debugging. | [Capitolo 02](./docs/02_core_workflow_outside_workflow_cli.md) · [Lab 03](./labs/lab03_state_import_moved_workspaces_debug/README.md) |
| **5** | **Interact with Terraform modules** | Root vs Child module, `source` (locale, Registry, Git, S3/GCS), `version` pinning, variable scope, output dei moduli (`module.<name>.<output>`), Public vs Private Registry, standard module structure. | [Capitolo 04](./docs/04_configurazione_hcl_espressioni_moduli.md) · [Lab 02](./labs/lab02_moduli_for_each_dynamic_lifecycle/README.md) |
| **6** | **Use the core Terraform workflow** | Ciclo `Write -> Plan -> Apply (+ Destroy)`, `init` (`-upgrade`, `-reconfigure`, `-migrate-state`), `validate`, `fmt`, `plan` (`-out`, `-target`, `-destroy`), `apply` su plan salvato, grafo delle dipendenze (DAG). | [Capitolo 02](./docs/02_core_workflow_outside_workflow_cli.md) · [Lab 01](./labs/lab01_core_workflow_variabili_expressions/README.md) |
| **7** | **Implement and maintain state** | Anatomia `terraform.tfstate` (`serial`, `lineage`, dati sensibili in chiaro), backend locali e remoti (`s3`, `azurerm`, `gcs`, `consul`, `cloud`), state locking (`force-unlock`), `terraform_remote_state`, CLI Workspaces, secret management. | [Capitolo 03](./docs/03_state_backends_locking_workspaces.md) · [Lab 03](./labs/lab03_state_import_moved_workspaces_debug/README.md) |
| **8** | **Read, generate, and modify configuration** | `resource`, `data`, `variable` (tipi, `validation`, precedenza), `locals`, `output`, meta-arguments (`depends_on`, `count`, `for_each`, `lifecycle`), blocchi `dynamic`, `moved`, `removed`, `check`, espressioni `for`, splat, built-in functions, `terraform console`. | [Capitolo 04](./docs/04_configurazione_hcl_espressioni_moduli.md) · [Lab 01](./labs/lab01_core_workflow_variabili_expressions/README.md) · [Lab 02](./labs/lab02_moduli_for_each_dynamic_lifecycle/README.md) |
| **9** | **Understand Terraform Cloud (HCP Terraform) capabilities** | HCP Terraform vs Community vs Enterprise, Remote/Local/Agent execution, workflow VCS/CLI/API, HCP Workspaces vs CLI Workspaces, Variable Sets, Private Registry, Run Triggers, Cost Estimation, Drift Detection, Sentinel & OPA, RBAC/Teams/SSO/Audit. | [Capitolo 05](./docs/05_hcp_terraform_cloud_governance_sentinel.md) |

---

## 3. Indice del Corso

### Manuale Teorico (`docs/`)
1. **[01 — Concetti IaC, Scopo di Terraform, Architettura e Providers](./docs/01_iac_concetti_terraform_basics_providers.md)** *(Domini 1, 2, 3)*
2. **[02 — Core Workflow, Uso Fuori dal Core Workflow e Debugging CLI](./docs/02_core_workflow_outside_workflow_cli.md)** *(Domini 4, 6)*
3. **[03 — State Management, Backend Remoti, Locking, Workspaces e Segreti](./docs/03_state_backends_locking_workspaces.md)** *(Dominio 7)*
4. **[04 — Configurazione HCL, Espressioni Avanzate, Meta-Arguments e Moduli](./docs/04_configurazione_hcl_espressioni_moduli.md)** *(Domini 5, 8)*
5. **[05 — HCP Terraform (Terraform Cloud), Governance, Sentinel e OPA](./docs/05_hcp_terraform_cloud_governance_sentinel.md)** *(Dominio 9)*
6. **[99 — Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)** *(Tutti i 9 Domini — Internals gRPC/DAG, State Locking, Exit Codes CI/CD, Edge-Case e Troubleshooting)*

### Laboratori Pratici 100% Locali (`labs/`)
Tutti i laboratori utilizzano provider locali (`local`, `random`, `null`, `tls`, `time` e `terraform_data`) e **non richiedono alcun account cloud a pagamento né carte di credito**:
1. **[Lab 01 — Core Workflow, Variabili, Precedenza, Espressioni e `terraform console`](./labs/lab01_core_workflow_variabili_expressions/README.md)**
2. **[Lab 02 — Moduli Riutilizzabili, `count` vs `for_each`, Blocchi `dynamic` e `lifecycle`](./labs/lab02_moduli_for_each_dynamic_lifecycle/README.md)**
3. **[Lab 03 — State Surgery, Blocco `import` (1.5+), `moved`, CLI Workspaces e Debugging `TF_LOG`](./labs/lab03_state_import_moved_workspaces_debug/README.md)**
4. **[Lab 04 — Architettura Multi-Stack (`terraform_remote_state`), Blocchi `removed` e `check`, Provisioners e Pipeline CI/CD](./labs/lab04_remote_state_checks_removed_provisioners_ci/README.md)** *(Avanzato — riproducibile in `/tmp/tf-lab04`)*

### Preparazione Esame e Guida PDF (`exam_prep/` & PDF)
- **[Simulazione d'Esame (28 Domande Realistiche con Scenari Avanzati e Soluzioni Dettagliate)](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)**
- **[Guida Rapida di Studio e Ripasso (PDF Stampabile)](./Terraform_Associate_003_Study_Guide.pdf)** *(Sorgente LaTeX: [`src_pdf/study_guide.tex`](./src_pdf/study_guide.tex))*

---

## 4. Strategia Consigliata di Studio (14 Giorni)

1. **Giorni 1–3**: Studia i Capitoli `01` e `02`, esegui il **Lab 01** per interiorizzare il ciclo `init -> fmt -> validate -> plan -> apply` e la precedenza delle variabili.
2. **Giorni 4–6**: Studia il Capitolo `03` (State, Backend, Locking, Workspaces) e il Capitolo `04` (HCL, Meta-arguments, Moduli). Esegui il **Lab 02** concentrandoti su `for_each` vs `count` e `lifecycle`.
3. **Giorni 7–9**: Esegui il **Lab 03** (State manipulation, `import`, `moved`, `TF_LOG`) e studia il Capitolo `05` (HCP Terraform, Sentinel, OPA, piani).
4. **Giorni 10–12**: Studia il **Deep Dive Tecnico (`99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md`)**, esegui il **Lab 04** in `/tmp/tf-lab04`, ripassa tutte le sezioni **"Trappole d'Esame"** e stampa/leggi il PDF `Terraform_Associate_003_Study_Guide.pdf`.
5. **Giorni 13–14**: Svolgi il **Mock Exam** cronometrato (35 minuti max per 28 domande) e rivedi gli errori fino a ottenere almeno **24/28 (~86%)**.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — Concetti IaC, Scopo di Terraform, Architettura e Providers | [MD](./docs/01_iac_concetti_terraform_basics_providers.md) | [Dispensa PDF](./lezioni/01_iac_concetti_terraform_basics_providers/dispensa_01_iac_concetti_terraform_basics_providers.pdf) | [Slide PDF](./lezioni/01_iac_concetti_terraform_basics_providers/slide_01_iac_concetti_terraform_basics_providers.pdf) |
| **02** | Capitolo 02 — Core Workflow, Uso Fuori dal Core Workflow e Debugging CLI | [MD](./docs/02_core_workflow_outside_workflow_cli.md) | [Dispensa PDF](./lezioni/02_core_workflow_outside_workflow_cli/dispensa_02_core_workflow_outside_workflow_cli.pdf) | [Slide PDF](./lezioni/02_core_workflow_outside_workflow_cli/slide_02_core_workflow_outside_workflow_cli.pdf) |
| **03** | Capitolo 03 — State Management, Backend Remoti, Locking, Workspaces e Segreti | [MD](./docs/03_state_backends_locking_workspaces.md) | [Dispensa PDF](./lezioni/03_state_backends_locking_workspaces/dispensa_03_state_backends_locking_workspaces.pdf) | [Slide PDF](./lezioni/03_state_backends_locking_workspaces/slide_03_state_backends_locking_workspaces.pdf) |
| **04** | Capitolo 04 — Configurazione HCL, Espressioni Avanzate, Meta-Arguments e Moduli | [MD](./docs/04_configurazione_hcl_espressioni_moduli.md) | [Dispensa PDF](./lezioni/04_configurazione_hcl_espressioni_moduli/dispensa_04_configurazione_hcl_espressioni_moduli.pdf) | [Slide PDF](./lezioni/04_configurazione_hcl_espressioni_moduli/slide_04_configurazione_hcl_espressioni_moduli.pdf) |
| **05** | Capitolo 05 — HCP Terraform (Terraform Cloud), Governance, Sentinel e OPA | [MD](./docs/05_hcp_terraform_cloud_governance_sentinel.md) | [Dispensa PDF](./lezioni/05_hcp_terraform_cloud_governance_sentinel/dispensa_05_hcp_terraform_cloud_governance_sentinel.pdf) | [Slide PDF](./lezioni/05_hcp_terraform_cloud_governance_sentinel/slide_05_hcp_terraform_cloud_governance_sentinel.pdf) |
| **06** | 99 — Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
