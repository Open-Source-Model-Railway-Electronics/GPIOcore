#include "input.h"
#include "routes.h"

extern uint16_t nextEEAddress ;
extern Input    input[16] ;

// Level crossing. All inputs of type CROSSING are the detectors of the crossing, one per track: the crossing is
// occupied as soon as one of them is. The first of them holds the actions, its steps without STEP_OPEN are
// the action 'a train comes', those with it 'all tracks free'. The crossing is free again once all detectors have
// been free for CROSSING_HOLD_MS (a gap between two wagons is no free track). A new action stops the running one,
// a crossing that opens closes again at once. After a start-up or a new setting the first look sets the crossing.
const uint16_t CROSSING_HOLD_MS = 2000 ;
static uint8_t  crossingState   = 2 ;       // 0 free, 1 occupied, 2 not known yet
uint8_t         outputNoStore ;

Input::Input() {}

void Input::begin()
{
    outputTimer.type = TIMER_BLEEP ;
    outputTimer.PT   = 500 ;
}

void Input::assignEEPROM()
{
    eeAddress      = nextEEAddress ;
    nextEEAddress += sizeof(eedata) ;
}

void Input::saveEEPROM() { EEPROM.put(eeAddress, eedata) ; }

void Input::loadEEPROM()
{
    EEPROM.get(eeAddress, eedata) ;
    setPinMode() ;
}

void Input::defaults()
{
    static uint8_t address = 0 ;

    eedata.outputID  = address ++ ;     // input[n] → output[n] by default
    eedata.myAddress = address ;        // DCC addresses 1-16 by default
    eedata.pin       = NA ;
    eedata.type      = LATCHING ;
}

void Input::set( InputSettings *data )
{
    eedata = *data ;
    setPinMode() ;
    saveEEPROM() ;
    rearm() ;                           // as at start-up: an absolute input follows its switch once
    forced        = 0 ;
    crossingState = 2 ;                 // the level crossing looks again
}

InputSettings* Input::get()
{
    return &eedata ;
}


void Input::setDccAddress( uint16_t address, uint8_t direction )
{
    if( address         != eedata.myAddress ) return ;
    if( isFollowInput( eedata.pin )          ) return ;   // the voltage decides
    uint8_t press = direction == 2 ;                      // SET_INPUT_STATE only: a press of its button
    if( direction       >                 1 ) direction = 1 ;
    if( eedata.type == CROSSING ) { forced = !direction ; return ; }   // a command 0 holds this detector occupied (closes the crossing), 1 lets go

    if( eedata.type == ROUTE_STRAIGHT && direction != 1 ) return ;   // this route only reacts to 'straight'
    if( eedata.type == ROUTE_CURVED   && direction != 0 ) return ;   // this route only reacts to 'curved'

    if( eedata.type == MOMENTARY || isRoute( eedata.type ) )         // repeated packets: take the first one
    {
        uint16_t now = millis() ;
        if( dccSeen && (uint16_t)( now - lastDcc ) < DCC_LOCKOUT_MS ) return ;
        lastDcc = now ;
        dccSeen = 1 ;
    }

    if( isRoute( eedata.type ) ) { startRoute() ; return ; }
    if( eedata.type == MOMENTARY ) state  = press ? !state : direction ;   // DCC sets the state, a press toggles
    if( eedata.type == LATCHING  ) state   = direction ;

    if( eedata.type == MOMENTARY || eedata.type == LATCHING ) switchOutput() ;
}

// Custom values: the input's route slot holds 2 steps marked STEP_VALUES, one per state, each
// a curved / straight or a raw value (servo angle, aspect, PWM, sound track) like a route step.
void Input::switchOutput()
{
    uint8_t me = this - input ;
    uint8_t step[STEP_BYTES] ;
    if( routeCount[ me ] == 2 )
    {
        readStep( me, state, step ) ;
        if( step[0] & STEP_VALUES )
        {
            uint8_t id = step[0] & STEP_ID ;
            routeExtra = step[4] ;
            if( step[0] & STEP_RAW ) { if( callbackRouteValue ) callbackRouteValue( id, step[1] ) ; }
            else                     { if( callbackInput      ) callbackInput( id, step[1], 0 ) ; }
            routeExtra = 0 ;
            return ;
        }
    }
    if( callbackInput ) callbackInput( eedata.outputID, state, 0 ) ;
}

void Input::setDccAddressExt( uint16_t address, uint8_t val )
{
    if( address != eedata.myAddress ) return ;
    if( eedata.type != MOMENTARY && eedata.type != LATCHING ) return ;   // routes have no single output
    if( isFollowInput( eedata.pin ) ) return ;
    if( callbackInputExt ) callbackInputExt( eedata.outputID, val ) ;
    else if( callbackInput ) callbackInput( eedata.outputID, 0, val ) ;
}

void Input::update()
{
    // ── Normal inputs ─────────────────────────────────────────────────────────
    if( eedata.type != NOT_IN_USE && isFollowInput( eedata.pin ) ) follow() ;
    else if( eedata.type != NOT_IN_USE && eedata.pin != NA )
    {
        uint8_t first = !trigger.armed ;
        trigger.update( readPin() ) ;

        // the first sample is the starting level: an absolute input applies it once, when the output differs
        if( first && eedata.type == LATCHING && trigger.state != state ) { state = trigger.state ; switchOutput() ; }

        if( trigger.toggled() )         // trigger.state is the new level: 1 = rising, 0 = falling edge
        {
            if( isRoute( eedata.type ) && !trigger.state ) startRoute() ;           // on press only (any route kind)
            if( eedata.type == MOMENTARY && !trigger.state ) state ^= 1 ;           // toggle on press only
            if( eedata.type == LATCHING  ) state   = trigger.state ;

            if( eedata.type == LATCHING || ( eedata.type == MOMENTARY && !trigger.state ) ) switchOutput() ;
        }
    }
    triggerOutputs() ;
}

// Nano A6/A7 (pin 20/21) are analog only, external pull-up: analogRead() < 512 = pressed (LOW)
void Input::setPinMode()            // button / contact to GND. A6/A7 (20/21) are analog only, D0/D1 only as pins without a PC
{
    if( isAnalogInput( eedata.pin ) || isFollowInput( eedata.pin ) ) { if( ( eedata.pin & 7 ) < 6 ) pinMode( inputPinNumber( eedata.pin ), INPUT ) ; return ; }
    if( eedata.pin < 20 && ( eedata.pin > 1 || serialPinsAsIO() ) ) pinMode( eedata.pin, INPUT_PULLUP ) ;
}

// Analog condition as a button level: LOW = pressed. It must be the same in two samples in a row
// (2 x 50 ms) before it counts: a resistor ladder passes other values while a button moves.
uint8_t Input::readAnalog()
{
    int16_t v    = analogRead( inputPinNumber( eedata.pin ) ) ;
    int16_t t    = eedata.level << 3 ;
    uint8_t mode = ( eedata.pin >> 3 ) & 3 ;
    uint8_t held = !trigger.state ;                  // pressed now: the hysteresis keeps it pressed
    uint8_t hit ;

    if(      mode == ANALOG_BELOW ) hit = v < t + ( held ? ANALOG_HYSTERESIS : 0 ) ;
    else if( mode == ANALOG_ABOVE ) hit = v > t - ( held ? ANALOG_HYSTERESIS : 0 ) ;
    else                            hit = abs( v - t ) <= ANALOG_HYSTERESIS / 2 ;

    if( hit != analogHit ) { analogHit = hit ; return trigger.state ; }   // not stable yet: keep the old level
    return !hit ;
}

// Follow input: the voltage, through the curve and dead zone of 'level', as 0-255 for the output.
// Sent when it moved 2 or more (ADC noise), or reached 0 / 255; the first sample always.
void Input::follow()
{
    int16_t v    = analogRead( inputPinNumber( eedata.pin ) ) ;
    int16_t dead = ( eedata.level >> 2 ) << 3 ;
    int16_t span = 511 - dead ;
    int16_t from ;
    switch( eedata.level & 3 )
    {
        case FOLLOW_FULL: from = v - dead ;         span = 1023 - dead ; break ;
        case FOLLOW_UP:   from = v - 512 - dead ;   break ;
        case FOLLOW_DOWN: from = 511 - dead - v ;   break ;
        default:          from = ( v >= 512 ? v - 512 : 511 - v ) - dead ; break ;
    }
    uint8_t out = from <= 0 ? 0 : from >= span ? 255 : (uint32_t)from * 255 / span ;

    if( dccSeen && ( out == lastFollow || ( out != 0 && out != 255 && abs( out - lastFollow ) < 2 ) ) ) return ;
    lastFollow = out ;
    dccSeen    = 1 ;
    if( callbackFollow ) callbackFollow( eedata.outputID, out ) ;
}

uint8_t Input::readPin()
{
    if( isAnalogInput( eedata.pin ) ) return readAnalog() ;
    if( eedata.pin < 2 && !serialPinsAsIO() ) return HIGH ;              // D0/D1 still the UART: not pressed
    if( eedata.pin >= 20 ) return analogRead( eedata.pin ) >= 512 ? HIGH : LOW ;
    return digitalRead( eedata.pin ) ;
}

uint8_t Input::movesTurnout()
{
    uint8_t route = this - input ;
    uint8_t step[STEP_BYTES] ;

    for( uint8_t i = 0 ; i < routeCount[ route ] ; i ++ )
    {
        readStep( route, i, step ) ;
        if( callbackIsTurnout && callbackIsTurnout( step[0] & STEP_ID ) ) return 1 ;
    }
    return 0 ;
}

void Input::startRoute()
{
    if( settingOutputs )                    // already running: it always finishes; a repeating route stops
    {                                       // after this round (triggered once more: it goes on after all)
        uint8_t route = this - input, step[STEP_BYTES] ;
        if( !routeCount[ route ] ) return ;
        readStep( route, routeCount[ route ] - 1, step ) ;
        if( step[0] & STEP_REPEAT ) lastRound ^= 1 ;
        return ;
    }

    uint8_t mode = ( board.flags & BOARD_INTERLOCK ) >> 2 ;
    uint8_t mine = mode == INTERLOCK_AUTO && movesTurnout() ;

    for( uint8_t i = 0 ; i < 16 ; i ++ )
    {
        if( !input[i].settingOutputs || input[i].eedata.type == CROSSING ) continue ;   // the crossing never blocks a route
        if( mode == INTERLOCK_ON ) return ;                         // one route at a time
        if( mine && input[i].movesTurnout() ) return ;              // auto: one turnout route at a time
    }

    settingOutputs = 1 ;
    lastRound      = 0 ;
    index          = 0 ;
    outputTimer.PT = 1 ;                    // first step right away
}

void Input::crossingUpdate()
{
    static uint16_t lastBusy ;
    Input *first = 0 ;
    uint8_t busy = 0 ;
    for( uint8_t i = 0 ; i < 16 ; i ++ )
    {
        if( input[i].eedata.type != CROSSING ) continue ;
        if( !first ) first = &input[i] ;
        busy |= input[i].occupied() ;
    }
    if( !first ) { crossingState = 2 ; return ; }

    uint16_t now = millis() ;
    if( busy ) lastBusy = now ;
    uint8_t want = busy || ( crossingState == 1 && (uint16_t)( now - lastBusy ) < CROSSING_HOLD_MS ) ;
    if( want == crossingState ) return ;
    crossingState = want ;
    first->startCrossing( !want ) ;
}

void Input::startCrossing( uint8_t open )
{
    settingOutputs = 1 ;
    opening        = open ;
    lastRound      = 0 ;
    index          = 0 ;
    outputTimer.PT = 1 ;
}

void Input::triggerOutputs()
{
    if( !isRoute( eedata.type ) && eedata.type != CROSSING ) return ;

    if( outputTimer.update( settingOutputs ) )
    {
        uint8_t route = this - input ;

        if( index < routeCount[ route ] )
        {
            uint8_t step[STEP_BYTES] ;
            readStep( route, index, step ) ;

            if( eedata.type == CROSSING && ( ( step[0] & STEP_OPEN ) != 0 ) != opening )   // a step of the other action
            {
                outputTimer.PT = 1 ;
                index ++ ;
                return ;
            }

            uint8_t id = step[0] & STEP_ID ;
            routeExtra    = step[4] ;                                                                // board link: the address
            outputNoStore = eedata.type == CROSSING ;                                                // an automatic action: no EEPROM wear
            if( step[0] & STEP_RAW ) { if( callbackRouteValue ) callbackRouteValue( id, step[1] ) ; }  // aspect, angle, PWM
            else                     { callbackInput( id, step[1], 0 ) ; }                            // curved / straight
            routeExtra    = 0 ;
            outputNoStore = 0 ;

            if( board.flags & BOARD_TIMING ) outputTimer.PT = ( ( (uint16_t)( step[3] & 0x3F ) << 8 ) | step[2] ) * 100UL ;
            else                             outputTimer.PT = board.delay * 100UL ;   // wait after this step, x 0.1 s
            index ++ ;
            if( ( step[0] & STEP_REPEAT ) && !lastRound ) index = 0 ;   // a repeating route starts again
        }
        else
        {
            settingOutputs  = false ;
            index           =     0 ;
        }
    }
}
