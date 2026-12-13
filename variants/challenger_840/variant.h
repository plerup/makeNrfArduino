
#ifndef _VARIANT_CHALLENGER_
#define _VARIANT_CHALLENGER_

/** Master clock frequency */
#define VARIANT_MCK       (64000000ul)

#define USE_LFXO      // Board uses 32khz crystal for LF
// define USE_LFRC    // Board uses RC for LF

/*----------------------------------------------------------------------------
 *        Headers
 *----------------------------------------------------------------------------*/

#include "WVariant.h"

#ifdef __cplusplus
extern "C"
{
#endif // __cplusplus

// Number of pins defined in PinDescription array
#define PINS_COUNT           (48)

// LEDs
#define PIN_LED1             (26)
#define LED_BUILTIN          PIN_LED1
#define LED_RED              PIN_LED1
#define LED_BLUE             PIN_LED1

#define LED_STATE_ON         1

#define PIN_NEOPIXEL         (40) // P1.08
#define NEOPIXEL_NUM         1

/*
 * Serial interfaces
 */

#define PIN_SERIAL1_RX      (38) // P1.06
#define PIN_SERIAL1_TX      (36) // P1.04
#define PIN_SERIAL2_RX      (8)  // P0.08
#define PIN_SERIAL2_TX      (1)  // P0.01

/*
 * SPI Interfaces
 */
#define SPI_INTERFACES_COUNT 1

#define PIN_SPI_MISO         (11) // P0.11
#define PIN_SPI_MOSI         (16) // P0.16
#define PIN_SPI_SCK          (14) // P0.14
#define FLASH_CS_PIN         (6)  // P0.06
#define DISPLAY_CS_PIN       (24) // P0.24

static const uint8_t MOSI = PIN_SPI_MOSI ;
static const uint8_t MISO = PIN_SPI_MISO ;
static const uint8_t SCK  = PIN_SPI_SCK ;

/*
 * Wire Interfaces
 */
#define WIRE_INTERFACES_COUNT 1

#define PIN_WIRE_SDA         (43) // P1.11
#define PIN_WIRE_SCL         (44) // P1.12


#ifdef __cplusplus
}
#endif

/*----------------------------------------------------------------------------
 *        Arduino objects - C++ only
 *----------------------------------------------------------------------------*/

#endif
