#include "routeStore.h"
#include "config.h"
#include <EEPROM.h>
#include <Wire.h>

const uint8_t  EEPROM_I2C   = 0x50 ;         // 24LC256 with A0-A2 to GND
const uint16_t PAGE_BYTES   = 64 ;
const uint16_t PAGES        = 512 ;          // 32 KB
const uint8_t  WRITE_MS     = 10 ;           // a page write takes up to 5 ms

static uint8_t eepromFound ;

static uint8_t eepromReady()                 // ACK polling: the chip answers again when the write is done
{
    uint32_t start = millis() ;
    do
    {
        Wire.beginTransmission( EEPROM_I2C ) ;
        if( Wire.endTransmission() == 0 ) return 1 ;
    }
    while( millis() - start < WRITE_MS ) ;
    return 0 ;
}

uint8_t routesBegin()
{
    Wire.begin() ;
    Wire.beginTransmission( EEPROM_I2C ) ;
    eepromFound = Wire.endTransmission() == 0 ;
    return eepromFound ;
}

uint16_t routeCapacity() { return eepromFound ? PAGES : 0 ; }

uint16_t routeCount()
{
    uint16_t count ;
    EEPROM.get( EE_ROUTE_COUNT, count ) ;
    return count <= PAGES ? count : 0 ;
}

void setRouteCount( uint16_t count ) { EEPROM.put( EE_ROUTE_COUNT, count ) ; }

void routesClear() { setRouteCount( 0 ) ; }

// n bytes at <offset> of page <route>; stays within the page (offset + n <= 64) and the Wire buffer (n <= 30)
uint8_t writeRouteBytes( uint16_t route, uint8_t offset, const uint8_t *data, uint8_t n )
{
    if( !eepromFound || route >= PAGES || offset + n > PAGE_BYTES || n > 30 ) return 0 ;
    uint16_t address = route * PAGE_BYTES + offset ;
    Wire.beginTransmission( EEPROM_I2C ) ;
    Wire.write( address >> 8 ) ;
    Wire.write( address & 0xFF ) ;
    Wire.write( data, n ) ;
    if( Wire.endTransmission() != 0 ) return 0 ;
    return eepromReady() ;
}

uint8_t readRouteBytes( uint16_t route, uint8_t offset, uint8_t *data, uint8_t n )
{
    if( !eepromFound || route >= PAGES || offset + n > PAGE_BYTES || n > 32 ) return 0 ;
    uint16_t address = route * PAGE_BYTES + offset ;
    Wire.beginTransmission( EEPROM_I2C ) ;
    Wire.write( address >> 8 ) ;
    Wire.write( address & 0xFF ) ;
    if( Wire.endTransmission( false ) != 0 ) return 0 ;
    if( Wire.requestFrom( EEPROM_I2C, n ) != n ) return 0 ;
    for( uint8_t i = 0 ; i < n ; i ++ ) data[i] = Wire.read() ;
    return 1 ;
}
