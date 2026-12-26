# Dominio 5 — Identity and Access Management (13%)

Il Dominio 5 copre la gestione completa del ciclo di vita delle identità, l'autenticazione forte, i protocolli enterprise (Kerberos, RADIUS, TACACS+, SAML, OAuth 2.0, OIDC), i modelli di controllo degli accessi e la protezione degli account privilegiati.

---

## 5.1 Controllo degli Accessi Fisici e Logici & Autenticazione

- **IAAA**: Identification, Authentication, Authorization, Accountability.
- **MFA (Multi-Factor Authentication)**: combinazione di almeno 2 fattori distinti (*Something you know*, *Something you have*, *Something you are*). **FIDO2 / WebAuthn (Passkeys)** è lo standard phishing-resistant moderno.
- **Biometria**:
  - **FRR (Type I Error)**: falso rifiuto di un utente legittimo.
  - **FAR (Type II Error)**: falsa accettazione di un impostore (il più grave per la sicurezza!).
  - **CER / EER**: punto in cui $\text{FAR} = \text{FRR}$ (più basso = sistema più accurato).
  - *Privacy biometrica*: i tratti biometrici **non possono essere cambiati** se compromessi! Salvare sempre solo template matematici/hash salati, mai immagini grezze.

---

## 5.2 Protocolli di Autenticazione Enterprise e Federazione

### Kerberos v5 (Porta 88) — Flusso Completo
Basato su crittografia **simmetrica** e gestito dal **KDC (Key Distribution Center)** composto da **AS** (*Authentication Server*) e **TGS** (*Ticket Granting Server*):
1. Il client richiede autenticazione all'**AS** (usando l'hash della propria password per la pre-autenticazione).
2. L'AS verifica le credenziali e restituisce un **TGT (Ticket Granting Ticket)** cifrato con la chiave segreta del TGS (`krbtgt`) + una *session key*.
3. Quando il client vuole accedere a un server applicativo (es. File Server), invia il **TGT** + un *Authenticator* (con timestamp) al **TGS**.
4. Il TGS valida il TGT e rilascia un **Service Ticket (ST)** cifrato con la chiave del server applicativo.
5. Il client presenta il **Service Ticket** al server applicativo, che lo decifra con la propria chiave e concede l'accesso.

> **Rischi e Mitigazioni Kerberos**:
> - **Clock Skew > 5 min**: fallisce l'autenticazione (serve **NTP**).
> - **KDC = Single Point of Failure**: richiede ridondanza (Domain Controller multipli).
> - **Golden Ticket**: se l'attaccante ruba l'hash dell'account `krbtgt`, può forgiare TGT per qualsiasi utente/privilegio (mitigazione: rotazione doppia della password `krbtgt` e Tiering AD).

### RADIUS vs TACACS+ vs Diameter
- **RADIUS (UDP 1812/1813)**: combina Authentication & Authorization, cifra **solo la password** (a meno di RadSec/TLS); ideale per Wi-Fi 802.1X e VPN.
- **TACACS+ (TCP 49)**: separa nettamente A, A e A, cifra l'**intero pacchetto**; ideale per autorizzazione per singolo comando su router/switch.
- **Diameter (TCP/SCTP 3868)**: successore di RADIUS con TLS/IPsec nativo (telecomunicazioni).

### Federazione e Single Sign-On (SSO)

| Standard | Formato | Scopo Principale | Componenti / Token |
| :--- | :---: | :--- | :--- |
| **SAML 2.0** | **XML** | **SSO Enterprise Web** (autenticazione + attributi) | **IdP** (Identity Provider) $\rightarrow$ **SP** (Service Provider) tramite *SAML Assertion* firmata |
| **OAuth 2.0** | **JSON / REST** | **Autorizzazione Delegata** (accesso API senza password) | Resource Owner, Client, Authorization Server, Resource Server; rilascia **Access Token** |
| **OpenID Connect (OIDC)** | **JSON / JWT** | **Autenticazione moderna** costruita sopra OAuth 2.0 | Rilascia **ID Token (JWT)** firmato + Access Token; ideale per App Mobile/SPA/Cloud |

> **Trappola d'esame CISSP**: **OAuth 2.0 NON è un protocollo di autenticazione**, ma di **autorizzazione**! Per autenticare un utente su OAuth 2.0 serve **OpenID Connect (OIDC)**.

---

## 5.3 Modelli di Controllo degli Accessi

- **DAC (Discretionary Access Control)**: il proprietario dell'oggetto assegna i permessi (NTFS/POSIX). Flessibile ma vulnerabile a trojan e condivisioni improprie.
- **MAC (Mandatory Access Control)**: il sistema applica rigidamente *Security Labels* (oggetti) e *Clearances* (soggetti); l'utente non può aggirarlo (es. SELinux, modelli Bell-LaPadula/Biba).
- **RBAC (Role-Based Access Control)**: permessi legati ai ruoli organizzativi; riduce il carico amministrativo in grandi aziende con turnover.
- **ABAC (Attribute-Based Access Control)**: policy dinamiche valutate su attributi di soggetto, risorsa, azione e ambiente (es. XACML, Zero Trust).
- **Rule-Based Access Control (RuBAC)**: regole deterministiche (ACL di rete, restrizioni orarie).
- **Risk-Based / Adaptive Access Control**: richiede MFA aggiuntiva (*step-up authentication*) o blocca l'accesso se rileva un rischio elevato (es. IP anomalo, *impossible travel*).

---

## 5.4 Identity Governance (IGA), Lifecycle e PAM

- **Identity Proofing / Registration**: verifica rigorosa dell'identità prima del rilascio delle credenziali.
- **Provisioning / Deprovisioning**: automatizzato via **SCIM** integrato con HR per eliminare *orphaned accounts* e **Privilege Creep**.
- **Access Reviews / Recertification**: revisione periodica (trimestrale/semestrale) dei permessi da parte dei **Data Owner** (non dell'IT!).
- **PAM (Privileged Access Management)**:
  - **Just-in-Time (JIT)** e **Just-Enough-Access (JEA)**: zero privilegi permanenti (*Zero Standing Privileges*).
  - **Password Vaulting**, rotazione automatica e **Session Recording** per audit e non-ripudio.
  - Gestione sicura di **Non-Human Identities** (Service Accounts, API Keys, Workload Identities / OIDC Federation).
