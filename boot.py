# boot.py -- ESP32 başlanğıc faylı
# Bu fayl ESP32 yandığında ilk olaraq işləyir

import gc
import esp

# ESP debug çıxışını söndür (istəyə görə)
esp.osdebug(None)

# Yaddaş təmizliyi
gc.collect()

print("ESP32 MicroPython hazırdır!")
print("main.py işə başlayır...")
