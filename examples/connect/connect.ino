//
// connect.ino
//
// BLE central connection example for makeNrfArduino
// Ported from the easy_nrf52 example with the same name
//
// Searches for a device running the advertiser example, connects to it
// via the Nordic Uart Service, queries the version and disconnects.
//
// Commands on the serial port:
//   go       Search and connect again
//
// Build with: anrfmake DEMO=connect
//
#include <Arduino.h>
#include <bluefruit.h>

#define PERIPH_NAME "Advertiser"
#define COMMAND     "Version?"
#define SCAN_TIMEOUT_S 10

BLEClientUart client_uart;

static bool searching;
static String response;
static uint32_t last_rx_time;

static void scan_callback(ble_gap_evt_adv_report_t *report) {
  char name[32] = {0};
  if (!searching) {
    return;
  }
  if ((Bluefruit.Scanner.parseReportByType(report, BLE_GAP_AD_TYPE_COMPLETE_LOCAL_NAME, (uint8_t *)name, sizeof(name) - 1) ||
       Bluefruit.Scanner.parseReportByType(report, BLE_GAP_AD_TYPE_SHORT_LOCAL_NAME, (uint8_t *)name, sizeof(name) - 1)) &&
      strcmp(name, PERIPH_NAME) == 0) {
    const uint8_t *a = report->peer_addr.addr;
    Serial.printf("Trying to connect to: %02X:%02X:%02X:%02X:%02X:%02X\n", a[5], a[4], a[3], a[2], a[1], a[0]);
    searching = false;
    Bluefruit.Central.connect(report);
  } else {
    Bluefruit.Scanner.resume();
  }
}

static void scan_stop_callback() {
  if (searching) {
    searching = false;
    Serial.println("Device not found");
  }
}

static void connect_callback(uint16_t conn_handle) {
  Serial.println("Connected");
  if (client_uart.discover(conn_handle)) {
    // Enable notifications and send the query
    client_uart.enableTXD();
    client_uart.print(COMMAND);
  } else {
    Serial.println("Uart service not found");
    Bluefruit.disconnect(conn_handle);
  }
}

static void disconnect_callback(uint16_t conn_handle, uint8_t reason) {
  Serial.printf("Disconnected, reason: 0x%02X\n", reason);
  // One query only, wait for the go command
  Bluefruit.Scanner.stop();
}

static void uart_rx_callback(BLEClientUart &uart) {
  // A response may arrive in several packets, it is handled in the loop when complete
  while (uart.available()) {
    response += (char)uart.read();
  }
  last_rx_time = millis();
}

static void start_search() {
  Serial.printf("-- Searching for \"%s\" --\n", PERIPH_NAME);
  response = "";
  searching = true;
  Bluefruit.Scanner.start(SCAN_TIMEOUT_S * 100);
}

void setup() {
  Serial.begin(115200);
  Serial.printf("\nmakeNrfArduino connect example\n");

  // Central role only
  Bluefruit.begin(0, 1);
  Bluefruit.setName("connect");
  client_uart.begin();
  client_uart.setRxCallback(uart_rx_callback);
  Bluefruit.Central.setConnectCallback(connect_callback);
  Bluefruit.Central.setDisconnectCallback(disconnect_callback);
  Bluefruit.Scanner.setRxCallback(scan_callback);
  Bluefruit.Scanner.setStopCallback(scan_stop_callback);
  Bluefruit.Scanner.setIntervalMS(100, 50);
  Bluefruit.Scanner.useActiveScan(true);
  start_search();
}

void loop() {
  if (response.length() && millis() - last_rx_time > 300) {
    Serial.printf("Response: %s\n", response.c_str());
    response = "";
    Bluefruit.disconnect(client_uart.connHandle());
  }
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd == "go") {
      start_search();
    }
  }
  delay(10);
}
