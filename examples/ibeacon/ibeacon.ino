//
// ibeacon.ino
//
// Simple ibeacon example for makeNrfArduino
// Ported from the easy_nrf52 example with the same name
//
// Build with:  anrfmake DEMO=ibeacon
// Check with:  anrfscan -m 4C000215
//
#include <Arduino.h>
#include <bluefruit.h>

#define ADV_INTERVAL_MS 1000
#define APPLE_COMPANY_ID 0x004C

static uint8_t beacon_uuid[16] = {
  0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08,
  0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x10
};

// Uuid, major, minor and rssi at 1 m
BLEBeacon beacon(beacon_uuid, 0x0001, 0x0002, -61);

void setup() {
  Serial.begin(115200);
  Serial.printf("\nmakeNrfArduino ibeacon example\n");

  Bluefruit.begin();
  Bluefruit.autoConnLed(false);
  Bluefruit.setTxPower(0);
  beacon.setManufacturer(APPLE_COMPANY_ID);
  Bluefruit.Advertising.setBeacon(beacon);
  // Not connectable and without name
  Bluefruit.Advertising.setType(BLE_GAP_ADV_TYPE_NONCONNECTABLE_NONSCANNABLE_UNDIRECTED);
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setIntervalMS(ADV_INTERVAL_MS, ADV_INTERVAL_MS);
  Bluefruit.Advertising.start(0);

  // Nothing more to do, advertising is handled in the background
  suspendLoop();
}

void loop() {
}
