#include "buttonMatrix.h"
#include "config.h"

const uint8_t DEBOUNCE_SCANS = 3 ;     // a row must read the same 3 scans in a row
const uint8_t QUEUE_SIZE     = 4 ;

static uint8_t row ;                   // the row that is driven LOW now
static uint8_t raw[ MATRIX_ROWS ] ;    // last reading, bit c = column c pressed
static uint8_t same[ MATRIX_ROWS ] ;   // how many scans raw[] stayed the same
static uint8_t stable[ MATRIX_ROWS ] ; // debounced state
static uint8_t queue[ QUEUE_SIZE ], head, count ;

static uint8_t readColumns()           // bit c set = column c is LOW = a button in the active row is pressed
{
    uint8_t bits = 0 ;
    for( uint8_t c = 0 ; c < MATRIX_COLS ; c ++ )
    {
        uint8_t pin = COL_PINS[c] ;
        uint8_t low = ( pin == A6 || pin == A7 ) ? analogRead( pin ) < 512 : digitalRead( pin ) == LOW ;
        if( low ) bits |= 1 << c ;
    }
    return bits ;
}

static void push( uint8_t button )
{
    if( count == QUEUE_SIZE ) return ;  // full: the press is lost (nobody presses 5 buttons in 24 ms)
    queue[ ( head + count ) % QUEUE_SIZE ] = button ;
    count ++ ;
}

void matrixBegin()
{
    for( uint8_t r = 0 ; r < MATRIX_ROWS ; r ++ ) pinMode( ROW_PINS[r], INPUT ) ;          // released: high impedance
    for( uint8_t c = 0 ; c < MATRIX_COLS ; c ++ )
    {
        if( COL_PINS[c] != A6 && COL_PINS[c] != A7 ) pinMode( COL_PINS[c], INPUT_PULLUP ) ;  // A6/A7: external pull-up
    }
    row = 0 ;
    pinMode( ROW_PINS[row], OUTPUT ) ;
    digitalWrite( ROW_PINS[row], LOW ) ;
}

void matrixUpdate()
{
    uint8_t bits = readColumns() ;

    if( bits == raw[row] ) { if( same[row] < DEBOUNCE_SCANS ) same[row] ++ ; }
    else                   { raw[row] = bits ; same[row] = 1 ; }

    if( same[row] >= DEBOUNCE_SCANS && stable[row] != raw[row] )
    {
        uint8_t pressed = raw[row] & ~stable[row] ;            // new presses only; releases just update the state
        for( uint8_t c = 0 ; c < MATRIX_COLS ; c ++ )
        {
            if( pressed & ( 1 << c ) ) push( row * MATRIX_COLS + c + 1 ) ;
        }
        stable[row] = raw[row] ;
    }

    pinMode( ROW_PINS[row], INPUT ) ;                          // release this row, drive the next one
    if( ++ row == MATRIX_ROWS ) row = 0 ;
    pinMode( ROW_PINS[row], OUTPUT ) ;
    digitalWrite( ROW_PINS[row], LOW ) ;
}

uint8_t matrixGetPress()
{
    if( count == 0 ) return 0 ;
    uint8_t button = queue[head] ;
    head = ( head + 1 ) % QUEUE_SIZE ;
    count -- ;
    return button ;
}

uint8_t matrixHeld( uint8_t button )
{
    if( button < 1 || button > MAX_BUTTONS ) return 0 ;
    button -- ;
    return ( stable[ button / MATRIX_COLS ] >> ( button % MATRIX_COLS ) ) & 1 ;
}

void matrixFlush() { count = 0 ; }
