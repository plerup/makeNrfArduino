#!/usr/bin/env python3
#
# Handling of Intel hex files
#
#  crop <dst.hex> <src.hex> <start> <end>            Extract an address range
#  merge <dst.hex> <src.hex>...                      Combine files
#  bin2hex <dst.hex> <src.bin> <address>...          Convert and combine binary files
#  settings <dst.hex> <template.bin> <address> <app.bin>
#                                                    Bootloader settings with the size of the application
#
# This file is part of makeNrfArduino
#

import sys
from os.path import getsize

RECORD_SIZE = 32
# Position of the application size in the bootloader settings
APP_SIZE_POS = 8

def read_hex(file_name):
    # Returns a list of (address, data)
    blocks = []
    base = 0
    with open(file_name) as f:
        for num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = bytes.fromhex(line[1:])
            except ValueError:
                rec = b""
            if line[0] != ":" or len(rec) < 5 or len(rec) != rec[0] + 5 or sum(rec) & 0xFF:
                sys.exit(f"* Invalid hex record in {file_name}, line {num}")
            addr, rec_type, data = int.from_bytes(rec[1:3], "big"), rec[3], rec[4:-1]
            if rec_type == 0:
                blocks.append((base + addr, data))
            elif rec_type == 1:
                break
            elif rec_type == 2:
                base = int.from_bytes(data, "big") << 4
            elif rec_type == 4:
                base = int.from_bytes(data, "big") << 16
    return blocks

#--------------------------------------------------------------------

def read_bin(file_name, addr):
    with open(file_name, "rb") as f:
        return [(addr, f.read())]

#--------------------------------------------------------------------

def join_blocks(blocks):
    # Sort and combine adjacent blocks. Overlapping data must be identical
    res = []
    for addr, data in sorted(blocks):
        if res and addr <= res[-1][0] + len(res[-1][1]):
            start, prev = res[-1]
            overlap = min(start + len(prev) - addr, len(data))
            if prev[addr - start:addr - start + overlap] != data[:overlap]:
                sys.exit(f"* Contradictory data at address 0x{addr:08X}")
            prev += data[overlap:]
        else:
            res.append((addr, bytearray(data)))
    return res

#--------------------------------------------------------------------

def write_hex(file_name, blocks):
    def record(addr, rec_type, data):
        rec = bytes([len(data)]) + addr.to_bytes(2, "big") + bytes([rec_type]) + data
        return ":" + (rec + bytes([-sum(rec) & 0xFF])).hex().upper() + "\n"

    base = None
    with open(file_name, "w", newline="\n") as f:
        for addr, data in join_blocks(blocks):
            pos = 0
            while pos < len(data):
                cur = addr + pos
                if cur >> 16 != base:
                    base = cur >> 16
                    f.write(record(0, 4, base.to_bytes(2, "big")))
                # Aligned records, which never pass a 64 kB limit
                size = RECORD_SIZE - cur % RECORD_SIZE
                f.write(record(cur & 0xFFFF, 0, bytes(data[pos:pos + size])))
                pos += size
        f.write(record(0, 1, b""))

#--------------------------------------------------------------------

def crop(blocks, start, end):
    res = []
    for addr, data in blocks:
        data = data[max(start - addr, 0):max(end - addr, 0)]
        if data:
            res.append((max(addr, start), data))
    return res

#--------------------------------------------------------------------

def number(text):
    return int(text, 0)

def main(args):
    try:
        command, dst, *par = args
        if command == "crop":
            src, start, end = par
            blocks = crop(read_hex(src), number(start), number(end))
        elif command == "merge":
            blocks = [block for src in par for block in read_hex(src)]
        elif command == "bin2hex":
            if len(par) % 2:
                raise ValueError("address is missing")
            blocks = [block for src, addr in zip(par[::2], par[1::2]) for block in read_bin(src, number(addr))]
        elif command == "settings":
            template, addr, app = par
            data = bytearray(read_bin(template, 0)[0][1])
            data[APP_SIZE_POS:APP_SIZE_POS + 4] = getsize(app).to_bytes(4, "little")
            blocks = [(number(addr), bytes(data))]
        else:
            raise ValueError(command)
    except ValueError as e:
        sys.exit(f"* Invalid parameters: {e}")
    except OSError as e:
        sys.exit(f"* {e}")
    write_hex(dst, blocks)

if __name__ == "__main__":
    main(sys.argv[1:])
