// i2c_scanner.ino - scan an I2C bus and print what answers.
// Works on Arduino Uno/Nano and ESP32 (Wire library on both).
// NOT hardware-validated by me yet - written from the Wire docs and
// the usual scanner pattern. Test on a known device first.
//
// Output format (115200 baud), one line per responding address:
//   FOUND 0x3C
// and at the end:
//   DONE count=2
// The Python host tool parses exactly this format.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin();          // ESP32 default SDA=21, SCL=22; Uno A4/A5
  delay(200);
  Serial.println("I2C SCAN START");
  int count = 0;
  // 0x00-0x07 and 0x78-0x7F are reserved, so scan 0x08..0x77.
  for (uint8_t addr = 0x08; addr <= 0x77; addr++) {
    Wire.beginTransmission(addr);
    uint8_t err = Wire.endTransmission();
    if (err == 0) {
      Serial.print("FOUND 0x");
      if (addr < 0x10) Serial.print("0");
      Serial.println(addr, HEX);
      count++;
    } else if (err == 4) {
      Serial.print("ERROR 0x");
      if (addr < 0x10) Serial.print("0");
      Serial.println(addr, HEX);
    }
  }
  Serial.print("DONE count=");
  Serial.println(count);
}

void loop() {
  // One scan at boot is enough for wiring checks. Reset to rescan.
}
