#pragma once
#include <Arduino.h>

// The NX flow: getFirstButton -> getSecondButton -> findIndex -> settingRoutes -> getFirstButton.
// Call nxStateMachine() from loop() as often as possible; it never blocks.
uint8_t nxStateMachine() ;
