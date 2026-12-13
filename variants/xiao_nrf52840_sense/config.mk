#====================================================================================
# Definitions for Seeed XIAO nRF52840 Sense
#
# This board is delivered with softdevice S140 7.3.0, which means that
# the application start address differs from the Adafruit boards
#
#====================================================================================

SD_VERSION = 7.3.0
SD_REQ = 0x0123
LDFILE = nrf52840_s140_v7.ld
# Softdevice and bootloader for a complete reflash via SWD
SD_ZIP = $(wildcard $(BOARD_DIR)/sd/*.zip)

USB_VID = 0x2886
USB_PID = 0x8045
USB_MANUFACTURER = Seeed
USB_PRODUCT = XIAO nRF52840 Sense

# No on board debugger. An external one is connected via the SWD pads
PROG_HW ?= stlink
