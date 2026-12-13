//
// advertiser.ino
//
// BLE advertising example for makeNrfArduino
// Ported from the easy_nrf52 example with the same name
//
// Advertises as connectable with the Nordic Uart Service and answers the
// command "Version?". The connect example searches for this device.
//
// Commands on the serial port:
//   start    Start advertising (done at startup)
//   stop     Stop advertising
//
// Build with: anrfmake DEMO=advertiser
//
#include <Arduino.h>
#include <bluefruit.h>
#include <buildinfo.h>

#define DEVICE_NAME "Advertiser"
#define ADV_INTERVAL_MS 100

BLEUart bleuart;

static void start_advertising() {
  Bluefruit.Advertising.stop();
  Bluefruit.Advertising.clearData();
  Bluefruit.ScanResponse.clearData();
  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setIntervalMS(ADV_INTERVAL_MS, ADV_INTERVAL_MS);
  if (Bluefruit.Advertising.start(0)) {
    Serial.println("Start advertising");
    digitalWrite(LED_BUILTIN, LED_STATE_ON);
  } else {
    Serial.println("Failed to start advertising");
  }
}

static void stop_advertising() {
  Bluefruit.Advertising.restartOnDisconnect(false);
  Bluefruit.Advertising.stop();
  Serial.println("Stop advertising");
  digitalWrite(LED_BUILTIN, !LED_STATE_ON);
}

static void connect_callback(uint16_t conn_handle) {
  Serial.println("Connected");
}

static void disconnect_callback(uint16_t conn_handle, uint8_t reason) {
  Serial.printf("Disconnected, reason: 0x%02X\n", reason);
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Serial.printf("\nmakeNrfArduino advertiser example\n");

  Bluefruit.autoConnLed(false);
  // Required for sending strings longer than 20 characters via the uart service
  Bluefruit.configPrphBandwidth(BANDWIDTH_MAX);
  Bluefruit.begin();
  Bluefruit.setName(DEVICE_NAME);
  Bluefruit.Periph.setConnectCallback(connect_callback);
  Bluefruit.Periph.setDisconnectCallback(disconnect_callback);
  bleuart.begin();
  start_advertising();
}

void loop() {
  if (bleuart.available()) {
    // Command from a connected central
    delay(20);
    String cmd;
    while (bleuart.available()) {
      cmd += (char)bleuart.read();
    }
    cmd.trim();
    Serial.printf("Received: %s\n", cmd.c_str());
    if (cmd.equalsIgnoreCase("Version?")) {
      bleuart.printf("%s %s %s", _BuildInfo.date, _BuildInfo.time, _BuildInfo.src_version);
    } else {
      bleuart.print("Unknown command");
    }
  }
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd == "start") {
      start_advertising();
    } else if (cmd == "stop") {
      stop_advertising();
    } else if (cmd.length()) {
      Serial.println("Commands: start, stop");
    }
  }
  delay(10);
}
