# Monitoreo del ritmo cardiaco con adquisición simultánea de PPG y ECG

![ESP32](https://img.shields.io/badge/MCU-ESP32-red) ![Python](https://img.shields.io/badge/GUI-Python-blue) ![License](https://img.shields.io/badge/License-MIT-green)

> *Low-cost embedded system that acquires ECG and PPG at the same time (ESP32 + analog conditioning), streams them over WiFi and estimates heart rate from R-R and peak-to-peak intervals in a Python GUI.*

Proyecto de **Bioingeniería II** (Ingeniería Electrónica, Universidad Distrital Francisco José de Caldas). Adquirir ECG y PPG a la vez permite validar la frecuencia cardíaca con dos métodos independientes y deja la base para estudiar variabilidad del ritmo cardíaco y tiempo de tránsito de pulso.

<p align="center"><img src="docs/poster_vista_previa.png" width="85%" alt="Póster del proyecto"></p>

📄 [Póster completo (PDF)](docs/poster_PPG_ECG.pdf)

## Diseño

```
PPG: LED IR + fotodiodo (pinza 3D) ─▶ Amp. inversor G=10 + offset 2,5 V ─▶ HPF 0,22 Hz ─▶ LPF 5 Hz ─┐
                                                                                                   ├▶ ESP32 (ADC, 3 kHz) ─TCP/WiFi─▶ GUI Python
ECG: 3 electrodos (RA, LA, RL, derivación I) ─▶ AD620 G≈970 ─▶ HPF 0,22 Hz ─▶ LPF 30 Hz ─────┘
```

| Canal | Sensor | Ganancia | Pasa-altos | Pasa-bajos | Nivel DC |
|---|---|---|---|---|---|
| PPG | LED infrarrojo + fotodiodo en pinza diseñada en 3D | 10 (inversor) | 0,22 Hz | 5 Hz | 2,5 V |
| ECG | 3 electrodos, derivación I | ≈ 970 (AD620, Rg = 51 Ω) | 0,22 Hz | 30 Hz | 2,5 V |

Los filtros son Sallen-Key de 2.º orden con LF353N.

### Esquemático

<p align="center"><img src="hardware/esquematicos.png" width="100%" alt="Esquemático del acondicionamiento de ECG y PPG"></p>

📄 [Esquemático en PDF](hardware/esquematicos.pdf)

El ECG entra por el **GPIO34** y el PPG por el **GPIO32**. El ESP32 se alimentó por USB-C desde el PC.

> **Notas sobre el esquemático:**
> - La etapa de entrada del PPG es un inversor de ganancia 10. El esquemático todavía muestra U3:B como seguidor (ganancia 1) y está pendiente de actualizar.
> - Los operacionales trabajan a 5 V y el ADC del ESP32 admite hasta 3,3 V. Si replicas el circuito, agrega un divisor o un limitador antes del ADC.

### Firmware e interfaz

- **Firmware (ESP32):** muestrea ambos canales a 3 kHz y los envía por TCP en bloques de 30 muestras. Cada muestra ocupa 4 bytes: `uint16` ECG y `uint16` PPG, little-endian.
- **Interfaz (PyQt5 + pyqtgraph):** muestra las dos señales en tiempo real y detecta picos con SciPy. Calcula los BPM a partir de los intervalos PP (PPG) y RR (ECG), y exporta las señales y los intervalos a CSV.

## Cómo ejecutarlo

### Interfaz

Requiere Python 3.

```bash
pip install -r requirements.txt
python bio_monitor.py
```

Pulsa **ENCENDER** para ver las señales e **INICIAR** para grabar, hasta un máximo de 2 horas.

### Probar sin hardware

Con la interfaz abierta, en otra terminal:

```bash
python herramientas/simulador_esp32.py --bpm 75
```

Envía ECG y PPG sintéticos con el mismo protocolo que el ESP32.

### Firmware

1. Abre `firmware/biomonitor_esp32/biomonitor_esp32.ino` en Arduino IDE con el core de ESP32.
2. Copia `secrets.example.h` como `secrets.h`, en la misma carpeta, y escribe tu red WiFi y la IP del PC. `secrets.h` está en `.gitignore`.
3. Carga el firmware. El PC y el ESP32 deben estar en la misma red, y el firewall debe permitir TCP en el puerto 8080.

## Resultados y limitaciones

- Según el póster, el sistema permite monitorear la frecuencia cardíaca de forma continua y no invasiva por dos horas.
- **Validación de los BPM:** se hizo con la señal PPG de un paciente en reposo junto a una señal ECG **sintética** de un generador, lo que demuestra el procesamiento en paralelo de ambos canales. El póster no reporta una comparación contra un equipo clínico de referencia.
- **La calidad depende del reposo del paciente.** El movimiento mete artefactos musculares en el ECG, y un dedo mal puesto en la pinza varía la luz que llega al fotodiodo y degrada el PPG. La GUI puede interpretar esos artefactos como latidos.
- El ancho de banda del ECG (0,22–30 Hz) sirve para estimar BPM pero no cumple el estándar de diagnóstico (0,05–150 Hz), así que no se ven bien las ondas P y T.
- **Prueba del software:** con el simulador, el código de recepción y detección procesó todas las muestras y estimó correctamente 75 y 121 BPM en ambos canales. Esta prueba no evalúa la ventana gráfica ni el hardware.
- Es un prototipo académico, no un dispositivo médico ni de diagnóstico.

## Trabajo futuro

Ampliar el ancho de banda de los filtros al estándar de 0,05–150 Hz y usar ADC de mayor resolución.

## Estructura del repositorio

```
├── bio_monitor.py     Interfaz y procesamiento
├── firmware/          Firmware del ESP32
├── herramientas/      Simulador del ESP32
├── analisis/          Script de MATLAB para graficar los CSV
├── hardware/          Esquemático
└── docs/              Póster
```

Los registros de señales no se publican porque pueden contener datos de personas.

## Autores

[Hosman Javier Nieto Cruz](https://github.com/oHs-coder) · [Joel Eduardo Reyes Barrios](https://github.com/joel05reyes) · [Estefanía Polo Molano](https://github.com/Esteffannia). Universidad Distrital Francisco José de Caldas, Bogotá.

## Licencia y atribución

[MIT](LICENSE). **Si usas o te basas en este trabajo, menciona a sus autores** ([`CITATION.cff`](CITATION.cff)).
