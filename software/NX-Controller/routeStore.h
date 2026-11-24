#pragma once
#include <Arduino.h>

// Routes in an I2C EEPROM (24LC256, address 0x50): one 64-byte page per route, page i = route i.
// Page i holds <k1> <k2> <total> <entry x total>.
//
// The route index lives in the ATmega EEPROM: <k1> <k2> of route i at EE_INDEX + 2 i. A button pair is
// looked up there (fast, no I2C), and its position is the page number in the I2C EEPROM.
// The number of routes is kept there as well: routes 0 .. count-1 are valid, so CLEAR only resets it.

const uint16_t ROUTE_NOT_FOUND = 0xFFFF ;

uint8_t  routesBegin() ;                                      // ERROR_NONE, or what is wrong with the bus / EEPROM
uint8_t  routeStoreError() ;                                  // the last error (ERROR_NONE: all fine)
uint16_t routeCapacity() ;                                    // 496, or 0 without a working EEPROM
uint16_t routeCount() ;
void     setRouteCount( uint16_t count ) ;
void     routesClear() ;
void     setRouteKeys( uint16_t route, uint8_t k1, uint8_t k2 ) ;   // the index entry
uint16_t findRoute( uint8_t k1, uint8_t k2 ) ;                      // route number, or ROUTE_NOT_FOUND
uint8_t  writeRouteBytes( uint16_t route, uint8_t offset, const uint8_t *data, uint8_t n ) ;   // 0: failed
uint8_t  readRouteBytes(  uint16_t route, uint8_t offset,       uint8_t *data, uint8_t n ) ;   // 0: failed
