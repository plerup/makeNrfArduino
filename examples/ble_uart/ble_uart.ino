//
// ble_uart.ino
//
// Demo sketch for makeNrfArduino with the Nordic Uart Service (NUS) and
// wireless firmware update (DFU).
//
// Connect with:   anrfuart -b mac_addr
// Update with:    anrfmake DEMO=1 DFU_ADDR=mac_addr dfu
//
// Flash via UF2: send the command uf2 and then run anrfmake DEMO=1 flash_uf2
//
// Commands: led, info, reset and uf2 (boards with native usb)
//
#include <Arduino.h>
#include <bluefruit.h>
#include <buildinfo.h>

#define DEVICE_NAME "anrf ble_uart"

BLEDfu bledfu;
BLEUart bleuart;

static void reply(const char *format, ...) {
  char buf[128];
  va_list args;
  va_start(args, format);
  vsnprintf(buf, sizeof(buf), format, args);
  va_end(args);
  Serial.println(buf);
  bleuart.print(buf);
}

static void handle_command(String cmd) {
  cmd.trim();
  if (cmd == "led") {
    digitalToggle(LED_BUILTIN);
    reply("Led toggled");
  } else if (cmd == "info") {
    reply("%s %s %s (%s)", _BuildInfo.date, _BuildInfo.time, _BuildInfo.src_version, _BuildInfo.env_version);
#ifdef USE_TINYUSB
  } else if (cmd == "uf2") {
    // Restart in bootloader with the UF2 drive enabled, ready for "anrfmake flash_uf2"
    reply("Restarting in UF2 mode");
    delay(500);
    enterUf2Dfu();
#endif
  } else if (cmd == "reset") {
    reply("Restarting");
    delay(500);
    NVIC_SystemReset();
  } else if (cmd.length()) {
    reply("Unknown command: %s", cmd.c_str());
  }
}

static void connect_callback(uint16_t conn_handle) {
  char name[32] = {0};
  Bluefruit.Connection(conn_handle)->getPeerName(name, sizeof(name));
  Serial.printf("Connected to: %s\n", name);
}

static void disconnect_callback(uint16_t conn_handle, uint8_t reason) {
  Serial.printf("Disconnected, reason: 0x%02X\n", reason);
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Serial.printf("\nmakeNrfArduino ble_uart example\n");

  Bluefruit.autoConnLed(false);
  Bluefruit.configPrphBandwidth(BANDWIDTH_MAX);
  Bluefruit.begin();
  Bluefruit.setTxPower(4);
  Bluefruit.setName(DEVICE_NAME);
  Bluefruit.Periph.setConnectCallback(connect_callback);
  Bluefruit.Periph.setDisconnectCallback(disconnect_callback);

  // The DFU service must be added first
  bledfu.begin();
  bleuart.begin();

  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower();
  Bluefruit.Advertising.addService(bleuart);
  Bluefruit.ScanResponse.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setInterval(32, 244);
  Bluefruit.Advertising.setFastTimeout(30);
  Bluefruit.Advertising.start(0);
  Serial.printf("Advertising as \"%s\"\n", DEVICE_NAME);
}

void loop() {
  // Commands can be given both via Bluetooth and the serial port
  if (bleuart.available()) {
    delay(20);
    String cmd;
    while (bleuart.available()) {
      cmd += (char)bleuart.read();
    }
    handle_command(cmd);
  }
  if (Serial.available()) {
    handle_command(Serial.readStringUntil('\n'));
  }
  delay(10);
}
