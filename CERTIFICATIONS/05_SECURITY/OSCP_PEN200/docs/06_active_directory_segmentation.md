# 06 — Active Directory & Network Segmentation

## Obiettivi del Modulo
- Comprendere l'architettura di autenticazione di Active Directory (Kerberos, NTLM, LDAP) e i meccanismi di delega.
- Analizzare le principali relazioni di fiducia e i percorsi di esposizione delle identità in un dominio.
- Progettare controlli di segmentazione di rete e monitoraggio per limitare il movimento laterale.

## 1. Architettura di Active Directory e Flusso Kerberos

Active Directory centralizza identità, autorizzazioni e policy di sicurezza. Kerberos gestisce l'autenticazione basata su ticket crittografici emessi dal Key Distribution Center (KDC) sul Domain Controller:

```
[Client] --- (1) AS-REQ / Pre-Auth ---> [KDC / Domain Controller]
[Client] <-- (2) AS-REP (TGT) --------- [KDC / Domain Controller]
[Client] --- (3) TGS-REQ (TGT + SPN) -> [KDC / Domain Controller]
[Client] <-- (4) TGS-REP (Service Tkt)- [KDC / Domain Controller]
[Client] --- (5) AP-REQ (Service Tkt)-> [Application Server]
```

## 2. Concetti Chiave di Esposizione e Difesa in Active Directory

| Concetto / Area | Meccanismo Architetturale | Rischio Principale | Contromisura Difensiva |
| :--- | :--- | :--- | :--- |
| **Analisi dei Grafi di Permessi (es. BloodHound)** | Mappatura delle relazioni tra utenti, gruppi, ACL e sessioni attive | Percorsi indiretti di delega o appartenenze nidificate verso gruppi Tier-0 | Audit regolare delle ACL AD, modello amministrativo a livelli (Tiering) |
| **Service Principal Names (Kerberoasting)** | Ticket di servizio cifrati con l'hash dell'account associato allo SPN | Password deboli su account di servizio esposte ad attacchi offline | Migrare a gMSA, usare password lunghe (>25 caratteri) e cifratura AES-256 |
| **Pre-Autenticazione Kerberos (AS-REP)** | Disabilitazione dell'opzione `Do not require Kerberos preauthentication` | Emissione di materiale cifrato senza verifica preventiva dell'identità | Mantenere la pre-autenticazione Kerberos sempre abilitata su tutti gli account |
| **Gestione Credenziali (PtH / PtT)** | Riutilizzo di hash NTLM o ticket Kerberos presenti in memoria | Movimento laterale tra host con credenziali locali o di dominio condivise | Abilitare Credential Guard, LAPS per password locali uniche, ridurre NTLM |
| **Network Pivoting & Tunneling** | Inoltro del traffico tra segmenti isolati tramite host dual-homed (SSH, proxy SOCKS, TUN/TAP) | Aggiramento di controlli perimetrali se la segmentazione interna è assente | Firewall host-based, micro-segmentazione, ispezione egress e bastion dedicati |

## 3. Confronto delle Tecnologie di Tunneling e Connettività Interna

In scenari di amministrazione remota e verifica della segmentazione di rete, è utile distinguere il livello OSI su cui operano i diversi meccanismi:

| Meccanismo | Livello Operativo | Caratteristiche Principali | Controllo Difensivo |
| :--- | :--- | :--- | :--- |
| **SSH Port Forwarding / Dynamic** | Livello Applicativo / Trasporto (TCP) | Inoltro singolo o proxy SOCKS locale cifrato su SSH | Disabilitare `AllowTcpForwarding` in `sshd_config` dove non necessario |
| **Tunnel HTTP/WebSocket (es. Chisel)** | Livello Applicativo (HTTP/S) | Incapsula traffico TCP all'interno di connessioni HTTP/S | Proxy egress autenticato con ispezione TLS e allowlist di domini |
| **Interfacce Virtuali TUN (es. Ligolo-ng)** | Livello Rete (Layer 3) | Routing trasparente dei pacchetti tramite interfaccia di rete virtuale | Controllo rigoroso dei privilegi di rete sugli host e monitoraggio flussi anomali |

## 4. Modello di Hardening a Livelli (AD Tiering)

Per prevenire la compromissione dell'intera foresta a partire da una singola workstation, l'architettura difensiva separa rigorosamente gli asset:

- **Tier 0**: Domain Controller, PKI, sistemi di gestione identità. Accesso consentito solo da Privileged Access Workstations (PAW).
- **Tier 1**: Server applicativi, database e infrastruttura di virtualizzazione. Nessuna credenziale Tier 0 memorizzata.
- **Tier 2**: Workstation utente e dispositivi endpoint. Gestione delle password locali tramite **Windows LAPS**.

> **Trappola d'esame**: Nell'ambiente Active Directory (40 punti), focalizzarsi solo sulle credenziali trovate su un singolo host ignorando le relazioni di gruppo, le ACL su oggetti AD o la presenza di interfacce di rete secondarie (`ipconfig /all`, `route print`) rallenta la comprensione della topologia. Mappare sempre identità, trust e subnet prima di procedere.

## 5. Checklist Difensiva Active Directory
1. Inserire gli account amministrativi sensibili nel gruppo **Protected Users** per forzare Kerberos AES e impedire il caching delle credenziali.
2. Abilitare **SMB Signing** e **LDAP Signing / Channel Binding** su tutti i Domain Controller.
3. Implementare **Windows LAPS** per eliminare il riutilizzo della stessa password di amministratore locale tra le macchine.
4. Limitare la delega Kerberos (preferire Constrained Delegation con protocol transition disabilitata ove possibile; evitare Unconstrained Delegation).
