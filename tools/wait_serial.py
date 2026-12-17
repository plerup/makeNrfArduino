#!/usr/bin/env python3
#
# Wait for a serial port to become available and print its device path.
#
# Usage: wait_serial.py [--now] [port] [usb_vendor_id]
#
# The port is given as a device path or as a string matching the port description.
# On Windows ACM or USB means any USB port, if possible one with the given vendor id.
# With --now there is no waiting, and a port is only printed when there is no other candidate.
#
# This file is part of makeNrfArduino
# Derived from easy_nrf52, https://github.com/plerup/easy_nrf52
# License: LGPL 2.1
#

from os.path import exists
from sys import argv, exit, stdout, stderr, platform
from time import sleep
from serial.tools import list_ports

WINDOWS = platform == "win32"

def find_ports(match, vid):
    # The name can be empty while Windows installs a new device
    ports = [port for port in list_ports.comports() if port.device]
    if WINDOWS:
        # The complete name must match as COM1 is also a part of COM10
        exact = [port.device for port in ports if port.device.upper() == match.upper()]
        if exact or match.upper().startswith("COM"):
            return exact
        if match in ("ACM", "USB"):
            usb_ports = [port for port in ports if port.vid is not None]
            return [port.device for port in usb_ports if port.vid == vid] or [port.device for port in usb_ports]
    elif match.startswith("/") and exists(match):
        return [match]
    return [port.device for port in ports if match in str(port)]

if __name__ == "__main__":
    # The output is used by the shell, which does not remove the CR of Windows line endings
    stdout.reconfigure(newline="\n")
    args = argv[1:]
    now = "--now" in args
    if now:
        args.remove("--now")
    match = args[0] if args else "ACM"
    vid = int(args[1], 0) if len(args) > 1 else None
    if now:
        ports = find_ports(match, vid)
        if len(ports) == 1:
            print(ports[0])
        exit(0)
    first = True
    try:
        while True:
            ports = find_ports(match, vid)
            if ports:
                print(ports[0])
                exit(0)
            if first:
                print(f"Waiting for serial port matching: '{match}'...", file=stderr)
                first = False
            sleep(1)
    except KeyboardInterrupt:
        exit(1)
