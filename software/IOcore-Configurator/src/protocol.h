#pragma once
// IOcore serial protocol (host side).
//
// Frame:  <command> <payload ...> <checksum>
//   command  : high nibble = message group, low nibble = payload length
//              (0x0F = extended: payload[0] holds the length, incl. itself)
//   checksum : XOR of command and all payload bytes
//
// Exceptions, mirrored from src/Transceiver.cpp in the firmware:
//   ACK  = 0x70           single byte, no checksum
//   NACK = 0x71 <reason>  two bytes,   no checksum
//   A host->device frame with length 0 (e.g. REQ_VERSION) is dispatched by
//   the firmware immediately, so it must be sent WITHOUT a checksum byte.

#include <QByteArray>
#include <QString>
#include <QVector>

namespace Proto {

constexpr quint8 SET_INPUT_DATA         = 0x1E;  // 14 bytes
constexpr quint8 GET_INPUT_DATA         = 0x11;  //  1 byte  (index)
constexpr quint8 SET_OUTPUT_DATA        = 0x2E;  // 14 bytes
constexpr quint8 GET_OUTPUT_DATA        = 0x21;  //  1 byte  (index)
constexpr quint8 SET_INPUT_STATE        = 0x32;
constexpr quint8 GET_INPUT_STATE        = 0x31;
constexpr quint8 SET_OUTPUT_STATE       = 0x42;
constexpr quint8 DCC_EXT                = 0x33;  // v2: <addr H> <addr L> <value>, as if a DCC extended packet arrived
constexpr quint8 GET_OUTPUT_STATE       = 0x41;  // v2: <output> -> OUTPUT_EVENT
// v2, device -> host, unsolicited after HELLO: <output> <state 0/1, 2 = raw> <value> <ms lo> <ms hi>
constexpr quint8 OUTPUT_EVENT           = 0x45;
constexpr quint8 REQ_VERSION            = 0x50;  //  0 bytes
constexpr quint8 VERSION_GROUP          = 0x5;   // reply: 0x5n, n = string length
constexpr quint8 ACK                    = 0x70;
constexpr quint8 NACK                   = 0x71;

// ── Protocol v2 (see PROTOCOL.md) ──────────────────────────────────────────
// HELLO: host -> device, 0 bytes, sent right after the serial port is opened.
// Starts a configuration session (the decoder keeps D0/D1 as serial).
// Reply 0x95: <protocol> <max steps per route> <step pool lo> <step pool hi> <flags>
constexpr quint8 HELLO                  = 0x90;
constexpr quint8 HELLO_GROUP            = 0x9;
constexpr quint8 HELLO_FLAG_SERIAL_PINS = 0x01;  // D0/D1 usable as I/O outside a config session
constexpr quint8 HELLO_FLAG_SERVO_LIVE  = 0x02;  // SERVO_LIVE supported
// 0x04 is reserved (was: external EEPROM for the recorder)
constexpr quint8 HELLO_FLAG_BOARD       = 0x08;  // GET_BOARD / SET_BOARD supported
constexpr quint8 HELLO_FLAG_ANALOG_SOUND = 0x10; // analog inputs (GET_ANALOG) and the sound effect output
constexpr quint8 HELLO_FLAG_BLUETOOTH   = 0x20;  // BT_SETUP, and the announce (a short press on the config button)
// The announce: the HELLO reply sent unasked, when the config button is pressed briefly. The board has
// opened its serial port again for 5 s (GUI mode) and waits for HELLO.

// Board settings and name (PROTOCOL.md section 10)
// GET_BOARD (0 bytes) -> reply SET_BOARD <len> <type> <flags> <delay> <name 0..16>
constexpr quint8 GET_BOARD              = 0xC0;
constexpr quint8 SET_BOARD              = 0xCF;

// Live reading of an analog pin, for setting up analog inputs:
// GET_ANALOG <channel 0-7> -> reply ANALOG_VALUE <channel> <value H> <value L> (analogRead, 0-1023)
// Power-Core over-current, device -> host, unsolicited after HELLO:
// CURRENT_EVENT <state 0 on again, 1 off (on again after 5 s), 2 off until a reset> <A6 H> <A6 L>
constexpr quint8 CURRENT_EVENT          = 0xB3;
constexpr double CurrentAmpsPerCount    = 5.0 / 1024 / 0.1;   // analogRead against 5 V over a 0.1 ohm shunt

constexpr quint8 GET_ANALOG             = 0xD1;
constexpr quint8 ANALOG_VALUE           = 0xD3;

// Bluetooth: BT_SETUP (0 bytes) makes the board set up an HC-05 in AT mode on D0/D1 (blocks ~2 s, noise
// at other baud rates meanwhile), then BT_RESULT <status> <baud / 2400> <name ok>
// status: 0 = done (115200 baud, name IOcore-<board name>), 1 = no HC-05 answered, 2 = AT+UART refused
constexpr quint8 BT_SETUP               = 0xE0;
constexpr quint8 BT_RESULT              = 0xE3;

// Routes: up to 16 steps of 5 bytes, transferred in chunks of up to 5 steps.
// GET_ROUTE <route> <first step>            -> reply SET_ROUTE
// SET_ROUTE <len> <route> <total> <first> <n x 5 step bytes>   (extended length)
constexpr quint8 GET_ROUTE              = 0x82;
constexpr quint8 SET_ROUTE              = 0x8F;
constexpr int    RouteChunkSteps        = 5;     // 4 header + 5 * 5 = 29 <= MaxLen

// SERVO_LIVE <output> <angle>: move a servo now, nothing is stored.
constexpr quint8 SERVO_LIVE             = 0xA2;

constexpr int    MaxLen                 = 32;

constexpr quint8 NACK_INVALID_CHECKSUM  = 1;
constexpr quint8 NACK_INVALID_LENGTH    = 2;
constexpr quint8 NACK_TIMEOUT           = 3;
constexpr quint8 NACK_FULL              = 4;     // v2: route / step pool full
constexpr quint8 NACK_INVALID_PIN       = 5;     // v2: pin 2 (DCC) or a pin that does not exist

struct Frame
{
    quint8     command = 0;
    QByteArray payload;

    bool   isAck()   const { return command == ACK;  }
    bool   isNack()  const { return command == NACK; }
    quint8 group()   const { return command >> 4;    }
    quint8 byte(int i) const { return i < payload.size() ? quint8(payload.at(i)) : 0; }
};

// Payload length encoded in a command byte (0x0F means extended).
inline int nibbleLength(quint8 command) { return command & 0x0F; }

// Build the bytes for one host->device frame. The payload is padded or
// truncated to the length the command byte announces.
QByteArray encode(quint8 command, const QByteArray &payload = QByteArray());

QString toHex(const QByteArray &bytes);
QString nackReason(quint8 reason);
QString commandName(quint8 command);

// Incremental parser for device->host bytes.
class FrameParser
{
public:
    struct Result
    {
        QVector<Frame>   frames;
        QVector<QString> errors;
    };

    void feed(const QByteArray &bytes, Result &out);
    void reset();
    bool idle() const { return m_state == Idle; }

private:
    enum State { Idle, NackReason, ExtLength, Payload, Checksum };

    State      m_state    = Idle;
    quint8     m_command  = 0;
    int        m_length   = 0;
    quint8     m_checksum = 0;
    QByteArray m_payload;
};

} // namespace Proto
