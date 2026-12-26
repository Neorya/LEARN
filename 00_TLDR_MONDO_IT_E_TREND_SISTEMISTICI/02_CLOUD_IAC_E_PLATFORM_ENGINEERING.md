# ☁️ 02. Cloud, IaC, Automazione & Platform Engineering (TL;DR)

> **In una frase:** Nessuno vuole più configurare infrastrutture cliccando su una dashboard. Oggi l'infrastruttura è **codice versionato su Git**, controllata nei costi (**FinOps**) e offerta agli sviluppatori come servizio self-service (**Platform Engineering**).

---

## 1. L'Evoluzione dell'Automazione Sistemistica

```text
ClickOps / SSH manuale
   └──▶ Script Bash / Python (imperativi)
           └──▶ Configuration Management (Ansible — configurare ciò che esiste)
                   └──▶ Infrastructure as Code (Terraform / OpenTofu — creare l'infrastruttura)
                           └──▶ GitOps (ArgoCD / Flux — riconciliazione continua da Git)
                                   └──▶ Platform Engineering (IDP — "golden paths" self-service)
```

| Livello | Strumenti chiave | Cosa risolve |
| :--- | :--- | :--- |
| **Scripting** | Bash, Python | Automazione rapida, glue code, troubleshooting, cron/systemd timer |
| **Config Management** | Ansible (dominante), Salt, Chef/Puppet (legacy) | Configurare OS, pacchetti, servizi in modo idempotente senza agent (Ansible) |
| **IaC (Provisioning)** | Terraform, **OpenTofu**, Pulumi, Crossplane | Creare e mantenere VPC, VM, cluster, DB, DNS in modo dichiarativo |
| **GitOps** | ArgoCD, Flux | Un controller nel cluster mantiene lo stato reale identico a quello su Git |
| **Platform Engineering** | Backstage, Port, Crossplane, Helm/Kustomize | Portali interni dove un dev crea un ambiente/DB conforme in 1 click, senza aprire ticket |

---

## 2. Come si Sta Muovendo Questo Mondo Oggi

### 💸 A. Dalla "Corsa al Cloud" a Hybrid Cloud, FinOps & Repatriation
* **Fine del dogma "tutto su Public Cloud"**: molte aziende hanno scoperto che spostare carichi stabili e prevedibili (*Lift & Shift*) su AWS/Azure/GCP costa molto più del previsto (soprattutto per traffico di rete *egress* e storage).
* **Hybrid Cloud**: oggi il modello vincente combina **Public Cloud** (per elasticità, servizi gestiti, presenza globale) con **On-Premise / Private Cloud** (per costi prevedibili, dati sensibili, GPU dedicate).
* **FinOps**: ottimizzare i costi cloud (right-sizing, Spot/Reserved Instances, spegnimento ambienti dev, visibilità per team) è diventata una competenza richiesta a ogni Cloud/DevOps Engineer.
* **Cloud Sovrano & Compliance (Europa)**: normative come **GDPR, NIS2 e DORA** spingono verso datacenter europei, provider europei (Hetzner, OVH, Scaleway, Aruba) o regioni sovrane dei grandi hyperscaler, con forte attenzione alla portabilità per evitare il *vendor lock-in*.

### 🌍 B. Terraform vs OpenTofu (e l'ascesa di Crossplane / Pulumi)
* Dopo il cambio di licenza di HashiCorp da open-source (MPL) a BSL (e la successiva acquisizione da parte di IBM), la Linux Foundation/CNCF ha lanciato **OpenTofu**, fork 100% open-source e compatibile con HCL/Terraform.
* **Oggi in pratica**: conoscere HCL (Terraform/OpenTofu) resta uno standard imprescindibile; in parallelo cresce **Pulumi** (IaC in Python/Go/TypeScript) e **Crossplane** (gestire risorse cloud come oggetti Kubernetes).

### 🏗️ C. Da "DevOps Puro" a Platform Engineering
* Il modello *"you build it, you run it"* puro spesso sovraccaricava gli sviluppatori (costretti a conoscere Terraform, YAML Kubernetes, IAM, networking, TLS).
* Il **Platform Engineering** è la risposta moderna: un team infrastrutturale costruisce una **Internal Developer Platform (IDP)** con *Golden Paths* (template già sicuri, osservabili e conformi) così gli sviluppatori rilasciano in autonomia e i sistemisti progettano la piattaforma invece di fare ticket ripetitivi.

### 🔁 D. GitOps come Standard di Rilascio
* Invece di far fare `kubectl apply` o deploy via SSH da una pipeline CI (modello *push*), un agente dentro l'infrastruttura (es. **ArgoCD**) osserva il repository Git e allinea automaticamente lo stato (modello *pull*).
* Vantaggi: meno credenziali esposte nelle pipeline CI, rilevamento automatico del *drift* (modifiche manuali non autorizzate) e rollback con un semplice `git revert`.

---

## 🔗 Dove Approfondire in Questo Repo
* Infrastructure as Code: [`04_TERRAFORM/README.md`](../04_TERRAFORM/README.md)
* Scripting & Automazione shell: [`05_BASH_SCRIPTING/README.md`](../05_BASH_SCRIPTING/README.md)
* Certificazioni Ansible, K8s & Terraform: [`CERTIFICATIONS/03_AUTOMATION_ORCHESTRATION/`](../CERTIFICATIONS/03_AUTOMATION_ORCHESTRATION/)
* Certificazioni AWS & Azure: [`CERTIFICATIONS/04_CLOUD/`](../CERTIFICATIONS/04_CLOUD/)
