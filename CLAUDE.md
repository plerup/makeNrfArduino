# makeNrfArduino

Makefile based build, flash and debug environment for Arduino sketches on nRF52, on top of the Adafruit nRF52 Arduino BSP. See `README.md` for usage. It is a sibling of easy_nrf52 (Nordic SDK) and follows its concepts and command names; tools taken from there say "Derived from easy_nrf52" in the header.

## Layout

- `makeNrfArduino.mk` is the whole build system. `install` creates the installation and `setup.mk` (not in git).
- `tools/` holds helper scripts, all Python. Use the Python environment of the installation, which the makefile puts first in `PATH`.
- `examples/<name>/<name>.ino` are selected with `DEMO=<name>`; `DEMO=1` is `ble_uart`. Settings for an example go in its `config.mk`.
- `variants/<board>/` adds boards which are not in the BSP. `config.mk` there sets chip, softdevice, linker script and USB identity.

## Verifying a change

There is no test suite. After a change to the makefile, build at least:

```bash
for b in pca10056 feather_nrf52832 xiao_nrf52840_sense; do anrfmake DEMO=1 BOARD=$b rebuild; done
```

These cover nRF52840, nRF52832 (no USB, no CryptoCell) and softdevice 7.3.0 with another application start address. For changes to examples, build all of them for the same boards. Flash and monitor targets can only be verified on hardware; say so when it has not been done.

## Windows

Tested on a Windows 11 PC: installation, builds, USB and Bluetooth flashing, ST-Link and J-Link (openocd) flashing, `gdb` and `rtt_monitor`. Not tested: `nrfjprog`, winget installation of Git and Python. `install` and `install.cmd` only start `install.py`, which is common for both systems. On Windows a native `make.exe` runs recipes with the `sh` of Git for Windows; `anrfmake.cmd` sets `PATH` for this.

- Use `ifdef WINDOWS` in the makefile for what differs. All paths are in the form `C:/dir`, also in recipes. Never use `/tmp`, use `TMP_DIR`, as make and the shell have different opinions of where it is.
- The `sh` of Git for Windows cuts command lines from make at about 8100 characters, without any error. Use `long_list` or `C_INCLUDES` (argument files) for long lists, and `$(info)` to print them.
- The `.cmd` commands end their own batch job before the program starts (`goto #_undefined_#`), otherwise cmd asks "Terminate batch job (Y/N)?" at ctrl-C.
- Ctrl-C reaches all programs in the command window. Background programs must be started with `start_server.py`.
- File names are not case sensitive: an include directory with `midi.h` also gives `MIDI.h`.
- Python tools whose output is read by the shell must write LF line endings (`stdout.reconfigure`).
- A board has another COM port in bootloader mode, so `enter_dfu.py` is used instead of the touch function of nrfutil.
- Hex files are handled by `tools/hex_tool.py`. Don't use `srec_cat` or other commands which are not part of Git for Windows.
- The Windows branch can be partly tested on Linux: use a scratch installation, put a link `sh.exe` to bash in `PATH` and set `OS=Windows_NT`.

## Makefile traps

- Every command target must be listed in `.PHONY`. The source search path (`VPATH`) contains BSP directories with names like `flash`, and make then silently does nothing.
- `GCC_ROOT` must stay unexported. GCC reads that environment variable itself and fails with "cannot execute cc1".
- Variables given on the command line are forwarded to sub-makes via `CMD_DEFINES`, and are part of the saved build state which triggers a full rebuild. Add variables which do not affect the build result to the filter in the state handling.
- Recipes are tab indented and some conditional blocks mix tabs and spaces. Keep the existing indentation of a line when editing it.
- Board `config.mk` files are included before the chip specific defaults, so defaults there must use `?=`.

## BSP facts

- `CFG_LOGGER`: 0 is `Serial`, 1 is `Serial1`, 2 is RTT. nRF52832 has no `Serial1`. With 1 nothing is printed until the sketch has called `Serial1.begin()`. On pca10056 the serial port of the J-Link needs `Serial1.setPins(8, 6)` before that.
- The BSP contains several softdevice API versions. Never add them with a wildcard, use `SD_VERSION`.
- `Adafruit_TinyUSB.h` is included by SPI and Wire also for boards without USB, so its include path is always needed.
- `BLEUart` truncates writes longer than the maximum MTU payload unless `Bluefruit.configPrphBandwidth(BANDWIDTH_MAX)` is called before `Bluefruit.begin()`.
- Long range (coded PHY) scanning does not work with the Bluefruit scanner.
- Bootloader images come from the fork plerup/Adafruit_nRF52_Bootloader (release named in `install.py`), unpacked in `bootloader/` of the installation. Bootloaders before 0.10 only accept 20 byte DFU packets, and stock 0.10/0.11 cannot be connected from Linux.
- The bootloader on nRF52832 loses data in a Bluetooth DFU when more than about 1 kB is sent between two receipts. `anrfdfu` limits this when the bootloader reports `s132`.
- Bootloader modes: the 1200 baud touch gives serial DFU only, without the UF2 drive. The drive needs a double reset or `enterUf2Dfu()`. Bluetooth DFU is the legacy Nordic protocol, and the bootloader advertises with the device address plus one.

## Working with hardware

- `PROBE` is `jlink`, `stlink` or `dap`; the makefile works with the normalized `PROBE_KIND`, as a `PROBE` given on the command line can't be changed. `PROG_HW` and `SEGGER_SNR` are the earlier names and must keep working.
- A board with `NO_BOOTLOADER = 1` (`xm122`) has no Adafruit bootloader: no bootloader settings, no serial, UF2 or Bluetooth upload. The BSP has no `Serial` for nRF52840 without USB, so the variant maps it to `Serial1`.
- Openocd 0.12.0 on Linux does not find every J-Link (not the one on the pca10040 here, USB id 1366:1025). `nrfjprog` does, so the J-Link targets use it when it is installed.
- Before a board is erased or reflashed via SWD, save its content with `dump_flash` unless the user has said that it is not needed. Restore with `erase_flash` followed by `flash_file`.
- With more than one board on USB, always give `UPLOAD_PORT=/dev/serial/by-id/...`. The default is the most recently connected port. The makefile resolves the name to the device before the upload, as a board can have another USB name in bootloader mode.
- Do not run `install` with default paths as a test. Use `--use_defaults --root=<dir> --bin_dir=<dir>` with scratch directories; the default replaces the user's installation and commands. Also such a run from the working copy rewrites `setup.mk` here, so save it first and put it back afterwards.

## Conventions

- New tools: Python, executable, header with "This file is part of makeNrfArduino".
- Keep `help` in the makefile and `README.md` in step with new targets and parameters.
- The version is the git tag (`git describe`), which ends up in the build information of every sketch.
