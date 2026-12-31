# NewtonDrift

Version 0.7.0, for testing. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

A screen saver engine for the MessagePad 2000/2100 (Newton OS 2.1). Savers are added as separate packages, and [SAVERS.md](SAVERS.md) tells how to write one.

![Moonlight Mail, upright and sideways, in newton-re](screenshots.png)

## Using it

Install `NewtonDrift.pkg`, and the savers you like from `modules/`. Tap the name to pick a saver, tap its settings to change them, then **Start Now**. A tap or a key ends it. (A key also does what it always does in the program behind.)

| Saver | |
|---|---|
| Starfield | Built in. A quiet flight through the stars |
| Moonlight Mail | `modules/DriftMoonlightMail.pkg`. An owl carries the night post over a sleeping town. Where a letter lands, somebody lights a lamp to read it |
| Night Clock | `modules/DriftNightClock.pkg`. The time in large digits, with the date and the battery, drifting slowly. Needs NewtonDrift 0.7.0 |
| Life | `modules/DriftLife.pkg`. John Conway's rule of 1970. New cells are white and turn gray with age |
| Pendulum | `modules/DriftPendulum.pkg`. A pen on a swinging pendulum draws one figure after another |

![Night Clock, Life and Pendulum, in newton-re](savers.png)

**Start when idle** is off to begin with. Switched on, the saver comes by itself when the Newton would have gone to sleep, also with NewtonDrift closed:

- On batteries it runs for five minutes, and then the Newton does go to sleep.
- Plugged in, with "Don't sleep when plugged in" ticked under Sleep in Prefs, it runs until you come back. It starts after the time set there, or after five minutes if that is "never".
- The power switch works as always.

A saver started with **Start Now** doesn't keep the Newton awake.

## Files

`src/` is the engine and `savers/` the savers; `python3 pkg/join.py` joins them into `NewtonDrift.ns` and `modules/`, with `.f` files (Mac line ends) for NTK. `tools/` draws the pictures and the icon.

## Building without NTK

Build [tntk](https://github.com/ekoeppen/tntk) with `pkg/newt0-fixes.patch` applied, as in NewtonGo's README, then:

    python3 pkg/build.py ../tntk/build/tntk ../tntk/examples/native

On an ARM computer, add `-DCMAKE_C_FLAGS=-fsigned-char -DCMAKE_CXX_FLAGS=-fsigned-char` when configuring tntk; without them it only prints its usage message.

## Building with NTK 1.6.4

As for NewtonDaB, with `NewtonDrift.f`, the symbol `NewtonDrift:fstltna` and this afterScript: `foreach slot, val in kDrBase do thisView.(slot) := val;`. The install and remove scripts are in `NewtonDrift.f` too. A saver is an **auto part** made from its `.f` file alone.

## What's been tested

`tests/run.ns`, `tests/sideways.ns`, `tests/idle.ns`, `tests/wake.ns`, `tests/gallery.ns` and `tests/soak.ns` run it on [newton-re](https://github.com/dparnell/newton-re): both savers in both directions, stopping by pen and by key, a saver that fails, one made for a newer NewtonDrift, removing a saver's package while it runs, and starting when idle, on batteries and plugged in.

In Einstein, Starfield and Moonlight Mail fill the screen. **Start when idle** in 0.6.0 started by itself there, and the Newton went to sleep five minutes later. newton-re has a lock screen of its own that comes up as soon as sleep is asked for, so there the saver starts in front of it.

**Not tested yet:** Night Clock, Life and Pendulum in Einstein, a real Newton, and building in NTK. Please look out for:

- how fast Life with small cells is on a real 2100
- how smooth Moonlight Mail is there, and whether the gray smears
- how much memory is free while it runs
- starting when idle during an online session, such as in NewtonGo or NewtonHotline

Einstein leaves a line of the button bar along the bottom of its window when it only draws part of the screen. That is a mistake in Einstein, with a fix sent to its authors at the end of 2026.

## DriftProbe

[`tools/DriftProbe`](tools/DriftProbe) is a small logger, made to find out how a Newton measures idle time and asks to sleep. Install `DriftProbe.pkg` and leave its window open while you do other things.

- **Idle** counts the seconds since the pen, keys or communications were last used.
- **Refuse idle sleep** stops the Newton sleeping from inactivity while it is on. The power switch still works. It is off to begin with, and turns off when the window closes.
- **Save to Notes** puts the log in a note.

### What to try on a real Newton

1. Leave it for 10 seconds, then type one key without touching the pen. The log should say `Activity after 10 s idle`.
2. In Prefs, set Sleep to 1 minute, and unplug it. Turn **Refuse idle sleep** on and leave it for two or three minutes. It should stay on, with a `REFUSED` line about every 30 seconds.
3. Press the power switch: it should still sleep.
4. Turn **Refuse idle sleep** off and leave it. It should sleep.
5. Plug it in, with "Don't sleep when plugged in" ticked, and leave it for a few minutes. No sleep requests should appear, but Idle should keep counting.
6. Go online in an app such as NewtonGo or NewtonHotline and leave it. Does `Communications busy` appear, and does Idle keep going back to 0?

### Building it

With tntk built as above, and NewtonDaB beside it for its package checks:

    python3 tools/DriftProbe/build.py ../tntk/build/tntk ../tntk/examples/native ../NewtonDaB

### What's been tested

`tests/run.ns` runs it on [newton-re](https://github.com/dparnell/newton-re): a key resets the idle time, idle sleep is refused only while the button is on, the power switch always works, and closing the window unregisters it. In Einstein, an idle sleep request came 325 seconds after the last tap, with Sleep set to 5 minutes. Refusing it works there too. **Not tested yet:** a real Newton, and building in NTK.

## License

GPL v3, see `LICENSE`. (C) 2026 Marisa Giancarla
