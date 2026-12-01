# Whisper Building

**ARTD6232 Creative Technologies 1 · Project 2 + 3 (final project) · Jiaming Xu**

*Work in progress. The 3D-printed model and projection setup are being made in December 2026; this repository is updated step by step.*

A small 3D-printed apartment building and a mailbox. You whisper a secret into the mailbox slot. The secret is never recorded or played back: only how loudly you said it is kept. A servo raises the mailbox flag, and one window of the building lights up in the colour of your voice. Quiet words glow blue, louder ones warm towards yellow, orange and pink. If someone shouts, the whole building goes dark and the flag shakes "no".

The story behind it is King Midas and the reeds: a barber who cannot keep a secret whispers it into a hole in the ground, and the reeds that grow there repeat it to everyone. Whisper Building turns that around. The building keeps the secret and only shows that something was said.

![Render of the building at night](docs/images/night.png)

## How it works

```
voice ──► XIAO nRF52840 Sense (PDM microphone)
             │  computes a loudness level every ~16 ms
             ├─► SG90 servo on D0 ── mailbox flag up / shakes "no" / down
             ├─► on-board LEDs ──── blue = voice, red = shout
             └─► USB serial "level:123,talk:100,shout:700"
                        │
                        ▼
              TouchDesigner (Serial DAT ► Execute DAT ► Script TOP)
                        │  24 light cells: 16 windows, 2 shop windows,
                        │  door, sign, frame, band, side, roof
                        ▼
              projector ──► white 3D-printed building (projection mapping)
```

The model is printed in white and sprayed matte white, so all colour comes from the projector. Each window is a slightly recessed face, which gives the light depth.

## Behaviour (current settings)

| Setting in `wb_settings` | Value | Meaning |
|---|---|---|
| `talk` | 100 | Level above which the microphone counts a voice |
| `shout` | 700 | Level above which it counts a shout (building goes dark for about 2.5 s) |
| `gap_seconds` | 0.3 | A pause this long ends a sentence; the next sentence lights a new window |
| `bright_seconds` | 1.5 | Speaking time for a window to reach full brightness |
| `warm_at` | 0.25 | How quickly louder voices move from blue towards warm colours |
| `half_life_seconds` | 60 | Old windows halve in brightness every minute and never fully disappear |

A window's colour is set by the loudest moment of its sentence (blue, cyan, green, yellow, orange, pink, with a small random shift so the facade stays varied).

## Repository contents

| Folder | Contents |
|---|---|
| `arduino/tests/` | First tests: LED blink, microphone level, servo sweep |
| `arduino/whisper_building_v1`–`v4` | Mailbox firmware, one folder per version (see [PROCESS.md](PROCESS.md)) |
| `touchdesigner/whisper_building.toe` | The TouchDesigner project |
| `touchdesigner/scripts/` | The Python inside the network, as plain files for reading |
| `touchdesigner/build_network.py` | Rebuilds the network from those scripts |
| `model/` | Building geometry (`whisper_building.obj`), light-cell list, Blender script |
| `print/` | STL files: building lower/upper, roof, mailbox plates A–G |
| `docs/images/` | Renders and mailbox drawings |

## Run it

**Hardware:** Seeed XIAO nRF52840 Sense, SG90 servo (orange → D0, red → 5V, brown → GND), optional 100 µF capacitor across 5V/GND.

1. Arduino IDE: add the board URL `https://files.seeedstudio.com/arduino/package_seeeduino_boards_index.json`, install **Seeed nRF52 mbed-enabled Boards** and the **Servo** library.
2. Board **XIAO nRF52840 Sense**, choose the XIAO's COM port, upload `arduino/whisper_building_v4`.
3. Close the Arduino Serial Plotter (only one program can read the port).
4. Open `touchdesigner/whisper_building.toe`. If the XIAO is not on COM4, change the port in the `serial_xiao` node.
5. Speak near the XIAO and watch the `wb_preview` window.

## Mailbox (print files)

Plates A–G in `print/4_mailbox_plates_1.stl` and `5_mailbox_plates_2.stl`:
A front with a 40 × 8 mm whisper slot · B back with a 14 × 10 mm USB cable hole · C left · D right with a 23.2 × 12.6 mm opening for the SG90 · E base · F lid · G flag (glued to the servo horn).

## Still to do

- [ ] Print the building and mailbox, spray matte white, assemble
- [ ] Projection mapping in TouchDesigner (Corner Pin / kantanMapper) onto the real model
- [ ] Replace the SG90 that sometimes sticks when returning
- [ ] Documentation video and photos

## Credits and AI use

Concept, story, material choices, testing and all decisions about how the piece should behave are my own. I used Claude (Anthropic) to help generate the building geometry, write and debug the Arduino and TouchDesigner code, and edit the English text. The XIAO microphone code follows Seeed Studio's PDM examples.
