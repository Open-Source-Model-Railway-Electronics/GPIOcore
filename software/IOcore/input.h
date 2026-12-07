#pragma once
#include "src/ST.h"
#include "config.h"
#include <EEPROM.h>

typedef struct eeInputSettings
{
    uint16_t myAddress : 12 ;   // DCC address (0xFFF = none)
    uint8_t  pin       : 6  ;   // GPIO pin (of NA)
    uint8_t  type      : 3  ;   // input type (3 bits → 0-7)
    uint8_t  outputID  : 4  ;   // linked output (0-15)
    uint8_t  level     : 7  ;   // analog inputs: threshold / 8 (config.h, ANALOG_*)
} InputSettings ;               // 4 bytes, the route is stored in the route pool (routes.h)
static_assert( sizeof( InputSettings ) == 4, "the input record must stay 4 bytes (EEPROM layout)" ) ;

class Input
{
public:
    Input() ;
    void    update() ;

    void    set( InputSettings *data ) ;
    InputSettings *get() ;

    void    begin() ;
    void    defaults() ;
    void    assignEEPROM() ;
    void    saveEEPROM() ;
    void    loadEEPROM() ;
    void    setDccAddress(    uint16_t address, uint8_t direction ) ;
    void    setDccAddressExt( uint16_t address, uint8_t       val ) ;

    InputSettings   eedata ;

    void    setPinMode() ;
    void    startRoute() ;          // interlocking, PROTOCOL.md section 10: a refused route is ignored
    static void crossingUpdate() ;  // every 50 ms: the level crossing closes or opens

    // learned address: a toggle / absolute input that has a DCC address (no route, sensor or follow input)
    uint8_t learnable() { return ( eedata.type == MOMENTARY || eedata.type == LATCHING ) && eedata.myAddress != 0
                               && eedata.myAddress != 0xFFF && !isFollowInput( eedata.pin ) ; }

    void    syncState( uint8_t outputState ) { state = outputState ; }   // after boot: toggle from the stored output state
    void    rearm() { trigger = Trigger() ; analogHit = 0 ; dccSeen = 0 ; }   // the next sample is a new starting level
    uint8_t occupied() { return forced || ( eedata.type != NOT_IN_USE && eedata.pin != NA && trigger.armed && !trigger.state ) ; }   // pressed / detector active

private:
    void    triggerOutputs() ;
    void    switchOutput() ;          // toggle / absolute: the custom value of this state, or the state itself
    void    startCrossing( uint8_t open ) ;   // the action of the level crossing, a running one is stopped
    uint8_t movesTurnout() ;
    uint8_t readPin() ;
    uint8_t readAnalog() ;
    void    follow() ;                // follow input: the voltage sets the output

    Trigger         trigger ;
    uint16_t        eeAddress ;
    uint8_t         settingOutputs : 1 ;
    uint8_t         index          : 6 ;
    uint8_t         state          : 1 ;
    uint8_t         dccSeen        : 1 ;   // lastDcc is valid (follow input: lastFollow has been sent)
    uint8_t         analogHit      : 1 ;   // analog condition in the previous sample
    uint8_t         lastRound      : 1 ;   // repeating route: triggered again, stop after this round
    uint8_t         opening        : 1 ;   // level crossing: the running action is 'all tracks free'
    uint8_t         forced         : 1 ;   // level crossing: a DCC command holds this detector occupied
    union {
        uint16_t    lastDcc ;              // millis() of the last accepted DCC command (lockout)
        uint8_t     lastFollow ;           // follow input (no DCC): the value sent last
    } ;
    Timer           outputTimer ;
} ;

void callbackInput(    uint8_t outputID, uint8_t state, uint8_t value ) __attribute__((weak)) ;
void callbackRouteValue( uint8_t outputID, uint8_t value              ) __attribute__((weak)) ;   // raw route step
void callbackInputExt(   uint8_t outputID, uint8_t value              ) __attribute__((weak)) ;   // DCC extended
uint8_t callbackIsTurnout( uint8_t outputID                           ) __attribute__((weak)) ;
void callbackFollow(     uint8_t outputID, uint8_t value              ) __attribute__((weak)) ;   // follow input, 0-255
