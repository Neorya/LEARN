# Modulo 04: Configurazione (`ConfigMap`/`Secret`), Storage CSI e `StatefulSets`

> **Obiettivo per il System Designer**: Gestire la configurazione esterna, i segreti e lo stato persistente in un cluster multi-nodo dove un Pod può morire sul Server A e rinascere 2 secondi dopo sul Server B senza perdere il proprio disco! In questo modulo esploriamo `ConfigMap` e `Secret`, il funzionamento di **CSI (Container Storage Interface)** con `StorageClass`, `PVC` e `PV`, e l'architettura completa di uno **`StatefulSet`**.

---

## 1. Disaccoppiare Configurazione e Segreti: `ConfigMap` vs `Secret`

Secondo il principio III della *12-Factor App*, l'immagine container è immutabile tra Staging e Produzione: ciò che cambia viene iniettato dal cluster tramite **`ConfigMap`** (dati non sensibili: URL, flag, file `.conf`) e **`Secret`** (credenziali, certificati TLS, chiavi API).

### Due Modi per Iniettare `ConfigMap` e `Secret` in un Pod (e il loro Trade-off!)

| Metodo di Iniezione | Come si dichiara nel Pod | Si aggiorna a caldo se modifichi la `ConfigMap`/`Secret`? | Sicurezza e Best Practice |
| :--- | :--- | :--- | :--- |
| **1. Variabili d'Ambiente (`env` / `envFrom`)** | `valueFrom: configMapKeyRef` o `secretKeyRef` | **NO!** Le variabili d'ambiente in Linux vengono fissate alla creazione del processo (`fork`/`exec`). Per vedere il nuovo valore devi riavviare i Pod (`kubectl rollout restart`). | Evita per i segreti critici (spesso finiscono stampate nei crash log delle applicazioni). |
| **2. Volume Mount (`volumes:`)** | Montato come file in una directory del container (i `Secret` sono montati sempre in RAM via **`tmpfs`**!) | **SÌ! Automaticamente!** Il `kubelet` aggiorna i file montati atomicamente tramite symlink (entro ~60s) senza riavviare il Pod! *(Nota: non si aggiorna se usi `subPath`)*. | **Scelta raccomandata per file `.yaml`/`.conf` e per tutti i Segreti e Certificati TLS!** |

> [!WARNING]
> **Un `Secret` in Kubernetes NON è cifrato per magia: Base64 $\neq$ Crittografia!**
> Nei manifest YAML di un `Secret`, i valori sono codificati in **Base64** (che chiunque può decodificare in 1 millisecondo con `echo "..." | base64 -d`).
> **Come si mettono in sicurezza i `Secret` in produzione?**
> 1. Abilitare **Encryption at Rest in `etcd`** collegata a un KMS cloud (AWS KMS / GCP KMS / HashiCorp Vault) così i dati su disco di `etcd` sono cifrati con AES-GCM.
> 2. Non salvare mai file `secret.yaml` in chiaro su Git! Usa **`External Secrets Operator` (ESO)** (che sincronizza i segreti da Vault / AWS Secrets Manager direttamente nel cluster) oppure **`SealedSecrets` / `SOPS`**.
> 3. Impostare `immutable: true` sulle `ConfigMap` e `Secret` versionate in produzione: riduce drasticamente il carico su `kube-apiserver` (il `kubelet` non deve mantenere un `Watch` aperto per modifiche).

---

## 2. Architettura dello Storage Persistente: CSI, `StorageClass`, `PVC` e `PV`

In Docker su singolo nodo basta un Named Volume locale (`/var/lib/docker/volumes/`).
Ma in Kubernetes, se il tuo Pod `postgres` gira sul **Worker Node 1** con un disco locale e il **Worker Node 1 prende fuoco**, lo Scheduler ricrea il Pod sul **Worker Node 2**: se i dati erano solo sul disco locale del Node 1, il database è vuoto!

Per risolvere questo problema, Kubernetes usa la **CSI (Container Storage Interface)** e separa la richiesta di storage dallo storage fisico tramite **3 oggetti**:

```mermaid
flowchart LR
    Dev["1. Sviluppatore\nCrea un PVC\n(PersistentVolumeClaim)\n'Chiedo 50Gi di SSD veloce\nin modalità ReadWriteOnce'"]
    
    SC["2. StorageClass (es. 'gp3-ssd')\nProvisioner CSI:\nebs.csi.aws.com / ceph / longhorn\nReclaimPolicy: Retain\nVolumeBindingMode: WaitForFirstConsumer"]
    
    PV["3. PersistentVolume (PV)\nDisco Cloud / SAN Reale da 50Gi\ncreato automaticamente via API\ne collegato (Bound 1:1) al PVC!"]
    
    Pod["4. Pod sul Worker Node\nIl kubelet attacca il disco di rete\nal Nodo e lo monta nel container!"]

    Dev -- "Specifica storageClassName" --> SC
    SC == "Dynamic Provisioning\n(Chiama API Storage/Cloud)" ==> PV
    PV <== "Bound 1:1" ==> Dev
    Pod -- "volumes.persistentVolumeClaim" --> Dev
```

### Dettagli Critici di System Design sullo Storage Kubernetes

1. **Le 3 `AccessModes` (Chi può montare il disco contemporaneamente?)**:
   * **`ReadWriteOnce` (`RWO`)**: Il volume può essere montato in lettura/scrittura da **un singolo Nodo** (Block Storage come AWS EBS, GCP Persistent Disk, Ceph RBD). **È la modalità obbligatoria per i Database (Postgres, MySQL, Kafka, Redis)**.
   * **`ReadWriteMany` (`RWX`)**: Il volume può essere montato contemporaneamente in lettura/scrittura da **più Nodi diversi** (File Storage di rete come NFS, AWS EFS, CephFS). Utile per cartelle di asset condivisi o CMS legacy, **mai per i file data di un RDBMS**!
   * **`ReadOnlyMany` (`ROX`)**: Montato in sola lettura da molti nodi.
2. **`volumeBindingMode: WaitForFirstConsumer` (Evita il disastro Multi-AZ!)**:
   Un disco Block Storage cloud (es. AWS EBS) vive in una specifica **Availability Zone** (es. `eu-west-1a`). Se la `StorageClass` crea il disco *subito* quando crei il `PVC` (`Immediate`) in `eu-west-1a`, ma poi lo Scheduler decide di piazzare il Pod su un nodo in `eu-west-1b` (perché lì c'è RAM libera), **il Pod rimane bloccato per sempre in `Pending` (`VolumeNodeAffinityConflict`)**!
   Con **`WaitForFirstConsumer`**, Kubernetes aspetta prima che lo Scheduler scelga il nodo per il Pod, e **solo allora** crea il disco fisico nella stessa identica Availability Zone del nodo scelto!
3. **`reclaimPolicy: Retain` vs `Delete`**:
   Di default molte `StorageClass` hanno `reclaimPolicy: Delete`: significa che se qualcuno cancella per errore il `PVC` (`kubectl delete pvc`), Kubernetes **distrugge anche il disco fisico sul cloud con tutti i dati**! Per i database di produzione usa sempre una `StorageClass` con **`reclaimPolicy: Retain`**.

---

## 3. `StatefulSet`: Come Eseguire Database e Sistemi Distribuiti Stateful

Perché non possiamo usare un normale `Deployment` con `replicas: 3` per eseguire un cluster PostgreSQL, Kafka o Redis?
Perché in un `Deployment`:
1. Tutte le 3 repliche condividono lo **stesso `PVC`** (e 3 istanze di Postgres che scrivono sullo stesso disco corrompono il database in 1 secondo!).
2. I Pod hanno nomi casuali (`postgres-6d4f8-x9q2a`) e partono tutti insieme in ordine casuale.

Lo **`StatefulSet`** è progettato specificamente per i carichi stateful e fornisce **3 garanzie architetturali**:

```mermaid
flowchart TB
    HS["Headless Service: postgres-hl (clusterIP: None)\nCrea record DNS dedicati per ogni singolo Pod!"]
    
    subgraph STS["StatefulSet: postgres (replicas: 3)"]
        direction LR
        P0["Pod: postgres-0\n(Primary / Writer)\nDNS: postgres-0.postgres-hl"]
        P1["Pod: postgres-1\n(Read Replica 1)\nDNS: postgres-1.postgres-hl"]
        P2["Pod: postgres-2\n(Read Replica 2)\nDNS: postgres-2.postgres-hl"]
    end

    PVC0[("PVC: data-postgres-0\n(Disco Dedicato 50Gi)")]
    PVC1[("PVC: data-postgres-1\n(Disco Dedicato 50Gi)")]
    PVC2[("PVC: data-postgres-2\n(Disco Dedicato 50Gi)")]

    HS -.-> P0 & P1 & P2
    P0 === PVC0
    P1 === PVC1
    P2 === PVC2
```

1. **Identità di Rete Stabile e Predicibile (`0, 1, ..., N-1`)**:
   I Pod si chiamano sempre `postgres-0`, `postgres-1`, `postgres-2`. Accoppiato a un **Headless Service (`clusterIP: None`)**, ogni Pod ottiene il proprio indirizzo DNS fisso:
   `postgres-0.postgres-hl.production.svc.cluster.local`.
2. **Storage Dedicato per Ogni Replica (`volumeClaimTemplates`)**:
   Invece di condividere un unico `PVC`, lo `StatefulSet` contiene uno stampo `volumeClaimTemplates` che genera automaticamente **un `PVC` separato e indipendente per ogni Pod** (`data-postgres-0`, `data-postgres-1`, `data-postgres-2`).
   Se il nodo su cui gira `postgres-1` muore, Kubernetes ricrea `postgres-1` su un altro nodo e **gli riattacca esattamente il suo disco `data-postgres-1`**!
3. **Avvio, Scaling e Aggiornamento Ordinato**:
   `postgres-1` non viene avviato finché `postgres-0` non è `Running` e `Ready`. Durante lo scale-down o il rolling update, procede in ordine inverso (`2` → `1` → `0`).
