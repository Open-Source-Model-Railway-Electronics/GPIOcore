#pragma once
#include <Arduino.h>

// ── Pins ──────────────────────────────────────────────────────────────────────
const uint8_t  DCC_PIN            = 2 ;      // DCC input, as on IOcore
const uint8_t  STATUS_LED_PIN     = 13 ;     // the LED on the Nano
// A4 / A5 (SDA / SCL): the I2C bus with the route EEPROM (24LC256)

// ── Routes (PROTOCOL.md section 4) ────────────────────────────────────────────
// A route = <k1> <k2> <total> + total entries of <flags> <address> <value>.
// k1 = start button, k2 = stop button (NO_BUTTON: a route with one button).
const uint8_t  NO_BUTTON          = 0xFF ;
const uint8_t  MAX_ROUTE_ENTRIES  = 20 ;     // header 3 + 20 x 3 = 63 bytes: one EEPROM page
const uint8_t  ROUTE_HEADER_BYTES = 3 ;
const uint8_t  ENTRY_BYTES        = 3 ;
const uint8_t  ENTRY_EXTENDED     = 0x01 ;   // flags bit0: DCC extended (signal aspect 0-255), else a turnout (0 / 1)

// ── Board settings in the ATmega EEPROM (PROTOCOL.md section 5) ──────────────
// Same message as IOcore's SET_BOARD: type, flags, delay, name.
const uint8_t  BOARD_NANO         = 1 ;      // board types as on IOcore
const uint8_t  BOARD_IOCORE       = 3 ;
const uint8_t  BOARD_NAME_LEN     = 16 ;
const uint8_t  DEFAULT_DELAY      = 3 ;      // 0.3 s between two commands of a route

struct BoardSettings
{
    uint8_t type ;
    uint8_t flags ;                          // none yet: 0
    uint8_t delay ;                          // time between two commands of a route, x 0.1 s
} ;

const uint16_t EE_MAGIC           = 0 ;      // 'N', '1': a board without it gets the defaults
const uint16_t EE_BOARD           = 2 ;
const uint16_t EE_NAME            = EE_BOARD + sizeof( BoardSettings ) ;
const uint16_t EE_ROUTE_COUNT     = EE_NAME + BOARD_NAME_LEN ;     // uint16_t: routes 0 .. count-1 are in use
const uint8_t  MAGIC_0            = 'N' ;
const uint8_t  MAGIC_1            = '1' ;

extern BoardSettings board ;
extern uint8_t       configSession ;         // 1 after HELLO: the USB line belongs to the editor until the next reset
extern uint8_t       serialIsIO ;            // 1 when no HELLO came within the serial window: board link mode

void linkSend( uint8_t extended, uint8_t address, uint8_t value, uint8_t hops ) ;
