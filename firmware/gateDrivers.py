import time
import board
import digitalio
import busio
from collections import OrderedDict
# --- Register Map ---
# Using OrderedDict to ensure the iteration order is maintained.
register_map = OrderedDict([
    ("IC_STAT1", {"address": 0x00, "value": 0x80}),
    ("VDS_STAT1", {"address": 0x01, "value": 0x00}),
    ("VDS_STAT2", {"address": 0x02, "value": 0x00}),
    ("VGS_STAT1", {"address": 0x03, "value": 0x00}),
    ("VGS_STAT2", {"address": 0x04, "value": 0x00}),
    ("IC_STAT2", {"address": 0x05, "value": 0x00}),
    ("IC_STAT3", {"address": 0x06, "value": 0x08}),
    ("IC_CTRL1", {"address": 0x07, "value": 0x86}),
    ("IC_CTRL2", {"address": 0x08, "value": 0x42}),
    ("BRG_CTRL1", {"address": 0x09, "value": 0xFF}),
    ("BRG_CTRL2", {"address": 0x0A, "value": 0xFF}),
    ("PWM_CTRL1", {"address": 0x0B, "value": 0x05}),
    ("PWM_CTRL2", {"address": 0x0C, "value": 0xAF}),
    ("PWM_CTRL3", {"address": 0x0D, "value": 0x00}),
    ("PWM_CTRL4", {"address": 0x0E, "value": 0xFF}),
    ("IDRV_CTRL1", {"address": 0x0F, "value": 0xFF}),
    ("IDRV_CTRL2", {"address": 0x10, "value": 0xFF}),
    ("IDRV_CTRL3", {"address": 0x11, "value": 0xFF}),
    ("IDRV_CTRL4", {"address": 0x12, "value": 0xFF}),
    ("IDRV_CTRL5", {"address": 0x13, "value": 0xFF}),
    ("IDRV_CTRL6", {"address": 0x14, "value": 0xFF}),
    ("IDRV_CTRL7", {"address": 0x15, "value": 0xFF}),
    ("IDRV_CTRL8", {"address": 0x16, "value": 0xFF}),
    ("IDRV_CTRL9", {"address": 0x17, "value": 0x00}),
    ("DRV_CTRL1", {"address": 0x18, "value": 0xC3}),
    ("DRV_CTRL2", {"address": 0x19, "value": 0x12}),
    ("DRV_CTRL3", {"address": 0x1A, "value": 0x12}),
    ("DRV_CTRL4", {"address": 0x1B, "value": 0x00}),
    ("DRV_CTRL5", {"address": 0x1C, "value": 0xAA}),
    ("DRV_CTRL6", {"address": 0x1D, "value": 0x00}),
    ("DRV_CTRL7", {"address": 0x1E, "value": 0x00}),
    ("VDS_CTRL1", {"address": 0x1F, "value": 0xAA}),
    ("VDS_CTRL2", {"address": 0x20, "value": 0xAA}),
    ("VDS_CTRL3", {"address": 0x21, "value": 0xAA}),
    ("VDS_CTRL4", {"address": 0x22, "value": 0xAA}),
    ("OLSC_CTRL1", {"address": 0x23, "value": 0x00}),
    ("OLSC_CTRL2", {"address": 0x24, "value": 0x00}),
    ("UVOV_CTRL", {"address": 0x25, "value": 0x92}),
    ("CSA_CTRL1", {"address": 0x26, "value": 0x09}),
    ("CSA_CTRL2", {"address": 0x27, "value": 0x00}),
    ("CSA_CTRL3", {"address": 0x28, "value": 0x20}),
    ("CSA_CTRL4", {"address": 0x29, "value": 0x00})
])

def write_register(cs_pin, address, value, spi):
    frame = ((address & 0x3F) << 8) | (value & 0xFF)
    tx_buf = bytearray([frame >> 8, frame & 0xFF])
    rx_buf = bytearray(2)
    while not spi.try_lock():
        pass
    cs_pin.value = False
    spi.write_readinto(tx_buf, rx_buf)
    spi.unlock()
    cs_pin.value = True   # Deselect the chip
    # time.sleep(0.001)     # Wait for at least 10 us (50 us for safety) for chip to process
    return rx_buf[1]

def read_register(cs_pin, address, spi):
    # build a 16-bit frame: W0=1 at bit14
    frame = 0x4000 | ((address & 0x3F) << 8)
    tx_buf = bytearray([frame >> 8, frame & 0xFF])
    rx_buf = bytearray(2)
    while not spi.try_lock():
        pass
    cs_pin.value = False  # Select the chip
    spi.write_readinto(tx_buf, rx_buf)
    spi.unlock()
    cs_pin.value = True   # Deselect the chip
    # time.sleep(0.001)     # Wait for at least 10 us (50 us for safety)
    return rx_buf[1]




def initialize_drv(cs_pin, DRVA_nSLEEP, DRVB_nSLEEP, spi):
    DRVA_nSLEEP.value = True
    DRVB_nSLEEP.value = True
    
    time.sleep(0.005) # Give it a moment to wake up
    for name, params in register_map.items():
        # Skip read-only status registers
        if "STAT" not in name:
            addr = params["address"]
            val = params["value"]
            # print(f"  Writing to {name:<12} (0x{addr:02X}) -> 0x{val:02X}")
            write_register(cs_pin, addr, val, spi)
    clear_fault(cs_pin, spi)
    print("Initialization complete.")


def clear_fault(cs_pin, spi):
    write_register(cs_pin, 0x07, 0x87, spi)

def _print_ic_stat1(value):
    """Helper to decode and print IC_STAT1 register bits."""
    print(f"  IC_STAT1 (0x00) = 0x{value:02X}{' GOOD' if value == 0x80 else 'FAULT!'}")
    if not (value & 0b10000000): print("    - FAULT: SPI communication fault detected (SPI_OK is low).")
    if value & 0b01000000: print("    - INFO: Power-on reset (POR) condition detected.")
    if value & 0b00100000: print("    - FAULT: General fault reported (mirrors nFAULT pin).")
    if value & 0b00010000: print("    - WARN: General warning.")
    if value & 0b00001000: print("    - FAULT: VDS or VGS fault.")
    if value & 0b00000100: print("    - FAULT: Undervoltage (UV) indicator.")
    if value & 0b00000010: print("    - FAULT: Overvoltage (OV) indicator.")
    if value & 0b00000001: print("    - WARN: Overtemp, Watchdog, IDIR, PCHR, PDCHR, or STC warning.")

def _print_ic_stat2(value):
    """Helper to decode and print IC_STAT2 register bits."""
    print(f"  IC_STAT2 (0x05) = 0x{value:02X}{' GOOD' if value == 0x00 else 'FAULT!'}")
    if value & 0b10000000: print("    - FAULT: Undervoltage on PVDD pin.")
    if value & 0b01000000: print("    - FAULT: Overvoltage on PVDD pin.")
    if value & 0b00100000: print("    - FAULT: Undervoltage on VCP pin.")
    if value & 0b00010000: print("    - WARN: Overtemperature warning (OTW).")
    if value & 0b00001000: print("    - FAULT: Overtemperature shutdown (OTSD).")
    if value & 0b00000100: print("    - FAULT: Watchdog timer fault (WD_FLT).")
    if value & 0b00000010: print("    - FAULT: SPI clock frame fault (SCLK_FLT).")

def _print_ic_stat3(value):
    """Helper to decode and print IC_STAT3 register bits."""
    print(f"  IC_STAT3 (0x06) = 0x{value:02X}{' GOOD' if value == 0x08 else 'FAULT!'}")
    device_id = value & 0x0F # Mask for the lower 4 bits
    if device_id == 0b1000:
        print("    - DEVICE ID: DRV8718-Q1 (8 half-bridge gate driver)")
    elif device_id == 0b0100:
        print("    - DEVICE ID: DRV8714-Q1 (4 half-bridge gate driver)")
    else:
        print(f"    - DEVICE ID: Unknown (ID: {bin(device_id)})")

def read_and_print_status(cs_pin, spi):
    print(f"\n--- Reading Device Status---")
    # Read IC_STAT1
    stat1_addr = register_map["IC_STAT1"]["address"]
    stat1_val = read_register(cs_pin, stat1_addr, spi)
    _print_ic_stat1(stat1_val)
    # Read IC_STAT2
    stat2_addr = register_map["IC_STAT2"]["address"]
    stat2_val = read_register(cs_pin, stat2_addr, spi)
    _print_ic_stat2(stat2_val)
    # Read IC_STAT3
    stat3_addr = register_map["IC_STAT3"]["address"]
    stat3_val = read_register(cs_pin, stat3_addr, spi)
    _print_ic_stat3(stat3_val)
    print("--- End of Status Report ---")

# --- Verification Function ---
def verify_registers(cs_pin, spi):
    print("\n--- Verifying Register Values ---")
    for name, data in register_map.items():
        address = data["address"]
        expected_val = data["value"]
        read_val = read_register(cs_pin, address, spi)
        status = "GOOD" if read_val == expected_val else "BAD"
        # Print the formatted output
        print(f"Register: {name:<10} (0x{address:02X})\tExpected: 0x{expected_val:02X}\tRead: 0x{read_val:02X}\t{status}")

