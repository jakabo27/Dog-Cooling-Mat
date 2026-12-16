# Adafruit:
# https://learn.adafruit.com/getting-started-with-raspberry-pi-pico-circuitpython/blinky-and-a-button
#
# Circuitpython thread https://www.reddit.com/r/circuitpython/comments/vqixwx/favorite_ide_for_circuitpython/

# MCU: Raspberry Pi Pico 2W
#   Programming i2c:  https://learn.adafruit.com/circuitpython-libraries-on-any-computer-with-raspberry-pi-pico/i2c
#   Adafruit I2C and SPI example: https://learn.adafruit.com/getting-started-with-raspberry-pi-pico-circuitpython/pinouts
#   I2C and SPI example: https://www.pcbway.com/blog/technology/Raspberry_Pi_Pico_i2c_devices_with_CircuitPython.html

# ADC:
#   ADS1115 16-bit 4-channel I2C:  https://www.adafruit.com/product/1085
#       Programming: https://learn.adafruit.com/adafruit-4-channel-adc-breakouts/python-circuitpython
#       Programming more: https://docs.circuitpython.org/projects/ads1x15/en/latest/
#       Datasheet: https://www.ti.com/lit/ds/symlink/ads1115.pdf
# Rotary POT:
#   Adafruit: https://www.adafruit.com/product/5880
#   Programming: https://learn.adafruit.com/adafruit-i2c-qt-rotary-encoder/python-circuitpython

# 7-segment display:
#   Adafruit: https://www.adafruit.com/product/1002
#   Programming: https://learn.adafruit.com/adafruit-led-backpack/0-dot-56-seven-segment-backpack-circuitpython-and-python-usage

# Motor drivers:
#   DRV8714-Q1:  https://www.ti.com/product/DRV8718-Q1
#       Datasheet: https://www.ti.com/lit/ds/symlink/drv8718-q1.pdf
#   DRV8874: https://www.ti.com/product/DRV8874
#       Datasheet: https://www.ti.com/lit/ds/symlink/drv8874.pdf

import board
import supervisor
millis = supervisor.ticks_ms # so that I can call millis() instead 
import time
import busio
import analogio
import digitalio
import math
import pwmio


# My python files
import mySensors
import gateDrivers

time.sleep(0.1)

i2c = busio.I2C(scl=board.GP5, sda=board.GP4) #SCL, SDA
spi = busio.SPI(clock=board.GP18, MOSI=board.GP19, MISO=board.GP16) #CLK, MOSI, MISO
while not spi.try_lock():
    pass
spi.configure(baudrate=100000, phase=1, polarity=0) # PHASE=1 IS IMPORTANT FOR TI PARTS
spi.unlock()

# 7-segment display
from adafruit_ht16k33.segments import Seg7x4
display = Seg7x4(i2c, address=0x70)
display.brightness = 1.0
display.blink_rate = 0 # 0 for static not blinking
display.print("boot")
# display.fill(0)
# display.print("37.1F")

# Rotary Encoders
from adafruit_seesaw import rotaryio, seesaw, neopixel
from rainbowio import colorwheel
breezeSeesaw = seesaw.Seesaw(i2c, addr=0x36)
breezeEncoder = rotaryio.IncrementalEncoder(breezeSeesaw)
breezeEncoder.position = 2 # 2 * 5 = 10% duty cycle
breezeLastPosition = None
breezePixel = neopixel.NeoPixel(breezeSeesaw, 6, 1)
breezePixel.brightness = 1.0

tempSeesaw = seesaw.Seesaw(i2c, addr=0x37)
tempEncoder = rotaryio.IncrementalEncoder(tempSeesaw)
tempEncoder.position = 100 # start at 100% duty = as cold as possible
tempLastPosition = 0
tempPixel = neopixel.NeoPixel(tempSeesaw, 6, 1)
tempPixel.brightness = 1.0

# ADC
import adafruit_ads1x15.ads1115 as ADS
ads1 = ADS.ADS1115(i2c,address=72, gain=1, data_rate=128) #address=72 for temperature sensors
ads2 = ADS.ADS1115(i2c,address=73, gain=1, data_rate=128) #address=73 for other
thermTempsF = [200] * 4 # Initialize a list to hold the temperatures
mySensors.initialFakeReads(ads1, ads2)
VCC = 3.3   # Use the unused channel on second ADC to read the VCC voltage, should be 3.3V ish
# VCC = mySensors.getVCC(ads2, VCC)

led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT
led.value = True

# DRV8718-Q1 A
PWM_FREQ = 100000
DRVA_CS = digitalio.DigitalInOut(board.GP17)
DRVA_CS.direction = digitalio.Direction.OUTPUT
DRVA_CS.value = True  # Start with CS high (deselected)
DRVA_nSLEEP = digitalio.DigitalInOut(board.GP14)
DRVA_nSLEEP.direction = digitalio.Direction.OUTPUT
DRVA_nSLEEP.value = False
NFAULTA = digitalio.DigitalInOut(board.GP15)
NFAULTA.direction = digitalio.Direction.INPUT
# DRVA_IN1 = digitalio.DigitalInOut(board.GP10)
# DRVA_IN1.direction = digitalio.Direction.OUTPUT
# DRVA_IN1.value = False
# DRVA_IN2 = digitalio.DigitalInOut(board.GP11)
# DRVA_IN2.direction = digitalio.Direction.OUTPUT
# DRVA_IN2.value = False
# DRVA_IN3 = digitalio.DigitalInOut(board.GP12)
# DRVA_IN3.direction = digitalio.Direction.OUTPUT
# DRVA_IN3.value = False
# DRVA_IN4 = digitalio.DigitalInOut(board.GP13)
# DRVA_IN4.direction = digitalio.Direction.OUTPUT
# DRVA_IN4.value = False
DRVA_IN1 = pwmio.PWMOut(board.GP10, frequency=PWM_FREQ, duty_cycle=0)
DRVA_IN2 = pwmio.PWMOut(board.GP11, frequency=PWM_FREQ, duty_cycle=0)
DRVA_IN3 = pwmio.PWMOut(board.GP12, frequency=PWM_FREQ, duty_cycle=0)
DRVA_IN4 = pwmio.PWMOut(board.GP13, frequency=PWM_FREQ, duty_cycle=0)

# DRV8718-Q1 B
DRVB_CS = digitalio.DigitalInOut(board.GP20)
DRVB_CS.direction = digitalio.Direction.OUTPUT
DRVB_CS.value = True  # Start with CS high (deselected)
DRVB_nSLEEP = digitalio.DigitalInOut(board.GP3)
DRVB_nSLEEP.direction = digitalio.Direction.OUTPUT
DRVB_nSLEEP.value = False # start with other device off
# DRVB_IN1 = digitalio.DigitalInOut(board.GP6)
# DRVB_IN1.direction = digitalio.Direction.OUTPUT
# DRVB_IN1.value = False
DRVB_IN1 = pwmio.PWMOut(board.GP6, frequency=PWM_FREQ, duty_cycle=0)
# DRVB_IN2 = digitalio.DigitalInOut(board.GP7)
# DRVB_IN2.direction = digitalio.Direction.OUTPUT
# DRVB_IN2.value = False
DRVB_IN2 = pwmio.PWMOut(board.GP7, frequency=PWM_FREQ, duty_cycle=0)

# DRVB_IN3 = digitalio.DigitalInOut(board.GP8)
# DRVB_IN3.direction = digitalio.Direction.OUTPUT
# DRVB_IN3.value = False
DRVB_IN3 = pwmio.PWMOut(board.GP8, frequency=PWM_FREQ, duty_cycle=0)

# DRVB_IN4 = digitalio.DigitalInOut(board.GP9)
# DRVB_IN4.direction = digitalio.Direction.OUTPUT
# DRVB_IN4.value = False
DRVB_IN4 = pwmio.PWMOut(board.GP9, frequency=PWM_FREQ, duty_cycle=0)
NFAULTB = digitalio.DigitalInOut(board.GP2)
NFAULTB.direction = digitalio.Direction.INPUT

# DRV8874 1 - FANS, start the thing with the fans ON
NSLEEP_8874A = digitalio.DigitalInOut(board.GP22)
NSLEEP_8874A.direction = digitalio.Direction.OUTPUT
NSLEEP_8874A.value = True
IN12_8874A = digitalio.DigitalInOut(board.GP1)
IN12_8874A.direction = digitalio.Direction.OUTPUT
IN12_8874A.value = True

# DRV8874 2 - BLOWER
NSLEEP_BLOWER = digitalio.DigitalInOut(board.GP21)
NSLEEP_BLOWER.direction = digitalio.Direction.OUTPUT
NSLEEP_BLOWER.value = True
# Output fans
IN12_BLOWER = digitalio.DigitalInOut(board.GP28)
IN12_BLOWER.direction = digitalio.Direction.OUTPUT
IN12_BLOWER.value = True

# PWM signal for blower
PWM_BLOWER = pwmio.PWMOut(board.GP0, frequency=25000, duty_cycle=0)  # GP0 is the actual pin
# PWM_BLOWER.duty_cycle = int(0 / 100 * 65535)

# --- Main Program ---
gateDrivers.initialize_drv(DRVA_CS, DRVA_nSLEEP, DRVB_nSLEEP, spi)
gateDrivers.initialize_drv(DRVB_CS, DRVA_nSLEEP, DRVB_nSLEEP, spi)
# gateDrivers.read_and_print_status(DRVA_CS, spi)
# gateDrivers.read_and_print_status(DRVB_CS, spi)
# # Read back all registers and see if they're as expected
# gateDrivers.verify_registers(DRVA_CS, spi)
# gateDrivers.verify_registers(DRVB_CS, spi)

# DRV8718 B Pinout
# Channel 1 (IN1) = OUT7
# Channel 2 (IN1) = OUT8
# Channel 3 (IN2) = OUT9
# Channel 4 (IN2) = OUT10 (Top Left, Left near intake)
# Channel 5 (IN4) and 6 (IN3) = OUT11 and OUT12, Top left FLAT module
# Channel 7 (IN3) = BIG2 (Bottom Left, Right near center)
# Channel 8 (IN4) = BIG1 (Top Left, Right near center)


# To turn on BIG4 only:  It's on GH8 of DRV8718 B
# Channel 8 is controlled by IN4
# So turn on IN4, since nothing is on HB7 nothing else will happen

# DRVB_IN1.value = True
# DRVB_IN2.value = True
# DRVB_IN2.duty_cycle = int(0 / 100 * 65535)
# DRVB_IN3.value = True
# DRVB_IN4.value = True
# DRVA_IN1.value = True
# DRVA_IN2.value = True
# DRVA_IN3.value = True
# DRVA_IN4.value = True

# --- Configuration Options ---
# Set to True to only power IN1, IN3, and IN4 (Channels 1, 2, 7, 8, plus 5 and 6 if connected)
# Set to False to power all modules
HALF_POWER_MODE = False

lastTemperatureUpdate = 0
breezeLastChangedTime = 0
tempLastChangedTime = 0
globalTECDuty = 0
globalAverageTemp = 0
globalMinTemp = 0

while True:
    now = time.monotonic() # Better than ticks_ms() for long-running timing

    # TEMPERATURE SENSING
    if (now - lastTemperatureUpdate >= 0.5): # 0.5 seconds
        lastTemperatureUpdate = now
        try:
            # Note: We dropped ads1 and ads2 arguments because they are global now
            mySensors.updateTemperatures(thermTempsF) 
            sortedTemps = sorted(thermTempsF)
            globalAverageTemp = (sortedTemps[1] + sortedTemps[2]) / 2
            globalMinTemp = sortedTemps[0]

            if (now - breezeLastChangedTime > 3.0) and (now - tempLastChangedTime > 3.0):
                display.print(f"{globalMinTemp:.2f}")
        except OSError:
            print("I2C bus error during temperature read. Retrying next loop.")

    # BREEZE ENCODER
    try:
        breezePosition = min(100, max(0, 5 * breezeEncoder.position))
        if breezePosition in (0, 100):
            if breezeEncoder.position < 0:  
                breezeEncoder.position = 0
            elif breezeEncoder.position > 20:
                breezeEncoder.position = 20

        if breezePosition != breezeLastPosition:
            breezeLastPosition = breezePosition
            breezeLastChangedTime = time.monotonic()

            PWM_BLOWER.duty_cycle = int(breezePosition / 100 * 65535)

            display.fill(0)
            display.print(breezePosition)

            if breezePosition <= 0: 
                breezePixel.brightness = 0
            else: 
                breezePixel.brightness = 1.0
            breezePixel.fill(colorwheel(breezePosition + 60))
    except OSError:
        pass # Ignore I2C hiccups from the seesaw board

    # TEMP ENCODER & DUTY CYCLE
    try:
        tempPosition = min(100, max(0, tempEncoder.position))
        if tempPosition in (0, 100):
            if tempEncoder.position < 0:  
                tempEncoder.position = 0
            elif tempEncoder.position > 100:
                tempEncoder.position = 100

        if tempPosition != tempLastPosition:
            tempLastPosition = tempPosition
            tempLastChangedTime = time.monotonic()
            globalTECDuty = tempPosition
            
            duty_16bit = int(globalTECDuty / 100 * 65535)
            
            if HALF_POWER_MODE:
                # Only power IN1 (Ch 1 & 2), IN3 (Ch 6 & 7), IN4 (Ch 5 & 8)
                DRVA_IN1.duty_cycle = 0
                DRVA_IN2.duty_cycle = 0
                DRVA_IN3.duty_cycle = duty_16bit
                DRVA_IN4.duty_cycle = duty_16bit
                
                DRVB_IN1.duty_cycle = 0
                DRVB_IN2.duty_cycle = 0
                DRVB_IN3.duty_cycle = duty_16bit
                DRVB_IN4.duty_cycle = duty_16bit
            else:
                # Full Power: Apply to all channels
                DRVA_IN1.duty_cycle = duty_16bit
                DRVA_IN2.duty_cycle = duty_16bit
                DRVA_IN3.duty_cycle = duty_16bit
                DRVA_IN4.duty_cycle = duty_16bit
                
                DRVB_IN1.duty_cycle = duty_16bit
                DRVB_IN2.duty_cycle = duty_16bit
                DRVB_IN3.duty_cycle = duty_16bit
                DRVB_IN4.duty_cycle = duty_16bit

            display.fill(0)
            display.print(tempPosition)
            tempPixel.fill(colorwheel(tempPosition * 1.6))
    except OSError:
        pass

    # FAN CONTROL (Logic remains unchanged)
    if (globalTECDuty == 0) and (globalAverageTemp > 60):
        IN12_8874A.value = False
        IN12_BLOWER.value = False
    if (globalTECDuty > 0):
        IN12_8874A.value = True
        IN12_BLOWER.value = True
        
    led.value = not led.value