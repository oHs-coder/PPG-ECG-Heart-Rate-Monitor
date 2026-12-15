% -------------------------------------------------
% Graficar señales ECG y PPG desde el CSV que exporta bio_monitor.py
% -------------------------------------------------

clc
clear
close all

% Leer archivo CSV
datos = readtable('senales_ECG_PPG.csv');

% Extraer columnas
tiempo = datos.tiempo_s;
ecg = datos.ecg;
ppg = datos.ppg;

%% -------------------------
% Grafica ECG
% -------------------------
figure
plot(tiempo, ecg, 'b')
grid on
title('Señal ECG')
xlabel('Tiempo (s)')
ylabel('Amplitud')

%% -------------------------
% Grafica PPG
% -------------------------
figure
plot(tiempo, ppg, 'r')
grid on
title('Señal PPG')
xlabel('Tiempo (s)')
ylabel('Amplitud')

%% -------------------------
% Ambas señales juntas
% -------------------------
figure
plot(tiempo, ecg)
hold on
plot(tiempo, ppg)
grid on

title('ECG y PPG vs Tiempo')
xlabel('Tiempo (s)')
ylabel('Amplitud')

legend('ECG','PPG')