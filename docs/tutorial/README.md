# Tutorial files

One board file per lesson of the [tutorial](../Tutorial.md): the board **as it should be at the end of the lesson**. If
you are stuck, open the file with **File → Open…** in the IOcore program and compare it with your own board. Screenshots of
all of them are at the bottom of the tutorial.

| File | Lesson | Board |
|---|---|---|
| `lesson-01-coils-dcc` | 1: four coil turnouts on DCC addresses | Power-Core |
| `lesson-02-coils-ladder` | 2: the same, with buttons on a resistor ladder | Power-Core |
| `lesson-03-servo-turnouts` | 3: servo turnouts | IO-Core Basic |
| `lesson-04-frogs` | 4: frog relays | IO-Core Basic |
| `lesson-05-servo-extras` | 5: bounce, custom values, a crane | IO-Core Basic |
| `lesson-06-actions` | 6: actions | IO-Core Basic |
| `lesson-07-signal-nl` | 7: a Dutch 3-aspect signal and a turnout | Power-Core |
| `lesson-08-signal-austria` | 8: an Austrian main signal on two outputs (lamp assignment is an assumption) | Power-Core |
| `lesson-09a-joystick-pan-tilt`, `lesson-09b-servos-joystick-motor` | 9: joysticks and servos | IO-Core Basic |
| `lesson-10a-sender`, `lesson-10b-receiver` | 10: the board link | IO-Core Basic, Power-Core |

The files are made by `software/IOcore-Configurator/examples/make_examples.py`: change them there, not by hand. The tests
check that every file loads and that lessons 2, 7, 8 and 10 do what the tutorial says.
