#!/usr/bin/env python3
#====================================================================================
# list_probes.py
#
# Lists the connected programming probes: kind, serial number and name.
# The kind is the value for PROBE, the serial number the one for
# JLINK_SNR, STLINK_SNR or DAP_SNR.
#
# Usage: list_probes.py [kind]
#
# This file is part of makeNrfArduino
#
# Copyright (c) 2026 Peter Lerup. All rights reserved.
#
#====================================================================================

import glob
import os
import re
import subprocess
import sys

STLINK_PIDS = ("3748", "374b", "374e", "374f", "3752", "3753", "3754")
# CMSIS-DAP adapters which Windows only gives the ids of: Pico debugprobe and DAPLink
DAP_IDS = (("2e8a", "000c"), ("0d28", "0204"))

def probe_kind(vid, pid, names):
    if vid == "0483" and pid in STLINK_PIDS:
        return "stlink"
    if vid == "1366":
        return "jlink"
    if any("CMSIS-DAP" in name for name in names) or (vid, pid) in DAP_IDS:
        return "dap"
    return None

#--------------------------------------------------------------------

def probe_serial(kind, serial):
    # In the form which the programs want it
    if kind == "stlink" and not re.fullmatch(r"[0-9A-Fa-f]+", serial):
        # Older ST-Links have a serial number which is not text, openocd takes it in hex
        return serial.encode("latin-1", "replace").hex().upper()
    if kind == "jlink":
        return serial.lstrip("0") or serial
    return serial

#--------------------------------------------------------------------

def probes_windows():
    found = []
    command = ("Get-CimInstance Win32_PnPEntity | Where-Object { $_.DeviceID -like 'USB\\VID_*' } | "
               "ForEach-Object { $_.DeviceID + '|' + $_.Name }")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", command], capture_output=True, text=True).stdout
    for line in out.splitlines():
        # Composite devices also have an instance for each interface (&MI_), these don't match
        m = re.match(r"USB\\VID_([0-9A-Fa-f]{4})&PID_([0-9A-Fa-f]{4})\\([^|]+)\|(.*)", line.strip())
        if not m:
            continue
        kind = probe_kind(m.group(1).lower(), m.group(2).lower(), [m.group(4)])
        if kind:
            # Windows makes up an id with "&" when the probe has no usable serial number
            serial = "" if "&" in m.group(3) else probe_serial(kind, m.group(3))
            found.append((kind, serial, m.group(4).strip()))
    return found

#--------------------------------------------------------------------

def probes_linux():
    found = []
    def text(path):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                return f.read().strip()
        except OSError:
            return ""
    for id_file in glob.glob("/sys/bus/usb/devices/*/idVendor"):
        dev = os.path.dirname(id_file)
        names = [text(f"{dev}/product")] + [text(name) for name in glob.glob(f"{dev}/*/interface")]
        kind = probe_kind(text(f"{dev}/idVendor").lower(), text(f"{dev}/idProduct").lower(), names)
        if kind:
            found.append((kind, probe_serial(kind, text(f"{dev}/serial")), names[0]))
    return found

#--------------------------------------------------------------------

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(newline="\n")
wanted = sys.argv[1] if len(sys.argv) > 1 else None
probes = sorted(probes_windows() if sys.platform == "win32" else probes_linux())
for kind, serial, name in probes:
    if not wanted or kind == wanted:
        print(f"{kind:7} {serial or '(no usable serial number)':26} {name}")
if not probes:
    print("No probes found")
