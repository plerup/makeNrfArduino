#!/usr/bin/env python3
#
# Wait for a serial port to become available and print its device path.
# The port is given as a device path or as a string matching the port description.
#
# This file is part of makeNrfArduino
# Derived from easy_nrf52, https://github.com/plerup/easy_nrf52
# License: LGPL 2.1
#

from os.path import exists
from sys import argv, exit, stderr
from time import sleep
from serial.tools import list_ports

match = argv[1] if len(argv) > 1 else "ACM"
first = True
try:
    while True:
        if match.startswith("/") and exists(match):
            print(match)
            exit(0)
        for port in list_ports.comports():
            if match in str(port):
                print(port[0])
                exit(0)
        if first:
            print(f"Waiting for serial port matching: '{match}'...", file=stderr)
            first = False
        sleep(1)
except KeyboardInterrupt:
    exit(1)
