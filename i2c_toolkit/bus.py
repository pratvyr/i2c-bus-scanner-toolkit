"""A simulated I2C bus so the host logic can be tested without hardware.

This models register files only: each device is a dict of register ->
byte. It does NOT model timing, clock stretching, NACK behaviour on
real wires, or multi-byte auto-increment quirks of specific chips.
"""
from .registry import is_reserved

class BusError(Exception):
    pass

class SimulatedDevice:
    def __init__(self, address, registers=None, name=""):
        if is_reserved(address):
            raise BusError(f"0x{address:02X} is a reserved address")
        self.address = address
        self.name = name
        self.registers = dict(registers or {})
        for reg, val in self.registers.items():
            self._check(reg, val)
    @staticmethod
    def _check(reg, val):
        if not 0 <= reg <= 0xFF:
            raise BusError(f"register out of byte range: {reg}")
        if not 0 <= val <= 0xFF:
            raise BusError(f"value out of byte range: {val}")
    def read_register(self, reg):
        if not 0 <= reg <= 0xFF:
            raise BusError(f"register out of byte range: {reg}")
        return self.registers.get(reg, 0x00)
    def write_register(self, reg, val):
        self._check(reg, val)
        self.registers[reg] = val

class SimulatedBus:
    def __init__(self):
        self._devices = {}
    def attach(self, device):
        if device.address in self._devices:
            raise BusError(
                f"address clash at 0x{device.address:02X}: two devices "
                "cannot share an address on one bus")
        self._devices[device.address] = device
        return device
    def scan(self):
        """Addresses that would ACK, sorted - like the firmware scan."""
        return sorted(self._devices)
    def _get(self, address):
        try:
            return self._devices[address]
        except KeyError:
            raise BusError(f"no device ACKed at 0x{address:02X} (NACK)") from None
    def read_register(self, address, reg):
        return self._get(address).read_register(reg)
    def write_register(self, address, reg, val):
        self._get(address).write_register(reg, val)
    def read_block(self, address, start_reg, count):
        if count < 1:
            raise BusError("count must be >= 1")
        if start_reg + count - 1 > 0xFF:
            raise BusError("block read runs past register 0xFF")
        dev = self._get(address)
        return [dev.read_register(start_reg + i) for i in range(count)]

def parse_scan_output(text):
    """Parse firmware serial output into (found, errors, declared_count).

    Lines look like 'FOUND 0x3C', 'ERROR 0x50', 'DONE count=2'.
    Unknown lines are ignored so boot noise does not break parsing.
    """
    found, errors, declared = [], [], None
    for raw in text.splitlines():
        parts = raw.strip().split()
        if len(parts) == 2 and parts[0] in ("FOUND", "ERROR"):
            try:
                addr = int(parts[1], 16)
            except ValueError:
                continue
            (found if parts[0] == "FOUND" else errors).append(addr)
        elif len(parts) == 2 and parts[0] == "DONE" and parts[1].startswith("count="):
            try:
                declared = int(parts[1].split("=", 1)[1])
            except ValueError:
                declared = None
    return found, errors, declared
