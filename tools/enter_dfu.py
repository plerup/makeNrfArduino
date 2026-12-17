#!/usr/bin/env python3
#
# Start the Adafruit bootloader of a board with native USB in serial DFU mode
# by a 1200 baud touch, and print the name of the port which then shows up.
# On Windows this is normally not the same port as the one used by the sketch.
#
# Usage: enter_dfu.py port
#
# This file is part of makeNrfArduino
#

from sys import argv, exit, stdout, stderr
from time import sleep, time
from serial import Serial, SerialException
from serial.tools import list_ports

TOUCH_SPEED = 1200
TIMEOUT = 30
# Time for the bootloader to be ready after that the port has been found
SETTLE_TIME = 0.5
ADAFRUIT_VIDS = (0x239A, 0x2886)
# Sketches have this bit set in the product id, the bootloader has not
APP_PID_FLAG = 0x8000

def get_ports():
    # The name can be empty while Windows installs a board which is connected for the first time
    return {port.device: (port.vid, port.pid, port.serial_number) for port in list_ports.comports() if port.device}

def in_bootloader(info):
    vid, pid, _ = info
    return vid in ADAFRUIT_VIDS and not pid & APP_PID_FLAG

def enter_dfu(name):
    before = get_ports()
    if name not in before:
        exit(f"* Serial port {name} not found")
    if in_bootloader(before[name]):
        return name
    try:
        port = Serial(name, TOUCH_SPEED)
        sleep(0.1)
        port.close()
    except SerialException as e:
        # The board can disappear before the port has been closed
        if name in get_ports():
            exit(f"* Failed to open {name}: {e}")
    # Wait for a port which is new, has changed identity or has been away
    end = time() + TIMEOUT
    while time() < end:
        ports = get_ports()
        for device, info in ports.items():
            if before.get(device) != info:
                sleep(SETTLE_TIME)
                return device
        before = {device: info for device, info in before.items() if device in ports}
        sleep(0.05)
    exit("* The board did not enter bootloader mode")

if __name__ == "__main__":
    # The output is used by the shell, which does not remove the CR of Windows line endings
    stdout.reconfigure(newline="\n")
    if len(argv) != 2:
        exit("* No upload port specified")
    print(f"Entering bootloader mode via {argv[1]}", file=stderr)
    print(enter_dfu(argv[1]))
