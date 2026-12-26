# Dominio 1: Architettura IoT End-to-End & Hardware Layer (20%)

## 1. Architettura IoT End-to-End a 4/5 Livelli

Un sistema IoT di produzione separa nettamente le responsabilità tra il livello fisico sul campo e le piattaforme analitiche cloud.

```text
+-----------------------------------------------------------------------------+
|  [5] APPLICATION & BUSINESS LAYER                                           |
|      Dashboard Grafana, Alerting, ERP/MES, Mobile App, ML/Predictive Maint. |
+-----------------------------------------------------------------------------+
                                      ^
                                      | REST / WebSockets / gRPC / SQL
+-----------------------------------------------------------------------------+
|  [4] CLOUD INGESTION, DATA & DIGITAL TWIN LAYER                             |
|      IoT Broker (EMQX/AWS IoT/Azure IoT Hub), Time-Series DB, Device Shadow |
+-----------------------------------------------------------------------------+
                                      ^
                                      | MQTT over TLS (8883) / HTTPS / CoAP-DTLS
+-----------------------------------------------------------------------------+
|  [3] EDGE / GATEWAY LAYER                                                   |
|      Protocol Translation (Modbus/BLE/LoRa -> MQTT), Filtering, Store&Fwd   |
+-----------------------------------------------------------------------------+
                                      ^
                                      | BLE / Zigbee / LoRaWAN / RS-485 / CAN
+-----------------------------------------------------------------------------+
|  [2] NETWORK / CONNECTIVITY LAYER  &  [1] PERCEPTION / HARDWARE LAYER       |
|      MCU (ESP32/STM32/RP2040), Sensori (ADC/I2C/SPI), Attuatori (PWM/Relay) |
+-----------------------------------------------------------------------------+
```

### Ruolo Critico dei Livelli
- **Perception Layer**: trasduce grandezze fisiche (temperatura, vibrazione, pressione, corrente) in segnali elettrici e converte comandi digitali in azioni fisiche (motori, valvole, relè).
- **Edge/Gateway Layer**: riduce la banda WAN (aggregazione, deadbanding, anomaly detection locale), garantisce continuità operativa offline (*Store-and-Forward*) e isola i bus industriali non-IP dalla rete aziendale/Internet.

---

## 2. Sensori, Attuatori, ADC/DAC e PWM

### Analog-to-Digital Converter (ADC)
Un sensore analogico (es. termistore NTC, potenziometro, sensore 4–20 mA su shunt) produce una tensione continua $V_{in}$ che l'MCU campiona tramite ADC.

- **Risoluzione ($n$ bit)**: numero di livelli discreti $= 2^n$.
  - 10-bit (ATmega328P / Arduino Uno): $1024$ livelli.
  - 12-bit (ESP32, STM32F4, RP2040): $4096$ livelli.
  - 16/24-bit (ADC esterni I2C/SPI come `ADS1115` o `HX711` per celle di carico): alta precisione.
- **Step di quantizzazione (LSB)**:
  $$\text{LSB} = \frac{V_{\text{ref}}}{2^n - 1} \quad \text{(oppure } \frac{V_{\text{ref}}}{2^n}\text{)}$$
  *Esempio*: con $V_{\text{ref}} = 3.3\text{ V}$ e ADC a 12-bit, $\text{LSB} \approx \frac{3.3}{4095} \approx 0.806\text{ mV}$.
- **Teorema di Nyquist-Shannon**: per ricostruire un segnale di frequenza massima $f_{\max}$ senza aliasing, la frequenza di campionamento deve soddisfare $f_s \ge 2 \cdot f_{\max}$ (in pratica industriale $f_s \ge 5\text{–}10 \cdot f_{\max}$ + filtro anti-aliasing RC passa-basso).
- **Attenzione ai loop industriali 4–20 mA**: si preferisce 4–20 mA a 0–10 V su lunghe distanze perché la corrente è immune alle cadute di tensione del cavo e `0 mA` identifica immediatamente un cavo interrotto (*live zero*).

### Digital-to-Analog Converter (DAC) e PWM
- **DAC**: genera una tensione analogica reale (es. ESP32 ha 2 canali DAC 8-bit su GPIO25/26; STM32 fino a 12-bit) utile per audio o setpoint analogici 0–3.3 V.
- **PWM (Pulse Width Modulation)**: simula un segnale analogico variando il **Duty Cycle** ($D = \frac{T_{on}}{T_{period}} \times 100\%$) a frequenza fissa $f_{PWM}$.
  - Usato per dimming LED (1–5 kHz), controllo velocità motori DC tramite MOSFET/H-Bridge (15–25 kHz sopra la soglia udibile), posizionamento servomotori RC (50 Hz, impulso 1.0–2.0 ms).
  - La tensione media equivalente su carico filtrato è $V_{\text{avg}} = D \cdot V_{cc}$.

> **Trappola d'esame**: Un ADC a 12-bit su ESP32 non è lineare agli estremi (0–100 mV e 3.1–3.3 V) e ha rumore interno; per misure metrologiche o di precisione non basta "aumentare il sampling rate", serve calibrazione (eFuse `esp_adc_cal`), attenuazione corretta (`ADC_ATTEN_DB_11`) o un ADC esterno dedicato (es. `ADS1115`).

---

## 3. MCU vs SBC: Scelta della Piattaforma Hardware

| Criterio | MCU (ESP32, STM32, RP2040, nRF52) | SBC (Raspberry Pi 4/5, Jetson Nano, BeagleBone) |
| :--- | :--- | :--- |
| **Sistema Operativo** | Bare-metal o RTOS (FreeRTOS, Zephyr) | OS completo (Linux / Yocto / Ubuntu Core) |
| **Determinismo Real-Time** | Alto (microsecondi, interrupt deterministici) | Basso/Medio (senza patch `PREEMPT_RT`) |
| **Consumo Energetico** | 5 $\mu$A – 250 mA (ideale a batteria) | 2 W – 15 W (richiede alimentazione continua / PoE) |
| **Tempo di Boot** | < 100 ms | 10 – 45 secondi |
| **Memoria RAM / Flash** | 256 KB – 8 MB SRAM / 1–16 MB Flash | 512 MB – 8 GB RAM / MicroSD o eMMC |
| **Costo BOM (volumi)** | \$1 – \$6 | \$35 – \$150+ |
| **Casi d'Uso Tipici** | Nodi sensore, wearables, attuatori smart, telemetria LPWAN | Edge Gateway, Computer Vision, Docker, broker locale |

### Confronto Rapido tra MCU Principali
- **ESP32 / ESP32-S3 / ESP32-C6**: Wi-Fi + BLE integrati (C6 aggiunge Thread/Zigbee 802.15.4), dual-core fino a 240 MHz, supporto Secure Boot v2 e Flash Encryption. Ottimo rapporto prezzo/connettività; consumo in deep sleep ~10–20 $\mu$A.
- **STM32 (serie L4/U5/F4/H7)**: standard industriale automotive/medicale. Serie **L4/U5** ultra-low-power (< 1 $\mu$A in Shutdown), periferiche industriali avanzate (CAN-FD, timer motor control, ADC precisi), ecosistemi certificabili.
- **RP2040 / RP2350 (Raspberry Pi)**: dual Cortex-M0+ (o M33/RISC-V su RP2350), senza radio integrata (a meno della Pico W), punto di forza sono le **PIO (Programmable I/O)** state machines che implementano protocolli custom via hardware deterministico.

---

## 4. Bus di Comunicazione Hardware (Local / Field Buses)

| Bus | Fili Segnale | Topologia | Velocità Tipica | Distanza Max | Indirizzamento | Caso d'Uso Principale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **I2C** | 2 (`SDA`, `SCL`) | Multi-master / Multi-slave | 100 kHz / 400 kHz / 1 MHz | < 1 m (PCB) | Indirizzo 7-bit (o 10-bit) | Sensori ambientali (`BME280`), OLED, EEPROM, RTC |
| **SPI** | 4 (`MOSI`, `MISO`, `SCLK`, `CS`) | Single-master / Multi-slave (1 CS per slave) | 1 – 50+ MHz | < 30 cm (PCB) | Pin hardware Chip Select (`CS`) | Display TFT, memorie Flash, radio LoRa (`SX1276`), ADC veloci |
| **UART** | 2 (`TX`, `RX`) | Point-to-Point (asincrono) | 9600 – 921600 bps (fino a pochi Mbps) | < 2 m (TTL); fino a 1200 m via RS-485 | Nessuno (su RS-485 via Modbus) | Moduli GPS, modem LTE/NB-IoT (AT commands), debug console |
| **1-Wire** | 1 (`DQ`) + GND | Bus multi-drop (supporta Parasitic Power) | 16.3 kbps (Overdrive 142 kbps) | 50 – 100 m | ROM ID univoco a 64-bit | Sonde temperatura distribuite (`DS18B20`), iButton |
| **CAN** | 2 (`CAN_H`, `CAN_L`) differenziali | Bus multi-master lineare (terminazione 120 $\Omega$ agli estremi) | 125 kbps – 1 Mbps (CAN-FD fino a 8 Mbps) | 40 m @ 1 Mbps; 1 km @ 50 kbps | Message ID (priorità per arbitraggio bit-a-bit) | Automotive (OBD-II), robotica, automazione industriale |

### Dettagli Critici d'Esame sui Bus
1. **I2C Pull-Up Resistors**: `SDA` e `SCL` sono **open-drain**; richiedono resistori di pull-up esterni (tipicamente 4.7 k$\Omega$ a 3.3 V per 100 kHz, 2.2 k$\Omega$ per 400 kHz). Senza pull-up il bus resta bloccato a livello basso (`0 V`).
2. **SPI Modes (CPOL / CPHA)**: 4 modalità (Mode 0..3) determinate da *Clock Polarity* (livello a riposo) e *Clock Phase* (fronte di campionamento). Se master e slave usano mode diversi, i dati letti sono corrotti/shiftati.
3. **CAN Arbitration (CSMA/CR)**: non distruttiva. Il bit `0` (Dominant) vince sul bit `1` (Recessive). Pertanto un frame con **CAN ID numericamente più basso ha priorità più alta** (es. ID `0x100` batte `0x200` senza collisione distruttiva).

### Comandi Reali di Diagnostica Bus su Linux / SBC (Raspberry Pi)
```bash
# Scansionare dispositivi connessi sul bus I2C #1 (es. BME280 a 0x76, ADS1115 a 0x48)
i2cdetect -y 1

# Leggere il registro Chip-ID (0xD0) di un sensore BME280 all'indirizzo 0x76 (atteso: 0x60)
i2cget -y 1 0x76 0xD0

# Verificare interfacce SPI abilitate
ls -l /dev/spidev*

# Configurare e monitorare un bus CAN (SocketCAN) a 500 kbps
sudo ip link set can0 type can bitrate 500000
sudo ip link set can0 up
candump can0
cansend can0 123#DEADBEEF
```

> **Trappola d'esame**: Se una domanda descrive un bus su PCB con 8 sensori e solo 2 pin GPIO disponibili, la risposta è **I2C** (non SPI, che richiederebbe 3 pin condivisi + 8 pin CS = 11 pin). Se invece serve trasferire 20 Mbps verso un display o un modulo radio LoRa, la risposta è **SPI** (full-duplex, push-pull).

---

## 5. Power Budget, Deep Sleep & Autonomia Batteria

Progettare un nodo IoT a batteria richiede il calcolo rigoroso del **Power Budget** basato sul duty cycle operativo.

### Stati di Alimentazione di un MCU (es. ESP32 / STM32)
1. **Active Mode (CPU + Radio TX)**: 80 – 250 mA (picchi TX Wi-Fi fino a 350 mA; necessari condensatori di disaccoppiamento per evitare *brownout reset*).
2. **Modem Sleep / Light Sleep**: CPU in pausa, RAM preservata, risveglio rapido (~1–3 ms): 0.8 – 20 mA.
3. **Deep Sleep / Stop Mode**: CPU e radio spente, solo **RTC (Real-Time Clock)** e ULP (Ultra-Low-Power coprocessor) attivi: **5 – 20 $\mu$A**.
4. **Wake-up Sources**: Timer RTC, interrupt esterno GPIO (es. reed switch porta, accelerometro wake-on-motion), comparatore analogico.

### Formula di Calcolo del Power Budget
Dato un periodo totale $T$ suddiviso in stati $(I_k, t_k)$:
$$I_{\text{avg}} = \frac{\sum (I_k \cdot t_k)}{T}$$
$$\text{Autonomia (ore)} = \frac{C_{\text{batteria (mAh)}} \cdot \eta}{I_{\text{avg (mA)}}}$$
dove $\eta$ è il fattore di derating reale della batteria (tipicamente `0.70–0.85` per autoscarica, temperatura e tensione di cut-off).

#### Esempio Svolto (Tipico Scenario d'Esame)
Un sensore agricolo alimentato da batteria Li-SOCl2 da **2400 mAh** ($\eta = 0.80$) si sveglia ogni **1 ora (3600 s)**:
- **Active + Sensore + TX LoRaWAN**: $I_{\text{active}} = 60\text{ mA}$ per $t_{\text{active}} = 3\text{ s}$.
- **Deep Sleep**: $I_{\text{sleep}} = 0.015\text{ mA}$ (15 $\mu$A) per $t_{\text{sleep}} = 3597\text{ s}$.

Calcolo:
$$I_{\text{avg}} = \frac{(60 \times 3) + (0.015 \times 3597)}{3600} = \frac{180 + 53.955}{3600} \approx 0.065\text{ mA}$$
$$\text{Ore} = \frac{2400 \times 0.80}{0.065} \approx 29\,538\text{ ore} \approx 1230\text{ giorni} \approx \mathbf{3.37\text{ anni}}$$

### Codice Firmware C/ESP-IDF: Lettura Sensore + Deep Sleep
```c
#include "esp_sleep.h"
#include "driver/adc.h"

#define SLEEP_US (3600ULL * 1000000ULL) // 1 ora in microsecondi

void app_main(void) {
    adc1_config_width(ADC_WIDTH_BIT_12);
    adc1_config_channel_atten(ADC1_CHANNEL_6, ADC_ATTEN_DB_11);
    int raw = adc1_get_raw(ADC1_CHANNEL_6);

    // ... invio pacchetto tramite radio (es. LoRa / ESP-NOW / MQTT) ...

    // Configura risveglio da timer RTC ed entra in Deep Sleep
    esp_sleep_enable_timer_wakeup(SLEEP_US);
    esp_deep_sleep_start(); // Il risveglio esegue un reset pulito da app_main()
}
```

### Best Practice Hardware per Ultra-Low-Power
- Usa un **regolatore LDO a bassa corrente di quiescenza** ($I_q < 2\ \mu\text{A}$) o un **Buck converter** ad alta efficienza a bassi carichi; un comune `AMS1117` ha $I_q \approx 5\text{ mA}$ e svuoterebbe la batteria in 15 giorni vanificando il deep sleep dell'MCU!
- Spegni l'alimentazione dei sensori esterni tramite MOSFET P-channel (*load switch*) durante il deep sleep.
- Evita partitori resistivi di bassa impedenza connessi permanentemente alla batteria (usa resistenze nell'ordine dei M$\Omega$ o uno switch MOSFET per leggere `VBAT`).

> **Trappola d'esame**: Quando un nodo IoT in deep sleep consuma comunque 4–6 mA nonostante `esp_deep_sleep_start()`, la causa più probabile non è il codice, ma componenti esterni sempre alimentati sulla dev-board: **LED di power**, **bridge USB-UART** (`CP2102`/`CH340`) o un **LDO con alta quiescent current** (`AMS1117`).


---

## 6. Progettazione Elettrica & Protezione Segnali sul Campo

Quando un sistema IoT esce dal banco di laboratorio e entra in ambiente industriale o outdoor, l'affidabilità hardware dipende da dettagli di protezione spesso testati all'esame:

- **Decoupling Capacitors (Condensatori di Disaccoppiamento)**: posizionare condensatori ceramici da `100 nF` il più vicino possibile a ogni pin `VDD/GND` dell'MCU e un elettrolitico/tantalio da `100–470 uF` vicino al modulo radio (Wi-Fi/LTE-M) per assorbire i picchi di corrente impulsivi (350 mA–2 A) evitando *Brownout Reset*.
- **Protezione ESD e Sovratensioni**: diodi **TVS (Transient Voltage Suppressor)** su linee esposte (USB, RS-485, ingressi sensori esterni, pulsanti) per deviare scariche elettrostatiche (IEC 61000-4-2).
- **Isolamento Galvanico (Optoisolatori / Isolatori Digitali)**: obbligatorio quando l'MCU (3.3 V) pilota relè industriali 24 V/230 V o legge ingressi da PLC remoti per prevenire *ground loop* e danni da sovratensione.
- **Watchdog Hardware Esterno vs Interno**: un *External Watchdog Timer* (es. `TPL5010`) può resettare fisicamente l'alimentazione dell'MCU se il firmware entra in deadlock su un bus I2C bloccato (*clock stretching infinito*).

### Scenario Reale di Debugging: Bus I2C Bloccato Dopo Reset
Se l'MCU si riavvia a metà di una transazione I2C mentre uno slave sta tenendo `SDA` basso (`0 V`), al boot successivo il master rileva `BUS_BUSY` perenne. **Soluzione firmware standard**: prima di inizializzare la periferica I2C hardware, configurare `SCL` come GPIO output e generare **9 impulsi di clock manuali** seguiti da una condizione di `STOP`, forzando lo slave a rilasciare `SDA`.
