#====================================================================================
# Special handling for Nordic nrf52840 dongle
#
# Author: Peter Lerup
# Date: October 2021
#
#====================================================================================

# The dongle has no on board debugger. An external one is connected via the SWD pads
# REGOUT0 is kept at 3.3V by the main makefile for this board
PROG_HW ?= stlink
