# makeNrfArduino

A makefile for building, flashing and debugging Arduino sketches for the nRF52 chipset, using the [Adafruit nRF52 Arduino BSP](https://github.com/adafruit/Adafruit_nRF52_Arduino), on Debian-based Linux PCs and on Windows 11, see [Windows](#windows).

It gives you the Arduino framework and libraries without the Arduino IDE: fast parallel builds from the command line, flashing over SWD, the Adafruit serial bootloader or Bluetooth, a serial and RTT monitor, gdb, and generated Visual Studio Code configuration.

The concept and most of the commands are the same as in [easy_nrf52](https://github.com/plerup/easy_nrf52) (for the Nordic SDK) and [makeEspArduino](https://github.com/plerup/makeEspArduino). If you know one of them you should feel at home.

Tested with BSP version 1.7.0 on nRF52840 and nRF52832 boards (Adafruit Feather nRF52832, iLabs Challenger 840 and Seeed XIAO nRF52840 Sense).

---

# Quick start

```bash
git clone https://github.com/plerup/makeNrfArduino.git
makeNrfArduino/install

anrfmake DEMO=1                 # Build the ble_uart example for the default board (pca10056)
anrfmake DEMO=1 flash_all       # Erase, flash softdevice, bootloader and sketch via SWD
anrfmake DEMO=1 monitor         # Serial monitor
```

---

# Installation

Either clone this repository and run `install`, or download and run the script directly. In the latter case the repository content is copied to the installation directory and git is not required afterwards:

```bash
wget -qO - https://github.com/plerup/makeNrfArduino/raw/master/install | bash
```

The script asks for:

- The installation root directory. Default is `~/.makeNrfArduino`
- The version of the Adafruit BSP, a tag or a branch. Default is `master`

It then installs:

- The Adafruit BSP and the CMSIS header files
- The GCC ARM compiler (10.3-2021.10)
- A Python virtual environment with the Adafruit nrfutil and the modules needed by the tools
- The commands `anrfmake`, `anrfpath`, `anrfscan`, `anrfuart` and `anrfdfu` in `~/.local/bin`
- The Cortex-Debug and C/C++ extensions, if Visual Studio Code is installed

Admin rights (sudo) are only requested if required system packages are missing, or if the user is not a member of the `dialout` group.

| Option | Description |
|---|---|
| `--use_defaults` | No prompts, default values are used |
| `--global` | Install everything under `/opt` for system-wide access |
| `--root=<dir>` | Installation root directory |
| `--bin_dir=<dir>` | Directory for the commands |
| `--bsp=<version>` | Tag or branch of the Adafruit BSP |

The installation settings are stored in the file `setup.mk` next to the makefile. Run `install` again to update to a newer BSP.

## Windows

Tested on Windows 11 with ST-Link and the J-Link of a Nordic development kit (via openocd, not `nrfjprog`). It runs in the normal command window, PowerShell or the VS Code terminal. MSYS2 or WSL are not needed.

Either clone this repository and run `install.cmd`, or download and run the script directly in a command window (cmd):

```
curl -LO https://github.com/plerup/makeNrfArduino/raw/master/install.cmd
install.cmd
```

[Git for Windows](https://git-scm.com) and [Python](https://python.org) are installed with `winget` if they are missing. Windows asks for admin rights when git is installed. Git also supplies the shell and the Unix commands used by the makefile.

Open a new command window afterwards, as the directory with the `anrf` commands is added to your `PATH`. The installation also contains `make`, openocd and ccache. The options are the same as above, except for `--global`.

- The directories of the installation, this repository and the sketches must not contain spaces.
- Always build with `anrfmake`. It sets up the environment, so running `make` directly will not work.
- Don't share one clone between Linux and Windows, e.g. via Dropbox, as `setup.mk` is different.
- The upload port is only selected automatically when there is one candidate. Otherwise use `UPLOAD_PORT=COM5`.
- `UF2_DRIVE` is a drive letter or a volume label.
- An ST-Link needs the USB driver from ST.
- Boards with a separate USB serial chip can need a driver for it, e.g. the CP210x driver from Silicon Labs for Adafruit Feather nRF52832. Without it the board has no COM port. The driver is available among the optional updates in Windows Update.

## Segger probes

Segger J-Link probes are handled with Nordic's `nrfjprog` when it is installed, otherwise with openocd. `nrfjprog` and the J-Link software are not installed by the script.

---

# Building

Run `anrfmake` in the directory of the sketch. The first `.ino` file found is used. Another sketch can be specified with `SKETCH`.

```bash
anrfmake                          # Build
anrfmake BOARD=feather_nrf52832   # Build for another board
anrfmake DEBUG=1                  # Debug build
anrfmake help                     # Show all commands and parameters
```

`BOARD` is the name of a variant directory. All variants of the Adafruit BSP are available together with the ones in the `variants` directory here. Additional directories can be specified with `VARIANT_DIR`. `anrfmake list_boards` shows the names.

The variants here are `pca10040`, `pca10059` (nRF52840 dongle), `challenger_840`, `xiao_nrf52840_sense` and `xm122` (Acconeer radar module). Boards with the nRF52833 chip are not supported.

A variant directory contains `variant.h` and `variant.cpp`, and optionally a `config.mk` with board specific settings, such as chip type, softdevice version, linker script and USB identity (`USB_VID`, `USB_PID`, `USB_MANUFACTURER`, `USB_PRODUCT`). See `variants/xiao_nrf52840_sense` for a board which uses softdevice S140 7.3.0.

A board without the Adafruit bootloader sets `NO_BOOTLOADER = 1`. It only gets the softdevice and the sketch and is flashed via SWD, so the serial, UF2 and Bluetooth uploads are not available. `xm122` is such a board. It has no USB either, so `Serial` is the uart there, which is `Serial1` on other nRF52840 boards.

Settings can be given on the command line, in a file named `config.mk` in the sketch directory, or in a top-level `Makefile` which includes makeNrfArduino:

```makefile
BOARD = feather_nrf52840_express
ADD_BLUEFRUIT = 1
LIBS += $(HOME)/Arduino/libraries/MyLib
C_PRE_PROC_FLAGS += -DMY_DEFINE=1

include $(shell anrfpath)
```

With such a file plain `make` can be used.

Some of the build parameters:

| Variable | Description |
|---|---|
| `LIBS` | Directories with additional libraries. All source files in them are compiled |
| `ADD_BLUEFRUIT` | Set to 1 to include the Bluefruit BLE library and its dependencies |
| `LOGGER` | Destination for `printf`: 0 `Serial` (default), 1 `Serial1` (the sketch must call `Serial1.begin()`), 2 Segger RTT |
| `SD_VERSION` | Softdevice API version. Default 6.1.1 |
| `BUILD_DIR` | Directory for build files. Default `/tmp/nrf_build/<sketch>_<board>`, with `_debug` added for `DEBUG=1` |
| `USE_CCACHE` | Set to 0 to disable ccache |
| `BUILD_THREADS` | Number of parallel compilations. Default is all cores |

Command line parameters and git versions are saved between builds. A full rebuild is made automatically when any of them change. Disable with `IGNORE_STATE=1`.

## Build information

A struct with the build time and the git versions of the sketch and the BSP is generated at every link:

```c
#include <buildinfo.h>
Serial.printf("%s %s %s (%s)\n", _BuildInfo.date, _BuildInfo.time, _BuildInfo.src_version, _BuildInfo.env_version);
```

## Examples

The sketches in `examples` can be built from any directory. `DEMO=1` selects `ble_uart`, `DEMO=<name>` selects another one.

- `ble_uart`: Nordic Uart Service with the commands `led`, `info`, `reset` and `uf2`, given via Bluetooth or the serial port. It also includes the service for wireless firmware update
- `blink`: Minimal sketch without Bluetooth
- `rtt`: Input and output via Segger RTT, used together with `rtt_monitor`
- `ibeacon`: Not connectable iBeacon advertising
- `advertiser`: Connectable advertising with the Nordic Uart Service
- `scanner`: Lists all advertising devices which have a name
- `connect`: Central which finds a device running `advertiser`, connects, sends a query and shows the response

All but `ble_uart` and `blink` are ports of the easy_nrf52 examples with the same names.

---

# Flashing

## Via SWD

Segger J-Link (including the Nordic development kits), ST-Link and CMSIS-DAP probes (e.g. a Raspberry Pi Pico with the debugprobe firmware) are supported. Select with `PROBE=jlink`, `PROBE=stlink` or `PROBE=dap`. The default is `jlink` for the Nordic kits and `stlink` for other boards.

```bash
anrfmake flash_all      # Erase everything, flash softdevice, bootloader and sketch
anrfmake flash          # Build and flash the sketch only
anrfmake run            # Build, flash if needed and start the monitor
anrfmake erase_flash    # Erase flash and UICR
anrfmake reset
```

The softdevice and bootloader come from the bootloader images which `install` downloads, see [Bootloader](#bootloader). A variant directory can supply its own bootloader hex file, and sets `BL_BOARD` in its `config.mk` when the board has another name in the bootloader repository.

When several probes of a kind are connected, give the serial number with `JLINK_SNR`, `STLINK_SNR` or `DAP_SNR`. A serial number also selects that kind of probe, so `PROBE` is not needed with it. `anrfmake list_probes` shows kind, serial number and name of all connected probes.

ST-Link and CMSIS-DAP probes are handled with openocd. On Linux a CMSIS-DAP probe needs the udev rules of openocd to be accessible.

For the nRF52840 dongle (`pca10059`) the `REGOUT0` setting is kept at 3.3V at erase and flash, to avoid losing contact with the device.

The complete flash content, including UICR, can be saved and restored:

```bash
anrfmake dump_flash FLASH_FILE=my_device.hex
anrfmake erase_flash
anrfmake flash_file FLASH_FILE=my_device.hex
```

`hex_all` creates one hex file with softdevice, bootloader and sketch for production flashing. `show_mac` and `show_uicr` show the device address and the changed UICR registers.

## Via the Adafruit serial bootloader

```bash
anrfmake flash_ada          # Build and flash
anrfmake run_ada            # Build, flash and start the monitor
anrfmake flash_sys_ada      # Update softdevice and bootloader
```

The most recently connected serial port is used. Set `UPLOAD_PORT` to select another one.

## Via UF2

For nRF52840 boards with a UF2 bootloader:

```bash
anrfmake uf2          # Create the UF2 file
anrfmake flash_uf2    # Create it and copy it to the bootloader drive
```

`flash_uf2` waits for the drive of the bootloader to show up. Double-tap the reset button to get it, or let the sketch call `enterUf2Dfu()` as the `uf2` command of the `ble_uart` example does. Use `UF2_DRIVE` to select the drive if several are mounted.

Note that the 1200 baud touch used by `flash_ada` gives a serial-only bootloader mode without the drive.

## Via Bluetooth

A sketch which includes the `BLEDfu` service of the Bluefruit library can be updated wirelessly from a PC with Bluetooth:

```bash
anrfmake DFU_ADDR=12:34:56:78:9A:BC dfu
```

The device is restarted in bootloader mode, the new firmware is transferred and started. This uses the legacy Nordic DFU protocol of the Adafruit bootloader.

The speed depends on the bootloader of the device. With the bootloader installed by `flash_sys` or `flash_sys_ada` 244 byte packets are used and a 124 kB sketch takes about 5 seconds. Bootloaders before 0.10 only accept 20 byte packets, which gives about 1 kB/s. `anrfdfu` selects the size from the version of the bootloader, `-p` overrides it.

## Bootloader

`install` downloads images of the Adafruit bootloader for all boards from [plerup/Adafruit_nRF52_Bootloader](https://github.com/plerup/Adafruit_nRF52_Bootloader/releases). This is version 0.11.0 with a number of fixes which are not yet merged upstream, listed in its release notes. They make Bluetooth DFU work reliably from Linux, also when started from a sketch, and with large packets.

A board keeps the bootloader it has until it is updated:

```bash
anrfmake flash_sys        # Via SWD, erases the board
anrfmake flash_sys_ada    # Via the existing serial bootloader
```

On a board in UF2 mode the `update-<board>_bootloader-<version>_nosd.uf2` file in the `bootloader` directory of the installation can also be copied to the drive.

Without these images the bootloader of the BSP is used.

---

# Monitor

```bash
anrfmake monitor
```

starts a serial terminal. Exit with ctrl-C. When the port disappears, as it does when a board with native USB is reset, the monitor waits for it to come back. `MONITOR_PORT` is either a device path or a string matching the port description. `MONITOR_SPEED` sets the baud rate.

A sketch built with `LOGGER=2` sends its `printf` output via Segger RTT. It is shown with:

```bash
anrfmake rtt_monitor
```

This works with both Segger and STLink probes.

---

# Debugging

```bash
anrfmake DEBUG=1 flash
anrfmake DEBUG=1 gdb
```

starts an openocd gdb server and the command line debugger, stopped at `setup`.

## Visual Studio Code

```bash
anrfmake vscode
```

generates IntelliSense configuration, build tasks and a debug configuration from the actual compiler command line, and then starts Visual Studio Code. Configurations are named after the sketch and existing ones with other names are kept.

The `.vscode` directory is searched for upwards from the sketch directory and is created there if not found. It can also be given with `VS_CODE_DIR`. Debugging requires the [Cortex-Debug](https://marketplace.visualstudio.com/items?itemName=marus25.cortex-debug) extension and code navigation the [C/C++](https://marketplace.visualstudio.com/items?itemName=ms-vscode.cpptools) extension. Both are installed by `install` and are listed as recommended extensions in the generated files, which also turn off the "Waiting for preLaunchTask" message for the workspace.

---

# Other commands

| Command | Description |
|---|---|
| `preproc SRC_FILE=file` | Show the source file after the compiler preprocessor |
| `list_boards` | Show the names of the available boards |
| `list_probes` | Show kind, serial number and name of the connected probes |
| `list_files` | Show used source files, include directories and defines. `LIST_ALL=1` includes the BSP |
| `rebuild` | Clean and build |

---

# Bluetooth tools

These work on a PC with Bluetooth.

| Tool | Description |
|---|---|
| `anrfscan` | Lists advertising devices: address, name, manufacturer data or services, and RSSI. Filter with `-m` |
| `anrfuart` | Nordic Uart Service client. Works with `BLEUart` in the Bluefruit library |
| `anrfdfu` | Firmware update for the Adafruit bootloader, used by the `dfu` command |

Example with the `ble_uart` sketch:

```bash
anrfmake DEMO=1 flash
anrfscan -m "anrf"
anrfuart -b DD:71:70:2C:02:9F
```

Use `--help` for a description of the parameters.

---

# License

LGPL 2.1, see the file `LICENSE`. The files in the variant directories keep the license of their origin.
