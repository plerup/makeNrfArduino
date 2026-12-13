//
// rtt.ino
//
// Simple Segger RTT input and output example for makeNrfArduino
// Ported from the easy_nrf52 example with the same name
//
// printf is directed to RTT via LOGGER=2 in config.mk
//
// Build and flash with:  anrfmake DEMO=rtt flash
// Communicate with:      anrfmake DEMO=rtt rtt_monitor
//
// Commands: hello, led
//
#include <Arduino.h>
#include <SEGGER_RTT.h>

static void handle_incoming(char *str) {
  String cmd(str);
  cmd.toLowerCase();
  if (cmd.indexOf("hello") >= 0) {
    printf("Hello from rtt example\n");
  } else if (cmd.indexOf("led") >= 0) {
    digitalToggle(LED_BUILTIN);
    printf("LED is %s\n", digitalRead(LED_BUILTIN) == LED_STATE_ON ? "on" : "off");
  } else {
    printf("Unknown command: %s\n", str);
  }
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  printf("rtt example started\n");
}

void loop() {
  static char incoming[50];
  if (SEGGER_RTT_HasData(0)) {
    unsigned int read_cnt = SEGGER_RTT_Read(0, incoming, sizeof(incoming) - 1);
    incoming[read_cnt] = 0;
    handle_incoming(incoming);
  } else {
    delay(100);
  }
}
