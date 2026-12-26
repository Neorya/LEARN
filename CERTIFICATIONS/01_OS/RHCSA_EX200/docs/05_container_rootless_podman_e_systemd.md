# Capitolo 05 — Container Rootless con Podman e Integrazione Systemd

Il dominio **Manage containers** è uno degli argomenti più caratteristici di **RHEL 9 EX200**. Red Hat non usa Docker: l'intero ecosistema container su RHEL 9 ruota intorno a **Podman**, **Skopeo**, **Buildah** e all'integrazione nativa con **`systemd --user`** (tramite `podman generate systemd` e, da RHEL 9.2+, **Quadlet**).

---

## 1. Architettura OCI: Podman Rootless vs Docker

Podman (*Pod Manager*) è compatibile al 100% con lo standard **OCI (Open Container Initiative)** e con la CLI di Docker, ma ha un'architettura radicalmente più sicura e integrata con Linux:

| Caratteristica | Docker Engine | Podman (RHEL 9) |
| :--- | :--- | :--- |
| **Architettura** | Client-Server con **demone `dockerd` permanente come `root`** | **Daemonless**: ogni container è un processo figlio diretto (`fork/exec`) supervisionato da `conmon` |
| **Modalità Rootless** | Opzionale/secondaria | **Nativa e di prima classe**: utenti non privilegiati eseguono container senza mai ottenere privilegi `root` sull'host |
| **User Namespaces** | Non attivo di default | Attivo automaticamente (`/etc/subuid`, `/etc/subgid`): `UID 0` nel container mappa sull'UID non privilegiato dell'utente sull'host |
| **Integrazione Systemd** | Gestita dal demone (`--restart=always`) | Gestita direttamente da **`systemd`** (unit di sistema o utente + `loginctl enable-linger`) |
| **Storage locale rootless** | `/var/lib/docker` (root) | `~/.local/share/containers/storage/` (isolato per singolo utente!) |

```mermaid
flowchart TD
    USR["Utente Linux non privilegiato (es. walhalla, UID 1005)"] -->|"ssh walhalla@node1 (NO su -!)"| SD["systemd --user (con loginctl enable-linger)"]
    SD -->|"Avvia al boot senza login"| POD["Podman / conmon (User Namespace)"]
    POD -->|"Bind mount :Z (SELinux container_file_t)"| VOL["Directory Host (~/container_data)"]
    POD -->|"slirp4netns / pasta (Porte > 1024)"| NET["Host Port 8080 -> Container Port 80"]
```

> [!CAUTION]
> **REGOLA CRITICA PER L'ESAME EX200: MAI USARE `su - utente` PER PODMAN + SYSTEMD --USER!**
> Quando passi a un utente con `su - utente` o `sudo -u utente -i`, **non viene creata una sessione PAM `systemd-logind` completa** e le variabili `XDG_RUNTIME_DIR=/run/user/<UID>` e `DBUS_SESSION_BUS_ADDRESS` non sono inizializzate. Risultato: `systemctl --user` fallisce con `Failed to connect to bus: No medium found`!
> **Soluzione obbligatoria**: accedi sempre come quell'utente tramite **`ssh utente@localhost`** (oppure `ssh utente@node1`).

---

## 2. Installazione, Registri (`registries.conf`) e `skopeo`

```bash
# Installa il meta-pacchetto container-tools (include podman, buildah, skopeo, slirp4netns, fuse-overlayfs)
dnf install -y container-tools
```

### 2.1 Configurazione dei Registri
- Configurazione globale: `/etc/containers/registries.conf`
- Configurazione per singolo utente (sovrascrive quella globale): `~/.config/containers/registries.conf`

Esempio di `~/.config/containers/registries.conf` per aggiungere un registry interno dell'esame (anche HTTP non sicuro `insecure = true`):
```toml
unqualified-search-registries = ["registry.example.com", "registry.access.redhat.com"]

[[registry]]
location = "registry.example.com:5000"
insecure = true
```

### 2.2 `skopeo` (Ispezione Immagini Remota)
`skopeo` permette di ispezionare manifest, tag, variabili d'ambiente e porte esposte di un'immagine su un registry **senza scaricarla** (e di copiare immagini tra registri):
```bash
skopeo inspect docker://registry.example.com/ubi9/httpd-24:latest
# Se il registry usa certificato self-signed / HTTP:
skopeo inspect --tls-verify=false docker://registry.example.com:5000/myapp:1.0
```

---

## 3. Ciclo di Vita Container e Immagini con Podman

Eseguiti come **utente regolare** (via `ssh utente@localhost`):

```bash
# 1. Login al registry (credenziali salvate in ${XDG_RUNTIME_DIR}/containers/auth.json)
podman login registry.example.com -u admin -p RedHat123
# (aggiungi --tls-verify=false se registry HTTP/self-signed)

# 2. Ricerca e download immagine
podman search httpd
podman pull registry.example.com/ubi9/httpd-24:latest
podman images

# 3. Avvio container detached (-d), nome (--name), port mapping (-p), env (-e), volume (-v)
podman run -d \
    --name web-prod \
    -p 8080:8080 \
    -e APP_ENV=production \
    -v /home/walhalla/webdata:/var/www/html:Z \
    registry.example.com/ubi9/httpd-24:latest

# 4. Ispezione, log ed esecuzione comandi interni
podman ps -a
podman logs -f web-prod
podman exec -it web-prod /bin/bash
podman inspect web-prod --format '{{.State.Status}} {{.NetworkSettings.Ports}}'

# 5. Arresto, rimozione container e pulizia immagini
podman stop web-prod
podman rm web-prod
podman rmi registry.example.com/ubi9/httpd-24:latest
```

---

## 4. Volumi Persistenti, SELinux (`:Z` vs `:z`) e Ownership Rootless

I container sono effimeri: i dati scritti nel layer del container spariscono con `podman rm`. Per rendere i dati persistenti si usa un **bind mount** (`-v /host/dir:/container/dir:Z`).

### 4.1 Flag SELinux `:Z` e `:z`
Con SELinux in `Enforcing`, un processo containerizzato gira nel dominio `container_t` e può accedere **solo** a file etichettati `container_file_t`. Se monti una directory normale dell'host (`user_home_t`), il container riceverà **`Permission denied`**!
- **`:Z` (maiuscolo — privato/esclusivo)**: etichetta la directory host con `container_file_t` **e una categoria MCS unica** riservata esclusivamente a *questo* singolo container (nessun altro container può leggerla). **Scelta predefinita e raccomandata.**
- **`:z` (minuscolo — condiviso)**: etichetta la directory host con `container_file_t:s0` condivisibile tra **più container** contemporaneamente.

> [!CAUTION]
> **Non montare MAI directory di sistema** (`/etc`, `/var`, `/home/utente` intera) con `:Z` o `:z`: rietichettare `/home/utente` con `container_file_t` può rompere SSH (`.ssh/authorized_keys`) e altri servizi! Crea sempre una sottodirectory dedicata (es. `mkdir -p ~/container_data`).

### 4.2 Permessi UID nel Container Rootless (`podman unshare`)
Se un container gira internamente come un utente non-root (es. `UID 1001` o `apache` UID `48`), sull'host quel processo viene mappato su un **subUID** (es. `100047` da `/etc/subuid`), quindi **non può scrivere** in una directory di proprietà dell'utente host `walhalla` (che dentro il container è visto come `root` UID `0`)!
Soluzione nativa Podman:
```bash
# Cambia il proprietario della directory host mappandolo all'UID interno 1001 del container!
podman unshare chown -R 1001:1001 /home/walhalla/container_data

# Oppure usa l'opzione :U (chown automatico da Podman 4+ su RHEL 9):
podman run -d --name app -v /home/walhalla/container_data:/data:Z,U myimage
```

### 4.3 Port Mapping Rootless (`> 1024`)
Un utente non privilegiato non può fare bind sulle porte privilegiate `< 1024` (es. `80`, `443`) dell'host. Usa sempre porte host `>= 1024` (es. `-p 8080:80` o `-p 8443:8443`), e ricorda di aprire la porta host su **`firewalld`** (come `root`):
```bash
firewall-cmd --permanent --add-port=8080/tcp
firewall-cmd --reload
```

---

## 5. Creazione Immagini con `Containerfile` e `podman build`

Un `Containerfile` (identico alla sintassi `Dockerfile`) descrive i layer per costruire un'immagine custom.

Esempio di `Containerfile` in stile esame EX200 (costruzione immagine Apache/Python leggera):
```dockerfile
FROM registry.access.redhat.com/ubi9/ubi-minimal:latest

LABEL maintainer="admin@example.com" \
      description="Custom EX200 Web App"

RUN microdnf install -y httpd && microdnf clean all && \
    sed -i 's/^Listen 80/Listen 8080/' /etc/httpd/conf/httpd.conf && \
    chown -R 1001:0 /var/log/httpd /run/httpd /var/www/html && \
    chmod -R g+rwX /var/log/httpd /run/httpd /var/www/html

COPY index.html /var/www/html/index.html

EXPOSE 8080
USER 1001

CMD ["/usr/sbin/httpd", "-D", "FOREGROUND"]
```

Build e verifica:
```bash
podman build -t localhost/myweb:1.0 -f Containerfile .
podman images
```

---

## 6. Persistenza al Reboot: `systemd --user`, `podman generate systemd` e Quadlet

Questo è il **cuore assoluto** del task Podman all'esame EX200: un container avviato manualmente con `podman run` **muore al reboot**. Per farlo ripartire automaticamente al boot dell'host **senza che l'utente debba fare login**, servono due meccanismi combinati:
1. **`loginctl enable-linger <utente>`**: istruisce `systemd` ad avviare l'istanza `user@<UID>.service` (`systemd --user`) di quell'utente già al boot del server e a mantenerla viva dopo il logout.
2. **Una unit systemd utente** (creata con Quadlet su RHEL 9.2+ oppure con `podman generate systemd`).

### 6.1 Metodo 1 (Classico EX200, funziona su tutte le versioni RHEL 9.x): `podman generate systemd`

Supponiamo che il task chieda all'utente **`walhalla`** di eseguire il container **`logserver`** con persistenza al riavvio:

```bash
# 1. Accedi via SSH come utente target (MAI con su -!)
ssh walhalla@localhost

# 2. Crea la directory per i volumi e avvia il container una prima volta
mkdir -p ~/container_logs
podman run -d --name logserver \
    -p 8080:80 \
    -v /home/walhalla/container_logs:/var/log/journal:Z \
    registry.example.com/rsyslog:latest

# 3. Crea la directory delle unit systemd utente
mkdir -p ~/.config/systemd/user

# 4. Genera il file unit systemd con --new (ricrea un container pulito a ogni start/reboot!)
cd ~/.config/systemd/user
podman generate systemd --name logserver --files --new

# Verifica il file generato: container-logserver.service
cat ~/.config/systemd/user/container-logserver.service

# 5. IMPORTANTE: ferma e rimuovi il container manuale prima di cedere il controllo a systemd!
podman stop logserver
podman rm logserver

# 6. Ricarica systemd utente e abilita+avvia il servizio
systemctl --user daemon-reload
systemctl --user enable --now container-logserver.service

# 7. ABILITA LINGER (fondamentale per sopravvivere al reboot senza login!)
loginctl enable-linger walhalla
loginctl show-user walhalla | grep Linger
# Output atteso: Linger=yes

# 8. Verifica finale
systemctl --user status container-logserver.service
podman ps
```

### 6.2 Metodo 2 (Moderno RHEL 9.2+): Quadlet (`.container`)
Da Podman 4.4 (RHEL 9.2+), `podman generate systemd` mostra un avviso di deprecazione e introduce **Quadlet**, un generatore systemd nativo molto più pulito e leggibile. Basta creare un file `.container` in **`~/.config/containers/systemd/`**:

```ini
# ~/.config/containers/systemd/logserver.container
[Unit]
Description=Logserver Rootless Container (Quadlet)
After=network-online.target

[Container]
Image=registry.example.com/rsyslog:latest
ContainerName=logserver
PublishPort=8080:80
Volume=/home/walhalla/container_logs:/var/log/journal:Z

[Service]
Restart=always
TimeoutStartSec=300

[Install]
WantedBy=default.target
```

Attivazione di un file Quadlet:
```bash
# Quadlet genera automaticamente logserver.service a ogni daemon-reload!
systemctl --user daemon-reload
# Nota: con Quadlet NON serve 'enable' (lo gestisce [Install] nel generatore), basta start!
systemctl --user start logserver.service
systemctl --user status logserver.service

# E come sempre, OBBLIGATORIO:
loginctl enable-linger walhalla
```

> [!TIP]
> **Quale metodo usare all'esame EX200?**
> Controlla se il testo del task nomina esplicitamente `container-<nome>.service` (in tal caso `podman generate systemd --name <nome> --files --new` genera esattamente quel nome!) oppure se lascia libertà di scelta (Quadlet in `~/.config/containers/systemd/` è rapidissimo da scrivere e super pulito; verifica la versione con `podman --version`: se è `>= 4.4`, Quadlet è supportato nativamente).

---

## 7. Trappole d'Esame EX200

1. **Usare `su - walhalla` invece di `ssh walhalla@localhost`**: `systemctl --user` darà `Failed to connect to bus`. Usa sempre `ssh utente@localhost` (o `machinectl shell utente@`).
2. **Dimenticare `loginctl enable-linger <utente>`**: il servizio `systemctl --user` funziona mentre sei loggato, ma **non parte al reboot** finché qualcuno non fa login (0 punti al grading!). Verifica sempre `loginctl show-user <utente> -p Linger` → `Linger=yes`.
3. **Dimenticare di rimuovere il container manuale** dopo `podman generate systemd --new`: quando avvii `systemctl --user start container-xxx.service`, fallisce perché esiste già un container con lo stesso nome (`name is already in use`).
4. **Dimenticare `:Z` sul bind mount**: il container parte ma non riesce a leggere/scrivere nella directory host a causa di SELinux (`Permission denied`).
5. **Dimenticare `--new` in `podman generate systemd`**: senza `--new`, se il container viene rimosso il servizio systemd non riesce più a ricrearlo.
6. **Dimenticare di aprire la porta su `firewalld`**: se il container espone `-p 8080:80` e deve essere raggiungibile dall'esterno, serve anche `firewall-cmd --permanent --add-port=8080/tcp && firewall-cmd --reload` come `root`.
7. **Dimenticare `systemctl --user daemon-reload`**: senza `daemon-reload`, systemd non vede né le unit copiate in `~/.config/systemd/user/` né i file Quadlet in `~/.config/containers/systemd/`.
