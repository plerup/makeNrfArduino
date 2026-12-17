#!/usr/bin/env python3
#
# Start a program in the background and print its process id. Used on Windows, where
# a program started by the shell would be stopped by a ctrl-C in the foreground program
#
# Usage: start_server.py <log file> <command> [arguments]
#
# This file is part of makeNrfArduino
#

import subprocess
import sys

if len(sys.argv) < 3:
    sys.exit("Usage: start_server.py <log file> <command> [arguments]")

# The output is read by the shell
sys.stdout.reconfigure(newline="\n")

with open(sys.argv[1], "wb") as log:
    # A process group of its own doesn't receive ctrl-C
    server = subprocess.Popen(sys.argv[2:], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                              creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
print(server.pid)
