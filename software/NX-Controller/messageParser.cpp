#include "messageParser.h"
#include "config.h"
#include "routeStore.h"
#include "src/Transceiver.h"
#include <EEPROM.h>

extern Transceiver transceiver ;

// callback from the transceiver: configuration data from the NX editor, or a request.
// Same set-up as IOcore: one OPCODE() function per message, process() in the switch below.

#define OPCODE(x) void inline x##F( Message *msg )

// HELLO reply: what this board can do
void sendHelloReply()
{
    uint16_t capacity = routeCapacity() ;
    Message m ;
    m.command    = OPCODE_HELLO_REPLY ;
    m.payload[0] = PROTOCOL_VERSION ;
    m.payload[1] = MAX_ROUTE_ENTRIES ;
    m.payload[2] = capacity & 0xFF ;
    m.payload[3] = capacity >> 8 ;
    m.payload[4] = HELLO_BOARD | HELLO_NX_CONTROLLER | ( routeStoreError() ? HELLO_STORE_ERROR : 0 ) ;
    transceiver.sendMessage( &m ) ;
}

static void failed( uint8_t nack )      // a route message failed: NACK, and tell what is wrong
{
    transceiver.nack = nack ;
    if( routeStoreError() ) reportError( routeStoreError() ) ;
}

static uint8_t validButton( uint8_t b ) { return b >= 1 && b <= MAX_BUTTONS ; }

OPCODE( OPCODE_REQ_VERSION )
{
    sendMyVersion() ;
}

OPCODE( OPCODE_HELLO )
{
    configSession = 1 ;
    sendHelloReply() ;
    if( routeStoreError() ) reportError( routeStoreError() ) ;
}

// ── Board settings: the same message as IOcore ───────────────────────────────
OPCODE( OPCODE_GET_BOARD )
{
    uint8_t n ;
    for( n = 0 ; n < BOARD_NAME_LEN ; n ++ )
    {
        uint8_t c = EEPROM.read( EE_NAME + n ) ;
        if( c == 0 || c == 0xFF ) break ;
        msg->payload[ 4 + n ] = c ;
    }
    msg->command    = OPCODE_SET_BOARD ;
    msg->payload[0] = 4 + n ;
    msg->payload[1] = board.type ;
    msg->payload[2] = board.flags ;
    msg->payload[3] = board.delay ;
    transceiver.sendMessage( msg ) ;
}

OPCODE( OPCODE_SET_BOARD )              // <len> <type> <flags> <delay> <name 0..16>
{
    uint8_t len = msg->payload[0] ;
    if( len < 4 || len > 4 + BOARD_NAME_LEN ) { transceiver.nack = NACK_INVALID ; return ; }
    board.type  = msg->payload[1] ;
    board.flags = msg->payload[2] ;
    board.delay = msg->payload[3] ;
    EEPROM.put( EE_BOARD, board ) ;
    for( uint8_t n = 0 ; n < BOARD_NAME_LEN ; n ++ )
    {
        EEPROM.update( EE_NAME + n, 4 + n < len ? msg->payload[ 4 + n ] : 0 ) ;
    }
}

// ── Routes ──────────────────────────────────────────────────────────────────
OPCODE( OPCODE_GET_ROUTE_COUNT )
{
    uint16_t count = routeCount() ;
    msg->command    = OPCODE_ROUTE_COUNT ;
    msg->payload[0] = count & 0xFF ;
    msg->payload[1] = count >> 8 ;
    transceiver.sendMessage( msg ) ;
}

OPCODE( OPCODE_CLEAR_ROUTES )
{
    routesClear() ;
}

// <route lo> <route hi> <first>: replies with SET_ROUTE holding up to 8 entries from <first> on
OPCODE( OPCODE_GET_ROUTE )
{
    uint16_t route = msg->payload[0] | msg->payload[1] << 8 ;
    uint8_t  first = msg->payload[2] ;
    uint8_t  header[ ROUTE_HEADER_BYTES ] ;
    if( route >= routeCount() )                                        { transceiver.nack = NACK_INVALID ; return ; }
    if( !readRouteBytes( route, 0, header, ROUTE_HEADER_BYTES ) )     { failed( NACK_NO_EEPROM ) ;        return ; }

    uint8_t total = header[2] ;
    uint8_t n     = first < total ? total - first : 0 ;
    if( n > ROUTE_CHUNK_ENTRIES ) n = ROUTE_CHUNK_ENTRIES ;
    if( n && !readRouteBytes( route, ROUTE_HEADER_BYTES + ENTRY_BYTES * first, &msg->payload[7], ENTRY_BYTES * n ) )
    {
        failed( NACK_NO_EEPROM ) ;
        return ;
    }
    msg->command    = OPCODE_SET_ROUTE ;
    msg->payload[0] = 7 + ENTRY_BYTES * n ;
    msg->payload[1] = route & 0xFF ;
    msg->payload[2] = route >> 8 ;
    msg->payload[3] = header[0] ;
    msg->payload[4] = header[1] ;
    msg->payload[5] = total ;
    msg->payload[6] = first ;
    transceiver.sendMessage( msg ) ;
}

// <len> <route lo> <route hi> <k1> <k2> <total> <first> <entry ...>
// first = 0 writes the header and the index entry (and adds the route when it is the next free number);
// the entries are written in place, so a route of up to 20 entries arrives in chunks of 8.
// Buttons 1-64; k2 = 255 for a route with one button.
OPCODE( OPCODE_SET_ROUTE )
{
    uint8_t  len   = msg->payload[0] ;
    uint16_t route = msg->payload[1] | msg->payload[2] << 8 ;
    uint8_t  total = msg->payload[5] ;
    uint8_t  first = msg->payload[6] ;
    uint8_t  n     = ( len - 7 ) / ENTRY_BYTES ;
    uint16_t count = routeCount() ;

    if( len < 7 || ( len - 7 ) % ENTRY_BYTES || total > MAX_ROUTE_ENTRIES || first + n > total
     || !validButton( msg->payload[3] ) || !( validButton( msg->payload[4] ) || msg->payload[4] == NO_BUTTON )
     || route > count )                                                { transceiver.nack = NACK_INVALID ; return ; }
    if( routeCapacity() == 0 )                                         { failed( NACK_NO_EEPROM ) ;        return ; }
    if( route >= routeCapacity() )                                     { transceiver.nack = NACK_FULL ;    return ; }

    if( first == 0 && !writeRouteBytes( route, 0, &msg->payload[3], ROUTE_HEADER_BYTES ) )
    {
        failed( NACK_NO_EEPROM ) ;
        return ;
    }
    if( n && !writeRouteBytes( route, ROUTE_HEADER_BYTES + ENTRY_BYTES * first, &msg->payload[7], ENTRY_BYTES * n ) )
    {
        failed( NACK_NO_EEPROM ) ;
        return ;
    }
    if( first == 0 )
    {
        setRouteKeys( route, msg->payload[3], msg->payload[4] ) ;     // the index: buttons -> page
        if( route == count ) setRouteCount( count + 1 ) ;             // a new route at the end
    }
}

#undef OPCODE

#define process(x) case x: x##F( msg ) ; break ;

void messageReceived( Message *msg, uint8 len )  // call back message
{
    switch( msg->command )
    {
        process( OPCODE_REQ_VERSION     ) ;
        process( OPCODE_HELLO           ) ;
        process( OPCODE_GET_BOARD       ) ;
        process( OPCODE_SET_BOARD       ) ;
        process( OPCODE_GET_ROUTE_COUNT ) ;
        process( OPCODE_CLEAR_ROUTES    ) ;
        process( OPCODE_GET_ROUTE       ) ;
        process( OPCODE_SET_ROUTE       ) ;
        default: transceiver.nack = NACK_INVALID ;    // unknown: NACK (a message without payload gets no answer)
    }
}
#undef process
