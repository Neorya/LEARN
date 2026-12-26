# 02 — Hardware, Media Acquisition & Verification

> **Peso indicativo d'esame**: ~20% (scritto + fase iniziale obbligatoria nei Practical Test Media).
> **Obiettivo**: Comprendere le differenze critiche tra HDD, SSD e NVMe in ambito forense (incluso TRIM), utilizzare correttamente write blocker hardware e software, acquisire immagini bitstream (RAW/E01/AFF4), verificare l'integrità crittografica e individuare aree nascoste del disco (HPA/DCO).

---

## 1. Architettura dei Supporti di Memorizzazione: HDD vs SSD/NVMe

Comprendere come i dati vengono scritti fisicamente è fondamentale per spiegare perché un dato può essere recuperato (o andato perso definitivamente).

| Caratteristica | **HDD (Hard Disk Drive)** | **SSD / NVMe (Flash NAND)** |
| :--- | :--- | :--- |
| **Tecnologia** | Piatti magnetici rotanti, testine R/W, geometria CHS/LBA. | Celle NAND Flash (SLC/MLC/TLC/QLC) gestite da controller **FTL** (*Flash Translation Layer*). |
| **Eliminazione file** | Vengono rimossi solo i puntatori nel file system; i dati restano in *unallocated space* finché sovrascritti. | Il SO invia il comando **TRIM** (SATA) / **UNMAP** (SCSI) / **Deallocate** (NVMe); il controller può azzerare le pagine via **Garbage Collection (GC)** autonomamente. |
| **Wear Leveling** | Non presente. | Il controller sposta blocchi fisici per uniformare l'usura delle celle, alterando la corrispondenza LBA <-> blocco fisico. |
| **Rischio di alterazione a disco alimentato** | Basso se collegato a write blocker (nessuna riscrittura autonoma). | **Alto**: anche con un write blocker collegato, se l'SSD riceve alimentazione può eseguire **Background Garbage Collection** e distruggere blocchi già marcati da TRIM! |
| **Over-Provisioning** | Non presente (solo settori di riserva per riallocazione). | 7%–28% di spazio NAND non esposto via LBA, contenente residui non acquisibili con imaging logico/LBA standard. |

> **Trappola d'esame**: Un **Hardware Write Blocker** blocca i comandi di scrittura provenienti dal sistema host verso l'SSD, ma **NON impedisce** al firmware interno dell'SSD di eseguire *Garbage Collection* autonoma su blocchi già marcati con TRIM una volta alimentato. Per questo gli SSD vanno acquisiti il più rapidamente possibile e, in caso di evidenze critiche su TRIM, documentati con estrema attenzione.

### Geometria del Disco: CHS vs LBA e Settori 512B vs 4Kn
- **CHS (Cylinder-Head-Sector)**: indirizzamento storico (limite ~8.4 GB su BIOS legacy).
- **LBA (Logical Block Addressing)**: indirizzamento lineare da settore `0` a `N-1`.
- **Dimensione settore**: storicamente **512 byte**; i dischi moderni **Advanced Format (AF)** usano settori fisici da **4096 byte (4 KiB)**:
  - **512e (512-byte emulation)**: 4096B fisici, emulati come 512B logici verso il SO.
  - **4Kn (4K native)**: 4096B sia fisici che logici.

---

## 2. Write Blockers: Hardware vs Software

Il **Write Blocker** è il dispositivo (o driver) che intercetta e blocca qualsiasi comando di scrittura (`WRITE`, `FORMAT`, `TRIM`, ecc.) inviato al supporto di evidenza, lasciando passare solo i comandi di lettura (`READ`, `IDENTIFY`).

```
[Evidence Drive] ===(SATA/NVMe/USB)===> [HARDWARE WRITE BLOCKER] ===(USB3/PCIe)===> [Forensic Workstation]
                                         (Blocca WRITE/TRIM/FORMAT)                  (dc3dd / FTK Imager)
```

### Confronto: Hardware vs Software Write Blocker

| Aspetto | **Hardware Write Blocker** (es. Tableau T8u/T35u, WiebeTech) | **Software Write Blocker** (es. Linux `blockdev --setro`, Registry `WriteProtect`) |
| :--- | :--- | :--- |
| **Livello di protezione** | Fisico/Firmware sul bus (SATA, SAS, NVMe, USB, FireWire). | Livello OS / Kernel / Driver. |
| **Affidabilità forense** | **Gold Standard** (raccomandato ISFCE/SWGDE per ogni acquisizione dead-box). | Secondaria; utilizzabile solo se hardware non disponibile o in ambienti controllati (es. live boot Linux forense come CAINE/PALADIN). |
| **Protezione al boot** | Protegge anche durante il POST/BIOS/UEFI. | Non protegge prima del caricamento del driver OS. |
| **Validazione** | Testato regolarmente secondo specifiche **NIST CFTT**. | Dipende dalla configurazione del kernel e dai mount options (`ro,noexec,noload`). |

```bash
# Esempio: Software write-blocking su Linux (prima di accedere al device)
sudo blockdev --setro /dev/sdb
sudo blockdev --getro /dev/sdb    # Deve restituire 1 (read-only)

# Mount forense rigoroso (sola lettura, evita replay del journal ext4/NTFS!)
sudo mount -o ro,noexec,noload,show_sys_files /dev/sdb1 /mnt/evidence
```

> **Trappola d'esame**: Montare una partizione ext4 o NTFS in modalità `-o ro` **senza** `noload` (su ext3/4) o `norecovery` (su XFS) può comunque causare il **replay del journal** da parte del kernel Linux, modificando l'evidenza originale!

---

## 3. Tipologie di Acquisizione e Formati di Immagine Forense

### Tipi di Acquisizione
1. **Physical (Bitstream / Bit-for-Bit) Acquisition**: copia ogni singolo settore indirizzabile del disco fisico (da LBA 0 fino all'ultimo settore), includendo MBR/GPT, tabelle partizioni, spazio non allocato (*unallocated*), slack space e partizioni eliminate. **È lo standard richiesto dal CCE**.
2. **Logical Acquisition**: copia solo file e cartelle visibili a livello di file system montato (es. AD1, L01). Non cattura unallocated space né file eliminati; usata solo in casi particolari (es. cloud, server enterprise non spegnibili, dispositivi cifrati live).
3. **Sparse / Targeted Acquisition**: copia solo un sottoinsieme mirato di artefatti/file (es. triage con KAPE).
4. **Live Acquisition (RAM + Disk)**: eseguita a sistema acceso quando è presente **Full Disk Encryption (BitLocker, FileVault, LUKS)** o per catturare evidenze volatili (RAM, processi, connessioni di rete) secondo l'**Order of Volatility (RFC 3227)**.

### Order of Volatility (RFC 3227) — dal più volatile al meno volatile
1. Registri CPU e Cache
2. Memoria RAM, routing table, ARP cache, tabella processi, statistiche kernel
3. File system temporanei (`/tmp`, swap/pagefile)
4. Dati su disco fisso (HDD/SSD)
5. Log remoti e dati di monitoraggio
6. Configurazione fisica e topologia di rete
7. Media di archiviazione / backup offline (nastri, dischi esterni, CD/DVD)

### Confronto Formati di Immagine Forense

| Formato | Estensione | Metadati Integrati | Compressione | Hash Integrato | Quando Usarlo |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **RAW / dd** | `.dd`, `.raw`, `.img`, `.001` | No (file log separato) | No | No (file `.md5`/`.sha256` esterno) | Massima compatibilità universale, analisi hex diretta, tool CLI Linux/TSK. |
| **E01 (EnCase / EWF)** | `.E01`, `.E02`... | **Sì** (Case #, Examiner, Notes, Date) | Sì (zlib) | **Sì** (MD5/SHA-1 + CRC per chunk) | **Standard de facto** in tribunale e nei laboratori (FTK, EnCase, X-Ways, Autopsy). |
| **Ex01 (EWF2)** | `.Ex01` | Sì (estesi) | Sì (migliorata) | Sì (MD5/SHA-1/SHA-256 + encryption) | Grandi volumi moderni, supporto cifratura nativa dell'immagine. |
| **AFF4** | `.aff4` | Sì (RDF/Turtle) | Sì (Snappy/LZ4) | Sì (SHA-256/SHA-512) | Standard aperto moderno per imaging ad alte prestazioni e memory forensics. |

---

## 4. Comandi CLI Reali di Acquisizione Forense

### `dc3dd` (Enhanced `dd` sviluppato dal DoD Cyber Crime Center)
Preferito al `dd` classico perché integra hashing on-the-fly, logging strutturato, gestione errori e splitting:
```bash
sudo dc3dd if=/dev/sdb of=/mnt/case01/evidence_01.raw \
  hash=md5 hash=sha256 \
  log=/mnt/case01/acquisition_dc3dd.log \
  hlog=/mnt/case01/hashes.log \
  rec=on conv=noerror,sync bs=512
```
- `hash=md5 hash=sha256`: calcola entrambi gli hash durante la lettura in un unico passaggio.
- `rec=on` (o `conv=noerror,sync`): in caso di **bad sector**, non interrompe l'imaging ma riempie il settore illeggibile con zeri (`0x00`) preservando l'allineamento esatto degli LBA successivi.
- `ofs=/mnt/case01/evidence_01.000 ofsz=2G`: divide l'immagine RAW in segmenti da 2 GiB.

### `ewfacquire` (Acquisizione in formato E01 — `libewf`)
```bash
sudo ewfacquire -t /mnt/case01/evidence_01 \
  -C "CASE-2026-042" \
  -D "Seagate 500GB SATA SN:Z3T12345" \
  -E "ITEM-01" \
  -e "Mario Rossi, CCE" \
  -N "Acquisito via Tableau T8u Write Blocker" \
  -f encase6 -c fast -S 2GiB -d sha256 -u /dev/sdb
```
- `-t`: prefisso file target (genererà `evidence_01.E01`, `.E02`...).
- `-f encase6`: formato E01 compatibile con tutti i principali tool forensi.
- `-c fast`: compressione veloce senza perdita (*lossless*).
- `-d sha256`: aggiunge digest SHA-256 oltre all'MD5 standard EWF.

### Verifica di un'Immagine E01 (`ewfverify` / `ewfinfo`)
```bash
ewfinfo /mnt/case01/evidence_01.E01
ewfverify /mnt/case01/evidence_01.E01
```

---

## 5. Verifica Crittografica (Hashing): MD5, SHA-1, SHA-256

L'hashing crittografico funge da **"impronta digitale matematica"** (*digital fingerprint*) dell'evidenza. Anche il cambiamento di un singolo bit provoca un output completamente diverso (*avalanche effect*).

| Algoritmo | Lunghezza Digest | Stato Forense Attuale |
| :--- | :---: | :--- |
| **MD5** | 128 bit (32 hex char) | Vulnerabile a collisioni intenzionali (*chosen-prefix*), ma ancora ampiamente usato come **hash di controllo secondario** e per legacy lookup (es. NSRL RDS). |
| **SHA-1** | 160 bit (40 hex char) | Deprecato crittograficamente (collisioni SHAttered), usato come legacy nei formati E01. |
| **SHA-256** | 256 bit (64 hex char) | **Standard forense primario raccomandato** (collision-resistant, richiesto per integrità legale moderna). |

### Best Practice di Verifica Hash (CCE)
- Calcolare **almeno due algoritmi** (es. **MD5 + SHA-256**): la probabilità di una collisione simultanea su entrambi è computazionalmente nulla.
- Verificare l'hash in **3 momenti distinti**:
  1. **Acquisition Hash**: calcolato durante la lettura del supporto sorgente.
  2. **Verification Hash**: ricalcolato leggendo l'immagine appena creata (deve combaciare al 100%).
  3. **Pre-Analysis / Working Copy Hash**: verificato prima di iniziare l'analisi sulla copia di lavoro (*Working Copy*), mantenendo la *Master Copy* sigillata in archivio.

---

## 6. Aree Nascoste del Disco: HPA e DCO

I dischi ATA/SATA possono nascondere interi intervalli di settori al sistema operativo e al BIOS tramite funzionalità firmware standard:

| Area Nascosta | Nome Completo | Scopo Originario | Rilevamento e Impatto Forense |
| :--- | :--- | :--- | :--- |
| **HPA** | *Host Protected Area* (ATA-4) | Partizioni di recovery OEM, utility diagnostiche del produttore. | Modifica il valore `MAX LBA` riportato dal comando `IDENTIFY DEVICE`. Se non rimossa temporaneamente, un imaging standard **salta** l'HPA! |
| **DCO** | *Device Configuration Overlay* (ATA-6) | Permette ai produttori di limitare artificialmente capacità e feature (es. nascondere la presenza stessa di HPA o SMART). | Opera a livello più profondo dell'HPA: può ridurre la capacità apparente e **nascondere l'esistenza dell'HPA**. |
| **AMAX** | *Accessible Max Address* (ACS-3) | Sostituisce HPA/DCO nei dischi SATA moderni. | Gestito tramite comandi `SET ACCESSIBLE MAX ADDRESS`. |

### Rilevamento HPA/DCO su Linux (`hdparm` e `disk_stat`)
```bash
# Verifica presenza HPA (confrontare i due valori: se differiscono, esiste un'HPA!)
sudo hdparm -N /dev/sdb
# Esempio output con HPA attiva:
# max sectors = 976771055/976773168, HPA is enabled

# Verifica presenza DCO
sudo hdparm --dco-identify /dev/sdb

# Strumento The Sleuth Kit dedicato
disk_stat /dev/sdb
```

> **Trappola d'esame**: Un **Hardware Write Blocker** normalmente blocca il comando ATA necessario per disabilitare temporaneamente l'HPA (`SET MAX ADDRESS`). Alcuni write blocker forensi avanzati (es. Tableau) offrono un'opzione specifica *"HPA/DCO Read-Only Access"* o una procedura dedicata documentata per leggere l'HPA senza alterare permanentemente il disco (impostando il bit `volatile` su `SET MAX ADDRESS`, che ripristina l'HPA al successivo power-cycle).
