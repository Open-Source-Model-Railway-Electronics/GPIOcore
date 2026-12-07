#pragma once

// ── Sentinel value for "not assigned" pins / IDs ──────────────────────────────
const int  NA               = 0x3F ;

// ── Input types ───────────────────────────────────────────────────────────────
// Input pins use INPUT_PULLUP: button / contact to GND, pressed = LOW = falling edge.
const int  MOMENTARY        = 0 ;   // toggle the output on the falling edge; a DCC command sets it (0 / 1)
const int  LATCHING         = 1 ;   // output follows the input level (or the DCC direction)
const int  ROUTE            = 2 ;   // set the route on the falling edge (press) or on any DCC command (0 and 1)
const int  NOT_IN_USE       = 3 ;
const int  SENSOR           = 4 ;   // occupancy detector: only reports its state (automatic block signals)
const int  CROSSING         = 5 ;   // level crossing detector (an occupancy detector of the crossing, see input.cpp)
const int  ROUTE_STRAIGHT   = 6 ;   // route on a button press, or on a DCC 'straight' (1) command only
const int  ROUTE_CURVED     = 7 ;   // route on a button press, or on a DCC 'curved' (0) command only

inline bool isRoute( uint8_t type ) { return type == ROUTE || type == ROUTE_STRAIGHT || type == ROUTE_CURVED ; }

// ── Analog inputs (resistor ladder, sensor) ───────────────────────────────────
// The input pin field holds 0x20 | mode << 3 | channel (A0-A7) instead of a pin number.
// The threshold is stored in 7 bits as value / 8 (0-1016). The condition counts as a pressed
// button (LOW), so toggle, absolute and route work as with a digital pin.
const uint8_t ANALOG_INPUT      = 0x20 ;
const uint8_t ANALOG_BELOW      = 0 ;    // pressed below the threshold, released at threshold + 20
const uint8_t ANALOG_ABOVE      = 1 ;    // pressed above the threshold, released at threshold - 20
const uint8_t ANALOG_AT         = 2 ;    // pressed within threshold +/- 10: one button of a resistor ladder
const uint8_t ANALOG_HYSTERESIS = 20 ;
inline bool    isAnalogInput( uint8_t pin ) { return pin != NA && ( pin & ANALOG_INPUT ) && ( ( pin >> 3 ) & 3 ) <= ANALOG_AT ; }

// Follow input: the pin field holds 0x18 | channel (A0-A7). The voltage sets the linked output in
// proportion, every 50 ms: a PWM output 0-255, a servo servoMin-servoMax, a board link the raw value.
// level bits 0-1: the curve, bits 2-6: a dead zone of n x 8 counts (around the middle, or at 0 for FULL).
// A joystick axis: FOLLOW_UP on one H-bridge input, FOLLOW_DOWN on the other, middle = both off.
const uint8_t ANALOG_FOLLOW = 0x18 ;
const uint8_t FOLLOW_FULL   = 0 ;    // 0-1023 -> 0-255
const uint8_t FOLLOW_UP     = 1 ;    // 512-1023 -> 0-255, below the middle 0
const uint8_t FOLLOW_DOWN   = 2 ;    // 511-0 -> 0-255, above the middle 0
const uint8_t FOLLOW_BOTH   = 3 ;    // distance from the middle -> 0-255 (direction: an ABOVE input on the same pin)
inline bool    isFollowInput( uint8_t pin ) { return ( pin & 0x38 ) == ANALOG_FOLLOW ; }
inline uint8_t inputPinNumber( uint8_t pin ) { return isAnalogInput( pin ) || isFollowInput( pin ) ? 14 + ( pin & 7 ) : pin ; }   // the real pin

// A command station repeats an accessory command a few times: a toggle input or a route
// takes the first one and ignores the same address for this long.
const uint16_t DCC_LOCKOUT_MS = 500 ;

// ── Board pins with a fixed job: never an input or output ──────────────────────
const uint8_t  CONFIG_LED_PIN    = 13 ;  // D13: on = normal, blinking = config mode
const uint8_t  CONFIG_BUTTON_PIN = 2 ;   // D2: the DCC input is also the config button (a button to GND)
inline bool isReservedPin( uint8_t pin ) { return pin == 2 || pin == CONFIG_LED_PIN ; }   // A7 is a normal analog input


// ── Sizes ─────────────────────────────────────────────────────────────────────
const int  OUTPUT_DATA_BYTES = 4 ;

// ── Board settings (PROTOCOL.md section 10) ───────────────────────────────────
enum boardTypes { BOARD_NANO, BOARD_DCCNEXT, BOARD_IOCORE_BASIC, BOARD_POWER_CORE } ;   // the GUI's BoardType

const uint8_t  BOARD_SERIAL_PINS  = 0x01 ;  // flags bit0: D0/D1 are inputs / outputs without a PC (no board link)
const uint8_t  BOARD_TIMING       = 0x02 ;  // flags bit1: per-step wait times stored
const uint8_t  BOARD_INTERLOCK    = 0x0C ;  // flags bit2-3: 0 = off, 1 = on, 2 = auto
const uint8_t  INTERLOCK_OFF      = 0 ;
const uint8_t  INTERLOCK_ON       = 1 ;
const uint8_t  INTERLOCK_AUTO     = 2 ;
const uint8_t  BOARD_BLINK        = 0xF0 ;  // flags bit4-7: block signal blink rate x 0.25 Hz, 0 = 1 Hz
const uint8_t  BOARD_NAME_LEN     = 16 ;

typedef struct                      // name[16] is not kept in RAM, it is read from EEPROM when needed
{
    uint8_t type ;
    uint8_t flags ;
    uint8_t delay ;                 // fixed wait after a route step when timing is off, x 0.1 s
} BoardSettings ;

extern BoardSettings board ;

// type byte bit7: the DCC addresses of the simple inputs are learned with the config button (IOcore.ino)
const uint8_t  BOARD_LEARN  = 0x80 ;
// type byte bit4: Roco / Z21 address offset: the address received from the track plus 4 is the address of the inputs.
const uint8_t  BOARD_OFFSET = 0x10 ;
inline uint8_t boardType()      { return board.type & 0x0F ; }
inline int8_t  addressOffset()  { return ( board.type & BOARD_OFFSET ) ? 4 : 0 ; }
void accessoryCommand( uint16_t address, uint8_t direction ) ;   // a DCC accessory command, address as the inputs know it
void signalCommand(    uint16_t address, uint8_t value     ) ;   // a DCC extended command, likewise

// ── Power-Core over-current ───────────────────────────────────────────────────
// The sources of all 16 output MOSFETs go to GND through a 0.1 ohm shunt; A6 reads it through 100R / 10 uF
// (a 1 ms filter). analogRead against 5 V: 1 count = 49 mA. Only on a Power-Core: on the other boards A6 is
// a normal input.
const uint8_t  CURRENT_PIN       = 20 ;                        // A6
#define        CURRENT_COUNTS( mA ) ( ( (uint32_t)( mA ) * 1024 + 25000 ) / 50000 )   // mA x 0.1 ohm / 5 V x 1024
const uint16_t CURRENT_LIMIT     = CURRENT_COUNTS( 3000 ) ;    // above this for CURRENT_LIMIT_MS: all outputs off
const uint16_t CURRENT_TRIP      = CURRENT_COUNTS( 3500 ) ;    // above this: all outputs off at once
const uint8_t  CURRENT_LIMIT_MS  = 75 ;
const uint16_t CURRENT_RETRY_MS  = 5000 ;                      // off this long, then on again
const uint16_t CURRENT_STABLE_MS = 1000 ;                      // on this long without a trip: the count starts again
const uint8_t  CURRENT_MAX_TRIPS = 3 ;                         // trips in a row: off until a reset
extern uint8_t outputsOff ;                                    // 1 after a trip: output.cpp writes every output pin LOW
extern uint8_t outputNoStore ;                                 // 1 while the level crossing sets outputs: their state is not stored

// Half a blink period of the block signals in ms: 1 Hz by default, else n x 0.25 Hz
inline uint16_t blockBlinkHalfMs() { uint8_t n = board.flags >> 4 ; return n ? 2000 / n : 500 ; }
extern uint16_t      boardEEAddress ;
extern uint8_t       configSession ;    // set by HELLO
extern uint8_t       serialIsIO ;       // 1: no GUI: the UART runs the board link (9600 baud), or D0/D1 are pins
#ifdef IOCORE_HOST
inline uint8_t serialPinsAsIO() { return board.flags & BOARD_SERIAL_PINS ; }                  // simulator: the GUI does not use D0/D1
#else
inline uint8_t serialPinsAsIO() { return serialIsIO && ( board.flags & BOARD_SERIAL_PINS ) ; }  // board: only without a PC
#endif

bool    isValidPin( uint8_t pin, uint8_t isOutput ) ;   // pin rules, PROTOCOL.md section 9
