# Lab 01 — Broker MQTT Edge con TLS, ACL Least-Privilege, LWT e Telemetria Sparkplug B

## Obiettivo
Configurare un broker MQTT **Eclipse Mosquitto** sicuro in `/tmp/gtc_lab01` con crittografia **TLS 1.2/1.3**, autenticazione e **ACL per-dispositivo** (*least privilege*), testare **QoS 1**, **Retained Messages**, **Last Will and Testament (LWT)** e simulare il ciclo di vita **Sparkplug B** (`NBIRTH` -> `NDATA` -> `NDEATH`).

## Domini Coperti
- **Dominio 3 (20%)**: MQTT QoS 0/1/2, LWT, Retained Messages, Sparkplug B namespace e ciclo di vita.
- **Dominio 4 (20%)**: Configurazione broker Mosquitto su Edge con persistenza.
- **Dominio 5 (20%)**: TLS in transito e isolamento topic tramite ACL.

## Prerequisiti
- Linux con `openssl`, `mosquitto`, `mosquitto_pub`, `mosquitto_sub`, `mosquitto_passwd` (su Debian/Ubuntu: `sudo apt install mosquitto mosquitto-clients openssl`).
- Nessun hardware esterno richiesto.

---

## Step 1 — Preparazione Ambiente e Generazione Certificati TLS

Crea la directory di lavoro e genera una CA locale e un certificato server per `localhost`:

```bash
mkdir -p /tmp/gtc_lab01/{certs,data}
cd /tmp/gtc_lab01/certs

# 1. Genera Root CA ECDSA P-256
openssl ecparam -name prime256v1 -genkey -noout -out ca.key
openssl req -x509 -new -nodes -key ca.key -sha256 -days 365 \
  -subj "/CN=GTC-Edge-CA" -out ca.crt

# 2. Genera chiave e CSR del broker con SAN localhost / 127.0.0.1
openssl ecparam -name prime256v1 -genkey -noout -out broker.key
openssl req -new -key broker.key -subj "/CN=localhost" -out broker.csr

cat << 'EOF' > san.ext
subjectAltName=DNS:localhost,IP:127.0.0.1
EOF

# 3. Firma il certificato broker
openssl x509 -req -in broker.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -out broker.crt -days 365 -sha256 -extfile san.ext

chmod 600 ca.key broker.key
```

**Output atteso**:
`Certificate request self-signature ok` e file `ca.crt`, `broker.crt`, `broker.key` presenti in `/tmp/gtc_lab01/certs`.

---

## Step 2 — Configurazione Utenti, ACL Least-Privilege e `mosquitto.conf`

Crea due identità: `edge_node01` (pubblica telemetria Sparkplug B) e `scada_host` (legge tutti i topic `spBv1.0/#`).

```bash
cd /tmp/gtc_lab01

# Crea file password
mosquitto_passwd -b -c passwd edge_node01 "EdgePass#2026"
mosquitto_passwd -b passwd scada_host "ScadaPass#2026"

# Crea file ACL: principio del minimo privilegio
cat << 'EOF' > acl
user edge_node01
topic write spBv1.0/milan_plant/NBIRTH/edge_node01
topic write spBv1.0/milan_plant/NDATA/edge_node01
topic write spBv1.0/milan_plant/NDEATH/edge_node01
topic read  spBv1.0/milan_plant/NCMD/edge_node01

user scada_host
topic readwrite spBv1.0/#
EOF

# Configurazione broker con TLS su porta 8883 e persistenza
cat << 'EOF' > mosquitto.conf
listener 8883 127.0.0.1
cafile /tmp/gtc_lab01/certs/ca.crt
certfile /tmp/gtc_lab01/certs/broker.crt
keyfile /tmp/gtc_lab01/certs/broker.key
tls_version tlsv1.2

allow_anonymous false
password_file /tmp/gtc_lab01/passwd
acl_file /tmp/gtc_lab01/acl

persistence true
persistence_location /tmp/gtc_lab01/data/
log_dest stderr
EOF
```

Avvia il broker in background:

```bash
mosquitto -c /tmp/gtc_lab01/mosquitto.conf &
BROKER_PID=$!
sleep 1
echo "Broker avviato con PID: $BROKER_PID"
```

**Output atteso**:
`mosquitto version ... starting` e `Opening ipv4 listen socket on port 8883.`

---

## Step 3 — Verifica Isolamento ACL e Pubblicazione Sparkplug B (`NBIRTH` + `NDATA`)

Apri un subscriber come `scada_host` in background per loggare tutti i messaggi ricevuti:

```bash
mosquitto_sub -h localhost -p 8883 --cafile /tmp/gtc_lab01/certs/ca.crt \
  -u scada_host -P "ScadaPass#2026" \
  -t "spBv1.0/milan_plant/#" -v > /tmp/gtc_lab01/scada_rx.log &
SUB_PID=$!
sleep 1

# 1. edge_node01 pubblica NBIRTH (retained=true, QoS=1)
mosquitto_pub -h localhost -p 8883 --cafile /tmp/gtc_lab01/certs/ca.crt \
  -u edge_node01 -P "EdgePass#2026" -i edge_node01 -q 1 -r \
  -t "spBv1.0/milan_plant/NBIRTH/edge_node01" \
  -m '{"bdSeq":1,"metrics":[{"name":"temp_c","alias":1,"value":22.4},{"name":"rpm","alias":2,"value":1450}]}'

# 2. edge_node01 pubblica NDATA (Report by Exception: solo la metrica variata)
mosquitto_pub -h localhost -p 8883 --cafile /tmp/gtc_lab01/certs/ca.crt \
  -u edge_node01 -P "EdgePass#2026" -i edge_node01 -q 1 \
  -t "spBv1.0/milan_plant/NDATA/edge_node01" \
  -m '{"seq":1,"metrics":[{"alias":1,"value":23.1}]}'

# 3. Test di sicurezza: edge_node01 prova a scrivere sul topic di un altro nodo (deve essere bloccato!)
mosquitto_pub -h localhost -p 8883 --cafile /tmp/gtc_lab01/certs/ca.crt \
  -u edge_node01 -P "EdgePass#2026" -i edge_node01 -q 1 \
  -t "spBv1.0/milan_plant/NDATA/edge_node02" \
  -m '{"spoof":true}'

sleep 1
cat /tmp/gtc_lab01/scada_rx.log
```

**Output atteso**:
Nel file `scada_rx.log` compaiono **solo** `NBIRTH/edge_node01` e `NDATA/edge_node01`. Il tentativo di spoofing su `edge_node02` viene silenziosamente scartato dal broker grazie all'ACL.

---

## Step 4 — Simulazione Crash Dispositivo e Attivazione Last Will (`NDEATH`)

Simuliamo un nodo connesso con **LWT** configurato sul topic `NDEATH` che perde bruscamente la connessione (`kill -9`, senza pacchetto `DISCONNECT`):

```bash
# Avvia un client edge_node01 con Keep-Alive 2s e LWT su NDEATH
mosquitto_sub -h localhost -p 8883 --cafile /tmp/gtc_lab01/certs/ca.crt \
  -u edge_node01 -P "EdgePass#2026" -i edge_node01_lwt -k 2 \
  --will-topic "spBv1.0/milan_plant/NDEATH/edge_node01" \
  --will-payload '{"bdSeq":1,"status":"OFFLINE_CRASH"}' \
  --will-qos 1 --will-retain \
  -t "spBv1.0/milan_plant/NCMD/edge_node01" &
NODE_PID=$!

sleep 1
# Simula caduta alimentazione improvvisa (SIGKILL: nessun DISCONNECT inviato)
kill -9 $NODE_PID

# Attendi > 1.5 * keepalive (circa 4-5 secondi) affinché il broker scatti il LWT
sleep 5
cat /tmp/gtc_lab01/scada_rx.log
```

**Output atteso**:
Compare automaticamente una nuova riga:
`spBv1.0/milan_plant/NDEATH/edge_node01 {"bdSeq":1,"status":"OFFLINE_CRASH"}`

---

## Step 5 — Verifica Finale e Pulizia

Verifica che un nuovo subscriber riceva immediatamente il messaggio **Retained** di `NDEATH` anche collegandosi dopo il crash, poi arresta i processi di test:

```bash
mosquitto_sub -h localhost -p 8883 --cafile /tmp/gtc_lab01/certs/ca.crt \
  -u scada_host -P "ScadaPass#2026" \
  -t "spBv1.0/milan_plant/NDEATH/edge_node01" -C 1 -v

# Pulizia processi e directory temporanea
kill $SUB_PID $BROKER_PID 2>/dev/null
rm -rf /tmp/gtc_lab01
```

### Checklist di Verifica
- [x] Connessione cifrata TLS su porta `8883` verificata contro CA privata.
- [x] ACL ha bloccato la pubblicazione non autorizzata su `edge_node02`.
- [x] `NDEATH` pubblicato automaticamente dal broker al crash improvviso del client e consegnato immediatamente ai nuovi subscriber grazie al flag `retain`.
