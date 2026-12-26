# 02 — IoT & Firmware Security Assessment

## 1. Obiettivi del Dominio CPENT

Il secondo dominio CPENT copre la valutazione della sicurezza dei dispositivi **Internet of Things (IoT)**, dall'analisi hardware e dell'immagine firmware fino all'ispezione dei binari embedded (ARM/MIPS) e dei protocolli di comunicazione radio e applicativi (MQTT, CoAP, BLE).

---

## 2. Architettura di un Dispositivo IoT e Interfacce Hardware

Un dispositivo embedded tipico integra un SoC (System-on-Chip), memoria flash non volatile (NOR/NAND), memoria RAM e interfacce di debug/manutenzione spesso lasciate accessibili sul PCB.

```text
+-------------------------------------------------------+
|                      PCB IoT                          |
|  +-----------+    SPI/I2C    +---------------------+  |
|  | SoC       |<------------->| Flash (Bootloader,  |  |
|  | (ARM/MIPS)|               | Kernel, RootFS)     |  |
|  +-----+-----+               +---------------------+  |
|        |                                              |
|   +----+-------------------+----------------------+   |
|   | UART (TX/RX/GND)       | JTAG / SWD (Debug)   |   |
|   +------------------------+----------------------+   |
+-------------------------------------------------------+
```

### Interfacce Hardware Principali per l'Acquisizione Firmware

| Interfaccia | Pin Principali | Scopo Tipico | Rischio di Sicurezza se Non Protetta |
| :--- | :--- | :--- | :--- |
| **UART** | TX, RX, GND (opz. VCC) | Console seriale di boot e diagnostica | Accesso diretto a shell di sistema o bootloader (es. U-Boot) |
| **SPI** | MOSI, MISO, SCLK, CS | Lettura/scrittura diretta su chip Flash | Estrazione completa del firmware in chiaro dalla memoria flash |
| **JTAG / SWD** | TDI, TDO, TCK, TMS, TRST | Debug hardware CPU, lettura registri/memoria | Ispezione dello stato di esecuzione e lettura di memorie protette |

### Mitigazioni Hardware
- Disabilitare fisicamente o logicamente JTAG/SWD in produzione (es. fusibili hardware / eFuse).
- Rimuovere i pin header UART dalle schede di produzione e disabilitare la console interattiva nel bootloader.
- Implementare **Secure Boot** con verifica crittografica delle firme del bootloader e del kernel.

---

## 3. Estrazione e Analisi del Firmware

Quando un'immagine firmware viene acquisita (dal sito del produttore, da un aggiornamento OTA o via dump hardware), la prima fase consiste nell'identificazione della struttura, dell'entropia e dei filesystem incorporati (SquashFS, JFFS2, CramFS, UBIFS).

### Comandi Standard di Analisi Statica

```bash
# Identificare tipo di file e architettura di base
file firmware.bin

# Analizzare le firme binarie presenti nell'immagine firmware
binwalk firmware.bin

# Estrarre i componenti riconosciuti in una directory dedicata
binwalk -e firmware.bin

# Valutare l'entropia per distinguere compressione da cifratura
binwalk -E firmware.bin

# Cercare stringhe leggibili (percorsi di configurazione, versioni, endpoint)
strings -n 8 firmware.bin | head -n 40
```

### Interpretazione dell'Entropia
- **Entropia bassa / variabile (0.2 - 0.7)**: codice non compresso, tabelle, stringhe in chiaro.
- **Entropia alta con picchi strutturati (0.85 - 0.95)**: sezioni compresse (gzip, LZMA, SquashFS) generalmente estraibili.
- **Entropia piatta vicina a 1.0 (~0.99)**: firmware cifrato o offuscato; richiede l'analisi del meccanismo di decifrazione nel bootloader o negli aggiornamenti precedenti.

---

## 4. Emulazione Firmware: QEMU vs FirmAE

Per valutare dinamicamente servizi e binari embedded senza possedere l'hardware fisico si ricorre all'emulazione.

### Modalità di Emulazione
1. **QEMU User-Mode (`qemu-arm-static`, `qemu-mipsel-static`)**: esegue un singolo binario compilato per ARM o MIPS all'interno di un ambiente `chroot` sul sistema host Linux x86_64.
2. **QEMU Full-System (`qemu-system-arm`, `qemu-system-mips`)**: emula l'intera architettura hardware, il kernel e il root filesystem.
3. **FirmAE / Firmadyne**: framework automatizzati basati su QEMU full-system che applicano patch al kernel e configurano interfacce di rete virtuali e NVRAM simulata per avviare interi firmware di router/gateway IoT.

```bash
# Verificare l'architettura e l'endianness di un binario estratto
readelf -h rootfs/bin/busybox

# Eseguire un binario ARM in user-mode tramite chroot (esempio didattico)
cp /usr/bin/qemu-arm-static rootfs/usr/bin/
chroot rootfs /usr/bin/qemu-arm-static /bin/busybox --help
```

### Tabella Comparativa: Quando Usare QEMU User-Mode vs Full-System / FirmAE

| Criterio | QEMU User-Mode | QEMU Full-System / FirmAE |
| :--- | :--- | :--- |
| **Velocità di Setup** | Rapida (pochi secondi) | Media/Alta (richiede kernel compatibile e NVRAM) |
| **Granularità** | Singolo binario/demone | Intero sistema operativo e stack di rete |
| **Dipendenze Hardware** | Limitata (manca NVRAM/periferiche reali) | Simula periferiche e interfacce di rete complete |
| **Caso d'Uso Ideale** | Analisi mirata di un binario CGI o servizio locale | Valutazione completa dell'interfaccia web e dei servizi di rete |

---

## 5. Architetture ARM e MIPS (Cenni Essenziali per Analisi Binaria)

Nei dispositivi IoT prevalgono architetture RISC come **ARM** (32/64 bit) e **MIPS** (Big-Endian `mipseb` o Little-Endian `mipsel`):

- **ARM (32-bit)**: registri `R0-R12` (generici), `SP` (`R13`), `LR` (`R14`, Link Register per l'indirizzo di ritorno), `PC` (`R15`, Program Counter). I primi 4 argomenti di funzione sono passati in `R0-R3`.
- **MIPS (32-bit)**: registri `$a0-$a3` (argomenti), `$v0-$v1` (valori di ritorno), `$sp` (stack pointer), `$ra` (return address). Caratteristica chiave è il **branch delay slot**: l'istruzione immediatamente successiva a un salto viene eseguita prima che il salto abbia effetto.

---

## 6. Protocolli IoT: MQTT, CoAP e BLE

### MQTT (Message Queuing Telemetry Transport)
- **Architettura**: modello Publish/Subscribe basato su Broker centrale (porte standard **1883** TCP in chiaro, **8883** TCP con TLS).
- **Aree di verifica**: accesso anonimo al broker, uso di wildcard (`#`, `+`) senza ACL per topic, assenza di cifratura TLS.
- **Hardening**: abilitare TLS 1.2+, autenticazione con certificati client (mTLS) o credenziali robuste, e applicare ACL granulari per singolo topic.

### CoAP (Constrained Application Protocol)
- **Architettura**: protocollo RESTful leggero progettato per dispositivi a risorse limitate, operante su **UDP porta 5683** (e **5684** con DTLS).
- **Aree di verifica**: discovery delle risorse (`/.well-known/core`) esposto senza controllo accessi, assenza di DTLS, esposizione a fattori di amplificazione UDP se mal configurato.
- **Hardening**: proteggere le comunicazioni con **DTLS** (o OSCORE) e limitare l'esposizione di CoAP alle sole reti interne fidate.

### BLE (Bluetooth Low Energy)
- **Architettura**: utilizza profili **GATT** (Generic Attribute Profile) organizzati in Services e Characteristics (identificati da UUID) con permessi di lettura, scrittura e notifica.
- **Aree di verifica**: modalità di pairing deboli (*Just Works* senza protezione MITM), caratteristiche GATT sensibili scrivibili senza autenticazione/cifratura, trasmissione di dati sensibili nei pacchetti di advertising.
- **Hardening**: adottare **LE Secure Connections (LESC)** con Numeric Comparison o Passkey Entry e richiedere link cifrato per tutte le caratteristiche critiche.

> **Trappola d'esame**: Un grafico di entropia piatta vicino a 1.0 in `binwalk -E` indica quasi certamente un'immagine **cifrata**, non semplicemente compressa. Inoltre, su architetture **MIPS**, verificare sempre l'**endianness** (`MSB` Big-Endian vs `LSB` Little-Endian) con `readelf -h` prima di scegliere l'emulatore QEMU (`qemu-mips` vs `qemu-mipsel`): un mismatch provoca errori immediati di esecuzione.

---

## 7. Checklist Rapida del Capitolo

- [ ] Verificare l'integrità, il formato e l'entropia del firmware prima dell'estrazione.
- [ ] Controllare architettura e endianness dei binari estratti con `file` e `readelf`.
- [ ] Verificare autenticazione, ACL e cifratura (TLS/DTLS/LESC) su MQTT, CoAP e BLE.
- [ ] Documentare raccomandazioni di hardening hardware (Secure Boot, disabilitazione JTAG/UART).
