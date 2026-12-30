"""Bus health checks over a scan result.

These catch the mistakes I actually make: forgetting pull-ups is not
detectable from addresses alone, but address clashes in my wiring plan,
reserved addresses, and scan/count mismatches are.
"""
from .registry import lookup, is_reserved

def check_addresses(addresses):
    """Return list of human-readable problems (empty = looks fine)."""
    problems = []
    seen = set()
    for addr in addresses:
        if not isinstance(addr, int) or not 0 <= addr <= 0x7F:
            problems.append(f"{addr!r} is not a 7-bit address")
            continue
        if is_reserved(addr):
            problems.append(f"0x{addr:02X} is in the reserved range - "
                            "probably a wiring/noise artefact, not a device")
        if addr in seen:
            problems.append(f"0x{addr:02X} appears twice - address clash "
                            "or duplicated scan line")
        seen.add(addr)
    return problems

def check_scan(found, errors, declared_count):
    problems = check_addresses(found)
    for addr in errors:
        problems.append(f"0x{addr:02X} returned a bus error (code 4) - "
                        "check wiring and pull-up resistors")
    if declared_count is not None and declared_count != len(found):
        problems.append(f"firmware said count={declared_count} but "
                        f"{len(found)} FOUND lines were parsed - "
                        "serial output may have been truncated")
    if not found and not errors:
        problems.append("no devices found - check SDA/SCL wiring, power, "
                        "and pull-ups (typically 4.7k to 3.3V/5V)")
    return problems

def describe(addresses):
    """Address map rows: (address, [candidate names])."""
    rows = []
    for addr in sorted(addresses):
        names = [d.name for d in lookup(addr)] or ["unknown device"]
        rows.append((addr, names))
    return rows

def format_map(addresses):
    lines = ["addr   candidates"]
    lines.append("-----  " + "-" * 40)
    for addr, names in describe(addresses):
        lines.append(f"0x{addr:02X}   " + " / ".join(names))
    return "\n".join(lines)
