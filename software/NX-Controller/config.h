#pragma once
#include <Arduino.h>

// ── Pins (Nano; IOcore board ports in brackets) ───────────────────────────────
const uint8_t  DCC_PIN            = 2 ;      // DCC input, as on IOcore
const uint8_t  STATUS_LED_PIN     = 13 ;     // off = idle, on = setting a route, fast blink = error
// A4 / A5 (P15 / P16): SDA / SCL, the I2C bus with the route EEPROM (24LC256)

// Button matrix 8 x 8 with a diode per button (cathode to the row): button = row x 8 + column + 1 (1-64).
// Button n is the connector with the silkscreen label BTNn on the NX connector board. The labels run against
// the column nets: label BTN1 sits at ROW1 / COL8, BTN8 at ROW1 / COL1. Hence COL8 first.
const uint8_t  MATRIX_ROWS        = 8 ;
const uint8_t  MATRIX_COLS        = 8 ;
const uint8_t  ROW_PINS[ MATRIX_ROWS ] = { 10, 9, 8, 7, 6, 5, 4, 3 } ;              // ROW1-ROW8 = P8-P1, driven LOW
const uint8_t  COL_PINS[ MATRIX_COLS ] = { 11, 12, A0, A1, A2, A3, A6, A7 } ;       // COL8-COL1 = P9-P14, P17, P18
// A6 / A7 are analog inputs only: they need a 10 kOhm pull-up to 5 V and are read with analogRead()

// ── Buttons and routes (PROTOCOL.md section 4) ────────────────────────────────
// A route = <k1> <k2> <total> + total entries of <flags> <address> <value>.
// k1 = start button, k2 = stop button (NO_BUTTON: a route with one button: the same button twice).
const uint8_t  MAX_BUTTONS        = MATRIX_ROWS * MATRIX_COLS ;   // buttons 1-64
const uint8_t  NO_BUTTON          = 0xFF ;
const uint8_t  MAX_ROUTE_ENTRIES  = 20 ;     // header 3 + 20 x 3 = 63 bytes: one EEPROM page
const uint8_t  ROUTE_HEADER_BYTES = 3 ;
const uint8_t  ENTRY_BYTES        = 3 ;
const uint8_t  ENTRY_EXTENDED     = 0x01 ;   // flags bit0: DCC extended (signal aspect 0-255), else a turnout (0 / 1)
const uint16_t SECOND_BUTTON_MS   = 2000 ;   // the stop button must follow within 2 s (or while the start button is held)

// ── Board settings in the ATmega EEPROM (PROTOCOL.md section 5) ──────────────
// Same message as IOcore's SET_BOARD: type, flags, delay, name.
const uint8_t  BOARD_NANO         = 0 ;      // board types as on IOcore
const uint8_t  BOARD_IOCORE_BASIC = 2 ;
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
const uint16_t EE_INDEX           = 32 ;     // the route index: <k1> <k2> of route i at EE_INDEX + 2 i
const uint16_t MAX_ROUTES         = ( 1024 - EE_INDEX ) / 2 ;      // 496
const uint8_t  MAGIC_0            = 'N' ;
const uint8_t  MAGIC_1            = '1' ;

// ── Errors (PROTOCOL.md section 6) ────────────────────────────────────────────
const uint8_t  ERROR_NONE         = 0 ;
const uint8_t  ERROR_NO_EEPROM    = 1 ;      // nothing answers on I2C address 0x50
const uint8_t  ERROR_I2C_BUS      = 2 ;      // SDA or SCL held low, or the bus hangs (timeout)
const uint8_t  ERROR_EEPROM_WRITE = 3 ;      // what was written does not read back the same

extern BoardSettings board ;
extern uint8_t       configSession ;         // 1 after HELLO: the USB line belongs to the editor until the next reset
extern uint8_t       serialIsIO ;            // 1 when no HELLO came within the serial window: board link mode

const uint8_t  LINK_HOPS_MAX      = 0x0F ;
void linkSend( uint8_t extended, uint8_t address, uint8_t value, uint8_t hops ) ;
void reportError( uint8_t error ) ;          // ERROR message to the editor (in a session) and the LED
void reportRoute( uint8_t k1, uint8_t k2, uint8_t result ) ;   // ROUTE_EVENT to the editor (in a session)
