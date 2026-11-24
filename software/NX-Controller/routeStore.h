#pragma once
#include <Arduino.h>

// Route storage in an I2C EEPROM (24LC256, address 0x50): one 64-byte page per route.
// Page i holds <k1> <k2> <total> <entry x total>. The number of routes in use is kept in the
// ATmega EEPROM (EE_ROUTE_COUNT): routes 0 .. count-1 are valid, so CLEAR only resets the count.

uint8_t  routesBegin() ;                                      // 1: the EEPROM answers
uint16_t routeCapacity() ;                                    // 512 with a 24LC256, 0 without EEPROM
uint16_t routeCount() ;
void     setRouteCount( uint16_t count ) ;
void     routesClear() ;
uint8_t  writeRouteBytes( uint16_t route, uint8_t offset, const uint8_t *data, uint8_t n ) ;   // 0: failed
uint8_t  readRouteBytes(  uint16_t route, uint8_t offset,       uint8_t *data, uint8_t n ) ;   // 0: failed
