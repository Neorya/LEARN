# 03 — Memory Safety & Code Review

## Obiettivi del Modulo
- Comprendere il layout della memoria di un processo (stack, heap, segmenti dati e codice).
- Riconoscere i difetti di gestione della memoria nel codice C/C++ e le relative protezioni moderne del compilatore e del sistema operativo.
- Applicare criteri metodologici per la revisione, il porting e la verifica sicura di script Python e sorgenti C.

## 1. Layout della Memoria di un Processo

Un processo in esecuzione su architettura x86/x86_64 organizza il proprio spazio di indirizzamento virtuale in regioni distinte:

```
Indirizzi Alti
+---------------------------------------+
| Stack (cresce verso indirizzi bassi)  |  Variabili locali, frame di chiamata
+---------------------------------------+
|              ...                      |
+---------------------------------------+
| Heap (cresce verso indirizzi alti)    |  Allocazioni dinamiche (malloc/free)
+---------------------------------------+
| BSS / Data                            |  Variabili globali e statiche
+---------------------------------------+
| Text (.text)                          |  Codice macchina eseguibile (sola lettura)
+---------------------------------------+
Indirizzi Bassi
```

### Cause Radice dei Difetti di Memoria
- **Scrittura fuori dai limiti (Buffer Overflow)**: Copia di dati in un buffer di dimensione fissa senza verificare la lunghezza sorgente (es. uso di `strcpy`, `gets`, `sprintf`).
- **Use-After-Free / Double Free**: Accesso o rilascio ripetuto di aree heap già deallocate.
- **Integer Overflow**: Calcoli di dimensione che vanno in wrap-around, portando ad allocazioni insufficienti.

## 2. Protezioni Moderne di Compilatore e Sistema Operativo

| Protezione | Livello | Meccanismo Difensivo | Verifica su Linux |
| :--- | :--- | :--- | :--- |
| **DEP / NX (No-Execute)** | Hardware / OS | Impedisce l'esecuzione di codice da pagine di memoria dati (stack/heap) | Flag `GNU_STACK` (`readelf -l`) |
| **ASLR** | Sistema Operativo | Randomizza gli indirizzi base di stack, heap e librerie condivise | `/proc/sys/kernel/randomize_va_space` |
| **Stack Canaries** | Compilatore | Inserisce un valore sentinella prima dell'indirizzo di ritorno | Compilazione con `-fstack-protector-strong` |
| **PIE / RELRO** | Compilatore / Linker | Randomizza il binario principale e rende la GOT in sola lettura | Compilazione con `-fPIE -pie -Wl,-z,relro,-z,now` |

## 3. Revisione Sicura di Codice C e Python

### Esempio di Gestione Sicura dei Buffer in C
Sostituire funzioni prive di controllo sui limiti con varianti bounded e verificare sempre il valore di ritorno:

```c
#include <stdio.h>
#include <string.h>

void copy_label(char *dest, size_t dest_size, const char *src) {
    if (dest == NULL || src == NULL || dest_size == 0) {
        return;
    }
    snprintf(dest, dest_size, "%s", src);
}
```

### Revisione e Porting di Script Tecnici (Python 2 -> Python 3)
Durante un assessment o la manutenzione di strumenti di test, è frequente dover analizzare e aggiornare codice legacy:

| Aspetto | Comportamento Legacy (Python 2) | Standard Moderno (Python 3) |
| :--- | :--- | :--- |
| **Stringhe vs Byte** | `str` rappresentava sia testo sia byte | Distinzione netta tra `str` (Unicode) e `bytes` |
| **Socket I/O** | Accettava stringhe direttamente | Richiede esplicitamente `.encode()` / `.decode()` |
| **Librerie HTTP** | `urllib2`, `httplib` | `urllib.request`, `http.client`, `requests` |
| **Gestione Eccezioni** | `except Exception, e:` | `except Exception as e:` |

## 4. Verifica di Compilazione Sicura

```bash
# Compilazione C con protezioni moderne attive
gcc -O2 -Wall -Wextra -fstack-protector-strong -D_FORTIFY_SOURCE=2 -fPIE -pie -Wl,-z,relro,-z,now app.c -o app

# Controllo delle protezioni ELF sul binario compilato
readelf -l app | grep -E "GNU_STACK|GNU_RELRO"
```

> **Trappola d'esame**: Compilare o eseguire codice recuperato da repository esterni senza leggerne attentamente le dipendenze, le versioni di architettura (32-bit vs 64-bit) e la gestione della codifica porta spesso a errori silenziosi o comportamenti imprevisti. Analizzare sempre il sorgente riga per riga prima di ogni esecuzione in laboratorio.
