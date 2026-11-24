# NX-editor ↔ board protocol

De editor praat met de firmware in `software/NX-Controller`. Het protocol staat daar:
[`../NX-Controller/PROTOCOL.md`](../NX-Controller/PROTOCOL.md). Het zijn dezelfde frames als bij IOcore
(`HELLO` 0x90, ACK 0x70, NACK 0x71 …), met eigen berichten voor de routes.

De pc-kant staat in `js/protocol.js` (frames en routes) en `js/serial.js` (`BoardClient`, en `MockLink`:
een nagebootst board dat dezelfde regels volgt als de firmware).

**Let op de wisselstand:** in de editor is 0 = rechtdoor en 1 = afbuigend. Over de lijn gaat de
DCC-richting (1 = rechtdoor, 0 = afbuigend); `js/protocol.js` rekent dat om.
