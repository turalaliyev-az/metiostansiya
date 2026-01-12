#include <Arduino.h>

// Sensorun UART əmrləri və cavab formatı (manualdan)
const byte command[] = {0xFF, 0x01, 0x86, 0x00, 0x00, 0x00, 0x00, 0x00, 0x79};
const int RESPONSE_SIZE = 26;

// Temperatur ofseti – sənin testlərinə görə tənzimlə (məsələn, -6.5, çünki sensor yüksək göstərir)
const float TEMPERATURE_OFFSET = -6.5;

// Checksum hesablama funksiyası
byte calculateChecksum(byte data[]) {
  int sum = 0;
  for (int i = 1; i < 25; i++) {  // Byte1-dən Byte24-ə qədər (indeks 1-24)
    sum += data[i];
  }
  return (~sum & 0xFF) + 1;  // Invert + 1
}

void setup() {
  // Serial monitor üçün (USB, debug üçün)
  Serial.begin(9600);
  Serial.println("ZPHS01B Sensor Oxuma Basladi...");

  // ESP32-də Serial1 əvəzinə Serial2 istifadə edək (GPIO 16 RX, GPIO 17 TX)
  Serial2.begin(9600);  // Baud rate 9600, 8N1 default
}

void loop() {
  // Command göndər
  Serial2.write(command, sizeof(command));

  // Cavab oxu (26 bayt gözlə)
  byte response[RESPONSE_SIZE];
  int bytesRead = Serial2.readBytes(response, RESPONSE_SIZE);

  if (bytesRead == RESPONSE_SIZE && response[0] == 0xFF && response[1] == 0x86) {
    // Checksum yoxla
    byte calcCheck = calculateChecksum(response);
    if (calcCheck == response[25]) {
      // Dəyərləri parse et (manualdan)
      int pm1_0 = (response[2] << 8) | response[3];
      int pm2_5 = (response[4] << 8) | response[5];
      int pm10 = (response[6] << 8) | response[7];
      int co2 = (response[8] << 8) | response[9];
      byte voc = response[10];

      int temp_raw = (response[11] << 8) | response[12];
      float temperature = ((temp_raw - 500) * 0.1) + TEMPERATURE_OFFSET;  // Ofset tətbiq et

      int humidity = (response[13] << 8) | response[14];
      float ch2o = ((response[15] << 8) | response[16]) * 0.001;
      float co = ((response[17] << 8) | response[18]) * 0.1;
      float o3 = ((response[19] << 8) | response[20]) * 0.01;
      float no2 = ((response[21] << 8) | response[22]) * 0.01;

      // Serial monitora çıxış (PC-yə)
      Serial.print("PM1.0: "); Serial.print(pm1_0); Serial.println(" µg/m³");
      Serial.print("PM2.5: "); Serial.print(pm2_5); Serial.println(" µg/m³");
      Serial.print("PM10: "); Serial.print(pm10); Serial.println(" µg/m³");
      Serial.print("CO2: "); Serial.print(co2); Serial.println(" ppm");
      Serial.print("VOC: "); Serial.print(voc); Serial.println(" grade");
      Serial.print("Temperature: "); Serial.print(temperature, 1); Serial.println(" °C (corrected)");
      Serial.print("Humidity: "); Serial.print(humidity); Serial.println(" %RH");
      Serial.print("CH2O: "); Serial.print(ch2o, 3); Serial.println(" mg/m³");
      Serial.print("CO: "); Serial.print(co, 1); Serial.println(" ppm");
      Serial.print("O3: "); Serial.print(o3, 2); Serial.println(" ppm");
      Serial.print("NO2: "); Serial.print(no2, 2); Serial.println(" ppm");
      Serial.println("-------------------");
    } else {
      Serial.println("Checksum sehv!");
    }
  } else {
    Serial.println("Cavab sehv ve ya qisa!");
  }

  delay(2000);  // 2 saniyə gözlə (istiləşməni azaltmaq üçün)
}
