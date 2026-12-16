import math
from adafruit_ads1x15.analog_in import AnalogIn
import adafruit_ads1x15.ads1115 as ADS

# Initialize channels ONCE globally, not inside the loop
ads1_chan0 = None
ads1_chan1 = None
ads1_chan2 = None
ads1_chan3 = None
ads2_chan0 = None

def setup_channels(ads1, ads2):
    global ads1_chan0, ads1_chan1, ads1_chan2, ads1_chan3, ads2_chan0
    ads1_chan0 = AnalogIn(ads1, ADS.P0)
    ads1_chan1 = AnalogIn(ads1, ADS.P1)
    ads1_chan2 = AnalogIn(ads1, ADS.P2)
    ads1_chan3 = AnalogIn(ads1, ADS.P3)
    ads2_chan0 = AnalogIn(ads2, ADS.P0)

def thermToF(r, Ro=10000.0, To=25.0, beta=3950.0):
    steinhart = math.log(r / Ro) / beta
    steinhart += 1.0 / (To + 273.15)
    steinhart = (1.0 / steinhart) - 273.15
    return (steinhart * 9.0/5.0) + 32.0

def getVCC():
    return ads2_chan0.voltage

def initialFakeReads(ads1, ads2):
    setup_channels(ads1, ads2)
    _ = ads1_chan0.voltage
    _ = ads1_chan1.voltage
    _ = ads1_chan2.voltage
    _ = ads1_chan3.voltage
    _ = ads2_chan0.voltage

def updateTemperatures(temps):
    # VCC2 = ads2_chan0.voltage
    VCC2 = 3.302 

    # Thermistor 1
    therm_voltage = ads1_chan0.voltage
    if (VCC2 - therm_voltage > 0.001) and (0.5 < therm_voltage < 3.0):
        temps[0] = thermToF((10000 * therm_voltage) / (VCC2 - therm_voltage))

    # Thermistor 2
    therm_voltage = ads1_chan1.voltage
    if (VCC2 - therm_voltage > 0.001) and (0.5 < therm_voltage < 3.0):
        temps[1] = thermToF((10000 * therm_voltage) / (VCC2 - therm_voltage))

    # Thermistor 3
    therm_voltage = ads1_chan2.voltage
    if (VCC2 - therm_voltage > 0.001) and (0.5 < therm_voltage < 3.0):
        temps[2] = thermToF((10000 * therm_voltage) / (VCC2 - therm_voltage))

    # Thermistor 4
    therm_voltage = ads1_chan3.voltage
    if (VCC2 - therm_voltage > 0.001) and (0.5 < therm_voltage < 3.0):
        temps[3] = thermToF((10000 * therm_voltage) / (VCC2 - therm_voltage))