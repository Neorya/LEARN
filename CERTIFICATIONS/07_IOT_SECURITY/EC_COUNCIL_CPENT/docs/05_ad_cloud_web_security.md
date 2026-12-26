# 05 — Active Directory, Cloud & Web Architecture Security

## 1. Obiettivi del Dominio CPENT

Il quinto dominio CPENT copre la valutazione di infrastrutture enterprise moderne: **Active Directory (AD)** e **ADCS (Active Directory Certificate Services)**, servizi **Cloud** (AWS/Azure/GCP, endpoint di metadati IMDS), architetture applicative **Web** e sicurezza dei **Container** (Docker/Kubernetes).

---

## 2. Sicurezza di Active Directory: Kerberos Delegation e ADCS

### 2.1 Meccanismi di Delega Kerberos (Architettura e Rischi)

In Active Directory, la delega consente a un servizio di autenticarsi verso risorse di backend per conto di un utente. Una configurazione eccessivamente permissiva crea percorsi di escalation di privilegio.

| Tipo di Delega | Caratteristica Principale | Rischio Architetturale | Mitigazione Consigliata |
| :--- | :--- | :--- | :--- |
| **Unconstrained Delegation** | Il servizio riceve e memorizza in memoria il TGT completo dell'utente | Un servizio compromesso può riutilizzare i TGT di utenti privilegiati che vi si connettono | Disabilitare ovunque tranne sui Domain Controller; aggiungere gli admin al gruppo **Protected Users** |
| **Constrained Delegation (KCD)** | Limitata a specifici SPN di destinazione (`msDS-AllowedToDelegateTo`) | Rischio se combinata con transizione di protocollo (`TRUSTED_TO_AUTH_FOR_DELEGATION`) verso servizi critici | Limitare gli SPN allo stretto necessario e disabilitare la transizione di protocollo ove non richiesta |
| **Resource-Based Constrained Delegation (RBCD)** | Configurata sull'oggetto risorsa di destinazione (`msDS-AllowedToActOnBehalfOfOtherIdentity`) | Chi possiede permessi di scrittura (`GenericWrite`/`WriteDacl`) sull'oggetto computer può modificare la delega | Applicare principio del minimo privilegio sulle ACL AD e monitorare modifiche all'attributo RBCD |

### 2.2 Active Directory Certificate Services (ADCS)

ADCS gestisce il rilascio di certificati X.509 per autenticazione (PKINIT / Smart Card Logon) e cifratura. I punti critici di audit riguardano i **Certificate Templates**:
- **Permessi di Enrollment**: verificare che template utilizzabili per l'autenticazione client (EKU *Client Authentication*) non consentano contemporaneamente l'enrollment a gruppi troppo ampi (*Domain Users*) e la specifica arbitraria del **Subject Alternative Name (SAN)** da parte del richiedente (`CT_FLAG_ENROLLEE_SUPPLIES_SUBJECT`).
- **Approvazione Manageriale**: richiedere *CA Certificate Manager Approval* per i template sensibili.
- **Hardening**: abilitare **EPA (Extended Protection for Authentication)** sugli endpoint web di enrollment (CES/CEP/NDES) e applicare il binding forte dei certificati sui Domain Controller.

---

## 3. Sicurezza Web e Cloud: SSRF e Protezione IMDS

### 3.1 Server-Side Request Forgery (SSRF)
La vulnerabilità **SSRF** si verifica quando un'applicazione web accetta un URL o un host fornito dall'utente e genera richieste HTTP/TCP dal lato server senza validazione rigorosa.

```text
[Client] ---> [App Web Vulnerabile] ---> [Servizi Interni / IMDS 169.254.169.254]
                     |
              (Manca allowlist
               e controllo IP)
```

### 3.2 Protezione dell'Instance Metadata Service (IMDSv1 vs IMDSv2)
Negli ambienti Cloud (es. AWS EC2, Azure, GCP), le istanze accedono a configurazioni e credenziali temporanee IAM tramite l'indirizzo link-local `169.254.169.254`.
- **IMDSv1 (Legacy)**: risponde a semplici richieste `GET` senza token di sessione; è particolarmente esposto in presenza di vulnerabilità SSRF o reverse proxy mal configurati.
- **IMDSv2 (Raccomandato)**: richiede una sessione autenticata tramite richiesta `PUT` con header specifico (`X-aws-ec2-metadata-token-ttl-seconds`) che restituisce un token temporaneo, e imposta di default un limite di hop IP (`HttpPutResponseHopLimit=1`) che blocca l'inoltro tramite proxy/container.

### Mitigazioni Difensive per SSRF e Cloud
- Validare gli URL in ingresso tramite **allowlist** di domini e schemi (`https://` only).
- Risolvere il DNS e verificare che l'IP risultante non appartenga a range privati (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), loopback (`127.0.0.0/8`) o link-local (`169.254.0.0/16`).
- Imporre **IMDSv2 obbligatorio** (`HttpTokens=required`) su tutte le istanze cloud e applicare policy IAM basate sul principio del minimo privilegio.

---

## 4. Isolamento dei Container e Prevenzione del Container Escape

I container Linux si basano su **Namespaces** (isolamento di PID, rete, mount, utenti) e **Cgroups** (limiti di risorse), ma condividono il kernel con l'host sottostante.

### Configurazioni ad Alto Rischio da Verificare in Audit
1. **Container in modalità `--privileged`**: concede quasi tutte le Linux Capabilities e l'accesso diretto ai dispositivi dell'host (`/dev`), annullando di fatto l'isolamento.
2. **Mount del Docker Socket (`/var/run/docker.sock`)**: consente a un processo nel container di comunicare con il demone Docker dell'host con privilegi equivalenti a `root`.
3. **Capabilities Eccessive**: assegnazione di capabilities critiche come `CAP_SYS_ADMIN`, `CAP_SYS_PTRACE` o `CAP_DAC_OVERRIDE`.
4. **Esecuzione come UID 0 (`root`) senza User Namespace Remapping**: aumenta l'impatto di eventuali errori di configurazione dei volumi montati.

### Verifica Difensiva della Configurazione di un Container

```bash
# Verificare se un container gira in modalità privileged o con mount sensibili
docker inspect --format '{{.Name}} | Privileged={{.HostConfig.Privileged}} | CapAdd={{.HostConfig.CapAdd}} | Binds={{.HostConfig.Binds}}' <container_id>

# Esempio di avvio container con hardening di base (non-root, read-only, drop capabilities)
docker run --rm --read-only --cap-drop=ALL --security-opt=no-new-privileges:true --user 1000:1000 alpine:latest id
```

> **Trappola d'esame**: Un container configurato senza `--privileged` può comunque compromettere l'isolamento dell'host se monta il socket `/var/run/docker.sock` o se riceve capabilities sensibili come `CAP_SYS_ADMIN`. In ambito cloud, inoltre, migrare da IMDSv1 a **IMDSv2** riduce drasticamente il rischio SSRF, ma occorre verificare che il valore `HttpPutResponseHopLimit` sia impostato a `1` se non è necessario l'accesso ai metadati dall'interno dei container.

---

## 5. Checklist Rapida del Capitolo

- [ ] Distinguere Unconstrained Delegation, Constrained Delegation (KCD) e RBCD in Active Directory.
- [ ] Verificare i permessi di enrollment e i flag SAN sui template ADCS.
- [ ] Applicare allowlist DNS/IP contro SSRF e imporre IMDSv2 negli ambienti cloud.
- [ ] Applicare `--cap-drop=ALL`, `--read-only`, utente non-root e `no-new-privileges` sui container.
