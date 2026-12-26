# 05 — Windows Privilege Model & Hardening

## Obiettivi del Modulo
- Comprendere l'architettura di sicurezza Windows: SID, Access Token, privilegi di sistema e ACL NTFS/Registry.
- Identificare le principali configurazioni errate di servizi, percorsi e chiavi di registro.
- Applicare controlli di audit e misure di hardening su workstation e server Windows.

## 1. Architettura dei Token e del Controllo Accessi Windows

Ogni processo Windows viene eseguito con un **Access Token** che contiene il Security Identifier (SID) dell'utente, i SID dei gruppi di appartenenza, il livello di integrità (Low, Medium, High, System) e l'elenco dei **Privilegi** assegnati.

```
+----------------------------------------------------------+
| Access Token del Processo                                |
| - User SID & Group SIDs                                  |
| - Integrity Level (Low / Medium / High / System)         |
| - Privileges (es. SeImpersonatePrivilege, SeDebug...)    |
+----------------------------+-----------------------------+
                             |
                             v
           [Security Reference Monitor (SRM)]
                             |
                             v
      Confronto con DACL dell'oggetto (File, Servizio, Chiave)
```

## 2. Principali Aree di Audit su Windows

| Area | Meccanismo Windows | Rischio Architetturale | Contromisura Difensiva |
| :--- | :--- | :--- | :--- |
| **Token Privileges** | Privilegi speciali assegnati ad account di servizio (es. `SeImpersonatePrivilege`) | Account di servizio compromessi possono abusare della delega di token locali | Usare Virtual Accounts / gMSA con privilegi minimi; limitare l'esposizione dei servizi web |
| **Permessi Servizi (SCM)** | ACL sul Service Control Manager e sul binario eseguito dal servizio | Modifica della configurazione o sostituzione del binario se scrivibile da utenti ordinari | Verificare le ACL con `sc sdshow` e `icacls`; rimuovere diritti di scrittura a gruppi generici |
| **Unquoted Service Paths** | Risoluzione dei percorsi con spazi privi di virgolette in `ImagePath` | Ricerca sequenziale dell'eseguibile nelle directory intermedie | Racchiudere sempre `ImagePath` tra virgolette doppie e blindare le ACL delle directory |
| **Registry & AutoRuns** | Chiavi di avvio automatico (`Run`, `RunOnce`, `AlwaysInstallElevated`) | Esecuzione di codice non autorizzato all'avvio o installazioni MSI elevate | Disabilitare `AlwaysInstallElevated` via GPO; proteggere le chiavi HKLM con ACL strette |
| **Scheduled Tasks** | Attività pianificate eseguite come `SYSTEM` o account amministrativi | Script o binari referenziati modificabili da utenti non privilegiati | Audit periodico delle directory target e separazione degli account di esecuzione |

## 3. Comandi di Audit Difensivo (PowerShell / CMD)

```powershell
# Verifica identità, gruppi e privilegi del token corrente
whoami /all

# Inventario dei servizi con percorso di esecuzione
Get-CimInstance Win32_Service | Select-Object Name, StartMode, State, PathName

# Verifica delle ACL su un eseguibile o una directory di servizio
icacls "C:\Program Files\AppService\service.exe"

# Controllo dello stato della policy AlwaysInstallElevated
reg query HKLM\SOFTWARE\Policies\Microsoft\Windows\Installer /v AlwaysInstallElevated
```

## 4. Confronto Account di Servizio Windows

| Tipo di Account | Gestione Password | Livello di Isolamento | Raccomandazione |
| :--- | :--- | :--- | :--- |
| **LocalSystem** | Gestita dal sistema | Privilegi massimi locali | Evitare per applicazioni esposte in rete |
| **NetworkService / LocalService** | Gestita dal sistema | Privilegi ridotti | Preferibile per servizi locali standard |
| **gMSA (Group Managed Service Account)** | Rotazione automatica in AD | Alto, specifico per servizio | Standard raccomandato in ambienti Active Directory |

> **Trappola d'esame**: Un binario di servizio con permessi di sola lettura può comunque essere a rischio se il percorso non è racchiuso tra virgolette e una delle directory intermedie è scrivibile, oppure se le ACL del servizio stesso permettono la riconfigurazione del parametro `binPath`. Verificare sempre entrambi gli aspetti (permessi NTFS e ACL del servizio).

## 5. Checklist di Hardening Windows
1. Applicare il principio del minimo privilegio a tutti i servizi di terze parti, evitando `LocalSystem` quando non indispensabile.
2. Assicurarsi che tutti i percorsi dei servizi contenenti spazi siano racchiusi tra virgolette.
3. Disabilitare `AlwaysInstallElevated` sia in `HKLM` sia in `HKCU`.
4. Abilitare UAC al massimo livello e applicare controlli AppLocker / WDAC per limitare l'esecuzione di binari non firmati.
