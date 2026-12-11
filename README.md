# Monitoreo del ritmo cardiaco con adquisición simultánea de PPG y ECG

![ESP32](https://img.shields.io/badge/MCU-ESP32-red) ![Python](https://img.shields.io/badge/GUI-Python-blue) ![License](https://img.shields.io/badge/License-MIT-green)

> *Low-cost embedded system that acquires ECG and PPG at the same time (ESP32 + analog conditioning), streams them over WiFi and estimates heart rate from R-R and peak-to-peak intervals in a Python GUI.*

Proyecto de **Bioinstrumentación 2** (Ingeniería Electrónica, Universidad Distrital Francisco José de Caldas). Adquirir ECG y PPG a la vez permite validar la frecuencia cardíaca con dos métodos independientes y deja la base para estudiar variabilidad del ritmo cardíaco y tiempo de tránsito de pulso.

<p align="center"><img src="docs/poster_vista_previa.png" width="85%" alt="Póster del proyecto"></p>

📄 [Póster completo (PDF)](docs/poster_PPG_ECG.pdf)

## Diseño

```
PPG: LED IR + fotodiodo (pinza 3D) ─▶ Amp. inversor G=10 + offset 2,5 V ─▶ HPF 0,22 Hz ─▶ LPF 5 Hz ─┐
                                                                                                   ├▶ ESP32 (ADC, WiFi) ─▶ GUI Python
ECG: 3 electrodos (RA, LA, RL, derivación I) ─▶ Inst. Amp. G=1000 ─▶ HPF 0,22 Hz ─▶ LPF 30 Hz ─────┘
```

| Canal | Sensor | Ganancia | Pasa-altos | Pasa-bajos | Nivel DC |
|---|---|---|---|---|---|
| PPG | LED infrarrojo + fotodiodo en pinza diseñada en 3D | 10 (inversor) | 0,22 Hz | 5 Hz | 2,5 V |
| ECG | 3 electrodos, derivación I | 1000 (instrumentación) | 0,22 Hz | 30 Hz | 2,5 V |

**Interfaz en Python:** muestra ambas señales en tiempo real, calcula los BPM midiendo el intervalo entre picos (PP en PPG, RR en ECG) y guarda los datos en CSV.

## Resultados y limitaciones

- Según el póster, el sistema permite monitorear la frecuencia cardíaca de forma continua y no invasiva por dos horas.
- **Validación de los BPM:** se hizo con la señal PPG de un paciente en reposo junto a una señal ECG **sintética** de un generador, lo que demuestra el procesamiento en paralelo de ambos canales. El póster no reporta una comparación contra un equipo clínico de referencia.
- **La calidad depende del reposo del paciente.** El movimiento mete artefactos musculares en el ECG, y un dedo mal puesto en la pinza varía la luz que llega al fotodiodo y degrada el PPG. La GUI puede interpretar esos artefactos como latidos.
- El ancho de banda del ECG (0,22–30 Hz) sirve para estimar BPM pero no cumple el estándar de diagnóstico (0,05–150 Hz), así que no se ven bien las ondas P y T.

## Trabajo futuro

Ampliar el ancho de banda de los filtros al estándar de 0,05–150 Hz y usar ADC de mayor resolución.

## Estado del repositorio

Documenta el diseño con el póster. **El firmware del ESP32, los esquemáticos fuente y la GUI en Python todavía no están publicados aquí.**

## Autores

Hosman Javier Nieto Cruz · Joel Eduardo Reyes Barrios · Estefanía Polo Molano. Universidad Distrital Francisco José de Caldas, Bogotá.

## Licencia y atribución

[MIT](LICENSE). **Si usas o te basas en este trabajo, menciona a sus autores** ([`CITATION.cff`](CITATION.cff)).
