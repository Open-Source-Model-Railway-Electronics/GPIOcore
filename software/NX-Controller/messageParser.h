#pragma once
#include <Arduino.h>

// Same frames, ACK (0x70) / NACK (0x71 <reason>) and opcodes as IOcore (software/IOcore/messageParser.h)
// where they mean the same. The opcode's low nibble is the payload length (0xF: the first payload byte
// is the length). See PROTOCOL.md.

const int OPCODE_REQ_VERSION       = 0x50 ;   // no payload -> SEND_VERSION
const int OPCODE_SEND_VERSION      = 0x50 ;   // | length: the version text, e.g. "v0.1.0"

const int OPCODE_HELLO             = 0x90 ;   // no payload -> HELLO_REPLY
const int OPCODE_HELLO_REPLY       = 0x95 ;   // <protocol> <max entries> <capacity lo> <capacity hi> <flags>

const int OPCODE_GET_BOARD         = 0xC0 ;   // no payload -> reply SET_BOARD
const int OPCODE_SET_BOARD         = 0xCF ;   // <len> <type> <flags> <delay> <name 0..16>

// ── NX routes ───────────────────────────────────────────────────────────────
const int OPCODE_GET_ROUTE_COUNT   = 0x80 ;   // no payload -> reply ROUTE_COUNT
const int OPCODE_CLEAR_ROUTES      = 0x81 ;   // <0> -> ACK when all routes are gone
const int OPCODE_ROUTE_COUNT       = 0x82 ;   // device -> host: <count lo> <count hi>
const int OPCODE_GET_ROUTE         = 0x83 ;   // <route lo> <route hi> <first entry> -> reply SET_ROUTE
const int OPCODE_SET_ROUTE         = 0x8F ;   // <len> <route lo> <route hi> <k1> <k2> <total> <first> <entry ...>

// ── Device -> host, unasked, only in a session (after HELLO) ──────────────────
const int OPCODE_ROUTE_EVENT       = 0xB3 ;   // <k1> <k2> <result 0 = set, 1 = no such route>
const int OPCODE_ERROR             = 0xE1 ;   // <error> (config.h ERROR_...): the route EEPROM or the I2C bus

const uint8_t NACK_FULL            = 4 ;      // as IOcore: no room (route number beyond the EEPROM)
const uint8_t NACK_INVALID         = 5 ;      // invalid content, or an unknown opcode
const uint8_t NACK_NO_EEPROM       = 6 ;      // the route EEPROM does not answer

const uint8_t PROTOCOL_VERSION     = 1 ;
const uint8_t HELLO_BOARD          = 0x08 ;   // GET_BOARD / SET_BOARD, as IOcore
const uint8_t HELLO_STORE_ERROR    = 0x40 ;   // the route EEPROM / I2C bus has a problem: an ERROR message follows
const uint8_t HELLO_NX_CONTROLLER  = 0x80 ;   // this is an NX controller, not an IOcore decoder

const uint8_t ROUTE_CHUNK_ENTRIES  = 8 ;      // 7 + 8 x 3 = 31 bytes: fits the 32-byte payload

void sendMyVersion() ;                        // NX-Controller.ino
void sendHelloReply() ;
