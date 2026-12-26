# 🧭 Guida Strategica alle Certificazioni e alle Migliori Piattaforme di Studio

Questa guida unisce tutte le **16 certificazioni** e le **4 piattaforme di riferimento** in una **Roadmap Operativa da 0 a Senior Cloud & Security Infrastructure Architect**.

---

## 1. Le 4 Piattaforme di Studio Top (Come e Quando Usare Ciascuna)

| Piattaforma / Autore | Specialità Imbattibile | Perché Sceglierla & Come Sfruttarla al Meglio |
| :--- | :--- | :--- |
| **🚀 KodeKloud** | **Linux, Docker, Ansible, Kubernetes (CKA/CKAD/CKS), Terraform** | **La #1 per l'apprendimento pratico in-browser**: ogni lezione di 5 minuti è seguita da un **laboratorio interattivo reale nel browser** senza dover configurare nulla sul PC! Il loro corso *CKA* di Mumshad Mannambeth + i *Mock Exams* sono lo standard aureo mondiale per superare il CKA al primo colpo. |
| **🎩 Sander van Vugt** *(O'Reilly / Pearson)* | **RHCSA (EX200) & RHCE (EX294 / Ansible)** | **Il punto di riferimento assoluto per Red Hat**: i suoi video corsi e libri su O'Reilly/Pearson spiegano esattamente la mentalità Red Hat (SELinux, `nmcli`, `firewalld`, `podman`, Ansible Roles/Vault) e includono esami pratici identici per difficoltà e ritmo all'EX200/EX294 reale. |
| **🌐 Jeremy's IT Lab** *(YouTube + Packet Tracer)* | **Cisco CCNA (200-301) Completo (100% Gratuito!)** | Probabilmente il miglior corso networking gratuito su Internet: **oltre 110 lezioni** con animazioni chiare dei pacchetti, **lab gratuiti in Cisco Packet Tracer** per ogni singola lezione e **mazzi di Flashcard Anki** già pronti per memorizzare porte, Administrative Distance, subnetting e comandi Cisco IOS! |
| **☁️ Adrian Cantrill** *(learn.cantrill.io)* | **AWS SAA-C03, AWS SysOps (SOA-C02) & Solutions Architect Pro** | **Zero "memorizzazione per passare l'esame", 100% vero System Design su AWS**: corsi profondissimi con diagrammi animati e *Mini-Projects* reali (VPC Multi-AZ, Serverless, Hybrid DNS) che ti preparano non solo a superare `SAA-C03` / `SysOps`, ma a lavorare subito da Cloud Architect in azienda! |

---

## 2. Roadmap Progressiva di Certificazione (Percorso Consigliato 12–18 Mesi)

```mermaid
flowchart LR
    F1["FASE 1: Fondamenta OS & Reti\n(Mesi 1-4)\n- Linux+ / LFCS o RHCSA (EX200)\n- Network+ o Cisco CCNA (200-301)"]
    F2["FASE 2: Container, Automazione & IaC\n(Mesi 5-9)\n- Docker & Ansible (RHCE EX294)\n- Kubernetes (CKA)\n- Terraform Associate (003)"]
    F3["FASE 3: Cloud & Hybrid Systems\n(Mesi 10-14)\n- AWS SAA-C03 (+ SysOps)\n- Azure AZ-104 (+ Windows Hybrid)"]
    F4["FASE 4: Sicurezza & Architettura\n(Mesi 15-18+)\n- CompTIA Security+ (SY0-701)\n- ISC2 SSCP -> ISC2 CISSP"]

    F1 --> F2 --> F3 --> F4
```

### Matrice Strategica: Formato d'Esame e Consigli Pratici

| Certificazione | Formato Esame | Risorsa Principale Consigliata | Cartella in `LEARN_VIRTUALIZATION` |
| :--- | :--- | :--- | :--- |
| **RHCSA (EX200)** | 100% Pratico (3h su VM RHEL) | Sander van Vugt (O'Reilly) + VM Vagrant Rocky 9 | [`06_LINUX_SYSADMIN`](../06_LINUX_SYSADMIN) + [`07_OS_LINUX_CERTS_AND_WINDOWS`](../07_OS_LINUX_CERTS_AND_WINDOWS) |
| **LFCS / LPIC / Linux+** | Pratico (LFCS) / Multiple-Choice | KodeKloud Linux + Lab Locali | [`05_BASH_SCRIPTING`](../05_BASH_SCRIPTING) + [`06_LINUX_SYSADMIN`](../06_LINUX_SYSADMIN) + [`07_OS_LINUX_CERTS_AND_WINDOWS`](../07_OS_LINUX_CERTS_AND_WINDOWS) |
| **Windows Server Hybrid (AZ-800/801)** | Multiple-Choice + Case Studies | Microsoft Learn + Lab Hyper-V/Azure | [`07_OS_LINUX_CERTS_AND_WINDOWS`](../07_OS_LINUX_CERTS_AND_WINDOWS) |
| **Cisco CCNA (200-301) / Network+** | Multiple-Choice + Lab Sim | **Jeremy's IT Lab** (YouTube + Packet Tracer + Anki) | [`08_NETWORKING_CCNA_AND_NETPLUS`](../08_NETWORKING_CCNA_AND_NETPLUS) |
| **RHCE (EX294 / Ansible)** | 100% Pratico (4h su VM RHEL) | Sander van Vugt + KodeKloud Ansible | [`09_AUTOMATION_ANSIBLE_RHCE_CKA_TF`](../09_AUTOMATION_ANSIBLE_RHCE_CKA_TF) |
| **CKA (Kubernetes)** | 100% Pratico (2h, terminale + docs) | **KodeKloud CKA** + Killer.sh (2 sessioni incluse!) | [`02_KUBERNETES`](../02_KUBERNETES) + [`09_AUTOMATION_ANSIBLE_RHCE_CKA_TF`](../09_AUTOMATION_ANSIBLE_RHCE_CKA_TF) |
| **Terraform Associate (003)** | Multiple-Choice (1h) | KodeKloud Terraform + Lab Docker Provider | [`04_TERRAFORM`](../04_TERRAFORM) + [`09_AUTOMATION_ANSIBLE_RHCE_CKA_TF`](../09_AUTOMATION_ANSIBLE_RHCE_CKA_TF) |
| **AWS SAA-C03 & SysOps** | Scenario Multiple-Choice (130m) | **Adrian Cantrill** + Tutorials Dojo Practice Exams | [`10_CLOUD_AWS_AND_AZURE`](../10_CLOUD_AWS_AND_AZURE) |
| **Azure Administrator (AZ-104)** | Scenario Multiple-Choice + Case Studies | Microsoft Learn + John Savill (YouTube) | [`10_CLOUD_AWS_AND_AZURE`](../10_CLOUD_AWS_AND_AZURE) |
| **Security+ / SSCP / CISSP** | Multiple-Choice / CAT Adattivo (CISSP) | Professor Messer (Sec+) / Pete Zerger & Official Study Guide (CISSP) | [`11_SECURITY_SECPLUS_SSCP_CISSP`](../11_SECURITY_SECPLUS_SSCP_CISSP) |
