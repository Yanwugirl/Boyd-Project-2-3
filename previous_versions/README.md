# Previous versions

Earlier versions of Whisper Building, kept to show how the piece developed step by step. The current versions are `arduino/whisper_building_v7/` and `touchdesigner/whisper_building.toe`. See [../PROCESS.md](../PROCESS.md) for the full story.

## Arduino firmware (`arduino/`)

| Version | Date | What changed |
|---|---|---|
| v1 | 30 Nov | First full sketch: microphone level raises the flag, a shout shakes it |
| v2 | 1 Dec | Servo detached when idle, angles 10–100°, microphone ignored for 1 s after each move, several frames needed above the threshold |
| v3 | 1 Dec | 3-second start-up delay with a red blink, gentler shake, shout at 750 |
| v4 | 1 Dec | Shout lowered to 700 so a raised voice is enough |
| v5 | 2 Dec | Second sensor: two knocks on the mailbox (IMU), green LED, `knocks:` sent to TouchDesigner |
| v6 | 3 Dec | Tuned for a noisy classroom: voice threshold 160, harder knocks, knocks ignored for 2 s after the servo moves |
| v7 (current, in `arduino/`) | Dec | Servo safety (no move at power-on, rest after too many moves), lighter knock, shout at 600 |

## TouchDesigner (`touchdesigner/`)

| File | Date | What it was |
|---|---|---|
| `whisper_building_v01.toe` | 1 Dec | First network: serial input and a simple preview |
| `whisper_building_v10.toe` | 1 Dec | Six colours, sentence pauses, peak colour hold, windows that fade but never disappear |
| `whisper_building_v14.toe` | 3 Dec | Knock invitation (door and sign glow) and automatic COM port |
| `whisper_building_v15.toe` | 8 Dec | Saved with firmware v7, before projection mapping started |
| `whisper_building_v19_windows_aligned.toe` | 9 Dec | All sixteen windows aligned on the printed model (upper and lower halves) |
| current `touchdesigner/whisper_building.toe` (v23) | 12 Dec | Ground floor, door, band and red roof aligned; tank and cylinder left white; whisper layer added |

TouchDesigner saves a numbered copy each time. In-between saves that only had small changes were not kept.
