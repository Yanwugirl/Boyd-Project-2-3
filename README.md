# Whisper Building

**ARTD6232 Creative Technologies 1 · Projects 2 + 3 (final project) · Jiaming Xu · Winchester School of Art, University of Southampton · December 2026**

A small interactive installation about being heard. A white 3D-printed apartment building stands in a dark box next to a small red mailbox. When you speak into the mailbox, a projector lights one window of the building for each sentence. Quiet voices glow cool blue, louder ones warm towards orange and pink. The windows fade slowly but never fully go out. If you shout, the whole building goes dark for a moment and the mailbox flag shakes "no". If you knock twice on the mailbox, the door and the sign above it glow like an invitation. When windows are lit, the mailbox also whispers back, using recordings of my own voice: more lit windows bring more whispers, but never a louder building.

Only loudness is measured. No words are recorded, stored or sent anywhere.

- **Demo video (46 s):** [docs/video/Whisper_Building_demo.mp4](docs/video/Whisper_Building_demo.mp4) · [video note](docs/video/Whisper_Building_video_note.txt)
- **Pictorial:** [docs/pictorial/Pictorial_Whisper_Building.pdf](docs/pictorial/Pictorial_Whisper_Building.pdf)
- **Final presentation:** [PDF](docs/presentation/Whisper_Building_Presentation_Jiaming_Xu.pdf) · [PowerPoint with speaker notes](docs/presentation/Whisper_Building_Presentation_Jiaming_Xu.pptx)
- **Process log:** [PROCESS.md](PROCESS.md) · **earlier versions:** [previous_versions/](previous_versions/README.md)

![Render of the building at night](docs/images/night.png)

## What I did

- Developed the idea from my own sentence about being heard and remembered (see the pictorial), and chose a small model you lean towards rather than a screen.
- Built and tested the electronics from scratch: microphone level, knock detection and the servo flag on a Seeed XIAO nRF52840 Sense, through seven firmware versions tuned in a noisy classroom.
- Designed the behaviour rules in TouchDesigner: one sentence, one window; colour from the loudest moment; slow fading that never reaches black; darkness for a shout; the door invitation for a knock.
- 3D-printed the building (in two halves, because it was too tall for the printer) and the mailbox, and assembled the dark box.
- Projection-mapped the drawing onto the real model with an Optoma projector: split the drawing into an upper and lower half because of the print seam, and added a keyboard calibration tool to nudge each part. The water tank and cylinder on the roof could not be lit cleanly, so they stay white.
- After the class presentation, added Boyd's suggestion: the mailbox whispers back. I recorded eight phrases in my own voice and processed them into sixteen higher-pitched whispers.

## How it works

```
voice / knock ──► XIAO nRF52840 Sense inside the mailbox
                    │  PDM microphone → loudness level every ~16 ms
                    │  LSM6DS3 IMU → two quick taps = a knock
                    ├─► servo on D0: flag up / shakes "no" / waves "come in" / down
                    ├─► on-board LEDs: blue = voice, red = shout, green = knock
                    └─► USB serial (COM4): "level:180,talk:160,shout:600,knocks:3"
                               │
                               ▼
                 TouchDesigner  /project1
                    serial_xiao (Serial DAT) ─► wb_logic (Execute DAT)
                    → 24 light cells: 16 windows, 2 shop windows, door, sign, frame, band, side, roof
                    → wb_preview (Script TOP) ─► wb_canvas (Transform) ─► level1 (brightness)
                      ─► wb_window (Window COMP, fullscreen on the projector)
                    wb_whisper (Execute DAT): counts lit windows → plays wb_wv0–5
                      (Audio File In) ─► wb_wmix ─► wb_wout (speakers)
                               │
                               ▼
                 projector ──► white 3D-printed building (projection mapping)
```

## Behaviour (final settings)

| Where | Setting | Value | Meaning |
|---|---|---|---|
| firmware v7 | `TALK` | 160 | Level above which a voice counts (classroom noise stays below) |
| firmware v7 | `SHOUT` | 600 | Level above which it counts as a shout: building dark for about 2.5 s |
| firmware v7 | `TAP_G` | 0.35 g | Jump in acceleration that counts as one tap; two taps within 0.7 s = a knock |
| firmware v7 | `MAX_MOVES` / `REST_MS` | 8 moves per 20 s / 15 s rest | Servo safety: the flag rests if it moves too often |
| `wb_settings` | `gap_seconds` | 0.3 | A pause this long ends a sentence; the next sentence lights a new window |
| `wb_settings` | `half_life_seconds` | 60 | Lit windows halve in brightness every minute and never fully disappear |
| `wb_settings` | `invite_seconds` | 20 | After a knock, the door and sign glow for this long |
| `wb_whisper` | voices | 0 lit → none; 1–2 → 1 voice every 6–12 s; 3–5 → 2 voices; 6–8 → 3; 9–12 → 4; 13+ → 6 voices close together | Each voice is played at 0.9 / √(number of voices), so the total never gets louder |

## Run it

**Hardware:** Seeed XIAO nRF52840 Sense; micro servo (signal → D0, red → 5V, black/brown → GND); optional 100 µF capacitor across 5V/GND; a projector set to extend the desktop (or duplicate if extended mode is not available); speakers or the laptop's speakers.

1. **Firmware.** In the Arduino IDE add the board URL `https://files.seeedstudio.com/arduino/package_seeeduino_boards_index.json`, install **Seeed nRF52 mbed-enabled Boards**, then the **Servo** and **Seeed Arduino LSM6DS3** libraries. Choose **XIAO nRF52840 Sense** and its COM port, and upload `arduino/whisper_building_v7/whisper_building_v7.ino`. Close the Serial Monitor/Plotter afterwards (only one program can read the port).
2. **TouchDesigner.** Open `touchdesigner/whisper_building.toe` (made with TouchDesigner 2025.33230). If the XIAO is not on COM4, change the port in `serial_xiao`. Make sure the timeline is playing.
3. **Whisper sounds.** The project expects the sounds in `D:/Users/Downloads/whisper_sounds`. Either copy the `whisper/sounds` folder there, or edit `FOLDER` in `whisper/whisper_setup.py` and run it once in the Textport: `exec(open('<path>/whisper/whisper_setup.py').read())`. It rebuilds the six voice players and the `wb_whisper` controller.
4. **Projection.** Pulse **Open** on `wb_window` to show the output full screen on the projector (monitor 1). Line it up with the model: click the preview and use the arrow keys, `[ ]` and `- =` to move and scale the whole drawing, `8 2 9 3` for the ground floor, `4 5 6 7` to choose one box (frame, roof, tank, cylinder) and `1` to go back; `0` resets. Adjust brightness on `level1`.
5. Speak into the mailbox, knock twice, or shout.

## Dependencies

| Part | Dependency |
|---|---|
| Firmware | Arduino IDE 2, Seeed nRF52 mbed-enabled Boards package, `Servo`, `Seeed Arduino LSM6DS3`, `PDM.h` and `Wire.h` (included with the board package) |
| Visuals and sound | TouchDesigner 2025.33230 (free non-commercial licence is enough), Windows, a USB serial port |
| Model | Blender 4.x (only to rebuild the model from `model/build_whisper_blender.py`), Python 3 for the helper scripts, any slicer for the STL files |
| Sound processing | The whispers were made with ffmpeg (high-pass, noise reduction, normalisation, silence trimming, +3 and +5 semitones). The finished WAV files are included, so ffmpeg is not needed to run the piece |

## File index

| Path | What it is |
|---|---|
| `README.md` | This file |
| `PROCESS.md` | Step-by-step process log, from the concept to the final presentation |
| `.gitignore` | Files git should ignore (backups, caches, helper .cmd files) |
| **`arduino/`** | |
| `arduino/tests/01_blink/01_blink.ino` | First upload test: blinks the on-board LED |
| `arduino/tests/02_mic_level/02_mic_level.ino` | Prints the microphone level to the Serial Plotter |
| `arduino/tests/03_servo_sweep/03_servo_sweep.ino` | Moves the servo between two angles |
| `arduino/whisper_building_v7/whisper_building_v7.ino` | **Current firmware**: microphone, knock, servo flag with safety rest, serial output |
| **`touchdesigner/`** | |
| `touchdesigner/whisper_building.toe` | **Current TouchDesigner project** (final version, saved as whisper_building.23): logic, projection-mapped output, calibration keys, whisper layer |
| `touchdesigner/build_network.py` | Rebuilds the early network from the scripts below |
| `touchdesigner/scripts/wb_logic.py` | Light-cell logic as plain text (from the v14 network; the final logic lives inside the .toe) |
| `touchdesigner/scripts/wb_preview_cb.py` | Drawing callback as plain text (v14; the final, projection-mapped drawing lives inside the .toe) |
| `touchdesigner/scripts/wb_cells_cb.py` | Small callback that exposes the light cells |
| **`whisper/`** | |
| `whisper/whisper_setup.py` | Builds the six voice players, the mixer and the `wb_whisper` controller inside TouchDesigner |
| `whisper/sounds/whisper_01.wav` – `whisper_08.wav` | My eight recorded phrases, cleaned and raised by 3 semitones |
| `whisper/sounds/whisper_09.wav` – `whisper_16.wav` | The same phrases raised by 5 semitones |
| **`model/`** | |
| `model/whisper_building.obj` | Building geometry |
| `model/cells.json` | List of the 24 light cells and their names |
| `model/whisper_geom.py` | Geometry of the facade, windows and roof objects |
| `model/build_whisper_blender.py` | Builds the model in Blender |
| `model/build_outputs.py` | Exports the STL print files |
| `model/render.py` | Makes the preview renders in `docs/images/` |
| **`print/`** | |
| `print/1_building_lower.stl`, `print/2_building_upper.stl` | The building, printed in two halves |
| `print/3_roof_hut_and_tank.stl` | Roof hut and water tank |
| `print/4_mailbox_plates_1.stl`, `print/5_mailbox_plates_2.stl` | Mailbox plates A–G: front with a 40 × 8 mm whisper slot, back with a USB hole, sides (one with the servo opening), base, lid and flag |
| **`docs/`** | |
| `docs/images/*.png` | Renders (`night`, `full`, `shout`, `clay`, `facade_numbers`) and mailbox drawings (`mailbox_parts`, `mailbox_topview`) |
| `docs/video/Whisper_Building_demo.mp4` | 46-second demo video |
| `docs/video/Whisper_Building_video_note.txt` | Short note that goes with the video |
| `docs/pictorial/Pictorial_Whisper_Building.pdf` / `.docx` | The pictorial: abstract, process, theory (Chion, Mera, Donnelly) and references |
| `docs/presentation/Whisper_Building_Presentation_Jiaming_Xu.pdf` / `.pptx` | Final presentation slides; the PowerPoint has my speaker notes in English and Chinese |
| `docs/blogs/CT1_Week08.pdf` – `CT1_Week12.pdf` | My Creative Technologies 1 blog posts written during this project |
| `docs/blogs/Ideas_Week05.pdf`, `Ideas_Week07.pdf` | Ideas in Art and Technology blogs used in the pictorial (Miguel Mera on synchronisation; projection and immersive environments) |
| **`previous_versions/`** | |
| `previous_versions/README.md` | Table of every earlier version and what changed |
| `previous_versions/arduino/whisper_building_v1` – `v6/` | Earlier firmware, one folder per version |
| `previous_versions/touchdesigner/*.toe` | Earlier TouchDesigner projects (v01, v10, v14, v15, v19 windows aligned) |

## Use of AI

The idea, the sentence it grew from, the voice recordings, the physical model, the testing, the alignment on the real building and every decision about how the building behaves are my own. I used Claude (Anthropic) to help write and debug the Arduino firmware and the TouchDesigner Python, to generate the building geometry for printing, to process my recordings with ffmpeg, and to edit my English in this README, the pictorial and the presentation. AI could not see the model on my desk, so all thresholds and alignment were tested and decided by me in the room.

## Credits

The microphone code follows Seeed Studio's PDM examples for the XIAO nRF52840 Sense. The theory in the pictorial draws on Miguel Mera's guest lecture *In Sync* (Ideas in Art and Technology, 21 October 2026), Michel Chion's *Audio-Vision* (1994) and K.J. Donnelly's *Occult Aesthetics* (2014).
