# Banc de température PT100 - programme du Pico (MicroPython)
# MAX31865 sur SPI0 : CLK=GP18, SDI=GP19, SDO=GP16, CS=GP17
# Chaque ligne envoyée : temps en ms, valeur brute, résistance en ohms

from machine import Pin, SPI
import time

PERIODE_MS = 200   # 5 mesures par seconde
R_REF = 430.0      # résistance de référence du module, en ohms

spi = SPI(0, baudrate=500000, polarity=0, phase=1,
          sck=Pin(18), mosi=Pin(19), miso=Pin(16))
cs = Pin(17, Pin.OUT, value=1)


def ecrire(registre, valeur):
    cs(0)
    spi.write(bytes([registre | 0x80, valeur]))
    cs(1)


def lire(registre, n):
    cs(0)
    spi.write(bytes([registre]))
    donnees = spi.read(n)
    cs(1)
    return donnees


ecrire(0x00, 0x11)  # montage 3 fils, filtre secteur 50 Hz
ecrire(0x00, 0xD3)  # + polarisation, conversion continue, effacement des défauts
time.sleep_ms(100)

debut = time.ticks_ms()
prochain = debut

while True:
    d = lire(0x01, 2)
    if d[1] & 1:  # défaut : sonde débranchée ou mal câblée
        print("# defaut PT100")
        ecrire(0x00, 0xD3)
    brut = ((d[0] << 8) | d[1]) >> 1
    resistance = brut * R_REF / 32768
    print("{},{},{:.3f}".format(time.ticks_diff(time.ticks_ms(), debut),
                                brut, resistance))
    prochain = time.ticks_add(prochain, PERIODE_MS)
    time.sleep_ms(max(0, time.ticks_diff(prochain, time.ticks_ms())))
