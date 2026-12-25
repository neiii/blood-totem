# TOTEMui for Blood

Pixel-sharp instruments for native [Blood](https://blood-lang.org) apps: 15 Signals (inputs), 32 Readouts (outputs), 2 long lists and 19 window parts, drawn with Blood's own `ui` package.

**[TOTEMui](https://github.com/iltimasd/totemui) is the work of Iltimas Doha**, who created the concept, design and components for Svelte 5. This is an unofficial community port.

**You're on the `experimental` branch.** It adds components that TOTEMui doesn't have, so far the long lists and the parts of an ordinary window. [`master`](https://github.com/neiii/blood-totem/tree/master) has the port alone.

![Seven instruments in motion: a fader, an encoder, an XY pad, a scope, event lanes, a transport and a trigger pad](assets/hero.gif)

[Quickstart](#quickstart) · [Components](#components) · [Original Svelte demo](https://totem.iltim.as) · [Figma library](https://www.figma.com/design/tuosG9NRmJjFBGFJ4oTAMQ)

## Quickstart

You need Blood 0.0.22 and Clang 16 or later. On Linux, read [the note below](#linux) first.

Add both packages to your `package.blood`:

```blood
Package {
    name: "mixer"
    entry: "mixer.main"
    deps: [
        Dep { name: "totem", source: .Git { url: "https://github.com/neiii/blood-totem", branch: "experimental" }, allow_ffi: true }
        Dep { name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] }
    ]
}
```

Copy the two `.otf` files from [`assets/fonts`](assets/fonts) next to it. Then give a fader and a meter the same number in `main.blood`:

```blood
namespace mixer

@derive(Copy, Eq)
enum Msg { Gain(totem.Edit<f64>) }

struct State { gain: totem.Setting<f64> = totem.Setting.at(70.0) }

fn draw(s: State, mut v: ui.View<Msg>) {
    let root = v.style(totem.backdrop(24.0))
    v.col("root", ui.Box { h: .Fill, gap: 16.0, style: root }) { mut v =>
        totem.fader(mut v, "gain", "GAIN", s.gain, totem.Fader { label: true, value: true, scale: true }) { e => .Gain(e) }
        totem.meter(mut v, "level", s.gain.value, totem.Meter {})
    }
}

fn on(mut s: State, move msg: Msg, move cmds: ui.Cmds<Msg>) -> ui.Cmds<Msg> {
    match msg {
        .Gain(e) => { let _ = s.gain.apply(e) }
    }
    move cmds
}

pub fn main() -> u8 {
    provide { ui.WindowHost } {
        totem.run("Mixer", 260.0, 160.0, "./DepartureMono-Regular.otf", State {}, draw, on)
    }
}
```

```sh
blood pkg lock
blood run mixer.main
```

Drag the diamond, or focus it and use the arrow keys.

`totem.run` opens a window and loads the font. A relative font path starts from the folder the app is launched in, and needs a slash: without the `./`, macOS looks for an installed font by that name. If you open windows yourself, call `totem.install_font` on each one.

On a Mac, `ui` draws under the close, minimise and zoom buttons, and doesn't say how much room they take. Keep the top left corner free: about 80 points across and 30 down.

## How it works

- **Signals take input, Readouts show values.** The fader sends you each edit. The meter draws whatever number you give it.
- **Optionally Maximal.** A bare `totem.Fader {}` is only a rail and a knob. Turn on the parts you want around it: `label`, `value`, `scale`, `history`, `output`, `peak`, `baseline`, `binding`.
- **Your state owns the value.** Faders, encoders, scrubbers, range selectors and XY pads take a `Setting` and send `Edit`s. `setting.apply(edit)` keeps the value current during a drag and returns `true` once, when the gesture ends on a new value. That is the moment to save it.
- **Everything works from the keyboard.** On those controls, arrows move one step, Page Up and Page Down a tenth of the range, and Home and End go to the limits. Escape puts back the value you started from.
- **Motion steps instead of gliding.** `totem.frame(totem.FPS)` is the time between steps, `totem.sweep` turns a scope, and `totem.Parallax` with `totem.depth` shifts layers by whole pixels.

## Gallery

```sh
git clone --branch experimental https://github.com/neiii/blood-totem
cd blood-totem
blood run totem.gallery.main
```

Run it from the repository's root so it finds the fonts. [`gallery/main.blood`](gallery/main.blood) uses every component, so it is a good place to copy from.

## Components

![All 68 components on one sheet, grouped into lists, windows, signals, level and state, time, plots and text](assets/gallery.png)

`blood show totem.Fader` prints a component's options, and `blood map 'totem.*' --sig` lists the whole API.

### Signals · 15

| Signal | Input |
| --- | --- |
| `fader` | Slide along a horizontal or vertical rail |
| `encoder` | Turn a rotary control |
| `stepper` | Step a number up or down |
| `scrubber` | Seek along a timeline |
| `range_selector` | Set the start and end of an interval |
| `xy_pad` | Move a point on two axes |
| `selector` | Pick one option from a few |
| `radio_cards` | Pick one from a few cards with a picture |
| `option_row` | Toggle a row's selection |
| `switch` | Turn a setting on or off |
| `button` | Fire an action |
| `trigger_pad` | Capture a hit and its release |
| `transport` | Send playback commands |
| `play_button` | Play or stop one thing |
| `text_input` | Edit a line of text |

### Readouts · 32

| Group | Readouts |
| --- | --- |
| Level and state | `meter` `scale` `marker` `blip` `state_lamp` `live` `delta` `counter` `binding` `face_keys` |
| Time | `time` `time_axis` `playhead` `event_lanes` `sparkline` `waveform` |
| Plots | `grid` `movement_trail` `scope` `idea_wheel` |
| Text | `label` `value` `chip` `status` `callout` `data_tag` `frequency_tag` `wheel_slot` `header` `panel` `controls` `chat_output` |

### Lists · 2

| List | Shows |
| --- | --- |
| `table` | Rows with sortable columns, tick boxes and lamps |
| `tiles` | Pictures in a grid that fits its width |

Both take the same `Line`s and share one `Rows` in your state, so you can switch between them without losing your place. They only ask for the rows in view and stay quick with thousands:

```blood
totem.table(mut v, "tapes", "Tapes", s.rows, s.lines, s.columns, totem.Table { width: 600.0, height: 400.0, drags: true }, { i => s.row(i) }) { e => .List(e) }
```

```blood
.List(e) => {
    s.change(s.rows.apply(e))
    s.rows.follow(mut cmds) { e => .List(e) }
}
```

`apply` returns what is left for you to do: open a line, tick some, move one. `follow` keeps the list scrolling while a dragged row rests at its edge. Lines can also be the heads of groups that fold.

| Input | Does |
| --- | --- |
| Arrows, Page Up and Down, Home, End | Move |
| Enter | Open a line, or fold a group |
| Space | Press its lamp. On a group, all of them |
| X, or the box | Tick it |
| Shift with X, or with a click anywhere on a line | Tick everything from the line clicked or ticked last |
| Drag, or Alt with an arrow | Move the line, if `drags` is on |
| Wheel, or the scroll bar | Scroll |
| Escape | Call off a drag |

`Pictures` uploads the pictures for `tiles` and drops the ones unseen for longest. Cut each one to `Tiles.picture` times the display's scale. [`gallery/library.blood`](gallery/library.blood) has all of it in use.

### Windows · 19

| Part | What it is |
| --- | --- |
| `action` | A low button: normal, the default one, or red for deleting |
| `tick` `lamp` | A box to tick, and a lamp to press |
| `tabs` `filters` | Words to choose one from, and words that each switch on and off |
| `search` | A search field with a cross to clear it |
| `title` | A heading at 22 or 33 points |
| `dialog` | A question over the whole window |
| `menu` `entry` | A box of choices, and one line of it |
| `notice` | One line across the window that says what happened, from a quiet one to solid red |
| `toasts` | News in the corner, up to three at once |
| `slab` | A striped red block for the one thing that stops everything else |
| `tab_bar` `tab_list` | Tabs that close and move, and a menu with all of them |
| `hint` | The name of a picture, on paper |
| `paragraph` | Words that break over several lines |
| `card` `ties` | A card that floats over a picture, and the lines that tie cards to points on it |

Draw a dialog or a menu last, in a group that fills the window. In `ui` only your `on` can move the keyboard, so the parts tell you where to send it:

```blood
// draw
let stops = totem.dialog(mut v, "ask", "ERASE THE TAPE?", 420.0, .Some(.Close), { mut v =>
    totem.action(mut v, "keep", "KEEP IT", totem.Action { weight: .Default }, .Close)
    totem.action(mut v, "erase", "ERASE", totem.Action { weight: .Danger }, .Erase)
}) { mut v => totem.paragraph(mut v, "why", "Its four minutes are lost.", 388.0, .Paper) }
stops.keys(mut v) { id => .Go(id) }
```

```blood
// on
.Ask => { s.asks = true; cmds.focus(totem.answer_of(ui.key("root").child("ask"), "keep")) }
.Close => { s.asks = false; cmds.focus(totem.focus_of(ui.key("root").child("erase"))) }
.Go(id) => cmds.focus(id)
```

| Call | Gives the id of |
| --- | --- |
| `focus_of(at)` | An `action`, `tick`, `lamp`, `search`, `entry` or `card` |
| `answer_of(at, key)` | An answer of a dialog |
| `body_of(at)` | A dialog's body, to find what is in it |
| `entry_of(at, key)` | An entry of a menu |
| `tab_of(at, i)` | One of the `tabs` |

`Stops.keys` keeps Tab going round inside, and lets the arrows, Home and End walk a menu. In a scroll area, the keyboard only reaches what is in view. Escape and a press outside close both. In a dialog, Enter presses the `Default` answer, unless the keyboard is on another answer or in a `text_input` or a `table`. A button in the body is pressed with Space. `watch_focus` tells you when the keyboard is on a `ui` control of your own, such as a `v.button_box` with a picture, so that a `hint` can show for it too. [`gallery/desk.blood`](gallery/desk.blood) has all of it in use.

### Tabs that close

`tabs` is for the fixed sections of a window. `tab_bar` is for what someone opened. Keep a `TabBar` in your state, and give every tab a number that stays with it:

```blood
// draw
totem.tab_bar(mut v, "tabs", "Open tapes", s.bar, s.tabs, s.open, 700.0) { e => .Tabs(e) }
totem.tab_list(mut v, "all", s.bar, s.tabs, s.open, 400.0, 40.0, 300.0) { e => .Tabs(e) }
```

```blood
// on
.Tabs(e) => {
    match s.bar.apply(e) {
        .Open(id) => s.open = .Some(id)
        .Close(id) => {
            if s.open == .Some(id) { s.open = totem.tab_after(s.tabs, id) }
            s.tabs.retain { t => t.id != id }
        }
        …
    }
    s.bar.follow(ui.key("root").child("tabs"), ui.key("root").child("all"), mut cmds) { e => .Tabs(e) }
}
```

| Input | Does |
| --- | --- |
| Click, or Enter | Open a tab |
| Its cross, a middle click, or Delete | Close it |
| Drag, or Alt with Left or Right | Move it |
| Left, Right, Home, End | Go to a tab without opening it |
| The button with the number, or Down | Open the list of all tabs |

If you ever clear the tabs yourself, set `s.bar = totem.TabBar {}` too, because the bar can't tell. The list is a menu, so draw it last. In Blood 0.0.22 the windows of `ui` only pass on left clicks. The middle click is ready for when they send it.

On a Mac, Cmd+W closes the window. Open it with `ui.SurfaceMode.Standard { tabbed: true }` to use the key for tabs.

### Toasts

Keep a `Toasts` in your state, draw it last, and call `follow` after every `show` and `apply`:

```blood
let _ = s.toasts.show(totem.Toast { kind: .Bad, head: "NOT SAVED", title: "Slow Tide", buttons: ["TRY AGAIN"], about: tape })
s.toasts.follow(ui.key("root").child("news"), mut cmds) { e => .Toasts(e) }
```

A `Done` toast goes after six seconds, or two seconds after the pointer and the keyboard have left it. All others stay until someone closes them. News `about` the same thing takes the place of the old. `Toasts.news` has the words of new ones for `ui.Window.a11y_announce`. New toasts slide in. For someone who asked for less motion, call `scene.prefer(.Reduced)`: `ui` doesn't read that setting by itself.

`Label.even` puts a label's letters on whole points, for displays that aren't Retina.

To draw instruments of your own in the same style, start with `surface`, `px`, `ink`, `sprite` and `mark`. Letters on top of a coloured area go through `ink_on`.

## Themes

![The same sheet in the light set](assets/gallery-day.png)

An app can change its colours while it runs. Call `use_theme` first in `draw`, before any `v.style`:

```blood
fn draw(s: State, mut v: ui.View<Msg>) {
    let theme = if s.day { totem.Theme.day() } else { totem.Theme {} }
    totem.use_theme(mut v, theme)
    let root = v.style(theme.backdrop(24.0))
    …
}
```

`Theme {}` is the kit's own black set, and `Theme.day()` a light one. Every field has a default, so a set of your own names only what it changes. Without `use_theme` nothing changes.

Each ink is a `Shade` of three colours: `fill` for areas, `text` for letters in that ink, and `on` for letters on top of the area. Some inks name a job, such as `Main` for the button that Enter presses and `Chosen` for an open row.

- `Tone.color` can't know the theme, and always gives the kit's own colour. Ask `fill_of`, `text_of` or `on_of` instead.
- A `v.memo` around the kit's parts needs the theme among its inputs, or it keeps the old colours.
- For a light set, call `sh.set_theme(theme.window())` too, or the title bar stays dark.
- A window has one theme at a time.

## Coming from Svelte

| TOTEMui for Svelte 5 | Blood |
| --- | --- |
| `<Fader label="GAIN" … />` | `totem.fader(mut v, "gain", "GAIN", …)` |
| `bind:value={gain}` | A `Setting` in your state, and `s.gain.apply(e)` |
| `oncommit={save}` | `if s.gain.apply(e) { … }` |
| `om={{ label: true, scale: true }}` | `totem.Fader { label: true, scale: true }` |
| Region snippets | `ui` rows and columns around the component |
| CSS variables | A `Theme`, with `use_theme` |

Trigger pads don't report pressure, because `ui` doesn't deliver it.

## Linux

Nobody has tried Blood 0.0.22 on Linux yet. With 0.0.21, apps that use `ui` can fail to build on Linux with `GNU-style inline assembly is disabled`. The problem is in `ui`, not in this package. Opening a window also needs `wgpu-native` v29, which that version only accepts when `ui` is a workspace member, such as inside a checkout of the Blood repository.

## Development

```sh
blood check
blood test
blood run --release totem.gallery.speed.main
```

The last one times the long lists with 10,000 lines, without opening a window. It fails if preparing a frame takes 1 ms or more at the median.

Four files are generated. Edit the scripts, not the output:

| Output | Script |
| --- | --- |
| `art.blood`, from the original's SVGs | [`tools/art.py`](tools/art.py) |
| `DepartureMono-Tracked.otf`, for text fields and lists | [`tools/tracked.py`](tools/tracked.py) |
| `assets/gallery.png` and `assets/gallery-day.png` | `blood run totem.gallery.sheet.main`, from [`gallery/sheet.blood`](gallery/sheet.blood) |

## Credits and license

**Iltimas Doha** created the [original TOTEMui](https://github.com/iltimasd/totemui), including the design, components and Optionally Maximal concept. It is MIT licensed, and its notice is in [LICENSE-TOTEMUI](LICENSE-TOTEMUI).

This port is [MIT licensed](LICENSE) too.

Departure Mono is by Helena Zhang, under the [SIL Open Font License 1.1](assets/fonts/OFL.txt). `DepartureMono-Tracked.otf` is a modified copy with wider letter spacing.
