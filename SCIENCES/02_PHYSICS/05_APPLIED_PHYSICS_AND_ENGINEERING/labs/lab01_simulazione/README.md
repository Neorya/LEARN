# Laboratorio 01 — Simulazione Integrata in Python: Controllore PID (RK4) + Filtro di Kalman + Analisi Spettrale FFT

In questo laboratorio costruiamo una pipeline completa di **Fisica Applicata e Ingegneria Meccatronica** in Python (usando `numpy` e `matplotlib`), combinando tre pilastri fondamentali del corso:

1. **Modello Dinamico integrato con RK4**: un sistema massa-molla-smorzatore (o giunto robotico 1D) $m\ddot{x} + c\dot{x} + kx = u(t) + d(t)$ soggetto a un disturbo sinusoidale esterno.
2. **Stima dello Stato via Filtro di Kalman Discreto**: fusione tra il modello fisico e le misure di posizione affette da rumore gaussiano.
3. **Controllore PID in Retroazione & Analisi FFT**: regolazione della posizione al setpoint $r = 1.0\text{ m}$, calcolo delle metriche di controllo (overshoot, errore RMSE) e analisi spettrale FFT dell'errore residuo per identificare le frequenze di disturbo.

---

## Prerequisiti

```bash
pip install numpy matplotlib
```

---

## Codice Completo della Simulazione (`sim_pid_kalman_fft.py`)

Salva il codice seguente come `sim_pid_kalman_fft.py` ed eseguilo con `python3 sim_pid_kalman_fft.py`.

```python
import numpy as np
import matplotlib.pyplot as plt


# ==============================================================================
# 1. IMPIANTO DINAMICO (Massa-Molla-Smorzatore) INTEGRATO CON RK4
#    m * x'' + c * x' + k * x = u + d(t)
# ==============================================================================
def plant_ode(state, u, disturbance, m=1.0, c=0.8, k=2.0):
    x, v = state
    a = (u + disturbance - c * v - k * x) / m
    return np.array([v, a])


def rk4_step(state, u, disturbance, dt):
    k1 = plant_ode(state, u, disturbance)
    k2 = plant_ode(state + 0.5 * dt * k1, u, disturbance)
    k3 = plant_ode(state + 0.5 * dt * k2, u, disturbance)
    k4 = plant_ode(state + dt * k3, u, disturbance)
    return state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


# ==============================================================================
# 2. SIMULAZIONE COMPLETA: RK4 + KALMAN FILTER 1D + CONTROLLORE PID + FFT
# ==============================================================================
def run_simulation():
    np.random.seed(42)

    dt = 0.01          # Passo temporale [s] -> f_s = 100 Hz
    T_total = 10.0     # Durata totale [s]
    N = int(T_total / dt)
    t = np.linspace(0.0, T_total, N)

    # Setpoint a gradino
    setpoint = 1.0

    # Parametri controllore PID
    Kp, Ki, Kd = 28.0, 18.0, 6.5
    integral_err = 0.0
    prev_err = 0.0

    # Parametri Filtro di Kalman (stato = [posizione, velocità])
    F = np.array([[1.0, dt],
                  [0.0, 1.0]])
    B = np.array([[0.5 * dt ** 2],
                  [dt]])
    H = np.array([[1.0, 0.0]])
    Q = np.array([[1e-5, 0.0],
                  [0.0, 1e-3]])     # Covarianza rumore di processo
    R = np.array([[0.015]])         # Covarianza rumore di misura (sigma ~ 0.12 m)
    x_hat = np.array([[0.0], [0.0]])
    P = np.eye(2) * 0.5

    # Array di logging
    true_state = np.array([0.0, 0.0])
    x_true_log = np.zeros(N)
    x_meas_log = np.zeros(N)
    x_kf_log = np.zeros(N)
    u_log = np.zeros(N)

    for i in range(N):
        # Disturbo esterno periodico a 4 Hz (es. vibrazione meccanica)
        disturbance = 0.8 * np.sin(2.0 * np.pi * 4.0 * t[i])

        # Misura rumorosa dal sensore di posizione
        z = true_state[0] + np.random.normal(0.0, np.sqrt(R[0, 0]))

        # --- CONTROLLORE PID (usa la stima pulita di Kalman) ---
        err = setpoint - x_hat[0, 0]
        integral_err += err * dt
        deriv_err = (err - prev_err) / dt
        u = Kp * err + Ki * integral_err + Kd * deriv_err
        u = np.clip(u, -50.0, 50.0)  # Saturazione attuatore
        prev_err = err

        # --- EVOLUZIONE REALE DELL'IMPIANTO VIA RK4 ---
        true_state = rk4_step(true_state, u, disturbance, dt)

        # --- FILTRO DI KALMAN (Predict + Update) ---
        # Accelerazione nominale del modello
        a_model = (u - 0.8 * x_hat[1, 0] - 2.0 * x_hat[0, 0]) / 1.0
        x_pred = F @ x_hat + B * a_model
        P_pred = F @ P @ F.T + Q

        S = H @ P_pred @ H.T + R
        K_gain = P_pred @ H.T @ np.linalg.inv(S)
        x_hat = x_pred + K_gain @ (np.array([[z]]) - H @ x_pred)
        P = (np.eye(2) - K_gain @ H) @ P_pred

        # Salvataggio dati
        x_true_log[i] = true_state[0]
        x_meas_log[i] = z
        x_kf_log[i] = x_hat[0, 0]
        u_log[i] = u

    # --- METRICHE DI PRESTAZIONE ---
    overshoot = (np.max(x_true_log) - setpoint) / setpoint * 100.0
    rmse_meas = np.sqrt(np.mean((x_meas_log - x_true_log) ** 2))
    rmse_kf = np.sqrt(np.mean((x_kf_log - x_true_log) ** 2))
    print(f"Overshoot PID: {overshoot:.2f}%")
    print(f"RMSE Sensore Grezzo: {rmse_meas:.4f} m | RMSE Filtro di Kalman: {rmse_kf:.4f} m")

    # --- ANALISI SPETTRALE FFT SULL'ERRORE A REGIME (t > 2 s) ---
    err_steady = setpoint - x_true_log[t >= 2.0]
    err_steady = err_steady - np.mean(err_steady)
    n_fft = len(err_steady)
    freqs = np.fft.rfftfreq(n_fft, d=dt)
    mag = (2.0 / n_fft) * np.abs(np.fft.rfft(err_steady))

    # --- VISUALIZZAZIONE ---
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    axes[0].plot(t, x_meas_log, ".", color="#94a3b8", markersize=2, alpha=0.5, label="Misura rumorosa")
    axes[0].plot(t, x_kf_log, color="#0284c7", lw=1.6, label="Stima Kalman")
    axes[0].plot(t, x_true_log, color="#15803d", lw=2.0, label="Posizione Reale (RK4)")
    axes[0].axhline(setpoint, color="#dc2626", ls="--", lw=1.2, label="Setpoint (1.0 m)")
    axes[0].set_title("1. Risposta PID + Filtro di Kalman")
    axes[0].set_xlabel("Tempo [s]")
    axes[0].set_ylabel("Posizione [m]")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(fontsize=8)

    axes[1].plot(t, u_log, color="#7c3aed", lw=1.4)
    axes[1].set_title("2. Segnale di Controllo u(t)")
    axes[1].set_xlabel("Tempo [s]")
    axes[1].set_ylabel("Forza [N]")
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(freqs, mag, color="#ea580c", lw=1.8)
    axes[2].set_xlim(0, 15)
    axes[2].set_title("3. Spettro FFT dell'Errore a Regime")
    axes[2].set_xlabel("Frequenza [Hz]")
    axes[2].set_ylabel("Ampiezza [m]")
    axes[2].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig("applied_physics_pid_kalman_fft.png", dpi=150)
    print("Grafico salvato in applied_physics_pid_kalman_fft.png")


if __name__ == "__main__":
    run_simulation()
```

---

## Esperimenti Guidati e Domande di Verifica

1. **Ruolo della Componente Derivativa ($K_d$)**: prova a impostare `Kd = 0.0` e confronta l'overshoot e il tempo di assestamento. Poi alimenta il PID direttamente con la misura grezza `z` invece di `x_hat[0, 0]`: osserva come il rumore di misura amplificato dal termine derivativo satura violentemente l'attuatore $u(t)$.
2. **Taratura del Filtro di Kalman**: aumenta la varianza di misura `R` di un fattore 10 e riduci `Q`. Verifica come il guadagno di Kalman $K_k$ diventi più piccolo, fidandosi maggiormente del modello fisico rispetto al sensore.
3. **Diagnostica Vibrazionale tramite FFT**: verifica che nel terzo grafico appaia un picco netto esattamente a **$4.0\text{ Hz}$** (la frequenza del disturbo esterno). Prova ad aggiungere una seconda armonica a $9.5\text{ Hz}$ e osserva la capacità della FFT di separare le sorgenti di disturbo.
