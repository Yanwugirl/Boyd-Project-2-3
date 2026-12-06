# Process log

## Concept (late November 2026)

Dropped an earlier paper-model idea and chose Whisper Building: a building that keeps secrets instead of repeating them, after the King Midas and the reeds story. Pitch deck and mood board posted on the class discussion board. 3D printing chosen over paper so the model can take projection.

## Night of 30 Nov – 1 Dec: first electronics

Received the XIAO nRF52840 Sense kit on 26 Nov with no previous microcontroller experience.

| Step | Result |
|---|---|
| Board package + first upload (`tests/01_blink`) | Board name in the IDE: *XIAO nRF52840 Sense (No Updates)*, port COM4. Blue LED blinks: upload works |
| Microphone (`tests/02_mic_level`) | Quiet room reads about 6–20. Normal speech lights the blue LED; the red "shout" LED needed a very loud voice |
| Servo (`tests/03_servo_sweep`) | Needed the Servo library. Flag moves 0° ↔ 90° |
| **v1** mic + servo | Talking raises the flag, a shout shakes it. Problems: when silent the servo twitched; the shout threshold (1200) was never reached |
| **v2** | Diagnosis: the servo jitters at its 0° end stop, and the microphone hears the servo's own motor, which re-triggers it. Fixes: detach the servo when idle, angles 10–100°, ignore the mic for 1 s after each move, require several frames above the threshold, shout at 600 |
| Servo stalled and got hot | Horn removed, servo left to cool. Probably blocked mid-move, drawing enough current to reset the XIAO repeatedly |
| **v3** | Shout at 750 (from my own plotter readings: a loud voice reaches about 600+), gentler shake, a 3 s red-blink start-up delay so a reset loop cannot make the servo twitch nonstop, 100 µF capacitor across 5V/GND |
| **v4** | Shout lowered to 700 so a raised voice is enough |

The servo still sometimes sticks on the way back down with no load, so it will be replaced; the electronics and code otherwise work.

## TouchDesigner (1 Dec)

The XIAO already prints `level:` over USB, so TouchDesigner reads it with a Serial DAT instead of Bluetooth. A Python Execute DAT turns the level into 24 light cells (`touchdesigner/scripts/wb_logic.py`).

Changes after testing it with my own voice:

1. Windows were hard to tell apart and warm colours were almost impossible: by the time my voice was loud enough for orange, it crossed the shout level and the building went dark. → Colour now uses only the lower part of the volume range, with six colours (blue, cyan, green, yellow, orange, pink) and a small random shift per window.
2. Breathing between words counted as a new sentence, and continuous speech kept lighting new windows. → A sentence ends after a pause (finally 0.3 s).
3. My voice drops after a loud word, so the colour fell back to blue. → The colour holds the loudest moment of the sentence.
4. Fading: a fixed 25–60 s fade felt too final. → Brightness halves every 60 s and never quite reaches zero, like secrets sinking but not disappearing.
5. Preview changed to match the printed facade: 16 windows, 2 shop windows, door and sign. Only the windows light up; frame, sign and roof keep a faint glow so the building's outline is visible, and go fully dark on a shout.

## 2–3 December: second sensor and classroom tuning

| Step | Result |
|---|---|
| Idea | The building had no clear start or end for a visitor. Boyd agreed to add a second sensor: two knocks on the mailbox light the door as an invitation to whisper |
| **v5** | Reads the XIAO's built-in IMU (LSM6DS3). A knock is a sudden jump in acceleration; two taps 120–700 ms apart count as a knock. Green LED, the flag waves "come in", and `knocks:` is added to the serial line. Shout now needs 3 frames in a row |
| TouchDesigner | New `invite_seconds` setting: after a knock the door and sign glow warm yellow for 20 s. `wb_autoport` picks the right COM port on start, because the XIAO moved from COM4 to COM6 |
| New servo | Swapped to an SM-S2309S (white = signal, red = 5V, black = GND) |
| **v6** | In class, noise and laughter kept raising the flag. Voice threshold raised to 160, knocks need more force (0.60 g), the flag needs 6 frames of speech, and knocks are ignored for 2 s after the servo moves because the motor shakes the box |

Boyd approved the project on 3 December and advised making the basic functions reliable first.

## Previous versions

All earlier firmware (v1–v5) and TouchDesigner files are kept in [previous_versions/](previous_versions/), so each step above can be opened and compared.
