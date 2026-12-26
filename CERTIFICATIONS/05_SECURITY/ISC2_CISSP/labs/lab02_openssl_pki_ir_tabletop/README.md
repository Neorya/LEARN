# Lab 02 — Verifica Enterprise PKI/TLS 1.3 con OpenSSL + Ransomware IR Tabletop & BCP/DRP

**Obiettivo del Laboratorio**:
1. **Parte Tecnica (Dominio 3 & 4)**: Generare una gerarchia PKI a due livelli (**Root CA Offline $\rightarrow$ Intermediate CA $\rightarrow$ Certificato Server**), verificarne la catena con OpenSSL e controllare l'enforcement di **TLS 1.3 (PFS + AEAD)**.
2. **Parte Strategica (Dominio 7)**: Condurre un **Tabletop Exercise CISSP** su uno scenario Ransomware con decisioni su Containment, Legal/GDPR, Forensics e metriche **BCP/DRP (MTD, RTO, RPO, WRT)**.

---

## Parte 1 — Gerarchia PKI Enterprise (Root CA $\rightarrow$ Intermediate CA $\rightarrow$ Leaf)

In un'azienda matura la **Root CA** resta **offline** (custodita in HSM), mentre una **Intermediate CA** firma i certificati operativi.

```bash
mkdir -p /tmp/cissp_lab02/{root,inter,leaf}
cd /tmp/cissp_lab02

# 1. Root CA (ECDSA P-384)
openssl ecparam -name secp384r1 -genkey -noout -out root/root.key
openssl req -x509 -new -key root/root.key -sha384 -days 3650 \
  -subj "/C=IT/O=Enterprise Trust/CN=Enterprise Root CA" \
  -out root/root.crt

# 2. Intermediate CA (CSR + firma dalla Root CA con CA:TRUE, pathlen:0)
openssl ecparam -name secp384r1 -genkey -noout -out inter/inter.key
openssl req -new -key inter/inter.key \
  -subj "/C=IT/O=Enterprise Trust/CN=Enterprise Issuing CA" \
  -out inter/inter.csr

cat <<'EOF' > inter/inter_ext.cnf
basicConstraints=critical,CA:TRUE,pathlen:0
keyUsage=critical,keyCertSign,cRLSign
subjectKeyIdentifier=hash
authorityKeyIdentifier=keyid:always,issuer
EOF

openssl x509 -req -in inter/inter.csr -CA root/root.crt -CAkey root/root.key \
  -CAcreateserial -out inter/inter.crt -days 1825 -sha384 -extfile inter/inter_ext.cnf

# 3. Certificato Leaf del portale aziendale firmato dalla Intermediate CA
openssl ecparam -name prime256v1 -genkey -noout -out leaf/portal.key
openssl req -new -key leaf/portal.key \
  -subj "/C=IT/O=Enterprise Trust/CN=portal.enterprise.local" \
  -out leaf/portal.csr

cat <<'EOF' > leaf/portal_ext.cnf
basicConstraints=CA:FALSE
keyUsage=critical,digitalSignature
extendedKeyUsage=serverAuth
subjectAltName=DNS:portal.enterprise.local,IP:127.0.0.1
EOF

openssl x509 -req -in leaf/portal.csr -CA inter/inter.crt -CAkey inter/inter.key \
  -CAcreateserial -out leaf/portal.crt -days 365 -sha256 -extfile leaf/portal_ext.cnf

# 4. Verifica dell'intera catena di fiducia (Root -> Intermediate -> Leaf)
openssl verify -CAfile root/root.crt -untrusted inter/inter.crt leaf/portal.crt
# Output atteso: leaf/portal.crt: OK
```

> **Perché `pathlen:0` nella Intermediate CA?** Impedisce alla Intermediate CA di emettere ulteriori sub-CA, applicando il principio del **Least Privilege** a livello PKI!

---

## Parte 2 — Tabletop Exercise CISSP: Attacco Ransomware & Decisioni BCP/DRP

### Scenario
Alle **02:15 UTC** di lunedì, il SIEM genera alert critici: un ransomware con doppia estorsione ha cifrato 35 server virtuali (incluso l'ERP) e un attaccante rivendica l'esfiltrazione di 80 GB di dati clienti UE.
- **BIA dell'ERP**: `MTD = 12 ore`, `RTO = 8 ore`, `WRT = 4 ore`, `RPO = 1 ora`.
- **Backup disponibili**: replica immutabile offsite aggiornata alle **01:30 UTC** (45 minuti prima dell'attacco).

### Decisioni Sequenziali (Verifica la tua Mentalità da CISO)

1. **Containment vs Evidenze (02:20 UTC)**
   - *Azione corretta*: Isolare immediatamente i segmenti VLAN/EDR colpiti e revocare i token/account privilegiati compromessi (es. doppio reset `krbtgt` se AD compromesso), **senza spegnere i server chiave** prima che il team forense acquisisca RAM e processi (**Order of Volatility**).
2. **Governance, Legal & GDPR (02:45 UTC)**
   - *Azione corretta*: Attivare il **Crisis Management Team** (CISO, Legal, DPO, PR, Senior Management). Avviare il timer delle **72 ore GDPR** per la notifica all'Autorità Garante, applicare **Legal Hold** e mantenere la **Chain of Custody**. Non pagare il riscatto (non garantisce decifratura, finanzia il crimine e può violare normative sanzionatorie).
3. **Verifica Metriche DRP (03:00 UTC)**
   - Il backup delle `01:30 UTC` rispetta l'**RPO** di 1 ora? **Sì** (perdita dati = 45 minuti $\le$ 60 minuti).
   - Se il ripristino tecnico sull'infrastruttura cloud pulita richiede **7 ore** (concluso alle `10:00 UTC`), il team applicativo ha fino alle `14:00 UTC` (4 ore di **WRT**) per validare i dati e riprendere il business restando entro l'**MTD** di 12 ore ($7 + 4 = 11\text{h} \le 12\text{h}$).
4. **Eradication, Recovery & Lessons Learned**
   - Mai ripristinare i backup sullo stesso ambiente prima di aver identificato e chiuso il vettore iniziale (es. VPN non patchata o credenziali rubate senza MFA)!
   - Entro 5 giorni dal ripristino, condurre una sessione formale di **Lessons Learned** e aggiornare IR Plan, DRP e controlli preventivi.

---

## Pulizia Finale

```bash
rm -rf /tmp/cissp_lab02
```
