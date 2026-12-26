# 🧪 Lab 06 (Tutorial Guidato): Stack Observability Completo — Prometheus + cAdvisor + Grafana

> **Modulo di riferimento**: [Modulo 10 — Observability Stack su Docker](../../docs/10_Catalogo_Microservizi_SysAdmin_Observability_IAM_Security_Ops.md).
> **Modalità**: *Learn by Doing* — Costruirai da zero lo stack di monitoraggio standard di ogni System Administrator per raccogliere in tempo reale le **metriche kernel (`cgroups`) di tutti i container** (`cAdvisor`), storicizzarle in **Prometheus** e visualizzarle in **Grafana**!

---

## 🛠️ Passo 1: Scrivi il file di configurazione `prometheus.yml`

Nella cartella corrente (`01_DOCKER/labs/lab06-sysadmin-observability-prometheus-cadvisor-grafana`), crea il file **`prometheus.yml`** che dice a Prometheus di fare lo *scrape* ogni 5 secondi di se stesso (`localhost:9090`) e del container **`cadvisor:8080`**:

<details>
<summary>💡 <b>Verifica il tuo <code>prometheus.yml</code></b></summary>

```yaml
global:
  scrape_interval: 5s

scrape_configs:
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: "cadvisor"
    static_configs:
      - targets: ["cadvisor:8080"]
```
</details>

---

## 🛠️ Passo 2: Scrivi il `compose.yaml` dello Stack Observability

Crea **`compose.yaml`** con 3 servizi collegati a una rete dedicata `monitoring_net`:
1. **`cadvisor`** (`gcr.io/cadvisor/cadvisor:v0.49.1`):
   * Monta in **Sola Lettura (`:ro`)** i path kernel necessari per leggere i cgroup dell'host:
     * `/:/rootfs:ro`, `/var/run:/var/run:ro`, `/sys:/sys:ro`, `/var/lib/docker/:/var/lib/docker:ro`.
2. **`prometheus`** (`prom/prometheus:v2.55.0`):
   * Monta `./prometheus.yml:/etc/prometheus/prometheus.yml:ro` e un Named Volume `prom_data:/prometheus`.
   * Pubblica `127.0.0.1:9090:9090` (solo su loopback!).
3. **`grafana`** (`grafana/grafana-oss:11.3.0`):
   * Named Volume `grafana_data:/var/lib/grafana`.
   * Pubblica `127.0.0.1:3000:3000`.
   * `environment`: `GF_SECURITY_ADMIN_USER=admin`, `GF_SECURITY_ADMIN_PASSWORD=admin`.

<details>
<summary>💡 <b>Verifica il tuo <code>compose.yaml</code></b></summary>

```yaml
name: lab06-observability

services:
  cadvisor:
    image: gcr.io/cadvisor/cadvisor:v0.49.1
    restart: unless-stopped
    volumes:
      - /:/rootfs:ro
      - /var/run:/var/run:ro
      - /sys:/sys:ro
      - /var/lib/docker/:/var/lib/docker:ro
    networks:
      - monitoring_net

  prometheus:
    image: prom/prometheus:v2.55.0
    restart: unless-stopped
    command:
      - "--config.file=/etc/prometheus/prometheus.yml"
      - "--storage.tsdb.retention.time=7d"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prom_data:/prometheus
    ports:
      - "127.0.0.1:9090:9090"
    networks:
      - monitoring_net
    depends_on:
      - cadvisor

  grafana:
    image: grafana/grafana-oss:11.3.0
    restart: unless-stopped
    environment:
      GF_SECURITY_ADMIN_USER: admin
      GF_SECURITY_ADMIN_PASSWORD: admin
    volumes:
      - grafana_data:/var/lib/grafana
    ports:
      - "127.0.0.1:3000:3000"
    networks:
      - monitoring_net
    depends_on:
      - prometheus

networks:
  monitoring_net:
    driver: bridge

volumes:
  prom_data:
  grafana_data:
```
</details>

---

## 🛠️ Passo 3: Avvia e Interroga le Metriche PromQL reali dei tuoi Container!

```bash
# 1. Avvia lo stack
docker compose up -d

# 2. Verifica che Prometheus stia facendo scrape di cAdvisor (Status: UP):
curl -s http://127.0.0.1:9090/api/v1/targets | grep -o '"health":"[^"]*"'
```
3. Apri **Prometheus** su `http://127.0.0.1:9090` ed esegui queste 2 query **PromQL** da Senior SysAdmin:
   * **Top memoria RAM usata dai container (in MB)**: `topk(5, container_memory_working_set_bytes{name!=""} / 1048576)`
   * **CPU Throttling (Cgroups!)**: `rate(container_cpu_cfs_throttled_periods_total{name!=""}[1m])`
4. Apri **Grafana** su `http://127.0.0.1:3000` (`admin`/`admin`) → *Connections → Data Sources → Prometheus* (`http://prometheus:9090`) → Importa la dashboard community ID **`14282`** (cAdvisor Docker Insights)!
5. Pulizia finale: `docker compose down -v`.
