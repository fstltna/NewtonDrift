# Writing a saver for NewtonDrift

A saver is one frame: a name, a few settings and three functions. NewtonDrift does the rest: filling the screen, timing, drawing without flicker, stopping, and keeping the settings.

1. Copy `savers/MoonlightMail.ns` to `savers/YourSaver.ns` and change it. Pictures can go in `savers/YourSaver-art.ns`. `savers/Starfield.ns` is a shorter example, one that draws by itself, `savers/NightClock.ns` one with a panel, and `savers/Life.ns` one with `Redraw`.
2. Run `python3 pkg/build.py ...` as in the README. This makes `modules/DriftYourSaver.pkg`, and `modules/DriftYourSaver.f` for NTK.
3. Install it. It appears in NewtonDrift's list at once.

## The frame

| Slot | Meaning |
|---|---|
| `id` | A symbol no other saver uses, such as `'starfield`. Settings are kept by it |
| `api` | `1`, or the highest number in brackets below that it uses. NewtonDrift 0.7 knows (2); older ones leave the saver out |
| `name`, `version`, `about` | Texts. `about` has room for about five lines |
| `settings` | Optional: up to three, each `{key: 'speed, label: "Speed", choices: ["Slow", "Fast"], usual: 0}` |
| `Start(stage)` | Called once: set things up |
| `Frame(stage)` | Called for each frame: move things. Gives the milliseconds from this frame to the next |
| `Stop(stage)` | Optional: called at the end. Set what you kept to `nil` |
| `Redraw(stage)` | Optional: only for savers using `Paint`, called when the screen has been drawn afresh |

Keep what you need in slots of `self`. They are gone when the saver stops. A saver that fails is stopped with a message, so test with an eye on that.

## The stage

The screen starts out black. 0, 0 is the top left corner.

| Call | |
|---|---|
| `stage:Width()`, `stage:Height()` | The size of the screen: 320 by 480, or 480 by 320 sideways |
| `stage:Setting('speed)` | The choice made for a setting, as a number from 0 |
| `stage:AddLayer(pic, x, y)` | Puts up a picture that stays where it is. Later ones are in front |
| `stage:AddDot(x, y, size, shade)` | The same with a small square, for a star. Shades are `kRGB_Gray1` to `kRGB_Gray14`, `vfWhite` and `vfBlack` |
| `stage:RemoveLayer(layer)` | Takes away what one of those two gave you |
| `stage:AddSprite(pics, masks, x, y)` | Puts up something that moves, in front of all layers. `pics` is an array of pictures of one size; `masks` has, for each, a black and white picture that is black where it covers what is behind. Without masks (`nil`) it covers all |
| `stage:AddPanel(w, h, x, y)` | (2) Puts up a black panel that moves like a sprite, to write and draw on. For words and other things that change |
| `stage:DrawPanel(panel, shapes)` | (2) Clears a panel and draws shapes and styles on it. White words need a style with `transferMode: modeBic` |
| `stage:RemoveSprite(sprite)` | Takes away a sprite or a panel |
| `stage:Paint(shapes)` | Draws shapes and styles straight to the screen, as `DrawShape` does. For savers without layers and sprites |

To move a sprite, set its `x`, `y`, `pic` (a number from 0) or `hidden` in `Frame`. That's all: NewtonDrift sees what changed.

## Keeping it quick

- What counts is how many sprites move, and how big they are. A sprite that stands still costs next to nothing.
- Moves of up to 8 dots a frame are drawn in one go; bigger ones take two.
- Many small layers cost a little for every sprite that moves.
- Never make a bitmap as big as the screen. In 16 grays that is 77K, out of a few hundred at best.
- Leave the Newton time for other things: 70 milliseconds or more between frames.

## Words to stay away from

NewtonScript doesn't tell capitals from small letters, so a slot `dirty` hides the method `Dirty`. `begin`, `end` and `to` can't be names at all.
