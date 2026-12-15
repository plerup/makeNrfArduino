#!/usr/bin/env python3
#====================================================================================
# Segger RTT monitor
#
# Two modes of operation:
#  - Segger J-Link via pynrfjprog (default)
#  - Any probe via an openocd RTT tcp server (--server and --port)
#
# This file is part of makeNrfArduino
# Derived from easy_nrf52, https://github.com/plerup/easy_nrf52
# License: LGPL 2.1
#
# Copyright (c) 2026 Peter Lerup. All rights reserved.
#
#====================================================================================

import shlex
import socket
import subprocess
import sys
import threading
from time import sleep, time
from re import match
from argparse import ArgumentParser

JLINK_SPEED_KHZ = 50000
READ_SIZE = 1024
COM_CHANNEL_ID = 0

RED     = "\033[1;31m"
GREEN   = "\033[1;32m"
ORANGE  = "\033[1;33m"
BLUE    = "\033[1;34m"
END_COL = "\033[0m"

def show(data):
    for line in data.splitlines():
        if line:
            col = GREEN
            m = match(r"^(<\w+>\s+[^:]+:\s+)(.+)", line)
            if m:
                if "error" in m.group(1):
                    col = RED
                elif "warning" in m.group(1):
                    col = ORANGE
                elif "debug" in m.group(1):
                    col = BLUE
                print(m.group(1) + col + m.group(2) + END_COL, flush=True)
            else:
                print(line, flush=True)

#--------------------------------------------------------------------

def fail(mess):
    print(f"{RED}* {mess}{END_COL}")
    sys.exit(1)

#--------------------------------------------------------------------

def input_loop(write):
    try:
        while True:
            try:
                cmd = input()
                if cmd:
                    write(cmd)
                else:
                   raise EOFError
            except EOFError:
                print(f"{RED}Use ctrl-C to exit{END_COL}")
                sleep(1)
    except KeyboardInterrupt:
        print()

#--------------------------------------------------------------------

def rtt_monitor_jlink(args):
    try:
        from pynrfjprog import LowLevel
    except ImportError:
        fail("The Python module pynrfjprog is required for RTT via Segger")
    api = LowLevel.API()
    api.open()
    print("--- Connecting RTT...")
    try:
        if args.snr:
            api.connect_to_emu_with_snr(args.snr, jlink_speed_khz=JLINK_SPEED_KHZ)
        else:
            api.connect_to_emu_without_snr(jlink_speed_khz=JLINK_SPEED_KHZ)
    except:
        fail("Failed to connect to JLink device")

    api.rtt_start()
    tries = 0
    while not api.rtt_is_control_block_found():
        sleep(1)
        tries += 1
        if tries > 5:
            print("Restarting the device")
            api.sys_reset()
            api.go()
            tries = 0

    print("- Connected. Enter command or ctrl-C to exit")
    api.rtt_async_callback_start(COM_CHANNEL_ID, READ_SIZE, lambda _, data, __: show(data.decode(errors="replace")))
    input_loop(lambda cmd: api.rtt_write(COM_CHANNEL_ID, cmd))
    print("--- Disconnecting RTT...")
    api.close()

#--------------------------------------------------------------------

def rtt_monitor_openocd(args):
    print("--- Starting RTT server...")
    server = subprocess.Popen(shlex.split(args.server), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    server_log = []
    threading.Thread(target=lambda: server_log.extend(iter(server.stdout.readline, "")), daemon=True).start()
    sock = None
    try:
        # Wait for the server to accept connections
        end = time() + args.timeout
        while not sock:
            if server.poll() is not None or time() > end:
                sleep(0.2)
                print("".join(server_log), end="")
                fail("Failed to start the RTT server")
            try:
                sock = socket.create_connection(("localhost", args.port), timeout=0.5)
            except OSError:
                sleep(0.3)
        sock.settimeout(None)

        def reader():
            pending = ""
            while True:
                try:
                    data = sock.recv(READ_SIZE)
                except OSError:
                    break
                if not data:
                    break
                pending += data.decode(errors="replace")
                lines = pending.split("\n")
                pending = lines.pop()
                show("\n".join(lines))
            print(f"{RED}* RTT connection closed{END_COL}")

        threading.Thread(target=reader, daemon=True).start()
        print("- Connected. Enter command or ctrl-C to exit")
        input_loop(lambda cmd: sock.sendall(cmd.encode()))
    except KeyboardInterrupt:
        print()
    finally:
        print("--- Disconnecting RTT...")
        if sock:
            sock.close()
        server.terminate()
        try:
            server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            server.kill()

#--------------------------------------------------------------------

if __name__ == "__main__":
    parser = ArgumentParser(description="RTT terminal")
    parser.add_argument("--snr", type=int, nargs="?", default=None, help="Optional Segger serial number")
    parser.add_argument("--server", default=None, help="Command which starts an openocd RTT tcp server")
    parser.add_argument("--port", type=int, default=9090, help="Tcp port of the RTT server")
    parser.add_argument("--timeout", type=int, default=15, help="Max time in seconds to wait for the server")
    args = parser.parse_args()
    if args.server:
        rtt_monitor_openocd(args)
    else:
        rtt_monitor_jlink(args)
