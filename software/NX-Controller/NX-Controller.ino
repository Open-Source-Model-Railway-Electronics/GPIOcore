/*
 * NX-Controller: an NX (entrance-exit) panel for IOcore.
 * Press a start and a stop button together and the controller sets the route: it sends the turnout and
 * signal commands of that route over the board link (TX) to the IOcore decoders.
 *
 * - serial link with the NX editor (PROTOCOL.md), board settings, routes in an I2C EEPROM (24LC256)
 * - a button matrix of 8 x 8 with diodes (up to 64 buttons), one row per millisecond (buttonMatrix)
 * - the NX flow as a state machine: start button, stop button, find the route, set it (nxStateMachine)
 * - an ERROR message and a fast blinking LED when the route EEPROM or the I2C bus is not OK
 *
 * The serial line works as on IOcore: after a reset the editor has 5 s to say HELLO (115200 baud).
 * Without HELLO the line becomes the board link (9600 baud) until the next reset.
 */
#include <EEPROM.h>
#include "src/version.h"
#include "src/macros.h"
#include "src/ST.h"
#include "src/NmraDcc.h"
#include "src/Transceiver.h"
#include "src/stateMachineClass.h"
#include "config.h"
#include "messageParser.h"
#include "routeStore.h"
#include "buttonMatrix.h"
#include "nxStateMachine.h"

NmraDcc         dcc ;
Transceiver     transceiver ;
Timer           tick ;                      // 50 ms
Timer           scan ;                      // 1 ms: one row of the button matrix
BoardSettings   board ;
uint8_t         configSession     = 0 ;     // 1 after HELLO
uint8_t         serialIsIO        = 0 ;     // 1 when no HELLO came within the serial window: board link mode
uint32_t        serialWindowStart = 0 ;
const uint16_t  SERIAL_WINDOW_MS  = 5000 ;


// ── Board settings in the ATmega EEPROM ─────────────────────────────────────
void boardBegin()
{
    if( EEPROM.read( EE_MAGIC ) == MAGIC_0 && EEPROM.read( EE_MAGIC + 1 ) == MAGIC_1 )
    {
        EEPROM.get( EE_BOARD, board ) ;
        return ;
    }
    board.type  = BOARD_NANO ;              // a new board: defaults, no name, no routes
    board.flags = 0 ;
    board.delay = DEFAULT_DELAY ;
    EEPROM.put( EE_BOARD, board ) ;
    for( uint8_t n = 0 ; n < BOARD_NAME_LEN ; n ++ ) EEPROM.update( EE_NAME + n, 0 ) ;
    setRouteCount( 0 ) ;
    EEPROM.update( EE_MAGIC,     MAGIC_0 ) ;
    EEPROM.update( EE_MAGIC + 1, MAGIC_1 ) ;
}

void sendMyVersion()
{
    uint8_t len ;
    Message toSend ;
    for( len = 0 ; version[len] != 0 && len < 14 ; len ++ ) toSend.payload[ len ] = version[ len ] ;
    toSend.command = OPCODE_SEND_VERSION | len ;
    transceiver.sendMessage( &toSend ) ;
}


// ── Serial window, then the board link (as IOcore) ──────────────────────────
void serialToIO()                               // no HELLO within the window: the board link
{
    Serial.flush() ;
    Serial.end() ;
    serialIsIO = 1 ;
    Serial.begin( 9600 ) ;
}

void serialCheck()                              // every 50 ms
{
    if( configSession || serialIsIO || millis() - serialWindowStart < SERIAL_WINDOW_MS ) return ;
    serialToIO() ;
}

// Board link frame (IOcore docs/PROTOCOL.md): <start> <address> <value> <check>
// start = 0xA0 | extended << 4 | hops left (0-15), check = start ^ address ^ value.
const uint8_t LINK_START = 0xA0 ;
const uint8_t LINK_EXT   = 0x10 ;
const uint8_t LINK_HOPS  = 0x0F ;

void linkSend( uint8_t extended, uint8_t address, uint8_t value, uint8_t hops )
{
    if( !serialIsIO ) return ;                  // the editor has the UART
    uint8_t f[4] = { (uint8_t)( LINK_START | ( extended ? LINK_EXT : 0 ) | hops ), address, value, 0 } ;
    f[3] = f[0] ^ f[1] ^ f[2] ;
    Serial.write( f, 4 ) ;
}


// ── Messages to the editor that it did not ask for (only in a session) ───────
void reportError( uint8_t error )
{
    if( !configSession || serialIsIO || error == ERROR_NONE ) return ;
    Message m ;
    m.command    = OPCODE_ERROR ;
    m.payload[0] = error ;
    transceiver.sendMessage( &m ) ;
}

void reportRoute( uint8_t k1, uint8_t k2, uint8_t result )
{
    if( !configSession || serialIsIO ) return ;
    Message m ;
    m.command    = OPCODE_ROUTE_EVENT ;
    m.payload[0] = k1 ;
    m.payload[1] = k2 ;
    m.payload[2] = result ;
    transceiver.sendMessage( &m ) ;
}

void statusLed()                                // every 50 ms: a store error blinks the LED at 4 Hz
{
    if( routeStoreError() != ERROR_NONE ) digitalWrite( STATUS_LED_PIN, ( millis() / 125 ) & 1 ) ;
}


// ── DCC (input on D2) ───────────────────────────────────────────────────────
// Later: e.g. start a route from the command station, or follow turnout positions for the panel.
void notifyDccAccTurnoutOutput( uint16_t address, uint8_t direction, uint8_t outputPower )
{
}

void notifyDccSigOutputState( uint16_t address, uint8_t state )
{
}


void setup()
{
    delay( 100 ) ;
    Serial.begin( 115200 ) ;
    delay( 100 ) ;
    // nothing is sent until the editor asks (REQ_VERSION / HELLO): without an editor the board stays silent

    dcc.pin( DCC_PIN, 0 ) ;
    dcc.init( MAN_ID_DIY, 11, FLAGS_OUTPUT_ADDRESS_MODE | FLAGS_DCC_ACCESSORY_DECODER, 0 ) ;

    boardBegin() ;
    routesBegin() ;                             // an error shows on the LED, and goes to the editor after HELLO
    matrixBegin() ;

    pinMode( STATUS_LED_PIN, OUTPUT ) ;
    tick.set( TIMER_BLEEP, 50 ) ;
    scan.set( TIMER_BLEEP, 1 ) ;
}

void loop()
{
    if( !serialIsIO ) transceiver.receive() ;

    dcc.process() ;

    if( scan.update( 1 ) ) matrixUpdate() ;      // one row per millisecond

    nxStateMachine() ;

    if( tick.update( 1 ) )
    {
        serialCheck() ;
        statusLed() ;
    }
}
