# 🧪 Lab 01 (Tutorial Guidato): Scrivere un Servizio `systemd` con Auto-Restart & un `systemd.timer`

> **Modulo di riferimento**: [Modulo 01 — `systemd` e `journalctl`](../../docs/01_Processi_Segnali_Systemd_e_Journald.md).
> **Modalità**: *Learn by Doing* — Useremo `systemctl --user` (`~/.config/systemd/user/`), così potrai creare, avviare, far crashare e monitorare una vera unit `systemd` e un `systemd.timer` **senza toccare i servizi di sistema di `root`**!

---

## 🛠️ Passo 1: Crea la Directory delle Unit Utente di `systemd`

```bash
mkdir -p ~/.config/systemd/user
```

---

## 🛠️ Passo 2: Scrivi la tua Unit `learn-heartbeat.service`

Crea il file **`~/.config/systemd/user/learn-heartbeat.service`** con queste specifiche:
1. `[Unit]`: `Description=SysAdmin Lab Heartbeat Service`.
2. `[Service]`:
   * `Type=simple`
   * `ExecStart=/usr/bin/env bash -c 'while true; do echo "[HEARTBEAT] PID=$$ attivo alle $(date -Is)"; sleep 5; done'`
   * **Auto-Healing**: `Restart=on-failure` e `RestartSec=2s`
   * **Hardening**: `NoNewPrivileges=true`
3. `[Install]`: `WantedBy=default.target`.

<details>
<summary>💡 <b>Verifica il tuo file <code>~/.config/systemd/user/learn-heartbeat.service</code></b></summary>

```ini
[Unit]
Description=SysAdmin Lab Heartbeat Service

[Service]
Type=simple
ExecStart=/usr/bin/env bash -c 'while true; do echo "[HEARTBEAT] PID=$$ attivo alle $(date -Is)"; sleep 5; done'
Restart=on-failure
RestartSec=2s
NoNewPrivileges=true

[Install]
WantedBy=default.target
```
</details>

---

## 🛠️ Passo 3: Avvia, Ispeziona i Log (`journalctl`) e Testa l'Auto-Healing!

```bash
# 1. Ricarica la configurazione di systemd (obbligatorio dopo ogni modifica!)
systemctl --user daemon-reload

# 2. Avvia il servizio e controllane lo stato (nota il CGroup e il Main PID!)
systemctl --user start learn-heartbeat.service
systemctl --user status learn-heartbeat.service --no-pager

# 3. Leggi i log del servizio direttamente da journald:
journalctl --user -u learn-heartbeat.service -n 10 --no-pager

# 4. SIMULA UN CRASH IMPROVVISO: uccidi brutalmente il Main PID con SIGKILL (-9)!
MAIN_PID=$(systemctl --user show -p MainPID --value learn-heartbeat.service)
echo "Uccido con kill -9 il PID $MAIN_PID..."
kill -9 "$MAIN_PID"

# 5. Aspetta 3 secondi e controlla lo stato: systemd lo ha AUTOMATICAMENTE rianimato con un nuovo PID!
sleep 3
systemctl --user status learn-heartbeat.service --no-pager
```

---

## 🧹 Passo 4: Spegnimento e Pulizia
```bash
systemctl --user stop learn-heartbeat.service
rm -f ~/.config/systemd/user/learn-heartbeat.service
systemctl --user daemon-reload
```
