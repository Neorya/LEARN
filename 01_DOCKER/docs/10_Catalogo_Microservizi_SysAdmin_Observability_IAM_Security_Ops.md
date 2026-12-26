# Modulo 10: Catalogo Microservizi SysAdmin su Docker (Parte II) — Observability, Identità, Sicurezza, Rete & Ops

> **Obiettivo del System Administrator**: Completare la cassetta degli attrezzi del SysAdmin su Docker padroneggiando lo **Stack Observability** (metriche, log, uptime), i **Servizi di Sicurezza, Identità e Rete** (Vault, Keycloak, WireGuard, CoreDNS, Docker Socket Proxy) e i **Servizi di Gestione, Registry e Backup**.

---

## 4. Famiglia 4: Observability Stack (Metriche, Log, Uptime & Alerting)

Un SysAdmin non aspetta che un cliente chiami per sapere che il server è lento o il disco è pieno: fa girare uno stack di osservabilità leggero in container dedicati:

| Microservizio | Immagine Ufficiale | Porta | Ruolo Preciso nello Stack |
| :--- | :--- | :---: | :--- |
| **Prometheus** | `prom/prometheus:v2.55.0` | `9090` | Motore **Time-Series Database (TSDB)** pull-based: interroga periodicamente (*scrape*) gli endpoint `/metrics` di app, cAdvisor e Node Exporter e valuta le regole di alert. |
| **cAdvisor** | `gcr.io/cadvisor/cadvisor:v0.49.1` | `8080` | **Obbligatorio per Docker!** Legge direttamente dai `cgroups` del kernel Linux CPU, CPU Throttling, Working Set RAM e Network I/O di **ogni singolo container** sull'host ed espone `/metrics` per Prometheus! |
| **Node Exporter** | `prom/node-exporter:v1.8.2` | `9100` | Espone le metriche del **sistema operativo Host** (Load Average, spazio disco, inode, RAM, errori NIC) verso Prometheus. |
| **Grafana** | `grafana/grafana-oss:11.3.0` | `3000` | Dashboard visuali e Alerting unificato collegato a Prometheus (metriche) + Loki (log). |
| **Grafana Loki + Promtail** | `grafana/loki:3.2.0` + `grafana/promtail:3.2.0` | `3100` | **Aggregazione Log Leggera** ("Come Prometheus, ma per i log"): indicizza solo le etichette (`container_name`, `service`) invece del testo intero, consumando 10x meno RAM di Elasticsearch! |
| **Uptime Kuma** | `louislam/uptime-kuma:1` | `3001` | Monitoraggio attivo HTTP/TCP/Ping/DNS/Scadenza Certificati TLS con **Status Page** pubblica e notifiche su Telegram/Slack/Discord/Email. |
| **Dozzle** | `amir20/dozzle:latest` | `8080` | **Real-time Log Viewer ultra-leggero (~15 MB RAM)**: interfaccia web istantanea per filtrare e cercare `docker logs` di tutti i container live senza salvare nulla su disco! |

---

## 5. Famiglia 5: Sicurezza, Identità (IAM), Segreti, DNS & VPN

### 5.1 Docker Socket Proxy (`tecnativa/docker-socket-proxy`) — *MUST-HAVE Zero-Trust!*
* **Il Problema**: Servizi come **Traefik**, **Dozzle**, **Portainer** o **Homepage** chiedono di montare `/var/run/docker.sock`. Ma dare accesso diretto al socket Docker equivale a dare **`root` completo sull'intero server host**!
* **La Soluzione SysAdmin**: Monti `/var/run/docker.sock:ro` **esclusivamente** dentro il container `docker-socket-proxy` (su una rete `internal: true`), abilitando **solo** le API in sola lettura strettamente necessarie (es. `CONTAINERS=1`, `NETWORKS=1`, mentre `POST=0`, `EXEC=0`, `SECRETS=0` sono bloccati!). Traefik parla via TCP su `tcp://socket-proxy:2375` senza mai toccare il socket host!

### 5.2 HashiCorp Vault (`hashicorp/vault:1.18`, porta `8200`)
* **Ruolo**: Cassaforte crittografica centrale per segreti applicativi, generazione di **credenziali database dinamiche** con TTL di 1 ora (addio password fisse!) e **Internal PKI** per emettere certificati TLS brevi.
* **Nota Docker**: Richiede `cap_add: [IPC_LOCK]` per impedire al kernel di spostare la memoria di Vault sullo Swap su disco!

### 5.3 Keycloak (`quay.io/keycloak/keycloak:26.0`, porta `8080`)
* **Ruolo**: **Identity Provider (IdP)** open-source enterprise (Red Hat). Fornisce **Single Sign-On (SSO)**, MFA/WebAuthn, federazione LDAP/Active Directory e protocolli **OIDC / OAuth 2.0 / SAML 2.0** per tutti i tuoi microservizi interni (inclusi Grafana, MinIO, Portainer!).

### 5.4 DNS Interno (`coredns/coredns` o `pihole/pihole`, porta `53` UDP/TCP)
* **Ruolo**: Risoluzione DNS privata (**Split-Horizon DNS**, es. `*.internal.corp` $\rightarrow$ IP del tuo server Reverse Proxy) e blocco domini malevoli/tracker per la tua LAN o VPN.

### 5.5 WireGuard VPN (`ghcr.io/wg-easy/wg-easy` o `lscr.io/linuxserver/wireguard`, porta `51820/udp`)
* **Ruolo**: Crea una VPN crittografata moderna nel kernel Linux (velocissima, ~4.000 righe di codice!) per accedere alle tue dashboard SysAdmin (Grafana, Portainer, SSH, Database) **senza esporre mai nessuna porta amministrativa su Internet!**
* **Nota Docker**: Richiede `cap_add: [NET_ADMIN, SYS_MODULE]` e `sysctls: [net.ipv4.ip_forward=1]`.

---

## 6. Famiglia 6: DevOps, Container Registry, Backup & Testing

| Microservizio | Immagine | Porta | Uso Quotidiano da SysAdmin |
| :--- | :--- | :---: | :--- |
| **Private Docker Registry** | `registry:2` *(o **Harbor** per Enterprise)* | `5000` | Ospita le tue immagini Docker private aziendali sul tuo server (con autenticazione BasicAuth/TLS o scan CVE integrato in Harbor). |
| **Gitea / Forgejo** | `gitea/gitea:1.22` | `3000`, `2222` | Server Git self-hosted leggerissimo (~100 MB RAM) con **Container Registry OCI integrato** e CI/CD Runner compatibile con GitHub Actions! |
| **Portainer CE / Dockge** | `portainer/portainer-ce` / `louislam/dockge` | `9443` / `5001` | UI di controllo per ispezionare stack Compose, volumi, reti ed eseguire manutenzioni rapide. |
| **Backup Sidecar (`restic` / `postgres-backup-local`)** | `prodrigestivill/postgres-backup-local` | — | Container dedicato che esegue automaticamente `pg_dump` schedulati con rotazione giornaliera/settimanale/mensile (e push cifrato verso S3/MinIO!). |
| **Mailpit** | `axllent/mailpit:latest` | `1025` (SMTP), `8025` (UI) | Finto server SMTP per Dev/Staging: cattura tutte le email inviate dalle tue app e te le mostra in una webmail locale senza inviare mai email reali ai clienti per errore! |

---

## 🚀 Metti Subito in Pratica questi Microservizi!
1. 🧪 **[Lab 05 — Edge Stack Zero-Trust: Traefik v3 + Docker Socket Proxy + Dozzle](../labs/lab05-sysadmin-edge-stack-traefik-socketproxy/README.md)**
2. 🧪 **[Lab 06 — Observability Stack Completo: Prometheus + cAdvisor + Grafana](../labs/lab06-sysadmin-observability-prometheus-cadvisor-grafana/README.md)**
