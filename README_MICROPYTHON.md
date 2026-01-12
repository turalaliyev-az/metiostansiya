# ESP32 MicroPython Yükləmə Təlimatı

## 📦 Lazımi proqramlar

```bash
# esptool və ampy quraşdırın
pip install esptool adafruit-ampy
```

## 1️⃣ MicroPython Firmware Yükləmə

### Addım 1: ESP32 flash-ı təmizlə
```bash
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash
```

### Addım 2: MicroPython firmware yüklə
```bash
# Firmware endirin (ən son versiya):
wget https://micropython.org/download/ESP32_GENERIC/ESP32_GENERIC-20240222-v1.22.2.bin

# Flash edin:
esptool.py --chip esp32 --port /dev/ttyUSB0 --baud 460800 write_flash -z 0x1000 ESP32_GENERIC-20240222-v1.22.2.bin
```

## 2️⃣ Kodları ESP32-yə yüklə

### Variant A: ampy ilə (tövsiyə)
```bash
# boot.py yüklə
ampy --port /dev/ttyUSB0 put boot.py

# main.py yüklə
ampy --port /dev/ttyUSB0 put main.py

# Faylları yoxla
ampy --port /dev/ttyUSB0 ls
```

### Variant B: rshell ilə
```bash
# rshell quraşdır
pip install rshell

# rshell ilə qoşul
rshell -p /dev/ttyUSB0

# rshell içində:
cp boot.py /pyboard/
cp main.py /pyboard/
ls /pyboard/
repl  # REPL-ə keçmək üçün (Ctrl+X ilə çıxmaq)
```

### Variant C: Thonny IDE (ən asan)
```bash
# Thonny quraşdır
sudo apt install thonny

# Thonny açın
# Tools > Options > Interpreter
# "MicroPython (ESP32)" seçin
# Port: /dev/ttyUSB0
# Faylları sürüşdürüb buraxın və ya File > Save to Device
```

## 3️⃣ Kodu test edin

### Serial monitor ilə
```bash
# screen ilə
screen /dev/ttyUSB0 115200

# və ya minicom ilə
minicom -D /dev/ttyUSB0 -b 115200

# və ya ampy ilə
ampy --port /dev/ttyUSB0 run main.py
```

## 🔌 Pin Bağlantıları

**ESP32 UART2:**
- **GPIO 17 (TX2)** → Sensor RX
- **GPIO 16 (RX2)** → Sensor TX
- **GND** → Sensor GND
- **3.3V** və ya **5V** → Sensor VCC (sensor spesifikasiyasına görə)

## 🔧 Problemlərin həlli

### Problem: Port icazə xətası
```bash
sudo usermod -a -G dialout $USER
# Sonra logout/login edin
```

### Problem: Port məşğuldur
```bash
# ESP32-ni yenidən taxın
# və ya lsof ilə yoxlayın:
sudo lsof /dev/ttyUSB0
```

### Problem: Firmware yüklənmir
```bash
# ESP32-ni boot rejiminə salın:
# 1. BOOT düyməsini basılı saxlayın
# 2. EN (RESET) düyməsinə basın
# 3. EN-i buraxın
# 4. BOOT-u buraxın
# 5. Yenidən esptool əmrini işə salın
```

## 📝 Faydalı əmrlər

```bash
# REPL-ə girmək (serial)
screen /dev/ttyUSB0 115200

# Faylları görmək
ampy --port /dev/ttyUSB0 ls

# Fayl oxumaq
ampy --port /dev/ttyUSB0 get main.py

# Fayl silmək
ampy --port /dev/ttyUSB0 rm main.py

# ESP32-ni restart etmək (REPL-də)
# Ctrl+D
```

## ⚡ Sürətli başlanğıc (hamısı bir yerdə)

```bash
# 1. Alətləri quraşdır
pip install esptool adafruit-ampy

# 2. Flash təmizlə
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash

# 3. Firmware yüklə (əvvəlcə endirin)
esptool.py --chip esp32 --port /dev/ttyUSB0 --baud 460800 write_flash -z 0x1000 ESP32_GENERIC-20240222-v1.22.2.bin

# 4. Kodları yüklə
ampy --port /dev/ttyUSB0 put boot.py
ampy --port /dev/ttyUSB0 put main.py

# 5. Test et
screen /dev/ttyUSB0 115200
# (Ctrl+A, sonra K ilə çıxmaq)
```

## 🎯 Nəticə

ESP32 yenidən başladıqda, `boot.py` sonra `main.py` avtomatik işləyəcək və sensor məlumatları hər 2 saniyədə ekrana çap olunacaq.
