#!/usr/bin/env python3
#
# Wait for the drive of a UF2 bootloader to be mounted and print its path.
# An optional parameter limits the search to mount points containing that string.
# On Windows it is compared with the drive letter and the volume label.
#
# This file is part of makeNrfArduino
#

from os.path import exists, join
from sys import argv, exit, stdout, stderr, platform
from time import sleep

INFO_FILE = "INFO_UF2.TXT"

def uf2_drives_windows(match):
    import ctypes
    DRIVE_REMOVABLE = 2
    SEM_FAILCRITICALERRORS = 1
    kernel = ctypes.windll.kernel32
    # No system dialogs for empty card readers
    kernel.SetErrorMode(SEM_FAILCRITICALERRORS)
    drives = []
    mask = kernel.GetLogicalDrives()
    for ind in range(26):
        drive = chr(ord("A") + ind) + ":"
        if not mask & (1 << ind) or kernel.GetDriveTypeW(drive + "\\") != DRIVE_REMOVABLE:
            continue
        if exists(drive + "\\" + INFO_FILE):
            label = ctypes.create_unicode_buffer(261)
            kernel.GetVolumeInformationW(drive + "\\", label, len(label), None, None, None, None, 0)
            if match.upper() in drive or match in label.value:
                drives.append(drive)
    return drives

def uf2_drives(match):
    if platform == "win32":
        return uf2_drives_windows(match)
    drives = []
    with open("/proc/mounts") as f:
        for line in f:
            # Spaces and other special characters are octal encoded
            path = line.split()[1].encode().decode("unicode_escape")
            if match in path and exists(join(path, INFO_FILE)):
                drives.append(path)
    return drives

# The output is used by the shell, which does not remove the CR of Windows line endings
stdout.reconfigure(newline="\n")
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
