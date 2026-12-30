import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from i2c_toolkit.registry import lookup, is_reserved
from i2c_toolkit.bus import SimulatedBus, SimulatedDevice, BusError, parse_scan_output
from i2c_toolkit.health import check_addresses, check_scan, describe
from i2c_toolkit.cli import main, demo_bus

class RegistryTests(unittest.TestCase):
    def test_ssd1306(self):
        self.assertIn("SSD1306 OLED display", [d.name for d in lookup(0x3C)])
    def test_ambiguous_0x68(self):
        names = [d.name for d in lookup(0x68)]
        self.assertTrue(any("MPU6050" in n for n in names))
        self.assertTrue(any("DS3231" in n for n in names))
    def test_unknown_address_empty(self):
        self.assertEqual(lookup(0x10), [])
    def test_bad_address_raises(self):
        with self.assertRaises(ValueError): lookup(0x80)
        with self.assertRaises(ValueError): lookup(-1)
    def test_reserved(self):
        self.assertTrue(is_reserved(0x00)); self.assertTrue(is_reserved(0x78))
        self.assertFalse(is_reserved(0x3C))

class BusTests(unittest.TestCase):
    def test_scan_sorted(self):
        self.assertEqual(demo_bus().scan(), [0x3C, 0x40, 0x76])
    def test_read_write_roundtrip(self):
        bus = demo_bus(); bus.write_register(0x40, 0x05, 0xAB)
        self.assertEqual(bus.read_register(0x40, 0x05), 0xAB)
    def test_unwritten_register_reads_zero(self):
        self.assertEqual(demo_bus().read_register(0x3C, 0x10), 0x00)
    def test_nack_raises(self):
        with self.assertRaises(BusError): demo_bus().read_register(0x20, 0x00)
    def test_address_clash_rejected(self):
        bus = demo_bus()
        with self.assertRaises(BusError): bus.attach(SimulatedDevice(0x3C))
    def test_reserved_device_rejected(self):
        with self.assertRaises(BusError): SimulatedDevice(0x02)
    def test_bad_value_rejected(self):
        with self.assertRaises(BusError): demo_bus().write_register(0x40, 0x00, 256)
    def test_block_read(self):
        self.assertEqual(demo_bus().read_block(0x40, 0x00, 2), [0x39, 0x9F])
    def test_block_read_overflow(self):
        with self.assertRaises(BusError): demo_bus().read_block(0x40, 0xFE, 4)

class ParseAndHealthTests(unittest.TestCase):
    SAMPLE = "boot noise\nFOUND 0x3C\nFOUND 0x76\nERROR 0x50\nDONE count=2\n"
    def test_parse(self):
        found, errors, declared = parse_scan_output(self.SAMPLE)
        self.assertEqual(found, [0x3C, 0x76]); self.assertEqual(errors, [0x50])
        self.assertEqual(declared, 2)
    def test_parse_garbage_ignored(self):
        self.assertEqual(parse_scan_output("hello\nFOUND xyz\n"), ([], [], None))
    def test_count_mismatch_flagged(self):
        problems = check_scan([0x3C], [], 5)
        self.assertTrue(any("count=5" in p for p in problems))
    def test_empty_scan_flagged(self):
        self.assertTrue(any("no devices" in p for p in check_scan([], [], 0)))
    def test_duplicate_flagged(self):
        self.assertTrue(any("twice" in p for p in check_addresses([0x3C, 0x3C])))
    def test_describe_unknown(self):
        self.assertEqual(describe([0x10]), [(0x10, ["unknown device"])])
    def test_cli_demo_and_lookup(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["lookup", "0x3C"]), 0)
        self.assertEqual(main(["lookup", "999"]), 2)

if __name__ == "__main__":
    unittest.main()
