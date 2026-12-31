# NewtonDrift

A screen saver engine for the MessagePad 2000/2100 (Newton OS 2.1), with savers added as separate packages. **Not written yet:** so far there is only DriftProbe, below.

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

With tntk built as in NewtonGo's README, and NewtonDaB beside it for its package checks:

    python3 tools/DriftProbe/build.py ../tntk/build/tntk ../tntk/examples/native ../NewtonDaB

On an ARM computer, add `-DCMAKE_C_FLAGS=-fsigned-char -DCMAKE_CXX_FLAGS=-fsigned-char` when configuring tntk; without them it only prints its usage message.

### What's been tested

`tests/run.ns` runs it on [newton-re](https://github.com/dparnell/newton-re): a key resets the idle time, idle sleep is refused only while the button is on, the power switch always works, and closing the window unregisters it. **Not tested yet:** Einstein, a real Newton, and building in NTK.

## License

GPL v3, see `LICENSE`. (C) 2026 Marisa Giancarla
