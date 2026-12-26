# Capitolo 02 — Networking, VPC, Connettività Ibrida e Edge

> **Domini coperti**: Dominio 1 (*Secure Architectures*), Dominio 2 (*Resilient Architectures*), Dominio 3 (*High-Performing Architectures*).

---

## 1. Architettura VPC: Subnet, Route Table, IGW e NAT

Una **Amazon VPC** è una rete virtuale isolata a livello di **Region** (CIDR consentito: da `/16` a `/28`). Le **Subnet** sono invece vincolate a una singola **Availability Zone (AZ)**.

> **Regola degli IP riservati**: In ogni subnet AWS riserva **5 indirizzi IP** (es. in `10.0.1.0/24` sono riservati `.0` rete, `.1` VPC router, `.2` DNS server, `.3` uso futuro, `.255` broadcast). Una `/24` ha quindi **251 IP utilizzabili**.

### Architettura Multi-AZ Pubblica/Privata Standard

```mermaid
graph TB
    Internet((Internet)) --- IGW[Internet Gateway]
    subgraph VPC [VPC 10.0.0.0/16]
        subgraph AZ1 [Availability Zone A]
            Pub1[Public Subnet A\n10.0.1.0/24\nALB + NAT GW A]
            Priv1[Private Subnet A\n10.0.11.0/24\nEC2 App + RDS Primary]
        end
        subgraph AZ2 [Availability Zone B]
            Pub2[Public Subnet B\n10.0.2.0/24\nALB + NAT GW B]
            Priv2[Private Subnet B\n10.0.12.0/24\nEC2 App + RDS Standby]
        end
    end
    IGW --- Pub1
    IGW --- Pub2
    Priv1 -->|0.0.0.0/0| Pub1
    Priv2 -->|0.0.0.0/0| Pub2
```

### Componenti Chiave di Routing
- **Internet Gateway (IGW)**: Altamente disponibile e gestito a livello di VPC. Una subnet è *pubblica* se la sua Route Table ha una rotta `0.0.0.0/0 -> igw-xxxx` (e le istanze hanno IP pubblico/Elastic IP).
- **NAT Gateway**: Servizio gestito situato in una **Public Subnet** con un Elastic IP. Permette alle istanze nelle **Private Subnet** di avviare connessioni *outbound* verso Internet (es. patch OS) bloccando connessioni *inbound* non richieste.
  - **Resilienza**: Un NAT Gateway vive in una **singola AZ**. Per Alta Disponibilità (HA) senza Single Point of Failure e senza costi di traffico cross-AZ, distribuire **un NAT Gateway per AZ** e configurare la Route Table di ciascuna Private Subnet affinché punti al NAT Gateway della propria AZ.
- **Egress-Only Internet Gateway**: Equivalente del NAT Gateway per traffico **IPv6** in uscita (IPv6 è globalmente univoco, non richiede NAT ma solo blocco inbound).

---

## 2. Sicurezza di Rete: Security Groups vs Network ACL (NACL)

| Caratteristica | Security Group (SG) | Network ACL (NACL) |
| :--- | :--- | :--- |
| **Livello di applicazione** | Interfaccia di rete (**ENI** / Istanza) | **Subnet** (tutto il traffico in entrata/uscita dalla subnet) |
| **Stato** | **Stateful** (il traffico di ritorno è automaticamente consentito) | **Stateless** (devi aprire esplicitamente anche le **porte effimere** 1024–65535 per il ritorno!) |
| **Regole supportate** | Solo **ALLOW** (impossibile fare Deny di un singolo IP) | Sia **ALLOW** che **DENY** |
| **Valutazione regole** | Tutte le regole vengono valutate insieme | In ordine numerico crescente (la prima regola che matcha vince; regola finale `*` Deny) |
| **Riferimento ad altri SG** | **Sì** (best practice: l'SG del DB accetta traffico solo dall'SG dell'App) | No (solo CIDR IP) |

> **Trappola d'esame**: Se lo scenario richiede di **bloccare un singolo indirizzo IP malevolo** a livello VPC, usa una **NACL** con regola `DENY` (numerazione bassa, es. 50) oppure **AWS WAF** (se traffico HTTP/HTTPS verso ALB/CloudFront). Un Security Group *non* può fare Deny!

---

## 3. VPC Endpoints e AWS PrivateLink

Consentono alle risorse nelle subnet private di comunicare con servizi AWS o servizi di terze parti **senza attraversare Internet e senza passare dal NAT Gateway** (riducendo i costi di Data Processing del NAT GW e migliorando la sicurezza).

| Tipo di Endpoint | Servizi Supportati | Meccanismo | Costo |
| :--- | :--- | :--- | :--- |
| **Gateway Endpoint** | **Solo Amazon S3 e DynamoDB** | Voce automatica nella Route Table (`pl-xxxx -> vpce-xxxx`) | **Gratuito** |
| **Interface Endpoint (PrivateLink)** | Quasi tutti gli altri servizi AWS (SQS, SNS, KMS, STS, SSM, ECR, S3 avanzato) + servizi custom | Crea una **ENI con IP privato** nella subnet + Private DNS | Tariffa oraria per AZ + GB elaborati |

- **AWS PrivateLink**: Espone un servizio ospitato nella tua VPC (dietro un **Network Load Balancer**) verso migliaia di VPC di altri account/clienti **senza richiedere VPC Peering**, evitando problemi di CIDR sovrapposti e limitando il traffico unidirezionalmente al singolo servizio.

---

## 4. Connettività Multi-VPC e Ibrida (On-Premises)

### VPC Peering vs AWS Transit Gateway (TGW)
- **VPC Peering**: Connessione 1-a-1 diretta tra due VPC (anche cross-region e cross-account). **Non è transitivo** (se A è in peering con B e B con C, A *non* comunica con C). I CIDR non possono sovrapporsi. Costo: solo data transfer.
- **AWS Transit Gateway (TGW)**: Hub di routing centrale *hub-and-spoke* altamente scalabile. Connette migliaia di VPC, Site-to-Site VPN e Direct Connect. **Supporta routing transitivo**, Route Tables separate per segmentazione e multicast. Consigliato appena hai > 3–5 VPC o connettività ibrida complessa.

### Connettività On-Premises: Site-to-Site VPN vs AWS Direct Connect (DX)

| Criterio | AWS Site-to-Site VPN | AWS Direct Connect (DX) |
| :--- | :--- | :--- |
| **Trasporto** | Internet pubblico (tunnel IPsec cifrato) | Connessione fisica privata dedicata (1/10/100 Gbps) |
| **Tempo di attivazione** | Minuti | Settimane / Mesi |
| **Crittografia nativa** | **Sì** (IPsec in transito) | **No** (traffico privato ma non cifrato; aggiungi VPN over DX o MACsec per cifratura) |
| **Latenza e Banda** | Variabile (dipende da Internet, max ~1.25 Gbps per tunnel) | Bassa e prevedibile, alta banda |
| **Costi Data Transfer Out** | Tariffe Internet standard | Ridotte |

- **AWS VPN CloudHub**: Collega più sedi aziendali remote tra loro usando una singola Virtual Private Gateway (VGW) e BGP (soluzione economica hub-and-spoke prima di TGW).
- **Direct Connect Gateway**: Permette a una singola connessione Direct Connect di raggiungere VPC in **Region AWS diverse** (stesso account o altri account).
- **Backup rapido per DX**: Usa sempre una **Site-to-Site VPN** come backup immediato/economico di una linea Direct Connect (o due linee DX su due DX Location distinte per massima resilienza mission-critical).

---

## 5. Amazon Route 53, CloudFront e Global Accelerator

### Route 53 Routing Policies

| Policy | Funzionamento | Caso d'Uso Tipico |
| :--- | :--- | :--- |
| **Simple** | Un singolo valore (o lista casuale) senza health check | Sito web semplice |
| **Weighted** | Distribuisce traffico per percentuale (es. 90% / 10%) | Canary deployment, A/B testing, migrazioni graduali |
| **Latency** | Instrada alla Region AWS con **minor latenza** per l'utente | Applicazioni globali ad alte prestazioni |
| **Failover** | Active-Passive con Health Check (Primary -> Secondary) | Disaster Recovery automatico |
| **Geolocation** | Instrada in base alla **nazione/continente** dell'utente | Compliance legale (GDPR), localizzazione contenuti/lingua |
| **Geoproximity** | Basata su distanza geografica + fattore **Bias** (richiede Traffic Flow) | Spostare traffico progressivamente tra regioni |
| **Multivalue Answer** | Restituisce fino a **8 record sani** (con health check) | Bilanciamento DNS semplice lato client |

> **Alias vs CNAME**: Usa **sempre un record Alias** per puntare a risorse AWS (ALB, CloudFront, S3 Website, API Gateway): è **gratuito** per query verso risorse AWS e funziona sul **Zone Apex** (`esempio.com`), dove il CNAME non è permesso dallo standard DNS.

### Amazon CloudFront vs AWS Global Accelerator

| Aspetto | Amazon CloudFront | AWS Global Accelerator |
| :--- | :--- | :--- |
| **Protocollo** | HTTP / HTTPS (Layer 7) | **TCP / UDP** (Layer 4) |
| **Caching ai margini (Edge)** | **Sì** (contenuti statici e dinamici accelerati) | **No** (instrada traffico sulla backbone AWS) |
| **Indirizzi IP** | Dinamici (FQDN `d111.cloudfront.net`) | **2 IP Anycast statici globali** (ideale per whitelisting firewall!) |
| **Failover** | Basato su Origin Groups / TTL DNS | **Istantaneo (< 1 min)** senza dipendere dal caching DNS client |
| **Casi d'uso** | Siti web, API REST, streaming video, protezione S3 via **OAC** (Origin Access Control) | Gaming online (UDP), VoIP, IoT, applicazioni finanziarie con IP statici |

- **S3 + CloudFront Security**: Per impedire agli utenti di accedere direttamente a S3 bypassando CloudFront, configura **Origin Access Control (OAC)** (successore moderno di OAI) e aggiorna la S3 Bucket Policy per consentire l'accesso solo al service principal `cloudfront.amazonaws.com` con condizione `AWS:SourceArn`.

---

## 6. Trappole d'Esame Frequenti (Networking)

1. **NAT Gateway costoso per S3**: Se istanze in subnet private scaricano/caricano terabyte su S3 tramite NAT Gateway, il costo esplode. Soluzione: aggiungere un **S3 Gateway Endpoint** (gratuito!).
2. **Traffico cifrato su Direct Connect**: Direct Connect è privato ma *non* cifrato di default. Se lo scenario chiede "connessione dedicata a bassa latenza **cifrata in transito**", la risposta è **Site-to-Site VPN over Direct Connect** (usando Public VIF) o **MACsec** (su link 10G/100G dedicati).
3. **VPC Flow Logs**: Catturano i metadati del traffico IP (ALLOW/REJECT) a livello VPC, Subnet o ENI (inviati a CloudWatch Logs o S3), **non** il payload dei pacchetti (per il payload serve **VPC Traffic Mirroring**).
4. **Geolocation vs Latency**: Se lo scenario parla di *licenze, restrizioni legali o lingua locale* → **Geolocation**. Se parla di *migliori prestazioni / minor tempo di risposta* → **Latency**.

---

## 7. Approfondimento Tecnico: Direct Connect VIFs, Hybrid DNS e Comandi CLI

### 7.1 Direct Connect Virtual Interfaces (VIF) — Quale Scegliere
| Tipo VIF | Destinazione | Quando Sceglierlo |
| :--- | :--- | :--- |
| **Private VIF** | Virtual Private Gateway (VGW) o Direct Connect Gateway | Accesso privato a **risorse VPC** (EC2, RDS, Private ALB) |
| **Public VIF** | Servizi pubblici AWS (S3, DynamoDB, SQS, VPN endpoint) | Accesso ad alta banda a endpoint pubblici AWS oppure per instaurare **Site-to-Site VPN over Direct Connect** (IPsec cifrato) |
| **Transit VIF** | **Direct Connect Gateway -> AWS Transit Gateway** | Connettere 1 linea DX a **decine/centinaia di VPC** in più Region/Account tramite TGW |

### 7.2 Hybrid DNS con Amazon Route 53 Resolver
- **Inbound Endpoint** (ENI in VPC): permette ai server DNS **on-premises** di risolvere i record delle **Route 53 Private Hosted Zones** in AWS (forwarding on-prem -> Inbound Endpoint).
- **Outbound Endpoint** + **Resolver Rules**: permette alle istanze EC2 in VPC di risolvere domini aziendali interni (es. `corp.local`) inoltrando le query al DNS **on-premises** via VPN/Direct Connect. Le Resolver Rules possono essere condivise tra account tramite **AWS RAM**.

### 7.3 Comandi AWS CLI v2 Essenziali (VPC, NACL, Endpoints, Reachability Analyzer)
```bash
# 1. Crea VPC Gateway Endpoint gratuito per S3 associato alle Route Table private
aws ec2 create-vpc-endpoint \
  --vpc-id vpc-0123456789abcdef0 \
  --vpc-endpoint-type Gateway \
  --service-name com.amazonaws.eu-west-1.s3 \
  --route-table-ids rtb-0aaa111 rtb-0bbb222

# 2. Blocca un singolo IP malevolo su una NACL (Rule #50 < Rule #100 Allow)
aws ec2 create-network-acl-entry \
  --network-acl-id acl-0123456789abcdef0 \
  --ingress \
  --rule-number 50 \
  --protocol -1 \
  --cidr-block 198.51.100.42/32 \
  --rule-action deny

# 3. Crea un'analisi con VPC Reachability Analyzer (diagnosi statica di SG, NACL, Route Table, TGW)
aws ec2 create-network-insights-path \
  --source eni-01111111111111111 \
  --destination eni-02222222222222222 \
  --protocol tcp --destination-port 5432

aws ec2 start-network-insights-analysis --network-insights-path-id nip-0abcdef1234567890

# 4. Abilita VPC Flow Logs verso S3 in formato Apache Parquet (riduce costi Athena)
aws ec2 create-flow-logs \
  --resource-type VPC \
  --resource-ids vpc-0123456789abcdef0 \
  --traffic-type ALL \
  --log-destination-type s3 \
  --log-destination arn:aws:s3:::corp-vpc-flow-logs \
  --destination-options FileFormat=parquet,HiveCompatiblePartitions=true,PerHourPartition=true
```
