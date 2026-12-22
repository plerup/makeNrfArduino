#====================================================================================
# Definitions for the Acconeer XM122 radar module
#====================================================================================

# The module has no USB connection, the serial port is on the XB122 breakout board
NO_USB = 1
PORT_DEF = USB

# There is no Adafruit bootloader for this module, softdevice and sketch are flashed via SWD
NO_BOOTLOADER = 1
# No on board debugger. An external one is connected via the SWD pins
PROBE ?= stlink
