# Lab 03 — Email Security (SPF/DKIM/DMARC), Audit Firewall/Nginx e FIM con Chain of Custody

**Obiettivo del Laboratorio**: Affrontare 4 scenari pratici avanzati in stile **PBQ (*Performance-Based Question*) SY0-701** in un ambiente isolato in `/tmp/sy0_701_arch_audit_lab`:
1. Analizzare header SMTP reali e una zona DNS per diagnosticare un attacco di **Email Spoofing / BEC** e correggere i record **SPF, DKIM e DMARC**.
2. Eseguire un **Security Audit** su una tabella ACL firewall (individuando *rule shadowing*, *implicit deny* mancante e violazioni DMZ -> DB interno) e su una configurazione **Nginx**.
3. Implementare un **File Integrity Monitoring (FIM)** crittografico con `sha256sum`, rilevare una manomissione (*tampering*) e produrre un registro di **Chain of Custody**.
4. Validare tutte le correzioni con uno script di verifica automatica.

**Domini SY0-701 coperti**: Dominio 2 (BEC/Spoofing, Misconfigurations), Dominio 3 (Network Architecture, DMZ, Firewall ACL, Reverse Proxy), Dominio 4 (Email Security, Hardening, FIM, Digital Forensics).

---

## Prerequisiti
- Ambiente Linux/macOS (o WSL2) con `bash`, `grep`, `awk`, `sha256sum` e `python3`.
- Tutti i file sono generati in `/tmp/sy0_701_arch_audit_lab` senza toccare configurazioni di sistema.

---

## Step 1 — Generazione del Dataset Realistico di Audit

Crea il workspace e genera i file di configurazione vulnerabili e l'email sospetta:

```bash
mkdir -p /tmp/sy0_701_arch_audit_lab/{email,firewall,web,forensics}
cd /tmp/sy0_701_arch_audit_lab

# 1. File di zona DNS attuale (contiene errori critici di sicurezza!)
cat <<'EOF' > email/zone_vulnerable.dns
finanza-corp.it.             3600 IN TXT "v=spf1 ip4:198.51.100.10/32 +all"
s2026._domainkey.finanza-corp.it. 3600 IN TXT "v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8A..."
_dmarc.finanza-corp.it.      3600 IN TXT "v=DMARC1; p=none; rua=mailto:soc@finanza-corp.it"
EOF

# 2. Header email sospetta (BEC - finta richiesta di bonifico urgente dal CEO)
cat <<'EOF' > email/suspicious_email.eml
Return-Path: <billing@promo-mailer-ext.example>
Received: from mail.promo-mailer-ext.example (203.0.113.99) by mx.finanza-corp.it with ESMTPS
Authentication-Results: mx.finanza-corp.it;
    spf=pass (sender IP is 203.0.113.99) smtp.mailfrom=promo-mailer-ext.example;
    dkim=fail reason="signature verification failed" header.d=finanza-corp.it;
    dmarc=fail (p=NONE dis=NONE) header.from=finanza-corp.it
From: "CEO Finanza Corp" <ceo@finanza-corp.it>
To: contabilita@finanza-corp.it
Subject: URGENTE - Bonifico fornitore entro le 17:00

Procedi subito con il bonifico riservato di 85.000 EUR sul nuovo IBAN allegato.
EOF

# 3. Tabella ACL Firewall perimetrale (ordine errato e violazioni di segmentazione!)
cat <<'EOF' > firewall/acl_vulnerable.csv
rule_id,src_zone,src_ip,dst_zone,dst_ip,proto,dst_port,action,comment
10,WAN,0.0.0.0/0,DMZ,172.16.10.20/32,tcp,443,ALLOW,HTTPS verso Web Server DMZ
20,WAN,0.0.0.0/0,LAN_DB,10.20.30.50/32,tcp,5432,ALLOW,Accesso temporaneo consulente DB
30,DMZ,172.16.10.20/32,LAN_DB,10.20.30.50/32,tcp,5432,ALLOW,Web app verso PostgreSQL
40,WAN,0.0.0.0/0,DMZ,172.16.10.20/32,tcp,22,ALLOW,SSH diretto da Internet
50,ANY,0.0.0.0/0,ANY,0.0.0.0/0,any,any,ALLOW,Regola di debug lasciata attiva
60,WAN,198.51.100.44/32,ANY,0.0.0.0/0,any,any,DENY,Blocco IP malevolo
EOF

# 4. Configurazione Nginx esposta in DMZ (debole)
cat <<'EOF' > web/nginx_vulnerable.conf
server {
    listen 443 ssl;
    server_name portal.finanza-corp.it;
    ssl_protocols TLSv1 TLSv1.1 TLSv1.2;
    ssl_ciphers ALL:!aNULL:!MD5;
    server_tokens on;
    location / {
        proxy_pass http://10.20.30.15:8080;
    }
}
EOF
```

---

## Step 2 — Audit Email Security (SPF, DKIM, DMARC)

Ispeziona gli header dell'email sospetta e i record DNS:

```bash
cd /tmp/sy0_701_arch_audit_lab

# 1. Estrai i risultati di autenticazione e confronta Return-Path vs From
grep -E "^(Return-Path:|From:|Authentication-Results:|    spf=|    dkim=|    dmarc=)" email/suspicious_email.eml

# 2. Analizza i record DNS vulnerabili
cat email/zone_vulnerable.dns
```

### Analisi Tecnica (cosa individuare)
1. **SPF `+all` in `zone_vulnerable.dns`**: il qualificatore `+all` (Pass All) autorizza **qualsiasi IP al mondo** a inviare email a nome del dominio! Va sostituito con **`-all`** (*Hard Fail*).
2. **Mancato Allineamento SPF + DKIM Fail**: nell'email sospetta, `spf=pass` è passato solo per il dominio esterno `promo-mailer-ext.example` (`Return-Path`), **non** per `finanza-corp.it` (`From:`). DKIM è `fail`. Quindi **DMARC fallisce (`dmarc=fail`)**, ma l'email è stata comunque recapitata (`dis=NONE`) perché la policy pubblicata è **`p=none`**!
3. **Rimedio**: creare il file `email/zone_hardened.dns` con `-all` su SPF e `p=reject; sp=reject; adkim=s; aspf=s; pct=100` su DMARC.

```bash
cat <<'EOF' > email/zone_hardened.dns
finanza-corp.it.                  3600 IN TXT "v=spf1 ip4:198.51.100.10/32 -all"
s2026._domainkey.finanza-corp.it. 3600 IN TXT "v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8A..."
_dmarc.finanza-corp.it.           3600 IN TXT "v=DMARC1; p=reject; sp=reject; adkim=s; aspf=s; pct=100; rua=mailto:soc@finanza-corp.it"
EOF
```

---

## Step 3 — Audit ACL Firewall (Rule Shadowing & Segmentazione) e Nginx Hardening

Esegui uno script Python di audit rapido per rilevare automaticamente le 4 criticità nella tabella ACL:

```bash
python3 - <<'EOF'
import csv

with open("firewall/acl_vulnerable.csv") as f:
    rules = list(csv.DictReader(f))

print("=== AUDIT FIREWALL ACL ===")
seen_allow_any = False
for r in rules:
    rid = r["rule_id"]
    if seen_allow_any and r["action"] == "DENY":
        print(f"[CRITICO] Rule {rid} ({r['comment']}) è SHADOWED (oscurata) da una regola ALLOW ANY precedente!")
    if r["src_zone"] == "WAN" and r["dst_zone"] == "LAN_DB":
        print(f"[CRITICO] Rule {rid}: Accesso diretto WAN -> LAN_DB sulla porta {r['dst_port']} viola la segmentazione DMZ!")
    if r["src_zone"] == "WAN" and r["dst_port"] == "22" and r["action"] == "ALLOW":
        print(f"[ALTO]    Rule {rid}: SSH (22) esposto a 0.0.0.0/0 su WAN (usare Bastion/VPN/Management VLAN)!")
    if r["src_ip"] == "0.0.0.0/0" and r["dst_ip"] == "0.0.0.0/0" and r["action"] == "ALLOW":
        print(f"[CRITICO] Rule {rid}: Regola 'ALLOW ANY ANY' distrugge il principio di Implicit Deny!")
        seen_allow_any = True
EOF
```

Ora scrivi la tabella ACL corretta (`firewall/acl_hardened.csv`) rispettando il principio **Most Specific First -> Explicit Deny IP malevoli -> Least Privilege -> Implicit Deny finale**:

```bash
cat <<'EOF' > firewall/acl_hardened.csv
rule_id,src_zone,src_ip,dst_zone,dst_ip,proto,dst_port,action,comment
10,WAN,198.51.100.44/32,ANY,0.0.0.0/0,any,any,DENY,Blocco prioritario IP malevolo
20,WAN,0.0.0.0/0,DMZ,172.16.10.20/32,tcp,443,ALLOW,HTTPS verso Web Server DMZ
30,DMZ,172.16.10.20/32,LAN_DB,10.20.30.50/32,tcp,5432,ALLOW,Web app DMZ verso PostgreSQL interno
40,MGMT,10.30.0.10/32,DMZ,172.16.10.20/32,tcp,22,ALLOW,SSH solo da Bastion Host in Management VLAN
999,ANY,0.0.0.0/0,ANY,0.0.0.0/0,any,any,DENY,Implicit Deny finale con logging
EOF
```

Crea anche la versione hardened di Nginx (`web/nginx_hardened.conf`) rimuovendo TLS 1.0/1.1, abilitando `server_tokens off`, OCSP Stapling e gli header HSTS/CSP/`X-Content-Type-Options`/`X-Frame-Options`:

```bash
cat <<'EOF' > web/nginx_hardened.conf
server {
    listen 443 ssl http2;
    server_name portal.finanza-corp.it;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384';
    ssl_stapling on;
    ssl_stapling_verify on;
    server_tokens off;
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    add_header Content-Security-Policy "default-src 'self'; object-src 'none'; frame-ancestors 'none';" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    location / {
        proxy_pass http://10.20.30.15:8080;
        proxy_cookie_flags ~ secure httponly samesite=strict;
    }
}
EOF
```

---

## Step 4 — File Integrity Monitoring (FIM) e Chain of Custody Forense

Crea una baseline crittografica dei file hardened, simula una modifica non autorizzata (*insider tampering*), rilevala e genera la documentazione di **Chain of Custody**:

```bash
cd /tmp/sy0_701_arch_audit_lab

# 1. Crea baseline FIM (SHA-256)
sha256sum email/zone_hardened.dns firewall/acl_hardened.csv web/nginx_hardened.conf > forensics/fim_baseline.sha256
sha256sum -c forensics/fim_baseline.sha256

# 2. Simula manomissione non autorizzata su acl_hardened.csv (backdoor rule)
cp firewall/acl_hardened.csv forensics/acl_hardened_original.bak
echo "55,WAN,0.0.0.0/0,LAN_DB,10.20.30.50/32,tcp,5432,ALLOW,backdoor" >> firewall/acl_hardened.csv

# 3. Esegui controllo FIM (deve rilevare FAILED su firewall/acl_hardened.csv!)
sha256sum -c forensics/fim_baseline.sha256 || echo "[ALERT FIM] Rilevata modifica non autorizzata!"

# 4. Acquisisci l'evidenza forense (copia di lavoro) e compila la Chain of Custody
cp firewall/acl_hardened.csv forensics/evidence_acl_tampered.csv
EVIDENCE_HASH=$(sha256sum forensics/evidence_acl_tampered.csv | awk '{print $1}')
UTC_NOW=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

cat <<EOF > forensics/chain_of_custody.txt
=== CHAIN OF CUSTODY RECORD ===
Incident ID      : INC-2026-0701
Evidence Item    : forensics/evidence_acl_tampered.csv
Collected By     : SOC Analyst (Lab User)
Timestamp (UTC)  : ${UTC_NOW}
SHA-256 Hash     : ${EVIDENCE_HASH}
Storage Location : /tmp/sy0_701_arch_audit_lab/forensics/ (Read-Only Archive)
Notes            : Acquisito dopo alert FIM su modifica non autorizzata della policy ACL.
EOF

# 5. Ripristina il file pulito dalla copia originale e riverifica il FIM
mv forensics/acl_hardened_original.bak firewall/acl_hardened.csv
sha256sum -c forensics/fim_baseline.sha256
```

---

## Step 5 — Checklist di Verifica Automatica

Esegui questo controllo finale per verificare che tutti gli obiettivi del laboratorio siano stati soddisfatti:

```bash
cd /tmp/sy0_701_arch_audit_lab

echo "=== CHECKLIST VERIFICA LAB 03 ==="
grep -q "\-all" email/zone_hardened.dns && echo "[OK] SPF configurato con Hard Fail (-all)" || echo "[FAIL] SPF"
grep -q "p=reject" email/zone_hardened.dns && echo "[OK] DMARC configurato con p=reject" || echo "[FAIL] DMARC"
grep -q "^10,WAN,198.51.100.44/32.*DENY" firewall/acl_hardened.csv && echo "[OK] Regola DENY prioritaria (no shadowing)" || echo "[FAIL] ACL DENY"
grep -q "^999,ANY,0.0.0.0/0,ANY,0.0.0.0/0,any,any,DENY" firewall/acl_hardened.csv && echo "[OK] Implicit Deny finale presente" || echo "[FAIL] Implicit Deny"
grep -q "TLSv1.3" web/nginx_hardened.conf && grep -q "Strict-Transport-Security" web/nginx_hardened.conf && echo "[OK] Nginx hardened con TLS 1.3 e HSTS" || echo "[FAIL] Nginx"
test -s forensics/chain_of_custody.txt && sha256sum -c forensics/fim_baseline.sha256 >/dev/null && echo "[OK] FIM ripristinato e Chain of Custody compilata" || echo "[FAIL] Forensics"
```

### Pulizia Finale

```bash
rm -rf /tmp/sy0_701_arch_audit_lab
```
