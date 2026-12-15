"""
╔══════════════════════════════════════════════════════════╗
║         BIOMONITOR PRO - ECG & PPG Monitor               ║
║         Bioingeniería II - Proyecto 1 - 2026-1            ║
╚══════════════════════════════════════════════════════════╝
Requisitos:
    pip install PyQt5 pyqtgraph scipy numpy

Uso:
    python bio_monitor.py
"""

import sys
import socket
import struct
import csv
import os
import time
import threading
from array import array
from collections import deque

import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
    QWidget, QLabel, QPushButton, QFileDialog, QFrame,
    QSizePolicy, QSpacerItem, QProgressBar, QMessageBox,
    QStatusBar
)
from PyQt5.QtCore import QThread, pyqtSignal, QTimer, Qt, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon, QFontDatabase

import pyqtgraph as pg
from scipy.signal import find_peaks

# ═══════════════════════════════════════════════
#  PALETA DE COLORES Y ESTILOS
# ═══════════════════════════════════════════════
COLORS = {
    "bg_dark":       "#0D1117",
    "bg_panel":      "#161B22",
    "bg_card":       "#1C2128",
    "border":        "#30363D",
    "accent_ppg":    "#FF6B6B",   # rojo coral
    "accent_ecg":    "#4ECDC4",   # verde azulado
    "accent_gold":   "#FFD93D",   # dorado para BPM
    "text_primary":  "#E6EDF3",
    "text_secondary":"#8B949E",
    "text_dim":      "#484F58",
    "btn_start":     "#238636",
    "btn_stop":      "#DA3633",
    "btn_download":  "#1F6FEB",
    "btn_hover_start":"#2EA043",
    "btn_hover_stop": "#F85149",
    "btn_hover_dl":  "#388BFD",
    "success":       "#3FB950",
    "warning":       "#D29922",
    "danger":        "#F85149",
}

QSS_BASE = f"""
QMainWindow, QWidget {{
    background-color: {COLORS['bg_dark']};
    color: {COLORS['text_primary']};
    font-family: 'Courier New', monospace;
}}

/* ── Tarjetas / Paneles ─────────────────────── */
QFrame#card {{
    background-color: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
}}

QFrame#topbar {{
    background-color: {COLORS['bg_panel']};
    border-bottom: 1px solid {COLORS['border']};
}}

/* ── Labels ──────────────────────────────────── */
QLabel#title {{
    color: {COLORS['text_primary']};
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 3px;
}}

QLabel#subtitle {{
    color: {COLORS['text_secondary']};
    font-size: 10px;
    letter-spacing: 2px;
}}

QLabel#bpm_ppg {{
    color: {COLORS['accent_ppg']};
    font-size: 42px;
    font-weight: bold;
    font-family: 'Courier New', monospace;
}}

QLabel#bpm_ecg {{
    color: {COLORS['accent_ecg']};
    font-size: 42px;
    font-weight: bold;
    font-family: 'Courier New', monospace;
}}

QLabel#signal_title_ppg {{
    color: {COLORS['accent_ppg']};
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 3px;
}}

QLabel#signal_title_ecg {{
    color: {COLORS['accent_ecg']};
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 3px;
}}

QLabel#status_on {{
    color: {COLORS['success']};
    font-size: 10px;
    font-weight: bold;
}}

QLabel#status_off {{
    color: {COLORS['text_dim']};
    font-size: 10px;
    font-weight: bold;
}}

QLabel#timer_label {{
    color: {COLORS['accent_gold']};
    font-size: 13px;
    font-family: 'Courier New', monospace;
}}

QLabel#info_label {{
    color: {COLORS['text_secondary']};
    font-size: 10px;
}}

/* ── Botones ─────────────────────────────────── */
QPushButton#btn_start {{
    background-color: {COLORS['btn_start']};
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1px;
    min-width: 110px;
}}
QPushButton#btn_start:hover {{
    background-color: {COLORS['btn_hover_start']};
}}
QPushButton#btn_start:disabled {{
    background-color: {COLORS['text_dim']};
    color: {COLORS['bg_dark']};
}}

QPushButton#btn_stop {{
    background-color: {COLORS['btn_stop']};
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1px;
    min-width: 110px;
}}
QPushButton#btn_stop:hover {{
    background-color: {COLORS['btn_hover_stop']};
}}
QPushButton#btn_stop:disabled {{
    background-color: {COLORS['text_dim']};
    color: {COLORS['bg_dark']};
}}

QPushButton#btn_download {{
    background-color: {COLORS['btn_download']};
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1px;
    min-width: 130px;
}}
QPushButton#btn_download:hover {{
    background-color: {COLORS['btn_hover_dl']};
}}
QPushButton#btn_download:disabled {{
    background-color: {COLORS['text_dim']};
    color: {COLORS['bg_dark']};
}}

QPushButton#btn_monitor_on {{
    background-color: {COLORS['bg_card']};
    color: {COLORS['success']};
    border: 2px solid {COLORS['success']};
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1px;
    min-width: 110px;
}}
QPushButton#btn_monitor_on:hover {{
    background-color: {COLORS['success']};
    color: {COLORS['bg_dark']};
}}

QPushButton#btn_monitor_off {{
    background-color: {COLORS['danger']};
    color: white;
    border: 2px solid {COLORS['danger']};
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1px;
    min-width: 110px;
}}
QPushButton#btn_monitor_off:hover {{
    background-color: {COLORS['btn_hover_stop']};
}}

/* ── Barra de progreso de grabación ─────────── */
QProgressBar {{
    border: 1px solid {COLORS['border']};
    border-radius: 4px;
    background-color: {COLORS['bg_dark']};
    height: 8px;
    text-align: center;
    font-size: 9px;
    color: {COLORS['text_secondary']};
}}
QProgressBar::chunk {{
    background-color: {COLORS['accent_gold']};
    border-radius: 3px;
}}

/* ── Status bar ──────────────────────────────── */
QStatusBar {{
    background-color: {COLORS['bg_panel']};
    color: {COLORS['text_secondary']};
    font-size: 10px;
    border-top: 1px solid {COLORS['border']};
}}
"""

# ═══════════════════════════════════════════════
#  PROTOCOLO ESP32 → PC
# ═══════════════════════════════════════════════
# Flujo TCP binario. Cada muestra ocupa 4 bytes (little-endian):
#   uint16 ECG | uint16 PPG   (cuentas del ADC, 0-4095)
SAMPLE_STRUCT = struct.Struct("<HH")


def parse_samples(buffer: bytes):
    """Devuelve (muestras completas, bytes sobrantes) de un bloque TCP."""
    usable = len(buffer) - len(buffer) % SAMPLE_STRUCT.size
    return list(SAMPLE_STRUCT.iter_unpack(buffer[:usable])), buffer[usable:]


# ═══════════════════════════════════════════════
#  HILO TCP CON BUFFER MEJORADO
# ═══════════════════════════════════════════════
class TCPReceiverThread(QThread):
    connection_status = pyqtSignal(str)

    def __init__(self, host='0.0.0.0', port=8080):
        super().__init__()
        self.host = host
        self.port = port
        self._running = True
        # Buffer thread-safe para acumular datos
        self._data_queue = deque(maxlen=30000)  # 10 s a 3 kHz
        self._lock = threading.Lock()

    def stop(self):
        self._running = False

    def get_buffered_data(self):
        """Obtiene todos los datos acumulados y limpia el buffer"""
        with self._lock:
            data = list(self._data_queue)
            self._data_queue.clear()
            return data

    def run(self):
        while self._running:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    # Buffer más grande del socket
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
                    s.bind((self.host, self.port))
                    s.listen(1)
                    s.settimeout(1.0)
                    self.connection_status.emit(f"Esperando ESP32 en puerto {self.port}...")

                    conn = None
                    while self._running:
                        try:
                            conn, addr = s.accept()
                            break
                        except socket.timeout:
                            continue

                    if conn is None:
                        break

                    self.connection_status.emit(f"Conectado: {addr[0]}")
                    buffer = b""
                    with conn:
                        # Buffer más grande y sin timeout para lectura fluida
                        conn.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
                        conn.settimeout(0.5)  # Timeout reducido
                        
                        while self._running:
                            try:
                                # Leer chunks más grandes
                                chunk = conn.recv(4096)
                                if not chunk:
                                    break

                                # TCP puede partir una muestra entre dos bloques:
                                # los bytes sobrantes se guardan para el siguiente.
                                samples, buffer = parse_samples(buffer + chunk)
                                with self._lock:
                                    self._data_queue.extend(samples)
                            except socket.timeout:
                                continue
                            except Exception:
                                break
                                
                    self.connection_status.emit("ESP32 desconectado. Reconectando...")
            except Exception as e:
                self.connection_status.emit(f"Error TCP: {e}")
                time.sleep(2)


# ═══════════════════════════════════════════════
#  APLICACIÓN PRINCIPAL
# ═══════════════════════════════════════════════
class BioMonitorApp(QMainWindow):
    # Duración total de grabación (segundos)
    RECORD_DURATION = 2 * 3600  # 2 horas

    def __init__(self):
        super().__init__()
        self.setWindowTitle("BioMonitor Pro  ·  ECG & PPG")
        self.resize(1200, 820)
        self.setMinimumSize(900, 620)
        self.setStyleSheet(QSS_BASE)

        # ── Parámetros de adquisición ──────────────────────
        self.fs = 3000  # Hz (debe coincidir con FS_HZ del firmware)
        self.max_samples = self.fs * 3  # ventana de 3 s visible

        # Buffers circulares (usar deque es más eficiente)
        self.ecg_data = deque([0] * self.max_samples, maxlen=self.max_samples)
        self.ppg_data = deque([0] * self.max_samples, maxlen=self.max_samples)

        # Umbral para detectar sensor desconectado
        self.noise_threshold = 5.0

        # Estado interno
        self.is_monitoring = False
        self.is_recording = False
        self.record_start_time = None
        self.record_elapsed = 0.0

        # Buffers para CSV
        # (enteros de 16 bits: 2 h a 3 kHz ocupan unos 86 MB)
        self.csv_ecg = array('H')
        self.csv_ppg = array('H')
        self.csv_pp = []
        self.csv_rr = []
        self._reset_interval_detection()

        # Caché para detección de picos (evitar cálculos repetidos)
        # Cada señal lleva su propio reloj para no bloquear a la otra
        self._last_ppg_calc = 0
        self._last_ecg_calc = 0
        self._cached_ppg_bpm = "--"
        self._cached_ecg_bpm = "--"
        self._cached_ppg_peaks = np.array([], dtype=int)
        self._cached_ecg_peaks = np.array([], dtype=int)

        self._build_ui()

        # ── Hilo TCP ───────────────────────────────────────
        self.tcp_thread = TCPReceiverThread()
        self.tcp_thread.connection_status.connect(self._on_conn_status)
        self.tcp_thread.start()

        # ── Timer de procesamiento de datos (60 Hz) ────────
        # Este timer procesa los datos del buffer del TCP thread
        self.data_timer = QTimer()
        self.data_timer.timeout.connect(self._process_buffered_data)
        
        # ── Timer de render (30 fps) ───────────────────────
        self.render_timer = QTimer()
        self.render_timer.timeout.connect(self._update_plots)

        # ── Timer de reloj de grabación (cada 1 s) ─────────
        self.rec_timer = QTimer()
        self.rec_timer.timeout.connect(self._tick_record)
        self.rec_timer.start(1000)

    # ───────────────────────────────────────────
    #  CONSTRUCCIÓN DE LA UI
    # ───────────────────────────────────────────
    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ── Top bar ────────────────────────────────────────
        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar.setFixedHeight(60)
        tb_layout = QHBoxLayout(topbar)
        tb_layout.setContentsMargins(20, 0, 20, 0)

        lbl_title = QLabel("BIOMONITOR PRO")
        lbl_title.setObjectName("title")
        lbl_subtitle = QLabel("ECG  ·  PPG  ·  CARDIAC MONITOR")
        lbl_subtitle.setObjectName("subtitle")
        lbl_subtitle.setAlignment(Qt.AlignVCenter)

        title_col = QVBoxLayout()
        title_col.setSpacing(0)
        title_col.addWidget(lbl_title)
        title_col.addWidget(lbl_subtitle)

        tb_layout.addLayout(title_col)
        tb_layout.addStretch()

        # Indicador de conexión
        self.lbl_conn = QLabel("● DESCONECTADO")
        self.lbl_conn.setObjectName("status_off")
        tb_layout.addWidget(self.lbl_conn)

        root_layout.addWidget(topbar)

        # ── Área central ───────────────────────────────────
        center = QWidget()
        center_layout = QHBoxLayout(center)
        center_layout.setContentsMargins(12, 12, 12, 12)
        center_layout.setSpacing(12)

        # ── Panel izquierdo: controles ─────────────────────
        ctrl_frame = QFrame()
        ctrl_frame.setObjectName("card")
        ctrl_frame.setFixedWidth(210)
        ctrl_layout = QVBoxLayout(ctrl_frame)
        ctrl_layout.setContentsMargins(14, 16, 14, 16)
        ctrl_layout.setSpacing(10)

        # BPM PPG
        lbl_ppg_h = QLabel("▲  PPG")
        lbl_ppg_h.setObjectName("signal_title_ppg")
        self.lbl_bpm_ppg = QLabel("--")
        self.lbl_bpm_ppg.setObjectName("bpm_ppg")
        self.lbl_bpm_ppg.setAlignment(Qt.AlignCenter)
        lbl_bpm_unit_ppg = QLabel("BPM")
        lbl_bpm_unit_ppg.setObjectName("info_label")
        lbl_bpm_unit_ppg.setAlignment(Qt.AlignCenter)
        self.lbl_ppg_status = QLabel("● SENSOR OFF")
        self.lbl_ppg_status.setObjectName("status_off")

        ctrl_layout.addWidget(lbl_ppg_h)
        ctrl_layout.addWidget(self.lbl_bpm_ppg)
        ctrl_layout.addWidget(lbl_bpm_unit_ppg)
        ctrl_layout.addWidget(self.lbl_ppg_status)

        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color: {COLORS['border']};")
        ctrl_layout.addWidget(div)

        # BPM ECG
        lbl_ecg_h = QLabel("♥  ECG")
        lbl_ecg_h.setObjectName("signal_title_ecg")
        self.lbl_bpm_ecg = QLabel("--")
        self.lbl_bpm_ecg.setObjectName("bpm_ecg")
        self.lbl_bpm_ecg.setAlignment(Qt.AlignCenter)
        lbl_bpm_unit_ecg = QLabel("BPM")
        lbl_bpm_unit_ecg.setObjectName("info_label")
        lbl_bpm_unit_ecg.setAlignment(Qt.AlignCenter)
        self.lbl_ecg_status = QLabel("● SENSOR OFF")
        self.lbl_ecg_status.setObjectName("status_off")

        ctrl_layout.addWidget(lbl_ecg_h)
        ctrl_layout.addWidget(self.lbl_bpm_ecg)
        ctrl_layout.addWidget(lbl_bpm_unit_ecg)
        ctrl_layout.addWidget(self.lbl_ecg_status)

        div2 = QFrame()
        div2.setFrameShape(QFrame.HLine)
        div2.setStyleSheet(f"color: {COLORS['border']};")
        ctrl_layout.addWidget(div2)

        # ── Botón ENCENDER / APAGAR monitoreo ─────────────
        lbl_mon = QLabel("MONITOREO")
        lbl_mon.setObjectName("info_label")
        lbl_mon.setAlignment(Qt.AlignCenter)
        ctrl_layout.addWidget(lbl_mon)

        self.btn_monitor = QPushButton("⏻  ENCENDER")
        self.btn_monitor.setObjectName("btn_monitor_on")
        self.btn_monitor.clicked.connect(self._toggle_monitoring)
        ctrl_layout.addWidget(self.btn_monitor)

        div2b = QFrame()
        div2b.setFrameShape(QFrame.HLine)
        div2b.setStyleSheet(f"color: {COLORS['border']};")
        ctrl_layout.addWidget(div2b)

        # Botones de grabación
        lbl_rec = QLabel("GRABACIÓN")
        lbl_rec.setObjectName("info_label")
        lbl_rec.setAlignment(Qt.AlignCenter)
        ctrl_layout.addWidget(lbl_rec)

        self.btn_start = QPushButton("▶  INICIAR")
        self.btn_start.setObjectName("btn_start")
        self.btn_start.setEnabled(False)
        self.btn_start.clicked.connect(self._start_recording)

        self.btn_stop = QPushButton("■  DETENER")
        self.btn_stop.setObjectName("btn_stop")
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self._stop_recording)

        ctrl_layout.addWidget(self.btn_start)
        ctrl_layout.addWidget(self.btn_stop)

        # Temporizador de grabación
        self.lbl_timer = QLabel("00:00:00 / 02:00:00")
        self.lbl_timer.setObjectName("timer_label")
        self.lbl_timer.setAlignment(Qt.AlignCenter)
        ctrl_layout.addWidget(self.lbl_timer)

        # Barra de progreso
        self.prog_bar = QProgressBar()
        self.prog_bar.setRange(0, self.RECORD_DURATION)
        self.prog_bar.setValue(0)
        self.prog_bar.setTextVisible(False)
        ctrl_layout.addWidget(self.prog_bar)

        div3 = QFrame()
        div3.setFrameShape(QFrame.HLine)
        div3.setStyleSheet(f"color: {COLORS['border']};")
        ctrl_layout.addWidget(div3)

        # Botones de descarga individuales
        lbl_dl = QLabel("EXPORTAR CSV")
        lbl_dl.setObjectName("info_label")
        lbl_dl.setAlignment(Qt.AlignCenter)
        ctrl_layout.addWidget(lbl_dl)

        self.btn_dl_senales = QPushButton("⬇  Señales (ECG+PPG)")
        self.btn_dl_senales.setObjectName("btn_download")
        self.btn_dl_senales.setEnabled(False)
        self.btn_dl_senales.clicked.connect(lambda: self._download_single("senales"))
        ctrl_layout.addWidget(self.btn_dl_senales)

        self.btn_dl_pp = QPushButton("⬇  Intervalos PP")
        self.btn_dl_pp.setObjectName("btn_download")
        self.btn_dl_pp.setEnabled(False)
        self.btn_dl_pp.clicked.connect(lambda: self._download_single("pp"))
        ctrl_layout.addWidget(self.btn_dl_pp)

        self.btn_dl_rr = QPushButton("⬇  Intervalos RR")
        self.btn_dl_rr.setObjectName("btn_download")
        self.btn_dl_rr.setEnabled(False)
        self.btn_dl_rr.clicked.connect(lambda: self._download_single("rr"))
        ctrl_layout.addWidget(self.btn_dl_rr)

        self.lbl_dl_info = QLabel("")
        self.lbl_dl_info.setObjectName("info_label")
        self.lbl_dl_info.setAlignment(Qt.AlignCenter)
        self.lbl_dl_info.setWordWrap(True)
        ctrl_layout.addWidget(self.lbl_dl_info)

        ctrl_layout.addStretch()

        center_layout.addWidget(ctrl_frame)

        # ── Panel derecho: gráficas ────────────────────────
        plots_frame = QFrame()
        plots_frame.setObjectName("card")
        plots_layout = QVBoxLayout(plots_frame)
        plots_layout.setContentsMargins(10, 10, 10, 10)
        plots_layout.setSpacing(10)

        # ─ Plot PPG ─────────────────────────────────────
        ppg_header = QHBoxLayout()
        lbl_ppg_title = QLabel("▲  SEÑAL PPG  —  Photoplethysmography")
        lbl_ppg_title.setObjectName("signal_title_ppg")
        self.lbl_ppg_time = QLabel("t = 0.000 s")
        self.lbl_ppg_time.setObjectName("timer_label")
        ppg_header.addWidget(lbl_ppg_title)
        ppg_header.addStretch()
        ppg_header.addWidget(self.lbl_ppg_time)
        plots_layout.addLayout(ppg_header)

        self.plot_ppg = pg.PlotWidget()
        self._style_plot(self.plot_ppg, COLORS['accent_ppg'])
        self.curve_ppg = self.plot_ppg.plot(
            pen=pg.mkPen(color=COLORS['accent_ppg'], width=1.5))
        self.scatter_ppg = pg.ScatterPlotItem(
            size=9,
            pen=pg.mkPen(color='w', width=1),
            brush=pg.mkBrush(COLORS['accent_ppg']))
        self.plot_ppg.addItem(self.scatter_ppg)
        plots_layout.addWidget(self.plot_ppg)

        # ─ Plot ECG ─────────────────────────────────────
        ecg_header = QHBoxLayout()
        lbl_ecg_title = QLabel("♥  SEÑAL ECG  —  Electrocardiography")
        lbl_ecg_title.setObjectName("signal_title_ecg")
        self.lbl_ecg_time = QLabel("t = 0.000 s")
        self.lbl_ecg_time.setObjectName("timer_label")
        ecg_header.addWidget(lbl_ecg_title)
        ecg_header.addStretch()
        ecg_header.addWidget(self.lbl_ecg_time)
        plots_layout.addLayout(ecg_header)

        self.plot_ecg = pg.PlotWidget()
        self._style_plot(self.plot_ecg, COLORS['accent_ecg'])
        self.curve_ecg = self.plot_ecg.plot(
            pen=pg.mkPen(color=COLORS['accent_ecg'], width=1.5))
        self.scatter_ecg = pg.ScatterPlotItem(
            size=9,
            pen=pg.mkPen(color='w', width=1),
            brush=pg.mkBrush(COLORS['accent_ecg']))
        self.plot_ecg.addItem(self.scatter_ecg)
        plots_layout.addWidget(self.plot_ecg)

        center_layout.addWidget(plots_frame)
        root_layout.addWidget(center)

        # ── Status bar ─────────────────────────────────────
        self.sb = QStatusBar()
        self.setStatusBar(self.sb)
        self.sb.showMessage("Sistema listo. Esperando conexión TCP del ESP32...")

    # ───────────────────────────────────────────
    #  UTILIDADES DE ESTILO
    # ───────────────────────────────────────────
    def _style_plot(self, pw: pg.PlotWidget, accent: str):
        pw.setBackground(COLORS['bg_dark'])
        pw.getPlotItem().getAxis('bottom').setPen(pg.mkPen(COLORS['border']))
        pw.getPlotItem().getAxis('left').setPen(pg.mkPen(COLORS['border']))
        pw.getPlotItem().getAxis('bottom').setTextPen(pg.mkPen(COLORS['text_secondary']))
        pw.getPlotItem().getAxis('left').setTextPen(pg.mkPen(COLORS['text_secondary']))
        pw.showGrid(x=True, y=True, alpha=0.15)
        pw.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # Configuración para mejor rendimiento
        pw.setClipToView(True)
        pw.setDownsampling(auto=True, mode='peak')

    # ───────────────────────────────────────────
    #  SLOTS DE CONEXIÓN
    # ───────────────────────────────────────────
    def _on_conn_status(self, msg: str):
        self.sb.showMessage(msg)
        if "Conectado" in msg:
            self.lbl_conn.setText("● CONECTADO")
            self.lbl_conn.setObjectName("status_on")
            self.lbl_conn.setStyleSheet(f"color: {COLORS['success']}; font-size: 10px; font-weight: bold;")
        else:
            self.lbl_conn.setText("● DESCONECTADO")
            self.lbl_conn.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 10px; font-weight: bold;")

    # ───────────────────────────────────────────
    #  ENCENDER / APAGAR MONITOREO
    # ───────────────────────────────────────────
    def _toggle_monitoring(self):
        if not self.is_monitoring:
            # ── ENCENDER ──────────────────────────────────
            self.is_monitoring = True
            # Arrancar ambos timers
            self.data_timer.start(16)  # ~60 Hz para procesar datos
            self.render_timer.start(33)  # ~30 fps para renderizar
            self.btn_monitor.setText("⏻  APAGAR")
            self.btn_monitor.setObjectName("btn_monitor_off")
            self.btn_monitor.style().unpolish(self.btn_monitor)
            self.btn_monitor.style().polish(self.btn_monitor)
            self.sb.showMessage("● Monitoreo ACTIVO — visualizando señales en tiempo real")
            self.btn_start.setEnabled(True)
        else:
            # ── APAGAR ────────────────────────────────────
            if self.is_recording:
                self._stop_recording()
            self.is_monitoring = False
            self.data_timer.stop()
            self.render_timer.stop()
            # Limpiar gráficas
            self.curve_ppg.setData([], [])
            self.curve_ecg.setData([], [])
            self.scatter_ppg.clear()
            self.scatter_ecg.clear()
            # Resetear buffers
            self.ecg_data.clear()
            self.ppg_data.clear()
            self.ecg_data.extend([0] * self.max_samples)
            self.ppg_data.extend([0] * self.max_samples)
            # Resetear etiquetas
            self.lbl_bpm_ppg.setText("--")
            self.lbl_bpm_ecg.setText("--")
            self.lbl_ppg_status.setText("● SENSOR OFF")
            self.lbl_ppg_status.setStyleSheet(
                f"color: {COLORS['text_dim']}; font-size: 10px; font-weight: bold;")
            self.lbl_ecg_status.setText("● SENSOR OFF")
            self.lbl_ecg_status.setStyleSheet(
                f"color: {COLORS['text_dim']}; font-size: 10px; font-weight: bold;")
            self.lbl_ppg_time.setText("t = ---")
            self.lbl_ecg_time.setText("t = ---")
            self.btn_monitor.setText("⏻  ENCENDER")
            self.btn_monitor.setObjectName("btn_monitor_on")
            self.btn_monitor.style().unpolish(self.btn_monitor)
            self.btn_monitor.style().polish(self.btn_monitor)
            self.sb.showMessage("● Monitoreo APAGADO")
            self.btn_start.setEnabled(False)
            self.btn_stop.setEnabled(False)
            self.btn_dl_senales.setEnabled(False)
            self.btn_dl_pp.setEnabled(False)
            self.btn_dl_rr.setEnabled(False)

    # ───────────────────────────────────────────
    #  PROCESAMIENTO DE DATOS BUFFEREADOS
    # ───────────────────────────────────────────
    def _process_buffered_data(self):
        """Procesa todos los datos acumulados en el buffer del TCP thread"""
        if not self.is_monitoring:
            return
            
        # Obtener datos del buffer
        data_batch = self.tcp_thread.get_buffered_data()
        
        if not data_batch:
            return
            
        # Agregar todos los datos al buffer circular de una vez
        for ecg_val, ppg_val in data_batch:
            self.ecg_data.append(ecg_val)
            self.ppg_data.append(ppg_val)
            
            # Guardar en CSV si está grabando
            if self.is_recording:
                self.csv_ecg.append(ecg_val)
                self.csv_ppg.append(ppg_val)
        
        # Detección de intervalos PP/RR (solo si está grabando)
        # y, como máximo, cuatro veces por segundo de señal
        n = len(self.csv_ecg)
        if (self.is_recording and n >= self.fs * 3
                and n - self._last_detect_n >= self.fs // 4):
            self._last_detect_n = n
            self._detect_intervals()

    def _reset_interval_detection(self):
        self._last_detect_n = 0
        self._last_ppg_peak = None   # índice absoluto del último pico PPG
        self._last_ecg_peak = None   # índice absoluto del último pico R

    def _detect_intervals(self):
        """Agrega un intervalo PP/RR por cada latido nuevo."""
        self._last_ppg_peak = self._append_new_intervals(
            self.csv_ppg, 0.3, self._last_ppg_peak, self.csv_pp)
        self._last_ecg_peak = self._append_new_intervals(
            self.csv_ecg, 0.4, self._last_ecg_peak, self.csv_rr)

    def _append_new_intervals(self, samples, prom_ratio, last_peak, intervals):
        """
        Busca picos en los últimos 3 s y guarda solo los posteriores a last_peak.

        Los picos se identifican por su índice absoluto en la grabación, así un
        latido se cuenta una sola vez aunque aparezca en varias ventanas.
        """
        start = max(0, len(samples) - self.fs * 3)
        window = np.array(samples[start:], dtype=float)
        min_d = int(self.fs * 0.4)
        peaks, _ = find_peaks(window, distance=min_d,
                              prominence=max(np.ptp(window) * prom_ratio, 1))
        for peak in peaks:
            # Cerca del final el pico aún puede cambiar: se espera a la próxima ventana
            if peak >= len(window) - min_d:
                break
            idx = start + int(peak)
            if last_peak is None:
                last_peak = idx
            elif idx - last_peak >= min_d:
                intervals.append((idx - last_peak) / self.fs)
                last_peak = idx
        return last_peak

    # ───────────────────────────────────────────
    #  ACTUALIZACIÓN DE GRÁFICAS (30 fps)
    # ───────────────────────────────────────────
    def _update_plots(self):
        if not self.is_monitoring:
            return
            
        # Convertir deque a numpy array de manera eficiente
        ecg_array = np.array(self.ecg_data)
        ppg_array = np.array(self.ppg_data)
        t_axis = np.linspace(0, self.max_samples / self.fs, self.max_samples)

        # ─ PPG ───────────────────────────────────────────
        ppg_active = np.std(ppg_array) > self.noise_threshold
        self.curve_ppg.setData(t_axis, ppg_array)

        if ppg_active:
            self.lbl_ppg_status.setText("● SENSOR ACTIVO")
            self.lbl_ppg_status.setStyleSheet(f"color: {COLORS['success']}; font-size: 10px; font-weight: bold;")

            # Calcular picos solo cada 10 frames para mejor rendimiento
            current_time = time.time()
            if current_time - self._last_ppg_calc > 0.3:  # Cada 300 ms
                min_dist = int(self.fs * 0.4)
                picos_ppg, _ = find_peaks(ppg_array, distance=min_dist,
                                         prominence=np.ptp(ppg_array) * 0.3)
                self._cached_ppg_peaks = picos_ppg
                
                if len(picos_ppg) > 1:
                    pp_s = np.diff(picos_ppg) / self.fs
                    bpm_ppg = 60.0 / np.mean(pp_s)
                    self._cached_ppg_bpm = f"{bpm_ppg:.0f}"
                    self.lbl_ppg_time.setText(f"PP = {np.mean(pp_s)*1000:.1f} ms")
                else:
                    self._cached_ppg_bpm = "···"
                    
                self._last_ppg_calc = current_time
            
            self.lbl_bpm_ppg.setText(self._cached_ppg_bpm)
            self.scatter_ppg.setData(t_axis[self._cached_ppg_peaks], ppg_array[self._cached_ppg_peaks])
        else:
            self.lbl_ppg_status.setText("● SENSOR OFF")
            self.lbl_ppg_status.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 10px; font-weight: bold;")
            self.lbl_bpm_ppg.setText("--")
            self.scatter_ppg.clear()
            self.lbl_ppg_time.setText("t = ---")

        # ─ ECG ───────────────────────────────────────────
        ecg_active = np.std(ecg_array) > self.noise_threshold
        self.curve_ecg.setData(t_axis, ecg_array)

        if ecg_active:
            self.lbl_ecg_status.setText("● SENSOR ACTIVO")
            self.lbl_ecg_status.setStyleSheet(f"color: {COLORS['success']}; font-size: 10px; font-weight: bold;")

            current_time = time.time()
            if current_time - self._last_ecg_calc > 0.3:
                min_dist = int(self.fs * 0.4)
                prom = np.ptp(ecg_array) * 0.4
                picos_r, _ = find_peaks(ecg_array, distance=min_dist, prominence=prom)
                self._cached_ecg_peaks = picos_r
                self._last_ecg_calc = current_time
                
                if len(picos_r) > 1:
                    rr_s = np.diff(picos_r) / self.fs
                    bpm_ecg = 60.0 / np.mean(rr_s)
                    self._cached_ecg_bpm = f"{bpm_ecg:.0f}"
                    self.lbl_ecg_time.setText(f"RR = {np.mean(rr_s)*1000:.1f} ms")
                else:
                    self._cached_ecg_bpm = "···"
            
            self.lbl_bpm_ecg.setText(self._cached_ecg_bpm)
            self.scatter_ecg.setData(t_axis[self._cached_ecg_peaks], ecg_array[self._cached_ecg_peaks])
        else:
            self.lbl_ecg_status.setText("● SENSOR OFF")
            self.lbl_ecg_status.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 10px; font-weight: bold;")
            self.lbl_bpm_ecg.setText("--")
            self.scatter_ecg.clear()
            self.lbl_ecg_time.setText("t = ---")

    # ───────────────────────────────────────────
    #  GRABACIÓN
    # ───────────────────────────────────────────
    def _start_recording(self):
        self.is_recording = True
        self.record_start_time = time.time()
        self.record_elapsed = 0
        self._reset_interval_detection()
        self.csv_ecg = array('H')
        self.csv_ppg = array('H')
        self.csv_pp.clear()
        self.csv_rr.clear()
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_dl_senales.setEnabled(False)
        self.btn_dl_pp.setEnabled(False)
        self.btn_dl_rr.setEnabled(False)
        self.lbl_dl_info.setText("")
        self.sb.showMessage("● Grabación iniciada — duración máxima: 2 horas")

    def _stop_recording(self):
        self.is_recording = False
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        n = len(self.csv_ecg)
        dur = self.record_elapsed
        self.btn_dl_senales.setEnabled(n > 0)
        self.btn_dl_pp.setEnabled(len(self.csv_pp) > 0)
        self.btn_dl_rr.setEnabled(len(self.csv_rr) > 0)
        self.lbl_dl_info.setText(
            f"{n} muestras\n"
            f"PP: {len(self.csv_pp)}  RR: {len(self.csv_rr)}\n"
            f"{int(dur)//60:.0f} min {int(dur)%60:.0f} s"
        )
        self.sb.showMessage(f"Grabación detenida. {n} muestras listas para exportar.")

    def _tick_record(self):
        if not self.is_recording:
            return
        self.record_elapsed = time.time() - self.record_start_time
        elapsed = int(self.record_elapsed)
        h = elapsed // 3600
        m = (elapsed % 3600) // 60
        s = elapsed % 60
        self.lbl_timer.setText(f"{h:02d}:{m:02d}:{s:02d} / 02:00:00")
        self.prog_bar.setValue(min(elapsed, self.RECORD_DURATION))

        if elapsed >= self.RECORD_DURATION:
            self._stop_recording()
            QMessageBox.information(self, "Grabación completa",
                                    "Se han grabado 2 horas de datos.\nPuede descargar los archivos CSV.")

    # ───────────────────────────────────────────
    #  DESCARGA INDIVIDUAL DE CSV
    # ───────────────────────────────────────────
    def _download_single(self, kind: str):
        default_names = {
            "senales": "senales_ECG_PPG.csv",
            "pp":      "intervalos_PP.csv",
            "rr":      "intervalos_RR.csv",
        }
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar archivo CSV",
            os.path.join(os.path.expanduser("~"), default_names[kind]),
            "CSV Files (*.csv)"
        )
        if not path:
            return

        try:
            if kind == "senales":
                with open(path, 'w', newline='') as fh:
                    w = csv.writer(fh)
                    w.writerow(["tiempo_s", "ecg", "ppg"])
                    w.writerows((i / self.fs, e, v) for i, (e, v)
                                in enumerate(zip(self.csv_ecg, self.csv_ppg)))
                n = len(self.csv_ecg)
                self.sb.showMessage(f"✓ Señales exportadas — {n} muestras → {path}")

            elif kind == "pp":
                with open(path, 'w', newline='') as fh:
                    w = csv.writer(fh)
                    w.writerow(["intervalo_PP_s"])
                    for v in self.csv_pp:
                        w.writerow([f"{v:.6f}"])
                self.sb.showMessage(f"✓ Intervalos PP exportados — {len(self.csv_pp)} valores → {path}")

            elif kind == "rr":
                with open(path, 'w', newline='') as fh:
                    w = csv.writer(fh)
                    w.writerow(["intervalo_RR_s"])
                    for v in self.csv_rr:
                        w.writerow([f"{v:.6f}"])
                self.sb.showMessage(f"✓ Intervalos RR exportados — {len(self.csv_rr)} valores → {path}")

            QMessageBox.information(self, "Exportación completa",
                                    f"Archivo guardado:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error al guardar", str(e))

    def closeEvent(self, event):
        self.tcp_thread.stop()
        self.tcp_thread.wait(2000)
        event.accept()


# ═══════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════
if __name__ == '__main__':
    # Mejor calidad de renderizado
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    pg.setConfigOptions(antialias=True, useOpenGL=False)

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = BioMonitorApp()
    window.show()
    sys.exit(app.exec_())