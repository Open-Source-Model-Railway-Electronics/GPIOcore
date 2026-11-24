#pragma once
#include <Arduino.h>

// 8 x 8 button matrix with a diode per button (no ghosting, any number of buttons at once).
// matrixUpdate() handles ONE row per call: it reads the columns of the row that was driven LOW at the
// previous call (so the lines had a full call to settle), releases it and drives the next row.
// Call it every millisecond: all 64 buttons every 8 ms, debounced over 3 scans (about 24 ms).

void    matrixBegin() ;
void    matrixUpdate() ;               // one row
uint8_t matrixGetPress() ;             // the next new press: button 1-64, or 0 when there is none
uint8_t matrixHeld( uint8_t button ) ; // 1 while the button is held down (debounced)
void    matrixFlush() ;                // forget the presses that are waiting
