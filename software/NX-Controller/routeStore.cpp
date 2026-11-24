#include "routeStore.h"
#include "config.h"
#include <EEPROM.h>
#include <Wire.h>

const uint8_t  EEPROM_I2C   = 0x50 ;         // 24LC256 with A0-A2 to GND
const uint16_t PAGE_BYTES   = 64 ;
const uint16_t PAGES        = 512 ;          // 32 KB; the index allows MAX_ROUTES (496) of them
const uint8_t  WRITE_MS     = 10 ;           // a page write takes up to 5 ms
const uint8_t  CHUNK        = 30 ;           // the Wire buffer is 32 bytes: 2 address bytes + 30 data bytes
const uint32_t BUS_TIMEOUT_US = 5000 ;       // a hanging bus is reset instead of blocking the board

static uint8_t storeError = ERROR_NO_EEPROM ;

static uint8_t busFailed()                   // the Wire timeout fired: the bus hangs
{
    if( !Wire.getWireTimeoutFlag() ) return 0 ;
    Wire.clearWireTimeoutFlag() ;
    storeError = ERROR_I2C_BUS ;
    return 1 ;
}

static uint8_t eepromReady()                 // ACK polling: the chip answers again when the write is done
{
    uint32_t start = millis() ;
    do
    {
        Wire.beginTransmission( EEPROM_I2C ) ;
        if( Wire.endTransmission() == 0 ) return 1 ;
        if( busFailed() ) return 0 ;
    }
    while( millis() - start < WRITE_MS ) ;
    return 0 ;
}

uint8_t routesBegin()
{
    pinMode( SDA, INPUT_PULLUP ) ;           // a line that stays low: no pull-up resistors, or a short
    pinMode( SCL, INPUT_PULLUP ) ;
    delayMicroseconds( 50 ) ;
    if( digitalRead( SDA ) == LOW || digitalRead( SCL ) == LOW ) return storeError = ERROR_I2C_BUS ;

    Wire.begin() ;
    Wire.setClock( 400000 ) ;                // the 24LC256 does 400 kHz
    Wire.setWireTimeout( BUS_TIMEOUT_US, true ) ;
    Wire.beginTransmission( EEPROM_I2C ) ;
    uint8_t answer = Wire.endTransmission() ;
    if( busFailed() )                       return storeError ;
    return storeError = answer == 0 ? ERROR_NONE : ERROR_NO_EEPROM ;
}

uint8_t  routeStoreError() { return storeError ; }

uint16_t routeCapacity() { return storeError == ERROR_NO_EEPROM || storeError == ERROR_I2C_BUS ? 0 : MAX_ROUTES ; }

uint16_t routeCount()
{
    uint16_t count ;
    EEPROM.get( EE_ROUTE_COUNT, count ) ;
    return count <= MAX_ROUTES ? count : 0 ;
}

void setRouteCount( uint16_t count ) { EEPROM.put( EE_ROUTE_COUNT, count ) ; }

void routesClear() { setRouteCount( 0 ) ; }

void setRouteKeys( uint16_t route, uint8_t k1, uint8_t k2 )
{
    if( route >= MAX_ROUTES ) return ;
    EEPROM.update( EE_INDEX + 2 * route,     k1 ) ;
    EEPROM.update( EE_INDEX + 2 * route + 1, k2 ) ;
}

uint16_t findRoute( uint8_t k1, uint8_t k2 )
{
    uint16_t count = routeCount() ;
    for( uint16_t i = 0 ; i < count ; i ++ )
    {
        if( EEPROM.read( EE_INDEX + 2 * i ) == k1 && EEPROM.read( EE_INDEX + 2 * i + 1 ) == k2 ) return i ;
    }
    return ROUTE_NOT_FOUND ;
}

static uint8_t readChunk( uint16_t address, uint8_t *data, uint8_t n )
{
    Wire.beginTransmission( EEPROM_I2C ) ;
    Wire.write( address >> 8 ) ;
    Wire.write( address & 0xFF ) ;
    if( Wire.endTransmission( false ) != 0 ) { busFailed() ; return 0 ; }
    if( Wire.requestFrom( EEPROM_I2C, n ) != n ) { busFailed() ; return 0 ; }
    for( uint8_t i = 0 ; i < n ; i ++ ) data[i] = Wire.read() ;
    return 1 ;
}

// n bytes at <offset> of page <route>, within the page; written in pieces of 30 and read back to check
uint8_t writeRouteBytes( uint16_t route, uint8_t offset, const uint8_t *data, uint8_t n )
{
    if( routeCapacity() == 0 || route >= MAX_ROUTES || offset + n > PAGE_BYTES ) return 0 ;
    uint16_t address = route * PAGE_BYTES + offset ;
    for( uint8_t done = 0 ; done < n ; )
    {
        uint8_t part = n - done < CHUNK ? n - done : CHUNK ;
        Wire.beginTransmission( EEPROM_I2C ) ;
        Wire.write( ( address + done ) >> 8 ) ;
        Wire.write( ( address + done ) & 0xFF ) ;
        Wire.write( data + done, part ) ;
        if( Wire.endTransmission() != 0 ) { if( !busFailed() ) storeError = ERROR_EEPROM_WRITE ; return 0 ; }
        if( !eepromReady() )              { if( storeError == ERROR_NONE ) storeError = ERROR_EEPROM_WRITE ; return 0 ; }

        uint8_t check[ CHUNK ] ;
        if( !readChunk( address + done, check, part ) ) return 0 ;
        if( memcmp( check, data + done, part ) != 0 ) { storeError = ERROR_EEPROM_WRITE ; return 0 ; }
        done += part ;
    }
    return 1 ;
}

uint8_t readRouteBytes( uint16_t route, uint8_t offset, uint8_t *data, uint8_t n )
{
    if( routeCapacity() == 0 || route >= MAX_ROUTES || offset + n > PAGE_BYTES ) return 0 ;
    uint16_t address = route * PAGE_BYTES + offset ;
    for( uint8_t done = 0 ; done < n ; done += CHUNK )
    {
        uint8_t part = n - done < CHUNK ? n - done : CHUNK ;
        if( !readChunk( address + done, data + done, part ) ) return 0 ;
    }
    return 1 ;
}
