#!/usr/bin/env python3
#
# Show a summary of the ram and flash usage of an executable.
# Input is the output of "arm-none-eabi-size -A"
#
# This file is part of makeNrfArduino
#

import re
import sys

ram = flash = 0
for line in sys.stdin:
    m = re.match(r"\.(\w+)\s+(\d+)", line)
    if not m:
        continue
    section, size = m.group(1), int(m.group(2))
    if section in ("data", "bss"):
        ram += size
    if section in ("text", "data"):
        flash += size

print("\nMemory usage")
for name, size in (("Ram:", ram), ("Flash:", flash)):
    print(f"  {name:<6} {size:6d} bytes ({size / 1024:.0f} KB)")
print()
