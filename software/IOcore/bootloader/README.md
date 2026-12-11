# Bootloader for boards you build yourself

A bare ATmega328P (or a board without a bootloader) cannot take firmware over its serial / USB port.
Burn the **Arduino Nano bootloader** on it once through the ICSP pins; after that it behaves like a Nano:
update the firmware with the IOcore program (*Board > Flash firmware…*, "Arduino Uno / Nano (new bootloader)").

## What you need

- A programmer: an Arduino with the **ArduinoISP** sketch (Arduino IDE: *File > Examples > ArduinoISP*), or a
  **USBasp**.
- Six wires to the ICSP header of your board: MISO, MOSI, SCK, RESET, 5 V, GND. With ArduinoISP on an Uno or
  Nano: D12 = MISO, D11 = MOSI, D13 = SCK, D10 = RESET of the target; a 10 µF capacitor between RESET and GND
  of the *programmer* stops it from resetting itself.
- A 16 MHz crystal on your board (the fuses select it).

## Burning

In this folder (in the installed program: `C:\Program Files\IOcore\bootloader`):

```
burn-bootloader.bat COM5          ArduinoISP on COM5
burn-bootloader.bat usbasp        USBasp
burn-bootloader.bat COM5 all      bootloader and the IOcore firmware in one go
```

The chip is erased first (the settings in EEPROM too). The fuses are the Arduino IDE's for a Nano:
lfuse `0xFF`, hfuse `0xDA`, efuse `0xFD`, lock `0x0F` afterwards.

## Files

| File | What |
|---|---|
| `optiboot_atmega328.hex` | the bootloader of the Arduino Nano (ATmega328, "new bootloader", 115200 baud) |
| `IOcore_with_bootloader.hex` | the IOcore firmware with that bootloader (made by `src/build.py`) |
| `burn-bootloader.bat` | burns one of them with the avrdude in `..\tools\avrdude` |

## Licence of the bootloader

`optiboot_atmega328.hex` is **Optiboot** by Peter Knight, Bill Westfield and others, as shipped in the Arduino AVR
core (`bootloaders/optiboot`). It is not in this repository: `src/build.py` copies it from the installed core into
`installer-files/bootloader/`. It is free software under the **GNU GPL version 2**; the source is at
<https://github.com/arduino/ArduinoCore-avr/tree/master/bootloaders/optiboot> and <https://github.com/Optiboot/optiboot>.
