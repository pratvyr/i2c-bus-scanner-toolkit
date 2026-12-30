"""Known I2C devices I actually run into in college projects.

Addresses are the common defaults from datasheets. Many chips can sit
on two addresses depending on an ADDR pin, so a match is a hint, not
proof - e.g. 0x3C is usually an SSD1306 OLED but could be something else.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Device:
    name: str
    addresses: tuple
    kind: str
    note: str = ""

DEVICES = [
    Device("SSD1306 OLED display", (0x3C, 0x3D), "display", "0x3D if SA0 pulled high"),
    Device("BME280 temp/humidity/pressure", (0x76, 0x77), "sensor", "0x77 is also BMP280 default"),
    Device("BMP280 pressure", (0x76, 0x77), "sensor"),
    Device("INA219 current sensor", (0x40, 0x41, 0x44, 0x45), "sensor", "depends on A0/A1 pins"),
    Device("MPU6050 IMU", (0x68, 0x69), "sensor", "0x68 is also DS3231 RTC"),
    Device("DS3231 RTC", (0x68,), "rtc"),
    Device("AT24C32 EEPROM", (0x50, 0x51, 0x52, 0x53), "memory", "on DS3231 modules"),
    Device("PCF8574 IO expander", (0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27), "io"),
    Device("ADS1115 ADC", (0x48, 0x49, 0x4A, 0x4B), "adc"),
    Device("BH1750 light sensor", (0x23, 0x5C), "sensor"),
    Device("SHT31 temp/humidity", (0x44, 0x45), "sensor", "clashes with INA219 options"),
    Device("LCD1602 via PCF8574 backpack", (0x27, 0x3F), "display"),
]

def lookup(address):
    """Return list of Devices that commonly use this 7-bit address."""
    if not isinstance(address, int) or not 0 <= address <= 0x7F:
        raise ValueError(f"not a 7-bit I2C address: {address!r}")
    return [d for d in DEVICES if address in d.addresses]

def is_reserved(address):
    """0x00-0x07 and 0x78-0x7F are reserved by the I2C spec."""
    if not isinstance(address, int) or not 0 <= address <= 0x7F:
        raise ValueError(f"not a 7-bit I2C address: {address!r}")
    return address < 0x08 or address > 0x77
