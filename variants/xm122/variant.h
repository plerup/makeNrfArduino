// Acconeer XM122 radar module (nRF52840 and A111), also on the XB122 breakout board
// Pin numbers are the same as the port pins, P0.x is x and P1.x is 32 + x
#ifndef _VARIANT_XM122_
#define _VARIANT_XM122_

/** Master clock frequency */
#define VARIANT_MCK       (64000000ul)

// Works with and without a 32 kHz crystal
#define USE_LFRC

#include "WVariant.h"

#ifdef __cplusplus
extern "C"
{
#endif // __cplusplus

// Number of pins defined in PinDescription array
#define PINS_COUNT           (48)
#define NUM_DIGITAL_PINS     (48)
#define NUM_ANALOG_INPUTS    (1)
#define NUM_ANALOG_OUTPUTS   (0)

// LEDs
#define PIN_LED1             (43)   // P1.11, D2 on the XM122
#define PIN_LED2             (4)    // P0.04, D2 on the XB122

#define LED_BUILTIN          PIN_LED1
#define LED_RED              PIN_LED1
#define LED_BLUE             PIN_LED2
#define LED_CONN             PIN_LED2

#define LED_STATE_ON         0

/*
 * Buttons
 */
#define PIN_BUTTON1          (25)   // SW2 on the XB122

/*
 * Analog pins
 */
#define PIN_A0               (31)   // Supply voltage divider, enabled with PIN_VIN_ADC_EN
#define PIN_VIN_ADC          PIN_A0
#define PIN_VIN_ADC_EN       (17)

static const uint8_t A0  = PIN_A0 ;
#define ADC_RESOLUTION    14

// Other pins
#define PIN_NFC1           (9)
#define PIN_NFC2           (10)

/*
 * Serial interfaces
 */

// The module has no USB connection, the serial port of the XB122 is connected here
#define PIN_SERIAL1_RX      (6)
#define PIN_SERIAL1_TX      (16)
#define PIN_SERIAL1_RTS     (20)
#define PIN_SERIAL1_CTS     (19)

/*
 * SPI Interfaces, connected to the A111 radar sensor
 */
#define SPI_INTERFACES_COUNT 1

#define PIN_SPI_MISO         (5)
#define PIN_SPI_MOSI         (40)   // P1.08
#define PIN_SPI_SCK          (27)

static const uint8_t SS   = 26 ;
static const uint8_t MOSI = PIN_SPI_MOSI ;
static const uint8_t MISO = PIN_SPI_MISO ;
static const uint8_t SCK  = PIN_SPI_SCK ;

// A111 radar sensor control
#define PIN_A111_ENABLE      (15)
#define PIN_A111_PS_ENABLE   (14)
#define PIN_A111_CTRL        (13)
#define PIN_A111_INTERRUPT   (8)
#define PIN_A111_CS          (26)

// Module connector
#define PIN_MS_IRQ           (24)
#define PIN_MS_WAKE_UP       (22)

/*
 * Wire Interfaces
 */
#define WIRE_INTERFACES_COUNT 1

#define PIN_WIRE_SDA         (21)
#define PIN_WIRE_SCL         (23)

#ifdef __cplusplus
}
#endif

// The BSP only has a "Serial" for nRF52840 when USB is used. Without USB it is the uart, named Serial1 there
#ifndef USE_TINYUSB
#define Serial Serial1
#endif

#endif
