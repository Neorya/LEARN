# EC-Council CPENT — Mock Exam (20 Scenari con Soluzioni Ragionate)

Simulazione di preparazione composta da **20 domande e scenari pratici** distribuiti sui 6 domini dell'esame **CPENT (312-39)**.
- **Soglia CPENT**: >= 70% (14/20)
- **Soglia LPT (Master)**: >= 90% (18/20)

---

### Domanda 1 — Dominio 01 (Scoping & RoE)
Durante un ingaggio multi-rete, scopri un server industriale appartenente a una subnet non inclusa nello scope contrattuale ma raggiungibile da un jump host interno. Qual è l'azione corretta?
- A) Eseguire solo una scansione porte rapida per documentarlo come rischio aggiuntivo.
- B) Arrestare qualsiasi interazione con l'host fuori perimetro, documentare l'evidenza del percorso di rete e notificare il referente indicato nelle Rules of Engagement (RoE).
- C) Modificare autonomamente le rotte del firewall per isolare la subnet.
- D) Ignorare completamente l'osservazione senza menzionarla.

**Risposta Corretta:** **B**
**Spiegazione:** Le RoE vietano interazioni non autorizzate fuori scope (A e C sono violazioni contrattuali e operative). Ignorare il percorso di segmentazione mancante (D) priverebbe il cliente di un'informazione architetturale preziosa; la prassi corretta è non interagire con l'asset e segnalare la falla di segmentazione.

---

### Domanda 2 — Dominio 01 (Multi-Zone Pivoting)
Hai configurato un tunnel SSH Dynamic Port Forwarding (`ssh -D 1080`) verso un jump host per ispezionare una subnet interna, ma un controllo tramite `ping` attraverso il proxy SOCKS5 fallisce sistematicamente. Qual è la causa principale?
- A) Il demone SSH non supporta indirizzi IPv4 privati.
- B) Un proxy SOCKS5 standard inoltra traffico applicativo TCP (e non pacchetti ICMP raw).
- C) La porta 1080 è riservata esclusivamente al traffico UDP.
- D) Il jump host ha automaticamente abilitato IP forwarding.

**Risposta Corretta:** **B**
**Spiegazione:** SOCKS5 opera a livello di sessione/trasporto (tipicamente TCP) e non incapsula ICMP (`ping`). A e C sono tecnicamente errate; D non impedirebbe comunque la comunicazione. Per traffico Layer 3 nativo (incluso ICMP) si usano soluzioni basate su interfaccia `tun` come Ligolo-ng.

---

### Domanda 3 — Dominio 01 (Double Pivoting)
Devi raggiungere un host `192.168.50.100` passando prima da `jump1` (`10.10.0.10`) e poi da `jump2` (`172.16.10.20`) usando OpenSSH moderno senza lasciare chiavi private sui nodi intermedi. Quale opzione è più appropriata?
- A) Copiare la chiave privata su `jump1` e `jump2`.
- B) Usare `ssh -J analyst@10.10.0.10,analyst@172.16.10.20 analyst@192.168.50.100`.
- C) Abilitare `PermitRootLogin yes` su entrambi i jump host.
- D) Usare `telnet` per ridurre l'overhead crittografico.

**Risposta Corretta:** **B**
**Spiegazione:** `ProxyJump` (`-J`) concatena in modo nativo e cifrato end-to-end più hop mantenendo le chiavi esclusivamente sulla workstation dell'analista. A espone le chiavi sui nodi intermedi; C e D introducono gravi debolezze di sicurezza.

---

### Domanda 4 — Dominio 01 (Scelta Strumento di Tunneling)
Un segmento interno consente traffico in uscita solo verso le porte `80/443` attraverso un proxy HTTP aziendale e non dispone di client SSH. Quale strumento tra quelli del blueprint CPENT è più adatto al tunneling?
- A) Chisel (tunneling incapsulato su HTTP/WebSocket).
- B) ARP spoofing.
- C) Telnet port forwarding.
- D) ICMP echo tunnel nativo di OpenSSH.

**Risposta Corretta:** **A**
**Spiegazione:** Chisel incapsula il tunnel su HTTP/WebSocket rendendolo compatibile con egress filtering su porte web e proxy HTTP. B non attraversa reti instradate L3; C e D non esistono come meccanismi validi per questo scenario.

---

### Domanda 5 — Dominio 02 (Hardware IoT)
Ispezionando il PCB di un gateway IoT, identifichi un connettore a 3 pin (TX, RX, GND) che trasmette il log di avvio di U-Boot a 115200 baud. Di quale interfaccia si tratta?
- A) SPI
- B) I2C
- C) UART
- D) CAN Bus

**Risposta Corretta:** **C**
**Spiegazione:** UART utilizza tipicamente linee asincrone TX, RX e GND per la console seriale di boot/diagnostica. SPI (A) usa MOSI/MISO/SCLK/CS; I2C (B) usa SDA/SCL; CAN Bus (D) è un bus differenziale automotive/industriale.

---

### Domanda 6 — Dominio 02 (Analisi Entropia Firmware)
Eseguendo `binwalk -E firmware.bin` ottieni una linea piatta costante molto vicina a `1.0` su quasi tutta la lunghezza del file e nessuna firma di filesystem riconosciuta. Qual è l'interpretazione più corretta?
- A) Il firmware è composto esclusivamente da file di testo ASCII.
- B) L'immagine è molto probabilmente cifrata o fortemente offuscata.
- C) Il file è corrotto e vuoto (tutti zeri).
- D) Il firmware contiene un filesystem SquashFS non compresso.

**Risposta Corretta:** **B**
**Spiegazione:** Un'entropia piatta prossima a `1.0` (o 8 bit/byte) indica distribuzione uniforme tipica della cifratura. Testo ASCII (A) e zeri (C) hanno entropia molto bassa; SquashFS compresso (D) presenta firme riconoscibili e variazioni di entropia tra sezioni.

---

### Domanda 7 — Dominio 02 (Emulazione Firmware ARM/MIPS)
Dopo aver estratto un rootfs IoT, `readelf -h bin/httpd` mostra `ELF 32-bit MSB executable, MIPS`. Quale emulatore user-mode QEMU devi utilizzare?
- A) `qemu-mipsel-static`
- B) `qemu-mips-static`
- C) `qemu-arm-static`
- D) `qemu-aarch64-static`

**Risposta Corretta:** **B**
**Spiegazione:** `MSB` (Most Significant Byte first) indica **Big-Endian**, che corrisponde a `qemu-mips-static`. `qemu-mipsel-static` (A) è per Little-Endian (`LSB`), mentre C e D sono per architetture ARM.

---

### Domanda 8 — Dominio 02 (Protocolli IoT: MQTT & CoAP)
Quale combinazione descrive correttamente la configurazione di sicurezza raccomandata per MQTT e CoAP?
- A) MQTT su 1883/TCP con accesso anonimo; CoAP su 5683/UDP senza cifratura.
- B) MQTT su 8883/TCP con TLS e ACL per topic; CoAP su 5684/UDP protetto con DTLS.
- C) MQTT su 5684/UDP con SSH; CoAP su 8883/TCP con IPsec.
- D) Entrambi i protocolli utilizzano esclusivamente la porta 443/TCP.

**Risposta Corretta:** **B**
**Spiegazione:** MQTT sicuro usa TLS su **8883/TCP** con autenticazione e ACL granulari; CoAP sicuro usa **DTLS** su **5684/UDP**. A descrive configurazioni in chiaro non protette; C e D invertono porte e protocolli di trasporto.

---

### Domanda 9 — Dominio 03 (Modello Purdue & IDMZ)
Nel modello Purdue (IEC 62443), quale livello funge da zona cuscinetto per separare la rete aziendale IT (Livello 4/5) dalla rete di supervisione e controllo OT (Livello 3 e inferiori)?
- A) Livello 0 (Processo fisico)
- B) Livello 1 (PLC/RTU)
- C) Livello 3.5 (Industrial DMZ / IDMZ)
- D) Livello 5 (Enterprise WAN)

**Risposta Corretta:** **C**
**Spiegazione:** Il Livello 3.5 (**IDMZ**) termina le connessioni tra IT e OT ospitando jump host, repliche Historian e server di patch, impedendo comunicazioni dirette tra rete office e controllori industriali. A, B e D rappresentano altri livelli della gerarchia.

---

### Domanda 10 — Dominio 03 (Safety nei Test OT/ICS)
Ti viene richiesto di eseguire l'asset discovery su una rete SCADA/PLC di un impianto in produzione attiva. Quale approccio rispetta le linee guida CPENT e la sicurezza fisica (Safety)?
- A) Scansione SYN ad alta velocità su tutte le 65535 porte di ogni PLC.
- B) Monitoraggio passivo del traffico tramite porta SPAN o network TAP hardware e analisi PCAP offline.
- C) Invio di pacchetti Modbus Write Single Coil per verificare la risposta dei controllori.
- D) Riavvio remoto dei PLC per catturare i pacchetti di boot.

**Risposta Corretta:** **B**
**Spiegazione:** In OT la Safety ha priorità assoluta; l'analisi passiva (SPAN/TAP + PCAP) non genera carico sui controllori real-time. A, C e D possono causare instabilità, arresti di impianto o danni fisici.

---

### Domanda 11 — Dominio 03 (Protocolli Industriali)
Quale protocollo industriale tra i seguenti è progettato nativamente con supporto integrato per certificati X.509, firma digitale e cifratura (`SignAndEncrypt`) sulla porta standard `4840/TCP`?
- A) Modbus TCP classico (502/TCP)
- B) S7comm legacy (102/TCP)
- C) OPC-UA
- D) Telnet industriale (23/TCP)

**Risposta Corretta:** **C**
**Spiegazione:** **OPC-UA** (porta `4840/TCP`) integra nativamente sicurezza applicativa tramite certificati X.509 e modalità `SignAndEncrypt`. A e B nelle versioni legacy operano in chiaro senza autenticazione nativa; D non è un protocollo ICS sicuro.

---

### Domanda 12 — Dominio 04 (Protezioni Binarie ELF)
Analizzando un eseguibile Linux con `readelf -l`, osservi `GNU_STACK` con permessi `RW` (senza `E`), `Type: EXEC` in `readelf -h`, e `randomize_va_space=2` sul kernel. Quale affermazione è corretta?
- A) NX è attivo, ma il binario è compilato senza PIE, quindi la sua sezione `.text` mantiene indirizzi fissi.
- B) Lo stack è eseguibile e ASLR è disabilitato.
- C) Full RELRO è certamente attivo.
- D) Il binario è un file Windows PE.

**Risposta Corretta:** **A**
**Spiegazione:** `GNU_STACK` `RW` (senza `E`) conferma **NX** attivo; `Type: EXEC` (invece di `DYN`) indica assenza di **PIE**, lasciando la sezione `.text` a indirizzi statici nonostante ASLR del kernel. B contraddice i dati; C richiede verifica di `GNU_RELRO` + `BIND_NOW`; D è errato (è un ELF).

---

### Domanda 13 — Dominio 04 (Format String & Secure Coding)
Un'applicazione C contiene la riga `printf(user_banner);`. Qual è la correzione corretta e il flag di compilazione GCC raccomandato per prevenire questa classe di bug?
- A) Sostituire con `gets(user_banner);` e compilare con `-O0`.
- B) Sostituire con `printf("%s", user_banner);` e compilare con `-Wformat -Wformat-security -Werror=format-security`.
- C) Usare `strcpy` prima di `printf(user_banner);`.
- D) Disabilitare `NX` per isolare lo stack.

**Risposta Corretta:** **B**
**Spiegazione:** Passare una stringa di formato costante (`"%s"`) elimina la vulnerabilità di format string, e i flag `-Wformat-security` bloccano in compilazione usi insicuri. A e C peggiorano la sicurezza; D rimuove una protezione fondamentale.

---

### Domanda 14 — Dominio 04 (Analisi Statica vs Dinamica vs Fuzzing)
Devi analizzare la logica interna di un binario ARM sconosciuto senza sorgenti per individuare funzioni di parsing complesse e successivamente testarne la robustezza contro input malformati. Quale combinazione di strumenti è più coerente?
- A) Ghidra per decompilazione/analisi statica e AFL++ (o libFuzzer con ASan) per fuzzing guidato dalla copertura.
- B) Solo `ping` e `traceroute`.
- C) Unicamente `chmod +x` e `ls -la`.
- D) Wireshark per decompilare le funzioni ELF.

**Risposta Corretta:** **A**
**Spiegazione:** Ghidra eccelle nell'analisi statica e decompilazione multi-architettura (incluso ARM), mentre AFL++/libFuzzer con AddressSanitizer individuano sistematicamente crash e bug di memoria. B, C e D non sono strumenti di reverse engineering o fuzzing binario.

---

### Domanda 15 — Dominio 05 (Active Directory Delegation)
In un audit Active Directory rilevi un server applicativo configurato con **Unconstrained Delegation**. Perché rappresenta un rischio elevato e qual è la mitigazione primaria?
- A) Riduce le prestazioni DNS; si risolve riavviando il servizio DHCP.
- B) Il server memorizza i TGT degli utenti che vi si autenticano; va sostituita con Constrained Delegation mirata e gli account amministrativi vanno inseriti nel gruppo **Protected Users**.
- C) Impedisce l'uso di Kerberos forzando solo LDAP anonimo.
- D) È la configurazione predefinita consigliata per tutte le workstation client.

**Risposta Corretta:** **B**
**Spiegazione:** Unconstrained Delegation espone i TGT in memoria su un host potenzialmente meno protetto di un Domain Controller. La mitigazione corretta è migrare a delega vincolata minima e proteggere gli account sensibili con **Protected Users**. A, C e D sono inesatte.

---

### Domanda 16 — Dominio 05 (ADCS Security)
Durante la revisione di Active Directory Certificate Services (ADCS), quale combinazione di impostazioni su un Certificate Template rappresenta una configurazione ad alto rischio?
- A) Enrollment consentito solo ai Domain Admins con approvazione manuale del CA Manager.
- B) Enrollment consentito a *Domain Users*, EKU *Client Authentication* abilitato e flag `ENROLLEE_SUPPLIES_SUBJECT` attivo senza approvazione manageriale.
- C) Certificati usati esclusivamente per cifratura email S/MIME con chiave hardware.
- D) EPA (Extended Protection for Authentication) abilitato su HTTPS.

**Risposta Corretta:** **B**
**Spiegazione:** Permettere a utenti non privilegiati di richiedere certificati di autenticazione specificando un SAN arbitrario senza approvazione consente di richiedere certificati a nome di altri account. A, C e D rappresentano configurazioni sicure o a basso rischio.

---

### Domanda 17 — Dominio 05 (Cloud SSRF & IMDSv2)
Un'applicazione web ospitata su AWS EC2 presenta una vulnerabilità SSRF. Quale controllo lato infrastruttura cloud blocca efficacemente le richieste `GET` semplici verso l'endpoint di metadati `169.254.169.254`?
- A) Abilitare IMDSv1 in modalità compatibilità.
- B) Imporre **IMDSv2 obbligatorio** (`HttpTokens=required`) con `HttpPutResponseHopLimit=1` oltre alla validazione allowlist lato applicazione.
- C) Aprire la porta 80 su tutti i Security Group.
- D) Disabilitare HTTPS sul Load Balancer.

**Risposta Corretta:** **B**
**Spiegazione:** IMDSv2 richiede un token di sessione ottenuto tramite richiesta `PUT` con header dedicato, neutralizzando la maggior parte degli SSRF basati su semplici `GET`, e il limite di hop previene l'abuso da proxy/container. A lascia esposto l'endpoint; C e D peggiorano la postura.

---

### Domanda 18 — Dominio 05 (Sicurezza Container)
Durante l'audit di un cluster container rilevi un container applicativo avviato con il volume `/var/run/docker.sock:/var/run/docker.sock` montato all'interno. Qual è l'impatto architetturale?
- A) Nessun impatto, il socket è in sola lettura.
- B) Il container può interagire con il demone Docker dell'host ottenendo controllo equivalente a `root` sull'intero nodo host.
- C) Serve solo a sincronizzare l'orario NTP del container.
- D) Abilita automaticamente SELinux e AppArmor.

**Risposta Corretta:** **B**
**Spiegazione:** Esporre `docker.sock` dentro un container equivale a concedere privilegi amministrativi sul demone Docker dell'host, vanificando l'isolamento dei namespace. A, C e D sono false.

---

### Domanda 19 — Dominio 06 (Reportistica Executive vs Tecnica)
Quale elemento deve caratterizzare la sezione **Executive Summary** di un report CPENT?
- A) L'output integrale non filtrato di tutti i log di scansione e dump esadecimali.
- B) Una sintesi chiara orientata al rischio di business, postura complessiva e priorità strategiche comprensibile al management non tecnico.
- C) Solo un elenco di porte TCP aperte senza contesto.
- D) Esclusivamente frammenti di codice assembly.

**Risposta Corretta:** **B**
**Spiegazione:** L'Executive Summary è destinato a CISO e decisori aziendali: traduce i rischi tecnici in impatto sul business e priorità di remediation. A, C e D appartengono eventualmente alle appendici tecniche, non alla sintesi manageriale.

---

### Domanda 20 — Dominio 06 (Strategia Esame CPENT 24h)
Quale strategia massimizza la probabilità di raggiungere il punteggio richiesto (>=70% CPENT / >=90% LPT Master) durante l'esame pratico da 24 ore?
- A) Rimandare tutta la raccolta di screenshot e appunti agli ultimi 30 minuti.
- B) Dedicare le prime 10 ore a un singolo host difficile ignorando le altre zone di rete.
- C) Pianificare due sessioni da 12 ore (se preferito), mappare subito le zone di rete, documentare ogni evidenza in tempo reale con remediation specifiche e rispettare un time-box per singolo obiettivo.
- D) Non includere le raccomandazioni di remediation nel report finale.

**Risposta Corretta:** **C**
**Spiegazione:** Gestione disciplinata del tempo (time-boxing), documentazione continua e reportistica completa con remediation concrete sono i fattori chiave di successo nell'esame CPENT. A, B e D causano tipicamente fallimenti o perdita severa di punteggio.
