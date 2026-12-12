# Playing with another FM-1 and recording loops

## First loop

1. Press FX to select drums. Press REC and play the keys. The lit REC button and red counter show where you are in the two-bar loop. Press REC again to end the take while playback continues.
2. Press SEL for synth. Press REC again to overdub a melody, then REC to finish. PLAY stops or restarts the loop. Starting REC during playback keeps the current position.
3. Tap SAVE after a take to undo it. Tap again to redo. Each new take, step edit or clear replaces the previous undo point. SAVE does not write to flash.
4. To hear just your pattern, hold SEQ, turn KNOB 2 left to disable the backing drums and song bass, then tap SEQ to exit. The instrument's live phrases, repeat and echo still work.

![Recording](img/jam/rec.png)

**Loops are temporary.** Power-off, reboot or another firmware update clears the pattern. The recorder stores the FM-1 panel's synth and drum presses on the nearest sixteenth. Each step can hold four synth pitches and four drum keys. A synth gate lasts one step. Repeated presses on the same step merge. Drum keys sharing a voice can sound only once each step. Extra entries on a full step are ignored. Changing pets changes the playback sounds.

Recording selects KEYS. TUNE and TALK are unavailable during recording. Generated backing, held-key repeats, external MIDI, audio, knob movements and individual note lengths aren't recorded.

## Step editor

![Step editor](img/jam/seq.png)

Hold SEQ for 350 ms to open the editor. This finishes an active recording. Tap SEQ to return. Pressing REC in the editor goes back to live recording.

| Control | Action |
| --- | --- |
| FX / SEL | Choose drums or synth |
| SELECT | Choose drum key 1–27 or synth pitch 1–16 |
| KNOB 1 | Turn left for bar 1, right for bar 2 |
| KNOB 2 | Turn left for backing off, right for on |
| 16 white keys | Toggle steps 01–16 from left to right in the displayed bar |
| SAVE | Undo or redo one change |
| Hold SAVE for one second and release | Clear both bars of the selected track, including all its lanes |

Mint cells show hits on the selected lane. A gold underline follows playback in the displayed bar. A coral cell has four other keys and no room for another. The white key LEDs show active steps and the playhead. For a four-on-the-floor kick, select DRUMS 01 and turn on 01, 05, 09 and 13 in each bar.

## FX chain

![FX chain](img/jam/fx.png)

Press ARP to open or close the chain. It affects live sounds and loop playback. Turn SELECT left to bypass the added effects or right to enable them. The four knobs start at zero and retain their settings when you leave the page. Existing patch SPACE is separate. Delay and reverb tails can ring out after bypass.

| Knob | Effect |
| --- | --- |
| 1 | Drive before the sends |
| 2 | Chorus amount |
| 3 | Eighth-note delay following GLO tempo, including chorus return |
| 4 | Room send, including chorus and delay returns |

## Playing with another FM-1

Hold GLO in any mode. The button lights up and the tempo screen appears after 220 ms or as soon as you turn a tempo control. The four bars below the number follow the beat when playback is on.

| While holding GLO | Change per click |
| --- | --- |
| Turn SELECT | 1 BPM |
| Turn KNOB 1 | 5 BPM |

Release GLO to restore the original knob assignments. A hold or a turn does not count as a tap.

![Firmware screen at 128 BPM](img/jam/Tempo.png)

1. Match the BPM shown at the bottom of the display. OCT- and OCT+ change it by one in any mode. KNOB 1 also adjusts it in DRUMS (FX) and TUNE (LFO in SYNTH). The range is 40 to 220 BPM. HOME resets it to 104.
2. To match by ear, tap and release GLO quickly on quarter notes (under 220 ms per press). Two taps set a tempo. Five taps average four intervals. Pause for more than 1.6 seconds to start fresh.
3. Hold GLO and press SEQ on the other player's downbeat for immediate sync. A short SEQ tap outside the editor also syncs on release. This starts or restarts the drum pattern on step one. PLAY toggles playback. The four dots show the beat. For a held TUNE melody, release and press its key on the downbeat too.
4. Leave BOUNCE at zero for straight timing. If independent clocks drift, press SEQ on a later downbeat. Tempo changes keep the drum phase. There is no external clock link or tempo saving.

## Changes and verification

The engine tracks held melody durations in the same units as drums and carries fractional block time across notes. Drum cutoffs decay more gradually in the dry and reverb paths. Unchanged patch settings skip repeated macro calculations. Display phase division now happens after audio interrupts resume.

The engine test sweeps 40–220 BPM and checks drum and melody phase. At 40 BPM a one-bar echo takes six seconds to arrive, so the random-play test allows eight seconds for all notes to finish.

For Linux x86-64, follow [BUILDING.md](../BUILDING.md) for dependencies. From the repository root run

```sh
sh tests/run_pm_tests.sh
python3 tests/jam_tap.py
sh tools/gen.sh
python3 tests/jam_panel.py
python3 tests/jam_live.py
```

The last two tests use generated headers. The headless test uses the firmware side of the emulator with a pthread mutex in place of the macOS lock. The tests write 240 × 240 RGB565 screen captures under `build/host/`.
