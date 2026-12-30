"""CLI: python3 -m i2c_toolkit.cli <command>

Commands:
  demo            run a simulated bus with an OLED + BME280 + INA219
  parse FILE      parse saved firmware serial output
  lookup 0x3C     what usually lives at this address?
"""
import argparse, sys
from .bus import SimulatedBus, SimulatedDevice, parse_scan_output, BusError
from .health import check_scan, format_map
from .registry import lookup

def demo_bus():
    bus = SimulatedBus()
    bus.attach(SimulatedDevice(0x3C, name="SSD1306"))
    # BME280 chip-id register 0xD0 reads 0x60 on real silicon.
    bus.attach(SimulatedDevice(0x76, {0xD0: 0x60}, name="BME280"))
    bus.attach(SimulatedDevice(0x40, {0x00: 0x39, 0x01: 0x9F}, name="INA219"))
    return bus

def cmd_demo(_args):
    bus = demo_bus()
    found = bus.scan()
    print("Simulated scan (no hardware involved):")
    print(format_map(found))
    chip_id = bus.read_register(0x76, 0xD0)
    print(f"\nBME280 chip-id register 0xD0 = 0x{chip_id:02X} "
          f"({'as expected' if chip_id == 0x60 else 'unexpected!'})")
    bus.write_register(0x40, 0x05, 0x10)  # pretend calibration write
    print(f"INA219 reg 0x05 readback = 0x{bus.read_register(0x40, 0x05):02X}")
    problems = check_scan(found, [], len(found))
    print("Health:", "OK" if not problems else "; ".join(problems))
    return 0

def cmd_parse(args):
    try:
        text = open(args.file).read()
    except OSError as e:
        print(f"error: cannot read {args.file}: {e}", file=sys.stderr)
        return 2
    found, errors, declared = parse_scan_output(text)
    print(format_map(found) if found else "No devices in scan output.")
    problems = check_scan(found, errors, declared)
    if problems:
        print("\nProblems:")
        for p in problems:
            print(" -", p)
    else:
        print("\nHealth: OK")
    return 0

def cmd_lookup(args):
    try:
        addr = int(args.address, 0)
        devices = lookup(addr)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not devices:
        print(f"0x{addr:02X}: nothing in my registry - could still be a real device")
    for d in devices:
        note = f" ({d.note})" if d.note else ""
        print(f"0x{addr:02X}: {d.name} [{d.kind}]{note}")
    return 0

def main(argv=None):
    p = argparse.ArgumentParser(prog="i2c_toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo").set_defaults(fn=cmd_demo)
    pp = sub.add_parser("parse"); pp.add_argument("file"); pp.set_defaults(fn=cmd_parse)
    pl = sub.add_parser("lookup"); pl.add_argument("address"); pl.set_defaults(fn=cmd_lookup)
    args = p.parse_args(argv)
    try:
        return args.fn(args)
    except BusError as e:
        print(f"bus error: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
