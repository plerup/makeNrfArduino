#ifndef _VARIANT_PCA10040_
#define _VARIANT_PCA10040_

/** Master clock frequency */
#define VARIANT_MCK       (64000000ul)

#define USE_LFXO

#include "WVariant.h"

#ifdef __cplusplus
extern "C"
{
#endif // __cplusplus

// Number of pins defined in PinDescription array
#define PINS_COUNT           (32)
#define NUM_DIGITAL_PINS     (32)
#define NUM_ANALOG_INPUTS    (4)
#define NUM_ANALOG_OUTPUTS   (0)

// LEDs
#define PIN_LED1             (17)
#define PIN_LED2             (18)
#define PIN_LED3             (19)
#define PIN_LED4             (20)

#define LED_BUILTIN          PIN_LED1
#define LED_CONN             PIN_LED2

#define LED_RED              PIN_LED1
#define LED_BLUE             PIN_LED2

#define LED_STATE_ON         0

/*
 * Buttons
 */
#define PIN_BUTTON1          13
#define PIN_BUTTON2          14
#define PIN_BUTTON2          15
#define PIN_BUTTON2          16

/*
 * Analog pins
 */
#define PIN_A0               (3)
#define PIN_A1               (4)

static const uint8_t A0  = PIN_A0 ;
static const uint8_t A1  = PIN_A1 ;
#define ADC_RESOLUTION    14

// Other pins
#define PIN_NFC1           (9)
#define PIN_NFC2           (10)

/*
 * Serial interfaces
 */

#define PIN_SERIAL_RX      (8)
#define PIN_SERIAL_TX      (6)

/*
 * SPI Interfaces
 */
#define SPI_INTERFACES_COUNT 1

#define PIN_SPI_MISO         (26)
#define PIN_SPI_MOSI         (2)
#define PIN_SPI_SCK          (27)

static const uint8_t SS   = 21 ;
static const uint8_t MOSI = PIN_SPI_MOSI ;
static const uint8_t MISO = PIN_SPI_MISO ;
static const uint8_t SCK  = PIN_SPI_SCK ;

/*
 * Wire Interfaces
 */
#define WIRE_INTERFACES_COUNT 1

#define PIN_WIRE_SDA         (3)
#define PIN_WIRE_SCL         (4)


#ifdef __cplusplus
}
#endif

#endif
