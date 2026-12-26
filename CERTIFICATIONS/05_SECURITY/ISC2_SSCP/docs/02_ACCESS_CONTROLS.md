# Dominio 2 — Access Controls (15%)

Il Dominio 2 approfondisce l'implementazione operativa dei meccanismi di identificazione, autenticazione, autorizzazione, federazione, modelli di controllo degli accessi e gestione del ciclo di vita delle identità.

---

## 2.1 Concetti di Controllo degli Accessi (IAAA)

1. **Identification**: dichiarare un'identità univoca (username, badge ID, email).
2. **Authentication**: dimostrare di essere chi si dichiara tramite uno o più fattori.
3. **Authorization**: verificare quali azioni/risorse sono permesse a quella identità autenticata.
4. **Accountability (Accounting)**: registrare in modo integro e non ripudiabile tutte le azioni eseguite.

### Fattori di Autenticazione e MFA
Per avere vera **MFA (Multi-Factor Authentication)** servono almeno **due categorie distinte**:
- **Type 1 — Something you know**: password, passphrase, PIN.
- **Type 2 — Something you have**: smart card, token hardware **FIDO2 / WebAuthn** (resistente al phishing!), app TOTP, certificato client.
- **Type 3 — Something you are**: biometria (impronta digitale, scansione iride, riconoscimento facciale, geometria della mano).

### Metriche Biometriche (Fondamentali per l'Esame!)
- **FAR (False Acceptance Rate — Tipo II)**: percentuale di utenti **non autorizzati** erroneamente accettati. (Il più grave per la sicurezza!).
- **FRR (False Rejection Rate — Tipo I)**: percentuale di utenti **autorizzati** erroneamente respinti. (Impatta l'usabilità).
- **CER / EER (Crossover Error Rate / Equal Error Rate)**: punto in cui $\text{FAR} = \text{FRR}$. **Più basso è il CER, più accurato è il sistema biometrico.**

---

## 2.2 Architetture di Fiducia e Protocolli di Autenticazione

### Kerberos v5 (Porta TCP/UDP 88)
Protocollo di autenticazione basato su crittografia **simmetrica** e ticket con scadenza (default in Active Directory):
1. Il client si autentica all'**AS (Authentication Server)** nel **KDC (Key Distribution Center)** e riceve un **TGT (Ticket Granting Ticket)**.
2. Il client presenta il TGT al **TGS (Ticket Granting Server)** per ottenere un **Service Ticket** per la risorsa desiderata.
3. Il client presenta il Service Ticket al server applicativo.
- *Requisito critico*: sincronizzazione oraria rigorosa via **NTP** (massimo 5 minuti di scarto) per prevenire **Replay Attacks**.

### RADIUS vs TACACS+ vs Diameter
| Protocollo | Trasporto / Porta | Cifratura | Uso Tipico |
| :--- | :---: | :--- | :--- |
| **RADIUS** | UDP 1812 (Auth) / 1813 (Acct) | Cifra **solo la password** (a meno di RadSec/TLS) | Accesso rete Wi-Fi (802.1X), VPN, ISP |
| **TACACS+** | TCP 49 | Cifra **l'intero payload**; separa A, A e A | Amministrazione granulare di router/switch/firewall |
| **Diameter** | TCP / SCTP 3868 | Supporta nativamente TLS / IPsec | Reti telecomunicazioni (4G/5G) ed evoluzione di RADIUS |

### Federazione e Single Sign-On (SSO)
- **SAML 2.0**: standard basato su **XML** per SSO web enterprise tra **Identity Provider (IdP)** e **Service Provider (SP)**.
- **OAuth 2.0**: framework di **autorizzazione delegata** (REST/JSON) basato su **Access Token**; consente accesso a risorse senza condividere credenziali.
- **OpenID Connect (OIDC)**: strato di **autenticazione** sopra OAuth 2.0 che rilascia un **ID Token** in formato **JWT** (*JSON Web Token*).
- **LDAP / LDAPS**: protocollo per interrogare servizi di directory (porta 389 in chiaro; usare sempre **LDAPS 636** o StartTLS).

---

## 2.3 Modelli di Controllo degli Accessi

| Modello | Chi decide i permessi? | Caratteristiche e Casi d'Uso |
| :--- | :--- | :--- |
| **DAC (Discretionary)** | Il **proprietario** dell'oggetto | Flessibile (es. permessi NTFS, `chmod`/`chown` Linux). Rischio di propagazione involontaria dei permessi |
| **MAC (Mandatory)** | Il **sistema** tramite etichette (*security labels*) e *clearances* | Rigidissimo, l'utente non può modificare i permessi. Ambiti governativi/militari, **SELinux** |
| **RBAC (Role-Based)** | L'amministratore tramite **ruoli aziendali** | Scalabile, ideale per aziende con elevato turnover (es. ruolo "Helpdesk", "DBA") |
| **ABAC (Attribute-Based)** | Policy dinamiche basate su **attributi** | Granulare e contestuale (ruolo + reparto + geolocalizzazione + stato EDR + orario). Ideale per Zero Trust |
| **RuBAC (Rule-Based)** | Regole fisse definite dall'amministratore | Liste di controllo (ACL firewall/router, restrizioni orarie di accesso) |

---

## 2.4 Gestione del Ciclo di Vita delle Identità (Identity Lifecycle)

```
[1. Provisioning] ---> [2. Maintenance & Access Review] ---> [3. Deprovisioning]
 (Onboarding HR         (Cambio ruolo: rimuovere vecchi      (Offboarding immediato:
  Least Privilege)       privilegi contro Privilege Creep)    disabilita -> revoca -> archivia)
```

- **Privilege Creep (Accumulo di Privilegi)**: avviene quando un dipendente cambia reparto accumulando nuovi permessi senza che vengano rimossi quelli precedenti. *Mitigazione*: **Access Recertification / Review** periodica approvata dai Data Owner.
- **Account Provisioning & Deprovisioning**: automatizzare tramite integrazione **HR-driven IAM** (SCIM) per evitare *orphaned accounts* (account orfani di ex-dipendenti).
- **Privileged Access Management (PAM)**:
  - Separazione tra account standard e account amministrativi dedicati.
  - **Just-in-Time (JIT)** e **Just-Enough-Access (JEA)**.
  - **Password Vaulting** (check-out/check-in automatico con rotazione immediata post-uso) e **Session Recording**.
  - Disabilitazione o monitoraggio stretto di account di servizio (*Service Accounts*) e rimozione delle credenziali di default.

---

## 2.5 Comandi Operativi e Trappole d'Esame (Dominio 2)

```bash
# Verifica ticket Kerberos e tipo di cifratura (AES256 vs RC4)
kinit -V utente@CORP.LOCAL && klist -e

# Verifica sincronizzazione NTP (obbligatoria < 5 min per Kerberos e SAML)
chronyc tracking

# Verifica permessi ACL estesi (DAC) e contesto SELinux (MAC)
getfacl /srv/finance/bilancio.csv
ls -Z /srv/finance/bilancio.csv
```

> **Trappole d'Esame Dominio 2**:
> - **OAuth 2.0** gestisce l'**autorizzazione delegata** (Access Token), **NON** l'autenticazione utente (per quella serve **OIDC** con ID Token JWT).
> - **RADIUS** cifra solo la password su UDP 1812; **TACACS+** cifra l'intero payload su TCP 49 e separa AuthN/AuthZ/Acct per singolo comando CLI.
> - Abbassare il **FAR** (più sicurezza biometrica) fa aumentare il **FRR** (più falsi rifiuti). Per confronti e playbook vedi [99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
