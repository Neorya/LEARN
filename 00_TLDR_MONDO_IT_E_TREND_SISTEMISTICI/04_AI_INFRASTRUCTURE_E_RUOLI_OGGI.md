# 🤖 04. AI Infrastructure & Come Cambiano i Ruoli IT Oggi (TL;DR)

> **In una frase:** L'AI non sta sostituendo i sistemisti — sta creando **nuova infrastruttura complessa da gestire** (GPU, dati, sicurezza) e trasformando il lavoro quotidiano in direzione di **architettura, automazione e verifica critica**.

---

## 1. Cosa Significa l'Ondata AI per un Sistemista (AI Infrastructure)

Dietro ogni modello AI / LLM non c'è magia, ma **infrastruttura sistemistica spinta al limite**:

| Area | Nuove sfide sistemistiche | Tecnologie chiave oggi |
| :--- | :--- | :--- |
| **Compute & GPU** | Gestione driver NVIDIA/ROCm, partizionamento GPU (MIG, time-slicing), scheduling efficiente di hardware costosissimo | Kubernetes + **DRA** (Dynamic Resource Allocation), **Kueue**, Slurm |
| **AI On-Premise / Privata** | Aziende che non possono inviare dati riservati a cloud esterni fanno girare modelli open-weights in casa | **vLLM**, Ollama, TGI, LiteLLM (AI Gateway) |
| **Networking & Storage** | Spostare terabyte di dataset e pesi tra nodi senza lasciare le GPU ferme (*idle*) | RDMA, InfiniBand/RoCE, NVMe-oF, object storage S3-compatibile (MinIO/Ceph) |
| **Sicurezza & Governance** | Prompt injection, data leakage, controllo costi token, sandboxing di agenti AI che eseguono codice | AI Gateways, MicroVM/gVisor/Kata per sandbox, RBAC sui dati RAG |

---

## 2. L'AI nel Lavoro Quotidiano del Sistemista (AIOps & Agentic Ops)

Come cambia la giornata tipo:
* **Prima:** passare ore a scrivere boilerplate YAML/Terraform/Bash da zero o a spulciare manualmente migliaia di righe di log.
* **Oggi:** usare assistenti e agenti AI per generare bozze di configurazioni, analizzare log anomali, proporre query PromQL/awk, scrivere test e documentazione.
* **Il paradosso delle competenze:** **più usi l'AI, più devi conoscere le basi.** Un'AI può scrivere un file Terraform o una regola firewall in 5 secondi, ma solo un sistemista che capisce networking, Linux e sicurezza sa accorgersi se quella configurazione apre un buco di sicurezza o distrugge un database in produzione.

---

## 3. Mappa dei Ruoli IT Sistemistici Oggi

I titoli cambiano spesso da azienda ad azienda, ma ecco una mappa chiara di chi fa cosa oggi:

| Ruolo | Focus principale | Stack tipico |
| :--- | :--- | :--- |
| **Linux / Systems Administrator** | OS, hardware/hypervisor, servizi core, backup, patching, troubleshooting | Linux (RHEL/Debian), Windows Server/AD, Proxmox/VMware, Bash, Ansible |
| **Network Engineer** | Connettività, routing/switching, firewall, VPN, load balancing, SDN | TCP/IP, BGP/OSPF, Cisco/Fortinet/MikroTik, WireGuard, NetBox |
| **Cloud Engineer** | Architettura, migrazione, IAM, networking e costi su public/hybrid cloud | AWS / Azure / GCP, Terraform/OpenTofu, FinOps, VPC/IAM |
| **DevOps Engineer** | Ponte tra sviluppo e operazioni: CI/CD, container, automazione rilasci | Git, GitHub Actions/GitLab CI, Docker, Kubernetes, Terraform, Ansible |
| **SRE (Site Reliability Engineer)** | Affidabilità su scala, SLO, incident management, performance, observability | Linux internals, Kubernetes, Prometheus/Grafana/OTel, Go/Python |
| **Platform Engineer** | Costruire piattaforme self-service interne (IDP) per i team di sviluppo | Kubernetes, ArgoCD, Crossplane, Backstage, Terraform, Policy as Code |
| **DevSecOps / Cloud Security** | Hardening, Zero Trust, IAM, compliance, sicurezza supply chain & runtime | Vault, OPA/Kyverno, Trivy, Falco, SIEM, NIS2/ISO27001 |

---

## 4. TL;DR Finale: Su Cosa Puntare Oggi

Se vuoi orientare il tuo studio con il massimo ritorno sull'investimento:

### 🟢 Competenze "Immortali" (Fondamenta su cui costruire tutto)
* **Linux in profondità** (processi, systemd, storage, permessi, troubleshooting)
* **Networking vero** (TCP/IP, DNS, HTTP/TLS, firewall, subnetting, VPN)
* **Git + Scripting** (Bash e almeno un linguaggio come Python o Go)
* **Security mindset** (minimo privilegio, crittografia, gestione segreti, backup)

### 🚀 Competenze in Forte Crescita (Alta richiesta oggi)
* **Container & Kubernetes** (non solo "lanciare un pod", ma networking, storage, debug, sicurezza)
* **IaC & Automazione dichiarativa** (Terraform/OpenTofu, Ansible, GitOps con ArgoCD)
* **Observability** (OpenTelemetry, Prometheus, Grafana)
* **Hybrid Cloud & Alternative Open-Source** (AWS/Azure + KVM/Proxmox/Linux enterprise)
* **AI Infrastructure & Uso Critico dell'AI** per automatizzare e velocizzare il lavoro ops

### 🟡 In Declino (Da non farci tutta la carriera sopra)
* Amministrazione puramente manuale (*ClickOps* senza automazione)
* Dipendenza da un singolo vendor proprietario chiuso (es. solo VMware senza basi Linux/KVM/Cloud)
* Monitoring statico basato solo su check manuali e soglie fisse senza contesto

---

## 🔗 Prossimo Passo nel Repo
* Per trasformare questa mappa in un piano di studio concreto: [`12_CERTIFICATION_ROADMAP_AND_PLATFORMS/README.md`](../12_CERTIFICATION_ROADMAP_AND_PLATFORMS/README.md)
* Per partire subito dalla pratica: [`01_DOCKER/README.md`](../01_DOCKER/README.md) → [`06_LINUX_SYSADMIN/README.md`](../06_LINUX_SYSADMIN/README.md)
