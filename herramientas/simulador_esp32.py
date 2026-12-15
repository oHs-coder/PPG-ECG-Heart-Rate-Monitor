"""
Simulador del ESP32: envía ECG y PPG sintéticos a bio_monitor.py por TCP.

Usa el mismo protocolo que el firmware (uint16 ECG | uint16 PPG, little-endian),
así que permite probar la interfaz sin hardware y sin datos de personas.

Uso (con bio_monitor.py abierto):
    python herramientas/simulador_esp32.py --bpm 75
"""

import argparse
import socket
import time

import numpy as np

FS_HZ = 3000
BATCH = 30


def synth(n0, n, bpm, rng):
    """Genera n muestras a partir de la muestra n0. Devuelve (ecg, ppg)."""
    period = 60.0 / bpm
    t = np.arange(n0, n0 + n) / FS_HZ

    def wave(center, width, amp):
        # Distancia al centro de la onda más cercano (señal periódica)
        d = (t - center + period / 2) % period - period / 2
        return amp * np.exp(-(d / width) ** 2)

    ecg = (wave(0.20, 0.025, 120) + wave(0.335, 0.010, -110)
           + wave(0.36, 0.011, 1000) + wave(0.385, 0.010, -200)
           + wave(0.58, 0.045, 260))
    ppg = wave(0.62, 0.09, 800) + wave(0.85, 0.09, 250)
    noise = rng.normal(0, 8, (2, n))
    to_adc = lambda x: np.clip(x, 0, 4095).astype("<u2")
    return to_adc(1900 + ecg + noise[0]), to_adc(1800 + ppg + noise[1])


def main():
    ap = argparse.ArgumentParser(description="Simulador del ESP32 de BioMonitor")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--bpm", type=float, default=75.0)
    ap.add_argument("--segundos", type=float, default=0, help="0 = sin límite")
    args = ap.parse_args()

    rng = np.random.default_rng()
    with socket.create_connection((args.host, args.port)) as s:
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        print(f"Enviando a {args.host}:{args.port} a {args.bpm:g} BPM. Ctrl+C para salir.")
        n, start = 0, time.perf_counter()
        while not args.segundos or n < args.segundos * FS_HZ:
            ecg, ppg = synth(n, BATCH, args.bpm, rng)
            s.sendall(np.column_stack((ecg, ppg)).tobytes())
            n += BATCH
            time.sleep(max(0, start + n / FS_HZ - time.perf_counter()))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except OSError as e:
        print(f"Conexión cerrada o no disponible: {e}")
