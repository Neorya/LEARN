# Dominio 7 — Systems and Application Security (15%)

Il Dominio 7 copre l'hardening degli endpoint e dei server, la difesa dal malware, la sicurezza del cloud e della virtualizzazione, lo sviluppo sicuro del software (SDLC/DevSecOps) e la protezione di dispositivi mobili, IoT e sistemi OT/ICS.

---

## 7.1 Endpoint Security e Difesa dal Malware

### Hardening di Endpoint e Server
- Applicazione di **Security Baselines** (CIS Benchmarks, DISA STIG).
- Rimozione di software, servizi, porte e account non necessari (*Attack Surface Reduction*).
- **Full-Disk Encryption (FDE)** con **TPM** (BitLocker, LUKS, FileVault) e **Secure Boot (UEFI)** per impedire bootkit/rootkit pre-OS.
- **Application Allowlisting** (es. Windows AppLocker / WDAC): consente l'esecuzione solo di binari firmati o approvati.
- **Host-Based Firewall** e **HIDS / HIPS**.

### Difesa Anti-Malware Moderna
- **EPP (Endpoint Protection Platform)**: antivirus tradizionale basato su firme ed euristiche per prevenire infezioni note.
- **EDR (Endpoint Detection and Response)**: monitoraggio comportamentale continuo, rilevamento di **Fileless Malware / Living off the Land (LotL)**, telemetria dettagliata e risposta remota (isolamento immediato dell'host).
- **Sandboxing**: esecuzione di allegati o binari sospetti in un ambiente isolato per osservarne il comportamento prima della consegna all'utente.
- **Patch Management**: ciclo strutturato di inventario, valutazione gravità, test in staging, deploy scaglionato e verifica post-patch.

---

## 7.2 Sicurezza Cloud, Virtualizzazione e Container

- **Shared Responsibility Model**: in IaaS, PaaS e SaaS il cliente rimane sempre responsabile della sicurezza di **dati, identità (IAM), configurazione del tenant ed endpoint**.
- **Cloud Security Controls**:
  - **CSPM (Cloud Security Posture Management)**: rileva automaticamente misconfigurazioni cloud (bucket pubblici, security group `0.0.0.0/0`, IAM eccessivi).
  - **CASB (Cloud Access Security Broker)**: visibilità su Shadow IT, DLP e controllo accessi verso app SaaS.
  - **CWPP (Cloud Workload Protection Platform)**: protegge VM, container e funzioni serverless.
- **Virtualization Security**: proteggere la console di gestione dell'hypervisor (rete management isolata + MFA), prevenire **VM Escape** e **VM Sprawl** (proliferazione incontrollata di VM non patchate).
- **Container Security (Docker / Kubernetes)**:
  - Usare immagini base minimali e firmate, scansionare le immagini nella pipeline CI/CD contro CVE.
  - Non eseguire mai container come `root`; applicare **read-only root filesystem**, limitazioni risorse (`cgroups`), **seccomp/AppArmor** e **Kubernetes NetworkPolicies**.

---

## 7.3 Sicurezza delle Applicazioni e Secure SDLC

### Integrazione della Sicurezza nell'SDLC (DevSecOps — "Shift Left")
Inserire i controlli di sicurezza fin dalle prime fasi costa enormemente meno rispetto a correggere vulnerabilità in produzione:
1. **Requirements**: definire requisiti di sicurezza e privacy (Privacy by Design).
2. **Design**: eseguire **Threat Modeling** (es. **STRIDE**: Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege).
3. **Implementation**: *Secure Coding Guidelines*, peer code review, **SAST** (*Static Application Security Testing* — analizza il codice sorgente) e **SCA** (*Software Composition Analysis* — controlla librerie open-source e genera **SBOM**).
4. **Testing**: **DAST** (*Dynamic Application Security Testing* — testa l'app in esecuzione dall'esterno), **IAST** (strumentazione interna durante i test), **Fuzzing** (input casuali/malformati).
5. **Deployment & Maintenance**: separazione rigorosa degli ambienti (*Dev / Test / Staging / Prod* — mai usare dati reali di produzione in Dev!), WAF, gestione segreti (Vault) e monitoraggio continuo.

### Vulnerabilità Applicative Critiche (OWASP Top 10) e Rimedi
- **Broken Access Control (A01)**: applicare controlli di autorizzazione lato server per ogni richiesta (*deny by default*).
- **Cryptographic Failures (A02)**: TLS 1.3 in transito, AES-256-GCM at rest, Argon2id per password.
- **Injection (SQLi, Command Injection — A03)**: **Parameterized Queries / Prepared Statements** e rigorosa **Input Validation** (allow list).
- **XSS (Cross-Site Scripting)**: **Context-Aware Output Encoding**, **Content Security Policy (CSP)**, cookie `HttpOnly`.
- **CSRF**: Anti-CSRF token sincronizzato + cookie `SameSite=Strict/Lax`.
- **SSRF (Server-Side Request Forgery)**: validare e filtrare gli URL/IP verso cui il server può effettuare richieste in uscita (bloccare `169.254.169.254`).
- **Insecure Design & Misconfiguration**: disabilitare debug/stack trace in produzione, applicare security headers (`HSTS`, `X-Content-Type-Options`, `CSP`).

---

## 7.4 Sicurezza Mobile, IoT e OT/ICS/SCADA

- **Mobile Security (MDM / UEM)**: containerizzazione dei dati aziendali (*BYOD*), cifratura obbligatoria, blocco remoto e *selective wipe* (cancella solo i dati aziendali senza toccare le foto personali), rilevamento rooting/jailbreak, installazione app solo da store approvati.
- **IoT & Embedded Devices**: cambiare immediatamente credenziali di default, aggiornare firmware firmato, isolare i dispositivi in VLAN dedicata priva di accesso alla rete corporate.
- **OT / ICS / SCADA**: priorità assoluta a **Safety (sicurezza fisica delle persone)** e **Availability**. Utilizzare segmentazione rigorosa (**Purdue Model**), firewall industriali, monitoraggio passivo (evitare scansioni attive invasive che possono bloccare i PLC!) e air-gapping dove richiesto.

---

## 7.5 Hardening Container / Kubernetes e Trappole d'Esame (Dominio 7)

```yaml
# Esempio Kubernetes Pod Security Context (Least Privilege + Immutable Root FS)
securityContext:
  runAsNonRoot: true
  runAsUser: 10001
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
  capabilities:
    drop: ["ALL"]
```

> **Trappole d'Esame Dominio 7**:
> - **SAST vs SCA vs DAST**: SAST analizza il *tuo* codice sorgente, SCA analizza le *librerie di terze parti* (e produce l'SBOM), DAST testa l'app *in esecuzione* dall'esterno.
> - **SSRF su Cloud (AWS/GCP/Azure)**: mitigare bloccando richieste verso l'endpoint di metadata `169.254.169.254` e imponendo **IMDSv2** (token di sessione obbligatorio).
> - **OT/ICS**: mai usare scanner attivi invasivi su PLC live; usare monitoraggio passivo e segmentazione **Purdue Model (Livello 3.5 IDMZ)**. Vedi [99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
