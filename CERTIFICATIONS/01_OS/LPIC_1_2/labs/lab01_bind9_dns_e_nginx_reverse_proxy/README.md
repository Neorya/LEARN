# Lab 01 — Server DNS Autorevole BIND 9 e Reverse Proxy Nginx con TLS (LPIC-2)

## Obiettivi del Laboratorio (*Learn by Doing*)

In questo laboratorio pratico LPIC-2 (Topic **207** e **208**) configurerai da zero, passo dopo passo, due servizi enterprise fondamentali su una macchina Linux (Ubuntu/Debian o RHEL/Rocky Linux):

1. Un **server DNS autorevole BIND 9** per la zona privata `esempio.lab` con **zona diretta** (record `SOA`, `NS`, `A`, `MX`, `CNAME`, `TXT`) e **zona inversa** (`PTR`), validato con `named-checkconf`, `named-checkzone` e testato con `dig`.
2. Un **reverse proxy Nginx con TLS/HTTPS** tramite certificato X.509 generato con **OpenSSL**, che termina TLS sulla porta `443` e inoltra il traffico a un backend HTTP locale sulla porta `8080`.

---

## Prerequisiti

- Una VM Linux (es. Ubuntu 22.04/24.04 o Debian 12) con accesso `sudo`/`root`.
- Indirizzo IP della VM (in questo lab assumiamo `127.0.0.1` e `192.168.10.10` — adatta al tuo IP reale visibile con `ip -4 addr show`).
- Pacchetti necessari: `bind9`, `bind9-utils`, `dnsutils`, `nginx`, `openssl`, `python3` (per simulare un micro-backend HTTP).

---

## Parte 1 — Installazione e Configurazione di BIND 9

### Passo 1.1: Installazione dei pacchetti
```bash
sudo apt update
sudo apt install -y bind9 bind9-utils dnsutils nginx openssl
```

### Passo 1.2: Configurazione delle opzioni globali (`/etc/bind/named.conf.options`)
Modifica `/etc/bind/named.conf.options` per limitare la ricorsione ai soli client fidati (best practice di sicurezza LPIC-2):

```bash
sudo nano /etc/bind/named.conf.options
```

Inserisci il seguente contenuto:
```text
acl "trusted" {
    127.0.0.0/8;
    192.168.10.0/24;
};

options {
    directory "/var/cache/bind";

    listen-on port 53 { 127.0.0.1; 192.168.10.10; };
    listen-on-v6 { ::1; };

    allow-query { any; };
    allow-recursion { trusted; };
    allow-transfer { none; };

    dnssec-validation auto;
    version "not disclosed";
};
```

### Passo 1.3: Dichiarazione delle zone (`/etc/bind/named.conf.local`)
Apri `/etc/bind/named.conf.local` e definisci la zona diretta `esempio.lab` e la zona inversa `10.168.192.in-addr.arpa`:

```bash
sudo nano /etc/bind/named.conf.local
```

```text
zone "esempio.lab" IN {
    type master;
    file "/etc/bind/zones/db.esempio.lab";
};

zone "10.168.192.in-addr.arpa" IN {
    type master;
    file "/etc/bind/zones/db.192.168.10";
};
```

### Passo 1.4: Creazione dei file di zona diretta e inversa
Crea la directory `/etc/bind/zones` e scrivi i due file di zona facendo massima attenzione ai **punti finali (`.`)** negli FQDN:

```bash
sudo mkdir -p /etc/bind/zones
sudo nano /etc/bind/zones/db.esempio.lab
```

```dns
$TTL 86400
@       IN  SOA  ns1.esempio.lab. admin.esempio.lab. (
                    2026113001 ; Serial
                    3600       ; Refresh
                    900        ; Retry
                    1209600    ; Expire
                    3600 )     ; Negative Cache TTL

@       IN  NS      ns1.esempio.lab.
@       IN  MX  10  mail.esempio.lab.

ns1     IN  A       192.168.10.10
mail    IN  A       192.168.10.20
web     IN  A       192.168.10.10
www     IN  CNAME   web.esempio.lab.
@       IN  TXT     "v=spf1 mx -all"
```

Ora crea il file di zona inversa `/etc/bind/zones/db.192.168.10`:

```bash
sudo nano /etc/bind/zones/db.192.168.10
```

```dns
$TTL 86400
@       IN  SOA  ns1.esempio.lab. admin.esempio.lab. (
                    2026113001 3600 900 1209600 3600 )
@       IN  NS   ns1.esempio.lab.
10      IN  PTR  ns1.esempio.lab.
20      IN  PTR  mail.esempio.lab.
```

### Passo 1.5: Validazione sintattica e avvio
Prima di riavviare il demone, esegui **sempre** i due validatori ufficiali BIND:

```bash
sudo named-checkconf
sudo named-checkzone esempio.lab /etc/bind/zones/db.esempio.lab
sudo named-checkzone 10.168.192.in-addr.arpa /etc/bind/zones/db.192.168.10
```

Entrambi i comandi `named-checkzone` devono terminare con `OK`. Ora ricarica BIND e testa con `dig`:

```bash
sudo systemctl restart named
sudo rndc status

# Test query diretta (A, CNAME, MX)
dig @127.0.0.1 www.esempio.lab A
dig @127.0.0.1 esempio.lab MX +short

# Test query inversa (PTR)
dig @127.0.0.1 -x 192.168.10.10 +short
```

---

## Parte 2 — Reverse Proxy Nginx con TLS Self-Signed (OpenSSL)

### Passo 2.1: Generazione chiave privata e certificato TLS X.509 con SAN
Genera un certificato self-signed valido 365 giorni per `www.esempio.lab`:

```bash
sudo openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout /etc/ssl/private/esempio.lab.key \
  -out /etc/ssl/certs/esempio.lab.crt \
  -days 365 \
  -subj "/C=IT/O=LPIC Lab/CN=www.esempio.lab" \
  -addext "subjectAltName=DNS:www.esempio.lab,DNS:web.esempio.lab"

sudo chmod 600 /etc/ssl/private/esempio.lab.key
```

Ispeziona il certificato generato:
```bash
openssl x509 -in /etc/ssl/certs/esempio.lab.crt -noout -subject -dates -ext subjectAltName
```

### Passo 2.2: Configurazione del Reverse Proxy Nginx
Crea il VirtualHost `/etc/nginx/sites-available/esempio.lab`:

```bash
sudo nano /etc/nginx/sites-available/esempio.lab
```

```nginx
upstream app_backend {
    server 127.0.0.1:8080;
}

server {
    listen 80;
    server_name www.esempio.lab web.esempio.lab;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name www.esempio.lab web.esempio.lab;

    ssl_certificate     /etc/ssl/certs/esempio.lab.crt;
    ssl_certificate_key /etc/ssl/private/esempio.lab.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    location / {
        proxy_pass http://app_backend;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Abilita il sito, valida la configurazione con **`nginx -t`** e ricarica:

```bash
sudo ln -sf /etc/nginx/sites-available/esempio.lab /etc/nginx/sites-enabled/esempio.lab
sudo nginx -t
sudo systemctl reload nginx
```

### Passo 2.3: Avvio di un backend temporaneo e verifica end-to-end
In un secondo terminale, avvia un micro-server HTTP sulla porta `8080`:

```bash
mkdir -p /tmp/lab_backend && echo "<h1>Backend LPIC-2 OK via Nginx TLS</h1>" > /tmp/lab_backend/index.html
python3 -m http.server 8080 --bind 127.0.0.1 --directory /tmp/lab_backend
```

Nel primo terminale, verifica il redirect HTTP→HTTPS, l'handshake TLS e la risposta del backend:

```bash
# Verifica redirect 301 su porta 80
curl -I --resolve www.esempio.lab:80:127.0.0.1 http://www.esempio.lab

# Verifica contenuto via HTTPS (usando -k per il certificato self-signed)
curl -k --resolve www.esempio.lab:443:127.0.0.1 https://www.esempio.lab

# Ispezione certificato servito da Nginx tramite OpenSSL
openssl s_client -connect 127.0.0.1:443 -servername www.esempio.lab </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer
```

---

## Criteri di Verifica Finale

- [ ] `named-checkconf` e `named-checkzone` restituiscono zero errori.
- [ ] `dig @127.0.0.1 www.esempio.lab` risolve il CNAME `web.esempio.lab.` → `192.168.10.10`.
- [ ] `dig @127.0.0.1 -x 192.168.10.10` restituisce il record `PTR` `ns1.esempio.lab.`.
- [ ] `nginx -t` restituisce `syntax is ok` e `test is successful`.
- [ ] `curl -k` su `https://www.esempio.lab` mostra la pagina servita dal backend sulla porta `8080`.
