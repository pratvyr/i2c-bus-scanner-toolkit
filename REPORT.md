# Report - i2c-bus-scanner-toolkit

Date: 2026-12-30
Track: electronics / embedded

## Objective

Stop guessing when a new I2C module does not respond. Build the
scanner I keep rewriting: firmware that reports which addresses ACK,
plus a host tool that maps addresses to likely devices, checks the
scan for obvious problems, and lets me test register logic in
simulation before touching hardware.

## How it works

- Firmware (`firmware/i2c_scanner.ino`) probes 0x08-0x77 (the rest is
  reserved), prints `FOUND 0xNN` / `ERROR 0xNN` lines and a final
  `DONE count=N`, so the host parser has a contract to check against.
- `registry.py` holds common devices and addresses, including
  ambiguous ones (0x68 = MPU6050 or DS3231, 0x76/0x77 = BME280/BMP280).
- `bus.py` simulates devices as register dicts; attaching two devices
  at one address, writing out-of-byte values, or reading a NACK
  address all raise `BusError` instead of silently succeeding.
- `health.py` flags reserved addresses, duplicates, firmware count
  mismatches, bus errors, and the empty-scan case with wiring hints.
- CLI: `demo` (simulated OLED+INA219+BME280, chip-id check),
  `parse FILE` for saved serial output, `lookup 0xNN`.

## Tests actually run

On 2026-12-30, Python 3.12.3:

```bash
python3 -m unittest discover -s tests
# Ran 21 tests in 0.003s - OK
```

Covering registry lookups/ambiguity, reserved ranges, simulated
scan/read/write/block-read, clash and NACK errors, scan-output
parsing (including garbage lines), health checks, and CLI exit codes.
CLI `demo`, `parse examples/scan_output.txt` and `lookup 0x68` were
also run; real output is in the README.

## Honest limitations

- Firmware is not hardware-validated. It follows the Wire docs but I
  have not flashed it yet; serial format is only tested against the
  parser, not a real board.
- Simulation ignores electrical reality: pull-ups, bus capacitance,
  clock stretching, 3.3V/5V level issues.
- Address-to-device mapping is probabilistic; only a chip-id register
  read (where one exists) actually identifies a part.

## Next steps

1. Flash the scanner, run it on my SSD1306 + BME280 wiring, save real
   output as an example and fix anything that differs.
2. Add chip-id probes for BME280/MPU6050 to disambiguate addresses.
3. Serial live-read mode in the CLI (pyserial would break stdlib-only,
   so maybe keep file parsing and document the tradeoff).
