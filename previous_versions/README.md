# Previous versions

Earlier versions of Whisper Building, kept to show how the piece developed step by step. The current versions are `arduino/whisper_building_v6/` and `touchdesigner/whisper_building.toe`. See [../PROCESS.md](../PROCESS.md) for the full story.

## Arduino firmware (`arduino/`)

| Version | Date | What changed |
|---|---|---|
| v1 | 30 Nov | First full sketch: microphone level raises the flag, a shout shakes it |
| v2 | 1 Dec | Servo detached when idle, angles 10–100°, microphone ignored for 1 s after each move, several frames needed above the threshold |
| v3 | 1 Dec | 3-second start-up delay with a red blink, gentler shake, shout at 750 |
| v4 | 1 Dec | Shout lowered to 700 so a raised voice is enough |
| v5 | 2 Dec | Second sensor: two knocks on the mailbox (IMU), green LED, `knocks:` sent to TouchDesigner |
| v6 (current, in `arduino/`) | 3 Dec | Tuned for a noisy classroom: voice threshold 160, harder knocks, knocks ignored for 2 s after the servo moves |

## TouchDesigner (`touchdesigner/`)

| File | Date | What it was |
|---|---|---|
| `whisper_building_v01.toe` | 1 Dec | First network: serial input and a simple preview |
| `whisper_building_v10.toe` | 1 Dec | Six colours, sentence pauses, peak colour hold, windows that fade but never disappear |
| current `touchdesigner/whisper_building.toe` (v14) | 3 Dec | Knock invitation (door and sign glow) and automatic COM port |

TouchDesigner saves a numbered copy each time (e.g. `whisper_building.14.toe`). Versions 2–9 and 11–13 were small in-between saves and were not kept.
