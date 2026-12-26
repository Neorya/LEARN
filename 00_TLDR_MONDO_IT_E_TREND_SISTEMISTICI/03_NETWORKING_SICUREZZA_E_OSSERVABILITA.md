# 🛡️ 03. Networking Moderno, Sicurezza & Observability (TL;DR)

> **In una frase:** La rete è diventata **software programmabile** (SDN/eBPF/WireGuard), la sicurezza si basa sull'**identità e non sull'IP** (Zero Trust), e il monitoring è evoluto in **Observability unificata** (OpenTelemetry).

---

## 1. Networking: Dal Cavo al Software

| Ieri | Oggi | Cosa significa in pratica |
| :--- | :--- | :--- |
| Configurazione manuale di switch/router via CLI | **SDN (Software-Defined Networking)** & Network Automation (Ansible/NetBox) | La topologia e le regole di rete sono definite via API e versionate |
| VPN concentrate lente (IPsec/OpenVPN legacy) | **Mesh VPN basate su WireGuard** (Tailscale, Headscale, NetBird, Nebula) | Connessioni peer-to-peer cifrate, velocissime, legate all'identità SSO, senza aprire porte pubbliche |
| `iptables` complessi e lenti in Kubernetes | **eBPF Networking (Cilium)** & **nftables** | Packet filtering, load balancing e osservabilità L3–L7 direttamente nel kernel a prestazioni altissime |
| Ingress Controller frammentati | **Kubernetes Gateway API** | Standard unificato e più espressivo per routing HTTP/gRPC/TLS |
| Sidecar proxy pesanti per ogni container | **Sidecarless Service Mesh** (Cilium Service Mesh, Istio Ambient) | mTLS e policy L7 senza raddoppiare i container nei pod |

> **Nota fondamentale:** Nonostante tutte queste astrazioni, quando qualcosa si rompe in produzione la diagnosi si fa **sempre** su DNS, TCP handshake, TLS/certificati, routing table, NAT e MTU (`ss`, `dig`, `tcpdump`, `curl`, `ip route`).

---

## 2. Sicurezza Infrastrutturale: Zero Trust & Supply Chain

Il modello del *"castello con il fossato"* (firewall perimetrale esterno, fiducia cieca dentro la rete aziendale) è superato. Oggi dominano 4 pilastri:

### 🔐 A. Zero Trust ("Never Trust, Always Verify")
* Nessuna richiesta è fidata solo perché arriva dalla LAN o da una VPN.
* Ogni chiamata tra utenti, macchine e microservizi richiede **autenticazione forte, autorizzazione minima e cifratura in transito (mTLS)**.
* **Credenziali effimere (Short-Lived)**: si eliminano password statiche e API key eterne a favore di **OIDC**, **Workload Identity** (SPIFFE/SPIRE) e gestori segreti dinamici (HashiCorp Vault / OpenBao, External Secrets Operator).

### 📦 B. Software Supply Chain Security
Gli attaccanti oggi colpiscono sempre più spesso **dipendenze, immagini Docker e pipeline CI/CD**:
* **SBOM (Software Bill of Materials)**: l'elenco preciso di ogni libreria contenuta in un'immagine o applicazione.
* **Firma e verifica degli artefatti**: **Sigstore / Cosign** per firmare immagini container e verificare in cluster che girino solo immagini approvate.
* **Vulnerability Scanning continuo**: Trivy, Grype, Falco (runtime security).

### 📜 C. DevSecOps & Policy as Code
* La sicurezza non è più un controllo manuale prima del rilascio ("Security Review" di 2 settimane), ma codice eseguito automaticamente in CI/CD e nei cluster (**OPA/Gatekeeper**, **Kyverno**): es. *"nessun pod può girare come root o senza limiti CPU/RAM"*.

### 🇪🇺 D. Pressione Normativa (NIS2 & DORA)
In Europa, direttive come **NIS2** (infrastrutture critiche e PMI nella supply chain) e **DORA** (settore finanziario) rendono obbligatori per legge: gestione del rischio, backup immutabili e testati (*ransomware resilience*), logging centralizzato, patching tracciato e piani di incident response.

---

## 3. Observability & SRE: Oltre il "Server UP/DOWN"

Nei sistemi distribuiti moderni un servizio può essere "UP" (porta aperta, CPU al 20%) ma fallire per il 15% degli utenti a causa di una latenza sul DB o di un timeout DNS.

### I 3 Pilastri (Standardizzati da **OpenTelemetry**)
1. **Metrics** (*Cosa sta succedendo?* — es. Prometheus, VictoriaMetrics, Grafana): numeri aggregati nel tempo (latenza p99, error rate, saturazione).
2. **Logs** (*Cos'è successo in dettaglio?* — es. Grafana Loki, OpenSearch/ELK): eventi strutturati (JSON) centralizzati.
3. **Traces** (*Dove si è bloccata questa specifica richiesta?* — es. Tempo, Jaeger): il percorso di una richiesta attraverso 10 microservizi.

> **Trend chiave oggi:** **OpenTelemetry (OTel)** è diventato lo standard universale vendor-neutral per raccogliere metriche, log e trace senza legarsi a un singolo fornitore (Datadog, New Relic, Grafana Stack).

### Cultura SRE (Site Reliability Engineering)
* **SLI / SLO / Error Budget**: invece di inseguire un irrealistico "100% uptime", si definisce un obiettivo misurabile (es. 99.9%) e si bilancia velocità di rilascio e affidabilità.
* **Postmortem Blameless**: quando avviene un incidente, si cerca la debolezza del **sistema** (processi, automazione, guardrails), non il colpevole umano.
* **Backup Immutabili (Regola 3-2-1-1-0)**: 3 copie, 2 supporti diversi, 1 offsite, **1 immutabile/air-gapped** contro ransomware, 0 errori nei test di ripristino.

---

## 🔗 Dove Approfondire in Questo Repo
* Networking (CCNA & Network+): [`CERTIFICATIONS/02_NETWORKING/`](../CERTIFICATIONS/02_NETWORKING/)
* Security (Security+, SSCP, CISSP): [`CERTIFICATIONS/05_SECURITY/`](../CERTIFICATIONS/05_SECURITY/)
* Linux SysAdmin & SRE: [`06_LINUX_SYSADMIN/README.md`](../06_LINUX_SYSADMIN/README.md)
