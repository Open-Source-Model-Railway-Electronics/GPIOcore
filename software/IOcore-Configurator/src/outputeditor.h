#pragma once
#include "gpioconfig.h"

#include <QVector>
#include <QWidget>

class QCheckBox;
class QDoubleSpinBox;
class QTimer;
class QComboBox;
class QFormLayout;
class QGroupBox;
class QLabel;
class QPushButton;
class QSlider;
class QSpinBox;
class QStackedWidget;

class OutputEditor : public QWidget
{
    Q_OBJECT
public:
    explicit OutputEditor(QWidget *parent = nullptr);

    void setOutput(int index, const Gpio::OutputConfig &c);
    Gpio::OutputConfig config() const { return m_cfg; }
    int  index() const { return m_index; }
    void setName(const QString &name);      // the user's name of this output, shown in the title

    // warnings (red) and a note (blue, information only, e.g. D0/D1)
    void setWarnings(const QStringList &warnings, const QString &note = QString());
    void setConnected(bool connected);
    void setLiveAvailable(bool available);   // board supports SERVO_LIVE
    void refreshPinCombos();                  // board profile changed (DCCnext, D0/D1)
    void refreshPinMarks();                   // pins used elsewhere in red
    // Input names (the user's name or "In 3") and types, for the detectors of a block signal / semaphore arm
    void setInputs(const QStringList &names, const QVector<quint8> &types);
    // Output names and types, for the H-bridge partner of a PWM output
    void setOutputs(const QStringList &names, const QVector<quint8> &types);

    enum Frog { FrogNone, FrogElectro, FrogUni };

signals:
    void changed(int index, const Gpio::OutputConfig &c);
    void liveServo(int index, int angle);

private:
    void buildUi();
    void refresh();            // config -> widgets
    void collect();            // widgets -> config, emits changed
    void updateVisibility();
    void updateTimeLabels();
    void fillBlockCombos();
    void fillPairCombo();
    void applyLevel();         // user level: the types offered
    static Frog frogOf(const Gpio::OutputConfig &c);

    int                m_index = 0;
    Gpio::OutputConfig m_cfg;
    bool               m_loading = false;
    bool               m_connected = false;
    bool               m_liveAvailable = false;
    Frog               m_frog = FrogNone;

    QLabel         *m_title = nullptr;
    QLabel         *m_help = nullptr;
    QWidget        *m_effectRow = nullptr;     // light effect: which effect
    QComboBox      *m_effect = nullptr;
    QLabel         *m_warn = nullptr;
    QLabel         *m_note = nullptr;
    QComboBox      *m_type = nullptr;

    QGroupBox      *m_pinBox = nullptr;
    QFormLayout    *m_pinForm = nullptr;
    QComboBox      *m_pins[4] {};

    QGroupBox      *m_relayBox = nullptr;
    QFormLayout    *m_relayForm = nullptr;
    QComboBox      *m_frogMode = nullptr;
    QComboBox      *m_relays[3] {};          // electrofrog A, electrofrog B, unifrog
    QLabel         *m_frogNote = nullptr;
    QCheckBox      *m_invertFrog = nullptr;  // relay pins driven inverted (relay modules that switch on LOW)

    QGroupBox      *m_paramBox = nullptr;
    QStackedWidget *m_params = nullptr;
    QSpinBox       *m_switchTime = nullptr;
    QLabel         *m_switchTimeMs = nullptr;
    QSpinBox       *m_swingPulse = nullptr;
    QSpinBox       *m_swingPause = nullptr;
    QLabel         *m_swingMs = nullptr;
    QSpinBox       *m_servoMin = nullptr;
    QSlider        *m_servoMinSlider = nullptr;
    QSpinBox       *m_servoMax = nullptr;
    QSlider        *m_servoMaxSlider = nullptr;
    QSpinBox       *m_servoSpeed = nullptr;
    QLabel         *m_servoTime = nullptr;
    QCheckBox      *m_follow = nullptr;      // servo: semaphore arm, follows a detector (data[3] bit7)
    QWidget        *m_followBox = nullptr;
    QComboBox      *m_followInput = nullptr; // data[3] & 0x0F
    QCheckBox      *m_followSwap = nullptr;  // data[3] bit6: occupied = straight
    QCheckBox      *m_bounce[2] {};          // data[3] bit4 / bit5: bounces back at position 0 / 1 (Expert)
    QWidget        *m_bounceBox = nullptr;
    QCheckBox      *m_live = nullptr;
    QTimer         *m_liveTimer = nullptr;   // live servo: at most 4 updates per second
    int             m_livePending = -1;      // newest angle not sent yet
    QSpinBox       *m_pwm = nullptr;
    QSlider        *m_pwmSlider = nullptr;
    QSpinBox       *m_fade = nullptr;        // PWM: data[1] = fade time in s for a full 0-255 change
    QLabel         *m_fadeNote = nullptr;
    QComboBox      *m_pair = nullptr;        // PWM: H-bridge partner output (data[2]), -1 = none
    QStringList     m_outputNames;
    QVector<quint8> m_outputTypes;
    QDoubleSpinBox *m_blinkHz = nullptr;     // signal: blink frequency (data[1] = Hz x 10)
    QComboBox      *m_blockOwn = nullptr;    // block signal: input of its own block detector
    QComboBox      *m_blockNext = nullptr;   // input of the next block detector, or none
    QSpinBox       *m_blockAspect[3] {};     // aspect: unsafe (own block occupied), caution (next block occupied), safe
    QLabel         *m_blockText[3] {};       // what that aspect shows
    QWidget        *m_blockRow[3] {};
    QStringList     m_inputNames;
    QVector<quint8> m_inputTypes;
    QWidget        *m_soundInfo = nullptr;   // sound effect: wiring and SD card help
    QSpinBox       *m_linkAddress = nullptr; // board link: its own address (data[0])
    QLabel         *m_linkNote = nullptr;
};
