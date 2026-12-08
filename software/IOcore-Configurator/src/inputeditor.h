#pragma once
#include "connections.h"
#include "gpioconfig.h"

#include <QVector>
#include <QWidget>

class QCheckBox;
class QComboBox;
class QDoubleSpinBox;
class QFormLayout;
class QGridLayout;
class QGroupBox;
class QLabel;
class QPushButton;
class QRadioButton;
class QSpinBox;
class QToolButton;

class InputEditor : public QWidget
{
    Q_OBJECT
public:
    explicit InputEditor(QWidget *parent = nullptr);

    void setInput(int index, const Gpio::InputConfig &c);
    Gpio::InputConfig config() const { return m_cfg; }
    int  index() const { return m_index; }
    void setName(const QString &name);      // the user's name of this input, shown in the title

    // Output names (the user's name or "Out 3") and types, for pickers and step values
    void setOutputs(const QStringList &names, const QVector<Gpio::OutputConfig> &outputs);
    void setOutputNames(const QStringList &names) { setOutputs(names, m_outputs); }
    void setRouteLimits(const Gpio::RouteLimits &limits, int stepsUsedElsewhere);
    void setTimingEnabled(bool on);         // board setting: own wait time per step
    // Board option "learn the address": routes have no DCC address; 'follows' = not the first learned input,
    // its address is the first one plus its place, so it cannot be typed
    void setLearning(bool on, bool follows);
    // warnings (red) and a note (blue, information only, e.g. D0/D1)
    void setWarnings(const QStringList &warnings, const QString &note = QString());
    void refreshPinCombos();
    void refreshPinMarks();                   // pins used elsewhere in red
    // Analog inputs: the live reading of a channel (GET_ANALOG), and whether there is one at all.
    void setAnalogReading(int channel, int value);
    void setLiveReadingAvailable(bool available);
    int  analogReading() const { return m_nowValue; }   // -1 = none yet

signals:
    void changed(int index, const Gpio::InputConfig &c);

private:
    struct StepRow
    {
        QLabel         *number = nullptr;
        QComboBox      *output = nullptr;
        QComboBox      *mode   = nullptr;     // curved / straight [/ angle]
        QSpinBox       *value  = nullptr;     // aspect, PWM or servo angle
        QSpinBox       *addr   = nullptr;     // board link: the target address
        QToolButton    *pick   = nullptr;     // aspect: choose lamp by lamp
        QDoubleSpinBox *wait   = nullptr;
        QToolButton    *up = nullptr, *down = nullptr, *remove = nullptr;
    };

    void buildUi();
    // The value editor of a route step or a custom value: curved / straight [/ angle], or a raw value
    void showStepValue(QComboBox *mode, QSpinBox *value, QToolButton *pick, QSpinBox *addr,
                       const Gpio::RouteStep &s, Gpio::StepKind kind);
    static void readStepValue(const QComboBox *mode, const QSpinBox *value, const QSpinBox *addr,
                              Gpio::StepKind kind, Gpio::RouteStep &s);
    void refresh();
    void collect();
    void applyLevel();                       // user level: the functions offered
    void rebuildSteps();
    void updateSteps();
    QString stepSignature() const;
    void fillOutputCombo(QComboBox *combo);
    void addOutputItems(QComboBox *combo);   // "Out n · type"; block signals disabled (not a target)
    quint8 outputType(int output) const { return outputCfg(output).type; }
    Gpio::OutputConfig outputCfg(int output) const { return m_outputs.value(output, Gpio::OutputConfig()); }
    Gpio::StepKind outputKind(int output) const { return Gpio::stepKind(outputCfg(output)); }

    int               m_index = 0;
    Gpio::InputConfig m_cfg;
    bool              m_loading = false;
    QStringList       m_outputNames;
    QVector<Gpio::OutputConfig> m_outputs;
    Gpio::RouteLimits m_limits;
    bool              m_timing = true;
    int               m_stepsElsewhere = 0;
    QString           m_signature;

    QLabel       *m_title = nullptr;
    QLabel       *m_help  = nullptr;
    QLabel       *m_warn  = nullptr;
    QLabel       *m_note  = nullptr;
    QComboBox    *m_function = nullptr;
    QGroupBox    *m_modeBox  = nullptr;
    QRadioButton *m_optA     = nullptr;   // toggle
    QRadioButton *m_optB     = nullptr;   // absolute
    QToolButton  *m_infoDirect = nullptr;
    QGroupBox    *m_srcBox  = nullptr;
    QCheckBox    *m_useAddr = nullptr;
    QSpinBox     *m_addr    = nullptr;
    bool          m_learnOn      = false;
    bool          m_learnFollows = false;
    QComboBox    *m_pin     = nullptr;
    QWidget      *m_pinRow  = nullptr;
    QComboBox    *m_readAs  = nullptr;    // digital, or analog below / above / at a value
    QWidget      *m_readAsRow = nullptr;
    QComboBox    *m_channel = nullptr;    // analog pin A0-A6
    QWidget      *m_channelRow = nullptr;
    QSpinBox     *m_threshold = nullptr;
    QWidget      *m_thresholdRow = nullptr;
    QLabel       *m_range   = nullptr;    // what the threshold means: pressed / released at ...
    QComboBox    *m_curve   = nullptr;    // follow: which part of 0-1023 drives the output
    QSpinBox     *m_dead    = nullptr;    // follow: dead zone in counts
    QLabel       *m_followInfo = nullptr; // follow: what it does / which outputs can follow
    QWidget      *m_followRow  = nullptr;
    QLabel       *m_now     = nullptr;    // live reading
    QPushButton  *m_useValue = nullptr;
    QWidget      *m_nowRow  = nullptr;
    int           m_nowValue = -1;
    bool          m_liveReading = false;
    void          updateAnalog();
    QGroupBox    *m_targetBox = nullptr;
    QComboBox    *m_output = nullptr;
    QCheckBox    *m_custom = nullptr;      // custom values of a toggle / absolute input
    QWidget      *m_customRow = nullptr;
    QWidget      *m_valueRow[2] {};        // off / curved, on / straight
    QComboBox    *m_valueMode[2] {};
    QSpinBox     *m_value[2] {};
    QToolButton  *m_valuePick[2] {};
    QSpinBox     *m_valueAddr[2] {};
    QGroupBox    *m_routeBox = nullptr;
    QComboBox    *m_routeTrigger = nullptr;   // any / straight only / curved only
    QWidget      *m_routeTriggerRow = nullptr;
    QLabel       *m_routeTriggerLabel = nullptr;
    QLabel       *m_routeCount = nullptr;
    QCheckBox    *m_repeat = nullptr;     // the route starts again after its last step
    QGridLayout  *m_stepGrid = nullptr;
    QLabel       *m_addrHead = nullptr, *m_waitHead = nullptr;   // column heads shown only when a column is
    QPushButton  *m_addStep = nullptr;
    QVector<StepRow> m_rows;
};
