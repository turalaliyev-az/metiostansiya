#!/bin/bash
# ESP32 MicroPython Yükləmə Skripti
# Bu skript ESP32-yə MicroPython yükləyir və sizin kodlarınızı əlavə edir

set -e  # Xəta baş verdikdə dayansın

# Rənglər
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# ESP32 portu (əgər fərqlidirsə, dəyişin)
PORT="/dev/ttyUSB0"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}ESP32 MicroPython Yükləmə ${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Virtual environment aktiv et
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment yaradılır...${NC}"
    python3 -m venv venv
    ./venv/bin/pip install esptool adafruit-ampy
fi

source venv/bin/activate

# Portu yoxla
if [ ! -e "$PORT" ]; then
    echo -e "${RED}Xəta: $PORT tapılmadı!${NC}"
    echo -e "${YELLOW}ESP32-ni USB ilə qoşduğunuzdan əmin olun${NC}"
    echo -e "${YELLOW}Mövcud portlar:${NC}"
    ls -l /dev/ttyUSB* 2>/dev/null || echo "Heç bir ttyUSB portu tapılmadı"
    exit 1
fi

echo -e "${YELLOW}Port: $PORT${NC}"
echo ""

# Addım 1: Flash Təmizlə
echo -e "${GREEN}[1/4] ESP32 flash-ını təmizləyirəm...${NC}"
read -p "Davam etmək üçün ENTER basın (və ya Ctrl+C ilə çıxın)..." dummy
esptool.py --chip esp32 --port $PORT erase_flash
echo -e "${GREEN}✓ Flash təmizləndi${NC}"
echo ""

# Addım 2: MicroPython Firmware Yüklə
echo -e "${GREEN}[2/4] MicroPython firmware-ni yükləyirəm...${NC}"
if [ ! -f "ESP32_GENERIC.bin" ]; then
    echo -e "${YELLOW}Firmware endirilir...${NC}"
    wget -O ESP32_GENERIC.bin https://micropython.org/resources/firmware/ESP32_GENERIC-20240222-v1.22.2.bin
fi

esptool.py --chip esp32 --port $PORT --baud 460800 write_flash -z 0x1000 ESP32_GENERIC.bin
echo -e "${GREEN}✓ Firmware yükləndi${NC}"
echo ""

# 2 saniyə gözlə ki, ESP32 restart olsun
echo -e "${YELLOW}ESP32 restart olur...${NC}"
sleep 3

# Addım 3: Kodları Yüklə
echo -e "${GREEN}[3/4] Python kodlarını yükləyirəm...${NC}"
ampy --port $PORT put boot.py
echo -e "${GREEN}✓ boot.py yükləndi${NC}"

ampy --port $PORT put main.py
echo -e "${GREEN}✓ main.py yükləndi${NC}"
echo ""

# Addım 4: Faylları yoxla
echo -e "${GREEN}[4/4] Yüklənmiş faylları yoxlayıram...${NC}"
ampy --port $PORT ls
echo ""

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✓ Uğurla tamamlandı!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}ESP32-ni restart edin (EN düyməsinə basın)${NC}"
echo ""
echo -e "${YELLOW}Serial monitor ilə nəticələri görmək üçün:${NC}"
echo -e "  screen $PORT 115200"
echo -e "${YELLOW}və ya:${NC}"
echo -e "  minicom -D $PORT -b 115200"
echo ""
echo -e "${YELLOW}Pin bağlantıları:${NC}"
echo -e "  GPIO 17 (TX2) → Sensor RX"
echo -e "  GPIO 16 (RX2) → Sensor TX"
echo -e "  GND           → Sensor GND"
echo -e "  3.3V/5V       → Sensor VCC"
echo ""
