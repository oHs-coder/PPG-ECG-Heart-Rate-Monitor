/**
 * ╔══════════════════════════════════════════════════════════╗
 * ║      BIOMONITOR PRO — Firmware ESP32                    ║
 * ║      Adquisición ECG + PPG  →  TCP WiFi                  ║
 * ║      Bioingeniería II - Proyecto 1 - 2026-1               ║
 * ╚══════════════════════════════════════════════════════════╝
 *
 * Protocolo: flujo TCP binario, 4 bytes por muestra (little-endian):
 *   uint16 ECG | uint16 PPG   (cuentas del ADC, 0-4095)
 *   Se envían bloques de 30 muestras (10 ms a 3 kHz) con TCP_NODELAY.
 */

#include <Arduino.h>
#include <WiFi.h>
#include "secrets.h"   // copia secrets.example.h como secrets.h

// ═══════════════════════════════════════════
//  CONFIGURACIÓN
// ═══════════════════════════════════════════
const char* WIFI_SSID     = WIFI_SSID_VALUE;
const char* WIFI_PASSWORD = WIFI_PASSWORD_VALUE;
const char* SERVER_IP     = SERVER_IP_VALUE;
const int   SERVER_PORT   = 8080;
const int   FS_HZ         = 3000;

// ═══════════════════════════════════════════
//  PINES
// ═══════════════════════════════════════════
const int PIN_ECG = 34;   // ADC1: compatible con WiFi activo
const int PIN_PPG = 32;   // ADC1, según el esquemático
const int PIN_LED = 2;

// ═══════════════════════════════════════════
//  VARIABLES GLOBALES
// ═══════════════════════════════════════════
WiFiClient client;

const unsigned long SAMPLE_PERIOD_US = 1000000UL / FS_HZ;
unsigned long last_sample_us = 0;

// Buffer optimizado: 30 muestras = ~10ms @ 3kHz
const int TX_BATCH = 30;
struct Sample {
    uint16_t ecg;
    uint16_t ppg;
} __attribute__((packed));

Sample tx_buf[TX_BATCH];
int tx_count = 0;

// ═══════════════════════════════════════════
//  FUNCIONES
// ═══════════════════════════════════════════
void connect_wifi() {
    Serial.printf("[WiFi] Conectando a %s", WIFI_SSID);
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }
    Serial.printf("\n[WiFi] Conectado. IP: %s\n", WiFi.localIP().toString().c_str());
}

bool connect_server() {
    Serial.printf("[TCP] Conectando a %s:%d ...\n", SERVER_IP, SERVER_PORT);
    if (client.connect(SERVER_IP, SERVER_PORT, 3000)) {
        // Configurar TCP para baja latencia
        client.setNoDelay(true);  // TCP_NODELAY
        Serial.println("[TCP] Conexión establecida (modo binario).");
        return true;
    }
    Serial.println("[TCP] No se pudo conectar. Reintentando...");
    return false;
}

// ═══════════════════════════════════════════
//  SETUP
// ═══════════════════════════════════════════
void setup() {
    Serial.begin(115200);
    pinMode(PIN_LED, OUTPUT);

    // ADC: 12 bits
    analogReadResolution(12);
    analogSetPinAttenuation(PIN_ECG, ADC_11db);
    analogSetPinAttenuation(PIN_PPG, ADC_11db);

    connect_wifi();
    while (!connect_server()) {
        delay(2000);
    }

    last_sample_us = micros();
    Serial.println("[INFO] Iniciando transmisión binaria...");
}

// ═══════════════════════════════════════════
//  LOOP
// ═══════════════════════════════════════════
void loop() {
    // Reconexión WiFi
    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("[WiFi] Reconectando...");
        WiFi.reconnect();
        delay(1000);
        return;
    }

    // Reconexión TCP
    if (!client.connected()) {
        Serial.println("[TCP] Reconectando...");
        client.stop();
        delay(500);
        if (!connect_server()) {
            delay(2000);
            return;
        }
        tx_count = 0;
        last_sample_us = micros();
    }

    // Muestreo a frecuencia fija
    unsigned long now = micros();
    if ((now - last_sample_us) < SAMPLE_PERIOD_US) return;
    if ((now - last_sample_us) > SAMPLE_PERIOD_US * TX_BATCH) {
        // Atraso mayor que un bloque (red lenta): se pierde ese tramo
        Serial.println("[WARN] Muestreo atrasado, se perdieron muestras");
        last_sample_us = now;
    } else {
        last_sample_us += SAMPLE_PERIOD_US;   // evita acumular deriva
    }

    // Leer señales
    tx_buf[tx_count].ecg = analogRead(PIN_ECG);
    tx_buf[tx_count].ppg = analogRead(PIN_PPG);
    tx_count++;

    // Enviar cada TX_BATCH muestras
    if (tx_count >= TX_BATCH) {
        size_t written = client.write((const uint8_t*)tx_buf, sizeof(tx_buf));
        tx_count = 0;

        if (written == sizeof(tx_buf)) {
            digitalWrite(PIN_LED, !digitalRead(PIN_LED));
        } else {
            // Un bloque incompleto desalinearía el flujo: se abre otra conexión
            Serial.printf("[ERROR] Envío incompleto: %u/%u bytes. Reconectando...\n",
                          (unsigned)written, (unsigned)sizeof(tx_buf));
            client.stop();
        }
    }
}
