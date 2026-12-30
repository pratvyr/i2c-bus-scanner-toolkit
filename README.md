# i2c-bus-scanner-toolkit

Every time I wire up a new sensor I end up asking the same question:
is the chip even answering, and at what address? This is my small
toolkit for that. An Arduino/ESP32 sketch scans the bus and prints
what ACKs; the Python side knows what usually lives at each address,
parses the scan output, and flags the obvious problems (reserved
addresses, duplicates, count mismatches, bus errors).

Honest status: the Python side is tested, the firmware is **not
hardware-validated yet** - it is written from the Wire library docs
and the standard scanner pattern. I will update this once I run it
against my OLED + BME280 setup.

## Layout

- `firmware/i2c_scanner.ino` - scans 0x08-0x77, prints `FOUND 0x3C`
  lines and a final `DONE count=N` at 115200 baud.
- `i2c_toolkit/registry.py` - known devices (SSD1306, BME280, INA219,
  MPU6050, DS3231, ADS1115, ...) and their usual addresses. Matches
  are hints: 0x68 could be an MPU6050 or a DS3231.
- `i2c_toolkit/bus.py` - simulated bus with per-device register files
  for testing register read/write logic without hardware, plus the
  parser for firmware serial output.
- `i2c_toolkit/health.py` - address map formatting and health checks.
- `i2c_toolkit/cli.py` - `demo`, `parse FILE`, `lookup 0x3C`.

## Run it

Python 3, standard library only.

```bash
python3 -m i2c_toolkit.cli demo
python3 -m i2c_toolkit.cli parse examples/scan_output.txt
python3 -m i2c_toolkit.cli lookup 0x68
python3 -m unittest discover -s tests -v
```

Sample output from an actual run on 2026-12-30 (`demo`, simulated bus
with an SSD1306, INA219 and BME280 attached):

```text
Simulated scan (no hardware involved):
addr   candidates
-----  ----------------------------------------
0x3C   SSD1306 OLED display
0x40   INA219 current sensor
0x76   BME280 temp/humidity/pressure / BMP280 pressure

BME280 chip-id register 0xD0 = 0x60 (as expected)
INA219 reg 0x05 readback = 0x10
Health: OK
```

And `lookup 0x68` shows why a scan alone is not identification:

```text
0x68: MPU6050 IMU [sensor] (0x68 is also DS3231 RTC)
0x68: DS3231 RTC [rtc]
```

## Firmware

Open `firmware/i2c_scanner.ino` in the Arduino IDE, pick your board
(Uno/Nano use A4/A5, ESP32 defaults to SDA=21/SCL=22), upload, open
serial monitor at 115200. Save the output to a file and feed it to
`parse`. Remember pull-ups (typically 4.7k) if your modules do not
have them onboard - no pull-ups, no ACKs, empty scan.

## Limitations

- Simulation models register files only, not timing, clock stretching
  or real NACK behaviour.
- Registry covers devices I own/use; unknown address does not mean
  nothing is there.
- Firmware not yet run on hardware (see above).
