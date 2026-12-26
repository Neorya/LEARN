# 05 — ICS Incident Response, Containment & Recovery

## 1. Peculiarità dell'Incident Response in Ambienti ICS/OT

Il ciclo classico di Incident Response (**Preparation → Identification → Containment → Eradication → Recovery → Lessons Learned**) si applica anche agli ICS, ma ogni fase deve integrare i vincoli di **Safety**, **processo continuo** e **collaborazione interdisciplinare** tra team Cyber (IT/OT) e ingegneri di impianto (Operations).

### Il Ruolo del Collection Management Framework (CMF)
Uno dei concetti cardine di SANS ICS515 / GIAC GRID è il **Collection Management Framework (CMF)**: una matrice vivente che mappa **dove** esistono i dati di visibilità, **cosa** registrano, **per quanto tempo** vengono conservati e **come** accedervi rapidamente durante un incidente.

| Livello Purdue | Asset / Sorgente | Tipo di Dato / Artefatto | Retention | Metodo di Raccolta Sicuro |
| :---: | :--- | :--- | :---: | :--- |
| **3.5 (IDMZ)** | Firewall IDMZ / VPN | Sessioni IT↔OT, autenticazioni remote | 90 giorni | Syslog centrale / export CLI |
| **3 (Ops)** | Sensore NSM (Zeek) | Metadati protocolli ICS (`conn`, `modbus`, `dnp3`) | 30 giorni | Query su sensore / export archivio |
| **3 (Ops)** | Historian | Serie temporali variabili fisiche di processo | 1+ anno | Query read-only su replica DMZ |
| **3 (Ops)** | Engineering Workstation | File progetto PLC, log software engineering | Locale | Copia read-only + hash SHA-256 |
| **2 (Sup)** | HMI / SCADA Server | Log allarmi operatore, connessioni, processi | 14–30 gg | Raccolta live a basso impatto |
| **1 (Ctrl)** | PLC / RTU / SIS | Diagnostic buffer, stato selettore chiave, logica | Volatile | Lettura assistita da ingegnere OT |

> **Trappola d'esame**: Il CMF **non** è un software o un SIEM: è uno strumento di pianificazione e documentazione che risponde alla domanda *"Se accade un incidente sul processo X, quali sorgenti ci danno visibilità e quali gap dobbiamo colmare prima?"*.

---

## 2. Analisi di Software Sospetto in Ambito OT

Quando si individua un eseguibile o uno script sospetto su una EWS, un Jump Host o un'HMI, l'analisi in ambito GRID segue criteri precisi:
1. **Isolamento del campione**: trasferire il file su una workstation di analisi completamente disconnessa dalla rete OT (mai caricare file proprietari o binari ICS su servizi pubblici online senza autorizzazione, per evitare leak di configurazioni di impianto).
2. **Triage statico iniziale**:
   - Calcolo hash crittografico (`sha256sum`) per catena di custodia.
   - Estrazione stringhe e metadati per verificare riferimenti a **protocolli industriali** (es. `Modbus`, `DNP3`, `OPC`, porte `502`, `20000`, `102`), librerie vendor (Siemens, Rockwell, Schneider) o file di progetto PLC.
3. **Valutazione dell'impatto sul processo**: distinguere tra un artefatto IT generico (che impatta la disponibilità del sistema operativo Windows) e un componente **ICS-aware** progettato per interagire con controller o protocolli di campo.

```bash
# Triage statico sicuro su campione isolato in laboratorio offline
sha256sum /tmp/isolated_sample/artifact.bin
file /tmp/isolated_sample/artifact.bin
strings -n 6 /tmp/isolated_sample/artifact.bin | grep -iE "modbus|dnp3|s7comm|opc|triconex|502|20000|2404"
```

---

## 3. Strategie di Containment Sicuro in OT

In IT il contenimento spesso equivale a "scollegare subito la macchina dalla rete". In OT, scollegare arbitrariamente un server SCADA, un PLC o un link di rete può causare la perdita di controllo del processo o uno shutdown di emergenza pericoloso.

### Opzioni di Containment Graduale (Dalla Meno alla Più Impattante)
| Strategia | Descrizione | Quando Applicarla |
| :--- | :--- | :--- |
| **1. Isolamento del confine IT/OT (IDMZ)** | Bloccare le regole firewall in Level 3.5 (disabilitare accessi remoti/VPN/RDP dall'enterprise). | **Prima scelta** quando l'attacco proviene da IT (Stage 1) e l'impianto può operare in autonomia locale. |
| **2. Micro-segmentazione selettiva** | Bloccare solo IP sorgenti compromessi o porte di scrittura verso PLC, lasciando passare la telemetria critica. | Quando un'HMI o EWS è sospetta ma il processo deve restare monitorato. |
| **3. Passaggio a controllo manuale / ridondanza** | Trasferire la conduzione su HMI di backup o modalità manuale locale supervisionata dagli operatori. | Prima di isolare un nodo di Level 2 compromesso. |
| **4. Shutdown controllato dell'impianto** | Fermata sicura pianificata con gli ingegneri di processo (mai "staccare la spina"). | **Ultima risorsa**, se l'integrità del controllo o del SIS non è più garantibile. |

> **Trappola d'esame**: Disconnettere il collegamento tra Level 4 (IT) e Level 3 (OT) all'IDMZ è generalmente la misura di contenimento più sicura ed efficace se l'impianto è progettato per funzionare temporaneamente in modalità *islanded* (isolata dall'IT).

---

## 4. Eradication e Recovery Sicuro (Firmware, Logica Ladder, HMI)

Il ripristino in ambiente ICS richiede rigore ingegneristico per evitare di reintrodurre configurazioni alterate o di danneggiare apparecchiature fisiche.

### Sequenza di Recovery Verificato
1. **Validare i Golden Backup offline**: verificare integrità (hash) di immagini HMI/EWS, firmware certificati dal vendor e progetti PLC/SIS archiviati offline (air-gapped).
2. **Ricostruire prima gli strumenti di gestione (EWS / Jump Host)**: non collegare mai una EWS compromessa a un PLC appena ripristinato.
3. **Verificare e ripristinare firmware e logica PLC/SIS**:
   - Confermare la firma/checksum del firmware rilasciato dal vendor.
   - Eseguire il *Download* della logica Ladder/Structured Text certificata solo in finestra controllata con l'ingegnere di processo.
   - Riportare il selettore hardware del PLC/SIS in posizione **`RUN`**.
4. **Ripristino graduale della connettività e monitoraggio intensivo**: riattivare prima i flussi interni essenziali, monitorare con sensori NSM passivi (Zeek/Suricata) per confermare assenza di traffico anomalo, poi ripristinare selettivamente i servizi IDMZ.

### Verifica Integrità Post-Recovery (Esempio Pratico)
```bash
# Confronto crittografico tra Golden Backup offline e configurazione ripristinata
sha256sum -c /mnt/offline_golden_backups/plc_projects.sha256
```

---

## 5. Lessons Learned e Miglioramento Continuo (Ritorno alla Sliding Scale)

Al termine dell'incidente, il team GRID trasforma le evidenze raccolte in miglioramenti architetturali durevoli:
- Aggiornare il **CMF** colmando i gap di visibilità emersi (es. aggiungere porte SPAN/TAP su segmenti Level 2 ciechi).
- Rafforzare l'**Architecture** (es. rimuovere connessioni dirette IT→OT, separare fisicamente il SIS, introdurre Data Diode per lo Historian).
- Condurre **Tabletop Exercises** congiunte tra team Cyber e Operations per testare le procedure di contenimento e operatività manuale.
