# Lab 02 — Capacity Planning, Regole `udev`, Stack PAM e Audit Firewall (LPIC-1/2)

## Obiettivi del Laboratorio (*Learn by Doing*)

In questo laboratorio pratico (Topic **200**, **201.3**, **210.2** e **212.1**) eseguirai quattro attività chiave richieste a un Linux Engineer LPIC-2:

1. **Capacity Planning**: raccogliere e interpretare metriche CPU, RAM e I/O disco con `vmstat`, `iostat`, `mpstat` e `sar`.
2. **Regole `udev` personalizzate**: ispezionare gli attributi `/sys` di un dispositivo con `udevadm info`, scrivere una regola in `/etc/udev/rules.d/` e verificarla con `udevadm test`.
3. **Hardening PAM**: configurare e testare una policy PAM sicura su un servizio/account di test (senza chiuderti fuori dal sistema!).
4. **Audit Rete e Firewall**: verificare i socket in ascolto con `ss` e configurare una policy firewall stateful con `iptables` o `nftables`.

---

## Prerequisiti

- Una VM Linux di laboratorio (Ubuntu/Debian o RHEL/Rocky) con privilegi `sudo`.
- **IMPORTANTE**: per la Parte 3 (PAM) e la Parte 4 (Firewall), tieni sempre aperta una **seconda sessione terminale di root** (`sudo -i`) come paracadute in caso di errori di configurazione!

---

## Parte 1 — Capacity Planning e Analisi Colli di Bottiglia

### Passo 1.1: Installazione di `sysstat`
```bash
sudo apt update && sudo apt install -y sysstat iotop
```

### Passo 1.2: Baseline di CPU, Memoria e I/O
Esegui i seguenti comandi osservando con attenzione le colonne critiche:

```bash
# 1. Memoria e CPU ogni 2 secondi per 5 campioni (ricorda: la prima riga è la media dal boot!)
vmstat 2 5

# 2. Statistiche dettagliate dischi (await e %util)
iostat -xz 2 3

# 3. Utilizzo CPU per singolo core
mpstat -P ALL 2 2

# 4. Raccolta live con sar (CPU -u, Memoria -r, Rete -n DEV)
sar -u 2 3
sar -r 2 3
```

### Passo 1.3: Generare un piccolo carico controllato I/O e osservarlo
In un secondo terminale, simula una scrittura sequenziale temporanea su `/tmp`:
```bash
dd if=/dev/zero of=/tmp/test_io.bin bs=1M count=512 oflag=direct
rm -f /tmp/test_io.bin
```
Mentre `dd` gira, esegui `iostat -xz 1 5` e `sudo iotop -oPa` nel primo terminale: identifica il processo `dd`, il picco di `wkB/s`, `await` e `%util`.

---

## Parte 2 — Scrittura e Test di una Regola `udev`

### Passo 2.1: Ispezionare gli attributi di un dispositivo a blocchi
Scegli un dispositivo presente sul sistema (es. `/dev/sda` oppure un loop device di test che puoi creare in sicurezza):

```bash
# Creiamo un file da 10 MB e lo colleghiamo come loop device sicuro per il lab
dd if=/dev/zero of=/tmp/disk_lab.img bs=1M count=10
sudo losetup -fP /tmp/disk_lab.img
LOOP_DEV=$(losetup -j /tmp/disk_lab.img | cut -d: -f1)
echo "Loop device assegnato: $LOOP_DEV"

# Ispeziona gli attributi udev e /sys del dispositivo
udevadm info -a -n "$LOOP_DEV" | head -n 40
```

### Passo 2.2: Creare la regola custom in `/etc/udev/rules.d/`
Crea il file `/etc/udev/rules.d/99-lpic-loop.rules` per creare il symlink `/dev/lpic_lab_disk` con permessi `0660` ogni volta che viene rilevato quel loop device:

```bash
LOOP_NAME=$(basename "$LOOP_DEV")
echo "ACTION==\"add|change\", SUBSYSTEM==\"block\", KERNEL==\"${LOOP_NAME}\", SYMLINK+=\"lpic_lab_disk\", MODE=\"0660\"" | sudo tee /etc/udev/rules.d/99-lpic-loop.rules
```

### Passo 2.3: Ricaricare, simulare e applicare le regole `udev`
```bash
sudo udevadm control --reload-rules
sudo udevadm test "/sys/block/$(basename "$LOOP_DEV")" 2>&1 | grep -E "lpic_lab_disk|99-lpic-loop"
sudo udevadm trigger --action=change "$LOOP_DEV"
ls -la /dev/lpic_lab_disk
```

Verifica che `/dev/lpic_lab_disk` sia un symlink verso il tuo `$LOOP_DEV`. Al termine pulisci:
```bash
sudo rm -f /etc/udev/rules.d/99-lpic-loop.rules
sudo udevadm control --reload-rules
sudo losetup -d "$LOOP_DEV"
rm -f /tmp/disk_lab.img
```

---

## Parte 3 — Configurazione e Verifica di uno Stack PAM

### Passo 3.1: Ispezionare lo stack PAM di `su` e `login`
Visualizza i file `/etc/pam.d/su` e `/etc/pam.d/common-auth` (o `/etc/pam.d/system-auth` su RHEL):

```bash
grep -vE '^\s*(#|$)' /etc/pam.d/su
```

Identifica la riga relativa a **`pam_wheel.so`** (solitamente commentata di default su Debian/Ubuntu):
```text
# auth required pam_wheel.so
```

### Passo 3.2: Limitare l'uso di `su` a un gruppo specifico (Hardening reale)
1. Crea un utente di test `labuser` e un gruppo `su_allowed`:
   ```bash
   sudo groupadd -f su_allowed
   sudo useradd -m -s /bin/bash labuser
   echo "labuser:LabPass2026!" | sudo chpasswd
   ```
2. Fai un backup di `/etc/pam.d/su`:
   ```bash
   sudo cp /etc/pam.d/su /etc/pam.d/su.bak
   ```
3. Aggiungi in `/etc/pam.d/su` (subito dopo `pam_rootok.so`) la riga:
   ```text
   auth required pam_wheel.so group=su_allowed
   ```
4. Testa come `labuser`:
   - Esegui `su - labuser` e da lì prova `su - root`: **deve fallire con `Permission denied`** anche conoscendo la password!
   - Aggiungi `labuser` al gruppo: `sudo usermod -aG su_allowed labuser`.
   - Rientra come `labuser` e riprova: ora PAM consente il tentativo di autenticazione.
5. Ripristina il file originale al termine del test:
   ```bash
   sudo mv /etc/pam.d/su.bak /etc/pam.d/su
   sudo userdel -r labuser && sudo groupdel su_allowed
   ```

---

## Parte 4 — Audit Socket (`ss`) e Firewall Stateful (`iptables` / `nftables`)

### Passo 4.1: Audit delle porte in ascolto
```bash
sudo ss -tulnp
```
Identifica ogni processo in ascolto su `0.0.0.0` o `::` (esposto in rete) rispetto a `127.0.0.1` (solo locale).

### Passo 4.2: Creazione e verifica di una catena firewall `iptables` di test
Per esercitarti senza rischiare di tagliare la connessione SSH, crea una catena custom `LPIC_AUDIT` e collegala a `INPUT`:

```bash
sudo iptables -N LPIC_AUDIT
sudo iptables -A LPIC_AUDIT -i lo -j ACCEPT
sudo iptables -A LPIC_AUDIT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
sudo iptables -A LPIC_AUDIT -p tcp --dport 22 -j ACCEPT
sudo iptables -A LPIC_AUDIT -p icmp --icmp-type echo-request -j LOG --log-prefix "LPIC_PING: "
sudo iptables -A LPIC_AUDIT -j RETURN

# Collega la catena all'inizio di INPUT e ispeziona contatori pacchetti/byte
sudo iptables -I INPUT 1 -j LPIC_AUDIT
sudo iptables -L LPIC_AUDIT -n -v --line-numbers
```

Invia 2 ping verso `127.0.0.1` o l'IP della VM, poi verifica i contatori con `sudo iptables -L LPIC_AUDIT -n -v` e i log del kernel con `dmesg | grep LPIC_PING`.

Ripulisci al termine:
```bash
sudo iptables -D INPUT -j LPIC_AUDIT
sudo iptables -F LPIC_AUDIT
sudo iptables -X LPIC_AUDIT
```

---

## Criteri di Verifica Finale

- [ ] Hai interpretato correttamente `si`/`so`/`wa` in `vmstat` e `await`/`%util` in `iostat`.
- [ ] Hai creato e verificato un symlink persistente via `/etc/udev/rules.d/` con `udevadm test` e `udevadm trigger`.
- [ ] Hai verificato il funzionamento di `pam_wheel.so` con `required` in `/etc/pam.d/su`.
- [ ] Hai verificato i contatori pacchetti e il logging di una regola stateful `iptables`.
