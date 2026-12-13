//
// blink.ino
//
// Minimal example for makeNrfArduino without Bluetooth
// Blinks the board led and counts on the serial port
//
// Build with: anrfmake DEMO=blink
//
#include <Arduino.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  static int cnt = 1;
  Serial.printf("Blink %d\n", cnt++);
  digitalToggle(LED_BUILTIN);
  delay(500);
}
