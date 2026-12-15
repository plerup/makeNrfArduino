#!/usr/bin/env python3
#
# List the serial numbers of all connected stlink interfaces on Windows
#
# This file is part of makeNrfArduino
#

import re
import subprocess

COMMAND = "Get-PnpDevice -PresentOnly | Select-Object -ExpandProperty InstanceId"

out = subprocess.run(["powershell", "-NoProfile", "-Command", COMMAND], capture_output=True, text=True).stdout
# Composite devices also have an instance for each interface, these contain "&MI_"
for serial in re.findall(r"^USB\\VID_0483&PID_37[0-9A-F]{2}\\(\w+)\s*$", out, re.MULTILINE | re.IGNORECASE):
    print(serial)
