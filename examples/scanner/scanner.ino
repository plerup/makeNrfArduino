//
// scanner.ino
//
// BLE scanning example for makeNrfArduino
// Ported from the easy_nrf52 example with the same name
//
// Prints address, name and rssi for all advertising devices which have a name
//
// Commands on the serial port:
//   start    Start scanning (done at startup)
//   stop     Stop scanning
//
// Build with: anrfmake DEMO=scanner
//
#include <Arduino.h>
#include <bluefruit.h>

static void scan_callback(ble_gap_evt_adv_report_t *report) {
  // Print information about a found device if it has a name
  char name[32] = {0};
  if (Bluefruit.Scanner.parseReportByType(report, BLE_GAP_AD_TYPE_COMPLETE_LOCAL_NAME, (uint8_t *)name, sizeof(name) - 1) ||
      Bluefruit.Scanner.parseReportByType(report, BLE_GAP_AD_TYPE_SHORT_LOCAL_NAME, (uint8_t *)name, sizeof(name) - 1)) {
    const uint8_t *a = report->peer_addr.addr;
    Serial.printf("%02X:%02X:%02X:%02X:%02X:%02X;%s;%d\n", a[5], a[4], a[3], a[2], a[1], a[0], name, report->rssi);
  }
  // Continue scanning
  Bluefruit.Scanner.resume();
}

static void start_scan() {
  Bluefruit.Scanner.stop();
  if (Bluefruit.Scanner.start(0)) {
    Serial.println("-- Start scanning --");
    digitalWrite(LED_BUILTIN, LED_STATE_ON);
  } else {
    Serial.println("Failed to start scanning");
  }
}

static void stop_scan() {
  Bluefruit.Scanner.stop();
  Serial.println("-- Stop scanning --");
  digitalWrite(LED_BUILTIN, !LED_STATE_ON);
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Serial.printf("\nmakeNrfArduino scanner example\n");

  // Central role only
  Bluefruit.autoConnLed(false);
  Bluefruit.begin(0, 1);
  Bluefruit.setName("scanner");
  Bluefruit.Scanner.setRxCallback(scan_callback);
  Bluefruit.Scanner.setIntervalMS(100, 50);
  // Active scan is needed for names in the scan response
  Bluefruit.Scanner.useActiveScan(true);
  start_scan();
}

void loop() {
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd == "start") {
      start_scan();
    } else if (cmd == "stop") {
      stop_scan();
    } else if (cmd.length()) {
      Serial.println("Commands: start, stop");
    }
  }
  delay(10);
}
