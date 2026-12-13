#!/usr/bin/env python3
#====================================================================================
#
# Parse UICR memory dump and show set values
#
# This file is part of makeNrfArduino
# Derived from easy_nrf52, https://github.com/plerup/easy_nrf52
# License: LGPL 2.1
#
# Copyright (c) 2022-2026 Peter Lerup. All rights reserved.
#
#====================================================================================

import re
import sys

print("== NRF UICR registers")
for line in sys.stdin:
    m = re.match(r"0x(\w+):\s+(.*)", line)
    if not m:
        continue
    addr = int(m.group(1), 16)
    for val in m.group(2).split():
        if "|" in val:
            # Start of the ascii part of the dump
            break
        if val.lower() != "ffffffff":
            print(f"{addr & 0x0FFF:04X}: {val.upper()}")
        addr += 4
print("\nInfo at: https://infocenter.nordicsemi.com/index.jsp?topic=%2Fps_nrf52840%2Fuicr.html")
