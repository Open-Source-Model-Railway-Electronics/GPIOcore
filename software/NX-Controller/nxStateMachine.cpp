#include "nxStateMachine.h"
#include "src/stateMachineClass.h"
#include "config.h"
#include "buttonMatrix.h"
#include "routeStore.h"

// ── State machine macros ─────────────────────────────────────────────────────
// A state is a function <name>F() that returns 1 when it is done (sm.exit() was called).
// entryState runs once when the state starts, onState every call, exitState once when it ends.
// After a state is done, the block behind State(<name>) in nxStateMachine() picks the next state.
#define StateFunction(x) static uint8_t x##F()
#define entryState       if( sm.entryState() )
#define onState          if( sm.onState() )
#define exitState        if( sm.exitState() )
#define endState         return sm.endState()

enum NxStates { getFirstButton, getSecondButton, findIndex, settingRoutes } ;

static StateMachine sm ;

static uint8_t  k1, k2 ;                 // the buttons of this route
static uint8_t  cancelled ;              // getSecondButton: no stop button came
static uint16_t routeIndex ;             // findIndex: the route number, or ROUTE_NOT_FOUND
static uint32_t since ;                  // start of a wait
static uint8_t  route[ ROUTE_HEADER_BYTES + MAX_ROUTE_ENTRIES * ENTRY_BYTES ] ;
static uint8_t  next ;                   // settingRoutes: the next entry to send


// ── Wait for the start button ────────────────────────────────────────────────
StateFunction( getFirstButton )
{
    entryState
    {
        k1 = k2 = NO_BUTTON ;
    }
    onState
    {
        uint8_t button = matrixGetPress() ;
        if( button ) { k1 = button ; sm.exit() ; }
    }
    exitState
    {
        
    }
    endState ;
}

// ── Wait for the stop button: while the start button is held, or within SECOND_BUTTON_MS ──
// The same button again = a route with one button (k2 = NO_BUTTON), as in the editor.
StateFunction( getSecondButton )
{
    entryState
    {
        cancelled = 0 ;
        since = millis() ;
    }
    onState
    {
        uint8_t button = matrixGetPress() ;
        if( button )
        {
            k2 = button == k1 ? NO_BUTTON : button ;
            sm.exit() ;
        }
        else if( !matrixHeld( k1 ) && millis() - since >= SECOND_BUTTON_MS )
        {
            cancelled = 1 ;
            sm.exit() ;
        }
    }
    exitState
    {
    }
    endState ;
}

// ── Look the button pair up in the route index (ATmega EEPROM) ────────────────
StateFunction( findIndex )
{
    entryState
    {
    }
    onState
    {
        routeIndex = findRoute( k1, k2 ) ;
        sm.exit() ;
    }
    exitState
    {
        if( routeIndex == ROUTE_NOT_FOUND ) reportRoute( k1, k2, 1 ) ;
    }
    endState ;
}

// ── Send the entries over the board link, with board.delay between them ──────
StateFunction( settingRoutes )
{
    entryState
    {
        next = 0 ;
        since = millis() - board.delay * 100UL ;                // the first entry goes at once
        if( !readRouteBytes( routeIndex, 0, route, sizeof( route ) ) )
        {
            reportError( routeStoreError() ) ;
            route[2] = 0 ;                                      // nothing to send
        }
        else
        {
            if( route[2] > MAX_ROUTE_ENTRIES ) route[2] = 0 ;
            reportRoute( k1, k2, 0 ) ;
            digitalWrite( STATUS_LED_PIN, HIGH ) ;
        }
    }
    onState
    {
        if( next >= route[2] ) sm.exit() ;
        else if( millis() - since >= board.delay * 100UL )
        {
            const uint8_t *e = &route[ ROUTE_HEADER_BYTES + ENTRY_BYTES * next ] ;
            linkSend( e[0] & ENTRY_EXTENDED, e[1], e[2], LINK_HOPS_MAX ) ;
            since = millis() ;
            next ++ ;
        }
    }
    exitState
    {
        digitalWrite( STATUS_LED_PIN, LOW ) ;
    }
    endState ;
}


uint8_t nxStateMachine()
{
    STATE_MACHINE_BEGIN( sm )

    State( getFirstButton )
    {
        sm.nextState( getSecondButton ) ;
    }

    State( getSecondButton )
    {
        if( cancelled ) sm.nextState( getFirstButton ) ;
        else            sm.nextState( findIndex ) ;
    }

    State( findIndex )
    {
        if( routeIndex == ROUTE_NOT_FOUND ) sm.nextState( getFirstButton ) ;
        else                                sm.nextState( settingRoutes ) ;
    }

    State( settingRoutes )
    {
        sm.nextState( getFirstButton ) ;
    }

    STATE_MACHINE_END( sm )
}
