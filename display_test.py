from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from luma.core.render import canvas
import time

serial = i2c(port=1, address=0x3C)
device = ssd1306(serial, width=128, height=64)

with canvas(device) as draw:
    draw.text((0, 0), "SYSTEM ONLINE", fill="white")
    draw.text((0, 16), "SmartTray AI", fill="white")
    draw.text((0, 32), "Task:", fill="white")
    draw.text((0, 48), "Base Analyse", fill="white")

time.sleep(10)
device.clear()
