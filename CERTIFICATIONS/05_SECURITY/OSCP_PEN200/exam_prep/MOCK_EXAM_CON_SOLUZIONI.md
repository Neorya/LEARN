# OSCP (PEN-200) — Scenari di Preparazione all'Esame

Raccolta di **20 scenari concettuali e architetturali** allineati ai 6 domini del blueprint PEN-200. Per ciascuno scenario viene illustrato il meccanismo di sicurezza sottostante e il principio difensivo o metodologico di riferimento.

---

### Scenario 1 — Inventario Porte TCP/UDP (Dominio 01)
**Contesto**: Durante la fase iniziale su una macchina standalone, le prime 1000 porte TCP mostrano solo SSH attivo, mentre l'host ospita in realtà un pannello gestionale interno e un servizio di monitoraggio.
**Meccanismo e Analisi**: I servizi non standard risiedono spesso su porte TCP alte o su protocollo UDP (come SNMP su 161). Una ricognizione completa dell'intervallo porte evita punti ciechi nell'inventario iniziale prima di formulare ipotesi.

### Scenario 2 — Sicurezza SMB e Signing (Dominio 01)
**Contesto**: Un file server espone condivisioni SMBv2/v3 senza firma digitale obbligatoria dei pacchetti e con accesso guest abilitato su una share di log.
**Meccanismo e Analisi**: L'assenza di SMB signing impedisce di garantire l'integrità delle sessioni autenticate, mentre le share anonime espongono configurazioni e credenziali. Richiedere SMBv3 con signing e ACL restrittive elimina entrambe le superfici.

### Scenario 3 — Esposizione WinRM (Dominio 01)
**Contesto**: Un server Windows consente connessioni WinRM sulla porta TCP 5985 da tutta la sottorete utente.
**Meccanismo e Analisi**: WinRM su 5985 utilizza trasporto HTTP privo di cifratura TLS a livello di canale. La mitigazione architetturale prevede l'uso esclusivo di HTTPS (5986) con certificati validati e filtraggio firewall verso le sole workstation amministrative.

### Scenario 4 — Virtual Host e Discovery Web (Dominio 01)
**Contesto**: Un indirizzo IP risponde con una pagina predefinita su porta 80, ma il certificato TLS sulla porta 443 contiene diversi Subject Alternative Name (SAN) interni.
**Meccanismo e Analisi**: I web server basati su virtual hosting instradano il traffico in base all'header `Host`. Identificare tutti i nomi di dominio associati all'IP consente di mappare completamente le applicazioni esposte sullo stesso server.

### Scenario 5 — Separazione Codice e Dati in SQL (Dominio 02)
**Contesto**: Un endpoint di ricerca costruisce query database concatenando parametri HTTP direttamente nella stringa SQL.
**Meccanismo e Analisi**: La concatenazione consente all'input utente di alterare la struttura sintattica della query interpretata dal DBMS. L'adozione di prepared statements garantisce che i parametri siano trattati esclusivamente come valori letterali.

### Scenario 6 — Inclusione Dinamica di File (LFI/RFI) (Dominio 02)
**Contesto**: Un'applicazione PHP carica template passando il nome del file tramite parametro GET direttamente alla funzione di inclusione.
**Meccanismo e Analisi**: Senza una mappatura statica (allowlist), il percorso può attraversare directory di sistema o richiamare risorse esterne se `allow_url_include` è attivo. La risoluzione sicura mappa chiavi simboliche a percorsi fissi lato server.

### Scenario 7 — Server-Side Template Injection (SSTI) (Dominio 02)
**Contesto**: Una pagina di anteprima inserisce direttamente il nome utente dentro una stringa template prima della fase di rendering lato server.
**Meccanismo e Analisi**: Quando input non fidati diventano parte della definizione del template, il motore di rendering può valutare espressioni arbitrarie. I dati utente devono sempre essere passati come variabili di contesto separate dal template.

### Scenario 8 — Deserializzazione Non Sicura (Dominio 02)
**Contesto**: Un cookie di sessione contiene un oggetto binario serializzato nativamente dal framework applicativo senza firma HMAC.
**Meccanismo e Analisi**: Deserializzare flussi provenienti dal client consente la manipolazione dello stato interno o l'attivazione di catene di classi presenti nel classpath. Formati data-only come JSON con validazione di schema e firma crittografica eliminano il problema.

### Scenario 9 — Invocazione Sicura di Comandi OS (Dominio 02)
**Contesto**: Un pannello di diagnostica di rete invoca `ping` tramite una shell di sistema concatenando l'indirizzo IP fornito dall'utente.
**Meccanismo e Analisi**: L'uso di una shell intermediaria interpreta metacaratteri di controllo come separatori di comando. Eseguire direttamente il binario con un array di argomenti e una validazione rigorosa dell'input previene l'iniezione di comandi.

### Scenario 10 — Protezioni di Memoria (NX/ASLR/Canary) (Dominio 03)
**Contesto**: Un servizio scritto in C copia input di rete in un buffer di stack a dimensione fissa; il binario è compilato senza stack canary né PIE.
**Meccanismo e Analisi**: L'assenza di controlli sui limiti consente la sovrascrittura dei metadati dello stack frame. Abilitare funzioni bounded (`snprintf`), stack canaries, NX e ASLR/PIE riduce drasticamente la sfruttabilità dei difetti di memoria.

### Scenario 11 — Porting e Revisione di Script Legacy (Dominio 03)
**Contesto**: Uno strumento di verifica scritto in Python 2 fallisce in Python 3 durante l'invio di dati su socket TCP a causa di un `TypeError`.
**Meccanismo e Analisi**: Python 3 separa rigidamente testo Unicode (`str`) e sequenze binarie (`bytes`). La revisione del codice richiede conversioni esplicite tramite `.encode()` e `.decode()` sui confini di I/O di rete.

### Scenario 12 — Audit dei Binari SUID su Linux (Dominio 04)
**Contesto**: Un amministratore ha applicato il bit SUID `root` a un interprete di scripting per permettere a utenti ordinari di leggere file di log protetti.
**Meccanismo e Analisi**: Il bit SUID esegue il processo con l'Effective UID del proprietario; assegnarlo a interpreti generici annulla la separazione dei privilegi. L'accesso selettivo ai log va gestito tramite gruppi dedicati o ACL POSIX (`setfacl`).

### Scenario 13 — POSIX Capabilities Eccessive (Dominio 04)
**Contesto**: Durante l'audit `getcap`, un binario di utilità risulta dotato di `cap_setuid+ep` invece delle sole capability di rete necessarie.
**Meccanismo e Analisi**: Le capabilities suddividono i poteri di `root`, ma alcune (come `cap_setuid` o `cap_dac_override`) equivalgono funzionalmente al controllo completo del sistema. Ogni binario deve ricevere esclusivamente il set minimo richiesto (es. `cap_net_bind_service`).

### Scenario 14 — Sicurezza di Cron e Variabile PATH (Dominio 04)
**Contesto**: Un job `cron` eseguito come `root` richiama uno script che utilizza nomi di comandi relativi e una variabile `PATH` contenente directory scrivibili.
**Meccanismo e Analisi**: Se una directory scrivibile precede `/usr/bin` nel `PATH`, un binario omonimo può essere risolto al posto di quello di sistema. Gli script privilegiati devono usare percorsi assoluti e permessi restrittivi (`root:root`, `700`).

### Scenario 15 — Appartenenza a Gruppi Container (Docker/LXD) (Dominio 04)
**Contesto**: Un utente sviluppatore non dispone di accesso `sudo`, ma appartiene al gruppo locale `docker` sul server host.
**Meccanismo e Analisi**: Il daemon Docker opera con privilegi elevati e consente di montare il filesystem dell'host nei container; l'appartenenza al gruppo equivale di fatto a privilegi amministrativi. La mitigazione prevede container rootless e controllo rigoroso del gruppo.

### Scenario 16 — Privilegi di Impersonificazione Token Windows (Dominio 05)
**Contesto**: Un account di servizio web su Windows possiede `SeImpersonatePrivilege` abilitato nel proprio Access Token.
**Meccanismo e Analisi**: Questo privilegio consente a un processo di assumere il contesto di sicurezza di un token client ricevuto. Isolare i servizi con account minimi dedicati e limitare l'esposizione di interfacce interne riduce il rischio di abuso del token.

### Scenario 17 — Unquoted Service Paths e ACL dei Servizi (Dominio 05)
**Contesto**: Un servizio configurato come `LocalSystem` ha un `ImagePath` con spazi privo di virgolette e risiede sotto una cartella con permessi di scrittura concessi a `Users`.
**Meccanismo e Analisi**: Windows tenta di risolvere i percorsi non quotati segmentandoli sugli spazi, cercando eseguibili nelle directory intermedie. Racchiudere `ImagePath` tra virgolette e blindare le ACL NTFS risolve la vulnerabilità alla radice.

### Scenario 18 — Policy `AlwaysInstallElevated` nel Registro (Dominio 05)
**Contesto**: Entrambe le chiavi di registro `HKLM` e `HKCU` relative a Windows Installer hanno `AlwaysInstallElevated` impostato a `1`.
**Meccanismo e Analisi**: Questa configurazione istruisce Windows Installer a eseguire qualsiasi pacchetto MSI con privilegi `SYSTEM` anche se avviato da un utente standard. La policy deve rimanere disabilitata in produzione tramite Group Policy.

### Scenario 19 — Account di Servizio Kerberos (SPN e Pre-Auth) (Dominio 06)
**Contesto**: In Active Directory un account di servizio con SPN registrato utilizza una password statica breve e ha la pre-autenticazione Kerberos disabilitata.
**Meccanismo e Analisi**: Ticket TGS o risposte AS-REP cifrati con chiavi derivate da password deboli sono esposti ad analisi crittografica offline. Migrare gli account di servizio a gMSA e mantenere attiva la pre-autenticazione Kerberos con AES-256 mitiga il rischio.

### Scenario 20 — Segmentazione di Rete e Controllo del Pivoting (Dominio 06)
**Contesto**: Una workstation compromessa nella DMZ dispone di una seconda interfaccia di rete connessa direttamente alla subnet dei server interni senza firewall host-based.
**Meccanismo e Analisi**: Host dual-homed privi di controllo del traffico consentono l'inoltro di connessioni (tunneling applicativo o routing L3) verso reti isolate. Micro-segmentazione, bastion dedicati e filtraggio egress impediscono il movimento laterale trasparente.
