#!/usr/bin/env python3
#
# Wait for the drive of a UF2 bootloader to be mounted and print its path.
# An optional parameter limits the search to mount points containing that string.
#
# This file is part of makeNrfArduino
#

from os.path import exists, join
from sys import argv, exit, stderr
from time import sleep

INFO_FILE = "INFO_UF2.TXT"

def uf2_drives(match):
    drives = []
    with open("/proc/mounts") as f:
        for line in f:
            # Spaces and other special characters are octal encoded
            path = line.split()[1].encode().decode("unicode_escape")
            if match in path and exists(join(path, INFO_FILE)):
                drives.append(path)
    return drives

match = argv[1] if len(argv) > 1 else ""
first = True
try:
    while True:
        drives = uf2_drives(match)
        if len(drives) > 1:
            print("* Several UF2 drives found, select one with UF2_DRIVE: " + ", ".join(drives), file=stderr)
            exit(1)
        if drives:
            print(drives[0])
            exit(0)
        if first:
            print("Waiting for a UF2 drive. Double-tap the reset button of the board...", file=stderr)
            first = False
        sleep(0.5)
except KeyboardInterrupt:
    exit(1)
