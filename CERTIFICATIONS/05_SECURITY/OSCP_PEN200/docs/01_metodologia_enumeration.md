# 01 — Metodologia & Enumeration Sistematica

## Obiettivi del Modulo
- Strutturare un processo ripetibile di inventario e analisi della superficie di attacco.
- Comprendere l'architettura dei principali protocolli di rete esposti in ambienti enterprise (HTTP, SMB, RPC, WinRM, SNMP).
- Applicare tecniche di verifica non distruttive e contromisure di hardening di rete.

## 1. Ciclo di Valutazione Metodologica

Una valutazione di sicurezza efficace segue un flusso ciclico e documentato:

```
+-------------------+     +---------------------+     +----------------------+
| 1. Discovery &    | --> | 2. Service & Banner | --> | 3. Analisi Superficie|
|    Inventario     |     |    Analysis         |     |    e Configurazione  |
+-------------------+     +---------------------+     +----------------------+
          ^                                                      |
          |                                                      v
+-------------------+                                 +----------------------+
| 5. Reporting &    | <------------------------------ | 4. Verifica Ipotesi  |
|    Remediation    |                                 |    e Validazione     |
+-------------------+                                 +----------------------+
```

### Principi Operativi
- **Completezza prima della profondità**: Mappare l'intero intervallo di porte TCP e i principali servizi UDP prima di concentrarsi su un singolo servizio.
- **Tracciabilità**: Salvare ogni output in directory dedicate per host (`notes/<target>/`) con timestamp.
- **Riduzione del rumore**: Preferire verifiche mirate rispetto a richieste massive non filtrate.

## 2. Analisi dei Protocolli di Rete Principali

| Protocollo | Porte Tipiche | Funzione Architetturale | Rischi di Configurazione | Mitigazione Principale |
| :--- | :--- | :--- | :--- | :--- |
| **HTTP / HTTPS** | 80, 443, 8080 | Applicazioni web e API | Directory listing, virtual host non protetti, header informativi | TLS moderno, disabilitare autoindex, WAF e least privilege |
| **SMB** | 445 (TCP) | Condivisione file e risorse Windows/Samba | Accesso anonimo/guest, SMB signing disabilitato | Richiedere SMBv3 con signing e cifratura, ACL restrittive |
| **RPC / MSRPC** | 135, porte dinamiche | Endpoint mapper e chiamate remote | Esposizione di interfacce amministrative su reti non fidate | Filtraggio firewall perimetrale, segmentazione VLAN |
| **WinRM** | 5985 (HTTP), 5986 (HTTPS) | Amministrazione remota Windows (WS-Man) | Trasporto in chiaro su 5985, policy di autenticazione deboli | Usare solo HTTPS (5986) con certificati e restrizioni IP |
| **SNMP** | 161 (UDP) | Monitoraggio dispositivi di rete e host | Versioni v1/v2c con community string predefinite | Migrare a SNMPv3 con autenticazione e cifratura (authPriv) |

## 3. Confronto degli Strumenti di Inventario e Verifica

| Categoria | Approccio / Strumento | Quando Usarlo | Limiti Principali |
| :--- | :--- | :--- | :--- |
| **Port & Service Discovery** | Nmap (TCP connect / SYN / UDP mirato) | Mappatura iniziale delle porte aperte e identificazione versioni | Le scansioni UDP complete sono lente e soggette a rate-limiting |
| **Web Content Discovery** | Gobuster / ffuf | Verifica di percorsi, estensioni e virtual host su server web autorizzati | Dipende dalla qualità della wordlist e può generare molti falsi positivi |
| **Verifica Locale Socket** | `ss -tulpn` / `netstat -ano` | Controllo diretto dei servizi in ascolto durante l'audit dell'host | Richiede accesso amministrativo/locale all'host |

### Esempi di Verifica Difensiva e Inventario Locale
Per verificare i servizi esposti localmente in un ambiente di test controllato:

```bash
# Verifica porte TCP/UDP in ascolto su Linux
ss -tulpn

# Verifica rapida di risoluzione DNS e certificati TLS
openssl s_client -connect esempio.local:443 -brief </dev/null
```

## 4. Organizzazione della Documentazione d'Esame

Una struttura ordinata delle note riduce drasticamente gli errori durante le 24 ore:

```text
workspace/
├── ad_set/
│   ├── network_map.md
│   └── findings.md
├── standalone_01/
│   ├── services.md
│   └── evidence/
├── standalone_02/
└── standalone_03/
```

> **Trappola d'esame**: Fermarsi alla scansione delle sole 1000 porte TCP predefinite può far perdere servizi critici ospitati su porte alte (es. applicazioni web su 8000/8443/9000 o servizi gestionali non standard) o su protocollo UDP (come SNMP su 161). Verificare sempre tutte le porte in modo ordinato.

## 5. Controlli di Hardening Associati
- **Segmentazione**: Esporre servizi gestionali (SMB, RPC, WinRM, SNMP) esclusivamente su VLAN di management dedicate.
- **Minimizzazione dei banner**: Rimuovere versioni dettagliate di server web e librerie dagli header HTTP (`Server`, `X-Powered-By`).
- **Principio del minimo privilegio**: Disabilitare sessioni nulle, share non necessarie e protocolli legacy (SMBv1, SNMPv1/v2c).
