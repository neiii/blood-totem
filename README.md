# TOTEMui for Blood

Pixel-sharp instruments for native [Blood](https://blood-lang.org) apps: 13 Signals (inputs) and 31 Readouts (outputs), drawn with Blood's own `ui` package.

**[TOTEMui](https://github.com/iltimasd/totemui) is the work of Iltimas Doha**, who created the concept, design and components for Svelte 5. This is an unofficial community port.

![Seven instruments in motion: a fader, an encoder, an XY pad, a scope, event lanes, a transport and a trigger pad](assets/hero.gif)

[Quickstart](#quickstart) · [Components](#components) · [Original Svelte demo](https://totem.iltim.as) · [Figma library](https://www.figma.com/design/tuosG9NRmJjFBGFJ4oTAMQ)

## Quickstart

You need Blood 0.0.21 and Clang 16 or later. On Linux, read [the note below](#linux) first.

Add both packages to your `package.blood`:

```blood
Package {
    name: "mixer"
    entry: "mixer.main"
    deps: [
        Dep { name: "totem", source: .Git { url: "https://github.com/neiii/blood-totem", branch: "master" }, allow_ffi: true }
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

## How it works

- **Signals take input, Readouts show values.** The fader sends you each edit. The meter draws whatever number you give it.
- **Optionally Maximal.** A bare `totem.Fader {}` is only a rail and a knob. Turn on the parts you want around it: `label`, `value`, `scale`, `history`, `output`, `peak`, `baseline`, `binding`.
- **Your state owns the value.** Faders, encoders, scrubbers, range selectors and XY pads take a `Setting` and send `Edit`s. `setting.apply(edit)` keeps the value current during a drag and returns `true` once, when the gesture ends on a new value. That is the moment to save it.
- **Everything works from the keyboard.** On those controls, arrows move one step, Page Up and Page Down a tenth of the range, and Home and End go to the limits. Escape puts back the value you started from.
- **Motion steps instead of gliding.** `totem.frame(totem.FPS)` is the time between steps, `totem.sweep` turns a scope, and `totem.Parallax` with `totem.depth` shifts layers by whole pixels.

## Gallery

```sh
git clone https://github.com/neiii/blood-totem
cd blood-totem
blood run totem.gallery.main
```

Run it from the repository's root so it finds the fonts. [`gallery/main.blood`](gallery/main.blood) uses every component, so it is a good place to copy from.

## Components

![All 44 components on one sheet, grouped into signals, level and state, time, plots and text](assets/gallery.png)

`blood show totem.Fader` prints a component's options, and `blood map 'totem.*' --sig` lists the whole API.

### Signals · 13

| Signal | Input |
| --- | --- |
| `fader` | Slide along a horizontal or vertical rail |
| `encoder` | Turn a rotary control |
| `stepper` | Step a number up or down |
| `scrubber` | Seek along a timeline |
| `range_selector` | Set the start and end of an interval |
| `xy_pad` | Move a point on two axes |
| `selector` | Pick one option from a few |
| `option_row` | Toggle a row's selection |
| `switch` | Turn a setting on or off |
| `button` | Fire an action |
| `trigger_pad` | Capture a hit and its release |
| `transport` | Send playback commands |
| `text_input` | Edit a line of text |

### Readouts · 31

| Group | Readouts |
| --- | --- |
| Level and state | `meter` `scale` `marker` `blip` `state_lamp` `live` `delta` `counter` `binding` `face_keys` |
| Time | `time` `time_axis` `playhead` `event_lanes` `sparkline` |
| Plots | `grid` `movement_trail` `scope` `idea_wheel` |
| Text | `label` `value` `chip` `status` `callout` `data_tag` `frequency_tag` `wheel_slot` `header` `panel` `controls` `chat_output` |

To draw instruments of your own in the same style, start with `surface`, `px`, `ink`, `sprite` and `mark`.

## Coming from Svelte

| TOTEMui for Svelte 5 | Blood |
| --- | --- |
| `<Fader label="GAIN" … />` | `totem.fader(mut v, "gain", "GAIN", …)` |
| `bind:value={gain}` | A `Setting` in your state, and `s.gain.apply(e)` |
| `oncommit={save}` | `if s.gain.apply(e) { … }` |
| `om={{ label: true, scale: true }}` | `totem.Fader { label: true, scale: true }` |
| Region snippets | `ui` rows and columns around the component |
| CSS variables | Fixed colors, in `Tone` |

Trigger pads don't report pressure, because `ui` doesn't deliver it.

## Linux

With Blood 0.0.21, apps that use `ui` can fail to build on Linux with `GNU-style inline assembly is disabled`. The problem is in `ui`, not in this package. Opening a window also needs `wgpu-native` v29, which that version only accepts when `ui` is a workspace member, such as inside a checkout of the Blood repository.

## Development

```sh
blood check
blood test
```

Two files are generated. Edit the scripts, not the output:

| Output | Script |
| --- | --- |
| `art.blood`, from the original's SVGs | [`tools/art.py`](tools/art.py) |
| `DepartureMono-Tracked.otf`, for text fields | [`tools/tracked.py`](tools/tracked.py) |

## Credits and license

**Iltimas Doha** created the [original TOTEMui](https://github.com/iltimasd/totemui), including the design, components and Optionally Maximal concept. It is MIT licensed, and its notice is in [LICENSE-TOTEMUI](LICENSE-TOTEMUI).

This port is [MIT licensed](LICENSE) too.

Departure Mono is by Helena Zhang, under the [SIL Open Font License 1.1](assets/fonts/OFL.txt). `DepartureMono-Tracked.otf` is a modified copy with wider letter spacing.
