from machine import UART, Pin
import time

# UART konfiqurasiyası (ESP32 UART2: TX=GPIO17, RX=GPIO16)
uart = UART(2, baudrate=9600, tx=17, rx=16, timeout=1000)

# Sensorun UART əmri
COMMAND = bytes([0xFF, 0x01, 0x86, 0x00, 0x00, 0x00, 0x00, 0x00, 0x79])
RESPONSE_SIZE = 26

# Temperatur ofseti
TEMPERATURE_OFFSET = -6.5

def calculate_checksum(data):
    """Checksum hesablama funksiyası"""
    total = sum(data[1:25])  # Byte1-dən Byte24-ə qədər
    return (~total & 0xFF) + 1

def read_sensor():
    """Sensoru oxu və məlumatları parse et"""
    # UART buffer-i təmizlə
    uart.read()
    
    # Əmr göndər
    uart.write(COMMAND)
    
    # Cavab gözlə (100ms)
    time.sleep_ms(100)
    
    # Cavabı oxu
    response = uart.read(RESPONSE_SIZE)
    
    if response is None or len(response) != RESPONSE_SIZE:
        print("Cavab sehv ve ya qisa! Alınan:", len(response) if response else 0, "bayt")
        return None
    
    # Başlıq yoxla
    if response[0] != 0xFF or response[1] != 0x86:
        print("Başlıq sehv!")
        return None
    
    # Checksum yoxla
    calc_check = calculate_checksum(response)
    if calc_check != response[25]:
        print(f"Checksum sehv! Hesablanmış: {calc_check:02X}, Alınan: {response[25]:02X}")
        return None
    
    # Məlumatları parse et
    data = {}
    data['pm1_0'] = (response[2] << 8) | response[3]
    data['pm2_5'] = (response[4] << 8) | response[5]
    data['pm10'] = (response[6] << 8) | response[7]
    data['co2'] = (response[8] << 8) | response[9]
    data['voc'] = response[10]
    
    temp_raw = (response[11] << 8) | response[12]
    data['temperature'] = ((temp_raw - 500) * 0.1) + TEMPERATURE_OFFSET
    
    data['humidity'] = (response[13] << 8) | response[14]
    data['ch2o'] = ((response[15] << 8) | response[16]) * 0.001
    data['co'] = ((response[17] << 8) | response[18]) * 0.1
    data['o3'] = ((response[19] << 8) | response[20]) * 0.01
    data['no2'] = ((response[21] << 8) | response[22]) * 0.01
    
    return data

def print_data(data):
    """Məlumatları ekrana çap et"""
    if data is None:
        return
    
    print("=" * 40)
    print(f"PM1.0:       {data['pm1_0']} µg/m³")
    print(f"PM2.5:       {data['pm2_5']} µg/m³")
    print(f"PM10:        {data['pm10']} µg/m³")
    print(f"CO2:         {data['co2']} ppm")
    print(f"VOC:         {data['voc']} grade")
    print(f"Temperature: {data['temperature']:.1f} °C (corrected)")
    print(f"Humidity:    {data['humidity']} %RH")
    print(f"CH2O:        {data['ch2o']:.3f} mg/m³")
    print(f"CO:          {data['co']:.1f} ppm")
    print(f"O3:          {data['o3']:.2f} ppm")
    print(f"NO2:         {data['no2']:.2f} ppm")
    print("=" * 40)

# Ana proqram
print("ZPHS01B Sensor Oxuma Basladi (MicroPython)...")
print(f"UART2: TX=GPIO17, RX=GPIO16, Baud=9600")
print()

while True:
    try:
        data = read_sensor()
        print_data(data)
        time.sleep(2)  # 2 saniyə gözlə
    except KeyboardInterrupt:
        print("\nProqram dayandırıldı")
        break
    except Exception as e:
        print(f"Xəta: {e}")
        time.sleep(2)
