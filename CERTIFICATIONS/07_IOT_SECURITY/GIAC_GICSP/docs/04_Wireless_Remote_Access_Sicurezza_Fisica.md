# Modulo 04 — Wireless Industriale, Remote Access & Sicurezza Fisica

Questo modulo tratta i protocolli wireless impiegati negli impianti (**ISA100.11a**, **WirelessHART**, **LoRaWAN**, **Wi-Fi industriale**), la progettazione di un **Remote Access sicuro** (Jump Host, MFA, Vendor Management) e i controlli di **Sicurezza Fisica** negli impianti critici.

---

## 1. Wireless Industriale (IWSN — Industrial Wireless Sensor Networks)

Il wireless è utilizzato in OT per monitoraggio remoto, sensori in aree difficili da cablare (serbatoi, aree rotanti) e manutenzione mobile. **Regola generale**: non usare wireless per **loop di controllo critici o sistemi SIS (Safety)**, poiché il mezzo radio è esposto a interferenze EMI e jamming.

### 1.1 Confronto Tecnologie Wireless Industriali

| Tecnologia | Standard Fisico / Banda | Topologia | Sicurezza Crittografica | Caso d'Uso Tipico |
| :--- | :--- | :--- | :--- | :--- |
| **WirelessHART** (IEC 62591) | IEEE 802.15.4 / 2.4 GHz (TDMA + Channel Hopping) | Mesh auto-riparante | **AES-128** obbligatoria (Join Key, Network Key, Session Key) | Monitoraggio processo (pressione, temperatura) in impianti con base HART esistente |
| **ISA100.11a** (IEC 62734) | IEEE 802.15.4 / 2.4 GHz (TDMA + Frequency Hopping) | Mesh / Star-Mesh (IPv6 / 6LoWPAN) | **AES-128** (chiavi simmetriche/asimmetriche, Security Manager dedicato) | Automazione multiprotocollo moderna con flessibilità applicativa |
| **LoRaWAN** | Chirp Spread Spectrum / Sub-GHz (868 MHz EU, 915 MHz US) | Star-of-Stars (lungo raggio: 2–15 km) | **AES-128** (due livelli: `NwkSKey` integrità rete, `AppSKey` cifratura payload E2E); preferire **OTAA** su ABP | Telemetria a bassissimo consumo su grandi distanze (smart metering, agricoltura, pipeline) |
| **Wi-Fi Industriale** (802.11ax/ac) | 2.4 / 5 / 6 GHz | Infrastruttura (AP) | **WPA3-Enterprise** (802.1X + EAP-TLS con certificati X.509) | Tablet operatori, AGV (veicoli autonomi), manutenzione locale |

### 1.2 Rischi Specifici Wireless in OT e Mitigazioni
- **RF Jamming (DoS fisico)**: impossibile da eliminare del tutto a livello software; mitigare con **Channel/Frequency Hopping** (nativo in WirelessHART/ISA100), monitoraggio dello spettro RF e design **fail-safe** del processo.
- **Rogue Access Point / Evil Twin**: rilevare con WIDS (Wireless IDS) passivo, disabilitare porte switch non usate (802.1X / Port Security) per impedire a personale o vendor di collegare AP personali non autorizzati.
- **LoRaWAN OTAA vs ABP**:
  - **OTAA (Over-The-Air Activation)** è fortemente preferito perché negozia chiavi di sessione dinamiche ad ogni join.
  - **ABP (Activation By Personalization)** usa chiavi statiche hardcodate nel dispositivo -> alto rischio in caso di estrazione fisica o replay.

> **Trappola d'esame**: Un ingegnere propone di collegare le valvole di blocco di emergenza del **SIS** tramite **WirelessHART** per ridurre i costi di cablaggio. Questa proposta va **rifiutata**: i sistemi di sicurezza (SIS) richiedono comunicazioni cablate deterministiche e immuni da interferenze RF o jamming.

---

## 2. Architettura di Remote Access Sicuro per OT

L'accesso remoto è storicamente uno dei principali vettori di compromissione negli impianti ICS (credenziali rubate, RDP diretto da Internet, modem/router cellulari non censiti, software di controllo remoto consumer come TeamViewer/AnyDesk non gestiti).

### 2.1 Architettura di Riferimento: Two-Stage Jump Host nella IDMZ

```text
[Utente / Vendor]
       |  1. VPN TLS/IPSec + MFA (Certificato + Token/TOTP)
       v
[Firewall Esterno (IT -> IDMZ)]
       |
       v
+-------------------------------------------------------------+
| IDMZ (Livello 3.5)                                          |
|  - PAM / Bastion / Jump Host (RDP/SSH Proxy + Recording)    |
|  - Autenticazione con credenziali dedicate OT + MFA         |
+-------------------------------------------------------------+
       |  2. Solo protocolli autorizzati, time-boxed
       v
[Firewall Interno (IDMZ -> OT)]  (Solo porte strettamente necessarie)
       |
       v
[Livello 3: EWS / SCADA Server]  (Nessuna connessione diretta a Liv. 1)
```

### 2.2 Requisiti Obbligatori del Remote Access OT
1. **Terminazione nella IDMZ (Livello 3.5)**: mai consentire VPN che atterrano direttamente su subnet di Livello 1, 2 o 3.
2. **MFA (Multi-Factor Authentication)**: obbligatoria sia sul gateway VPN esterno sia sul Jump Host/PAM, usando fattori indipendenti (es. smart card/certificato + OTP hardware).
3. **Accesso Just-In-Time (JIT) e Time-Boxed**: l'account remoto del vendor è **disabilitato di default**. Viene attivato solo a fronte di un ticket di manutenzione approvato, per una finestra temporale limitata (es. 2 ore), con supervisione dell'operatore di impianto (**"Over-the-shoulder" monitoring**).
4. **Session Recording & Audit**: registrazione video e log dei comandi (keystroke/SSH/RDP recording) sul bastion host per conformità e analisi forense.
5. **Disabilitare Split Tunneling**: sulla VPN verso la IDMZ, lo split tunneling deve essere disabilitato per evitare che il laptop del vendor faccia da ponte (pivot) tra Internet e la rete OT.
6. **Eliminazione di Backdoor Non Gestite**: bandire modem cellulari 4G/5G installati direttamente nei quadri elettrici dai vendor senza passare dalla IDMZ (**Dual-Homed / Shadow Cellular Gateways**).

### 2.3 Verifica Configurazione Sicura (Esempio SSH Bastion / Jump Host)
```bash
# Configurazione /etc/ssh/sshd_config su Jump Host IDMZ (Livello 3.5)
# Impedisce port forwarding arbitrario e tunneling non autorizzato
AllowTcpForwarding no
AllowAgentForwarding no
X11Forwarding no
PermitTunnel no
AuthenticationMethods publickey,keyboard-interactive
LogLevel VERBOSE
```

---

## 3. Gestione dei Fornitori Terzi (Vendor Management)

I vendor OEM e i system integrator sono essenziali per mantenere gli impianti, ma rappresentano un vettore di rischio elevato:
- **Laptop dei Vendor (Transient Cyber Assets — NERC CIP-010)**: un laptop che visita 20 stabilimenti diversi può trasportare malware.
  - **Controllo migliore**: fornire al vendor una **Engineering Workstation aziendale** già hardened, oppure richiedere scansione in una **Kiosk / Sanitization Station** prima dell'ingresso in area OT.
- **Media Rimovibili (USB)**: implementare **USB Kiosk di sanitizzazione** (scansione multi-engine offline + trasferimento su chiavette cifrate e autorizzate aziendali; blocco hardware/GPO di tutte le altre USB sulle macchine OT).
- **Clausole Contrattuali**: includere requisiti IEC 62443-2-4 nei contratti con gli integratori (notifica vulnerabilità, hardening di default, niente credenziali condivise o hardcodate).

---

## 4. Sicurezza Fisica negli Impianti Industriali

In OT, la sicurezza fisica è inseparabile dalla cybersecurity: chi ha accesso fisico a un quadro PLC può estrarre la scheda SD, commutare il selettore a chiave in `PROG`, collegare un tap Ethernet o inserire una chiavetta USB nell'HMI.

### Difesa Fisica a Strati (Defense-in-Depth Fisico)
1. **Perimetro Esterno**: recinzioni, cancelli controllati, illuminazione, telecamere CCTV (su VLAN dedicata, non sulla rete PLC!), sensori antintrusione.
2. **Accesso Edifici e Sale Controllo (PSP — Physical Security Perimeter)**: badge RFID/biometria, tornelli anti-tailgating, registro visitatori con scorta obbligatoria.
3. **Armadi di Controllo e Quadri Elettrici (Cabinets)**:
   - Chiusi a chiave (evitare chiavi universali di fabbrica uguali per tutti gli armadi!).
   - **Sensori di apertura sportello (Door Contact Switches)** collegati a un ingresso digitale monitorato dal sistema di sicurezza fisica/SCADA per generare un allarme in sala controllo.
4. **Livello Dispositivo / Porta**:
   - Blocchi fisici meccanici su porte Ethernet (RJ45) e USB inutilizzate.
   - Protezione fisica dei cavi seriali/fibra in canaline sigillate.
   - Controllo ambientale (UPS, ridondanza alimentazione, condizionamento, antincendio) per proteggere la **Availability**.

> **Trappola d'esame**: Un sito remoto (es. stazione di pompaggio isolata) non ha personale in loco 24/7. La combinazione corretta di controlli per proteggere i PLC sul posto include: **armadi chiusi con sensori di intrusione (tamper/door switch) allarmati verso il centro controllo**, disabilitazione delle porte switch non usate, chiave PLC in posizione `RUN` e tunnel VPN cifrato verso la IDMZ centrale.
