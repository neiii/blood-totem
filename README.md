<img src="assets/icon.svg" width="64" height="64" alt="">

# totem

[TOTEMui](https://github.com/iltimasd/totemui) for [Blood](https://blood-lang.org): 13 Signals (inputs) and 31 Readouts (outputs) for native windows, drawn with Blood's `ui` package.

![The gallery: faders, an encoder, pads, meters, scopes and tags](assets/gallery.png)

## See everything

```sh
blood run totem.gallery.main
```

Run it from this folder so it finds the font. [gallery/main.blood](gallery/main.blood) uses every component, so it's the quickest place to copy from.

## Use it

Building needs Clang (`winget install LLVM.LLVM` on Windows; see [Linux](#linux) for more). Push this repository somewhere, tag it, and add both packages:

```blood
Package {
    name: "mixer"
    entry: "mixer.main"
    deps: [
        Dep { name: "totem", source: .Git { url: "https://github.com/YOU/REPO", tag: "v0.1.0" }, allow_ffi: true }
        Dep { name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] }
    ]
}
```

Copy `assets/fonts/DepartureMono-Regular.otf` next to your app, run `blood pkg lock`, and write:

```blood
namespace mixer

@derive(Copy, Eq) enum Msg { Gain(totem.Edit<f64>) }
struct State { gain: totem.Setting<f64> = totem.Setting.at(70.0) }

fn draw(s: State, mut v: ui.View<Msg>) {
    let root = v.style(totem.backdrop(24.0))
    v.col("root", ui.Box { h: .Fill, gap: 16.0, style: root }) { mut v =>
        totem.fader(mut v, "gain", "GAIN", s.gain, totem.Fader { label: true, value: true, scale: true }) { e => .Gain(e) }
        totem.meter(mut v, "level", s.gain.value, totem.Meter {})
    }
}

fn on(mut s: State, move msg: Msg, move cmds: ui.Cmds<Msg>) -> ui.Cmds<Msg> {
    match msg { .Gain(e) => { let _ = s.gain.apply(e) } }
    move cmds
}

pub fn main() -> u8 {
    provide { ui.WindowHost } {
        totem.run("Mixer", 260.0, 160.0, "DepartureMono-Regular.otf", State {}, draw, on)
    }
}
```

`totem.run` is `ui.run` plus the font. A relative font path starts from the folder the app is launched in, so pass a full path if it can be started from elsewhere. Without the file, the kit falls back to the system's monospace font. If you open windows yourself, call `totem.install_font(mut window, path)` on each one.

## How it works

**Readouts are opt-in.** This is TOTEMui's "Optionally Maximal" idea. A bare `totem.Fader {}` is only a rail and a knob. Each field you set adds one readout around it: `label`, `value`, `scale`, `history`, `output`, `peak`, `baseline`, `binding`. Every one of those also exists as a component of its own.

**A drag has a beginning and an end.** Continuous Signals take a `Setting` and send `Edit`s. `setting.apply(edit)` keeps the value current while the pointer moves. It returns `true` once, when a drag or key press commits a new value, which is the moment to save or send it. If the drag is cancelled, the old value comes back.

**Keyboard and screen readers work.** Arrows step, Page Up and Page Down move ten steps, Home and End jump to the limits. Tab moves between controls and draws `ui`'s focus ring. Painted readouts carry a text version for screen readers.

**Motion steps.** Send yourself a message with `cmds.after(totem.frame(totem.FPS), .Tick)`, and turn a scope with `totem.sweep(angle, totem.FPS)`. `totem.Parallax` and `totem.depth` shift layers by whole pixels.

## Linux

With Blood 0.0.21 and the desktop development packages installed, any app that uses `ui` fails to build with `GNU-style inline assembly is disabled`. Blood forbids inline assembly in packages, and `ui`'s own Linux files contain some. The kit's tests pass there with `BLOOD_CC` pointing at this wrapper, which takes `ui`'s other code path:

```sh
#!/bin/sh
exec clang -Qunused-arguments -U__ELF__ -Wl,--no-as-needed -lfontconfig -lfreetype -lharfbuzz -lwayland-client -lxcb -lxcb-randr -lxkbcommon "$@"
```

A window also needs `wgpu-native` v29, which Blood 0.0.21 only accepts when `ui` is a workspace member, for example inside a checkout of the Blood repository.

## Components

| | |
|---|---|
| **Signals** | `fader` `encoder` `stepper` `scrubber` `range_selector` `xy_pad` `selector` `switch` `button` `option_row` `trigger_pad` `transport` `text_input` |
| **Level and state** | `meter` `scale` `marker` `blip` `state_lamp` `live` `delta` `counter` `binding` `face_keys` |
| **Time** | `time` `time_axis` `playhead` `event_lanes` `sparkline` |
| **Plots** | `grid` `movement_trail` `scope` `idea_wheel` |
| **Text** | `label` `value` `chip` `status` `callout` `data_tag` `frequency_tag` `wheel_slot` `header` `panel` `controls` `chat_output` |

`blood show totem.Fader` prints a component's options, and `blood map 'totem.*' --sig` lists them all. To draw your own instruments in the same style, use `surface`, `px`, `ink`, `sprite` and `mark` from [paint.blood](paint.blood).

## Differences from the Svelte version

- Colors are fixed in `Tone.color` in [core.blood](core.blood). There are no CSS variables to override.
- Svelte's snippets (`above`, `leading`, custom parts) become ordinary `ui` rows and columns around a component.
- Escape doesn't cancel a drag. Losing the window does.
- Keyboard focus is `ui`'s white ring around a control, not a thin colored outline inside it.
- A text input's flag follows its content, not its focus: READY when empty, DRAFT when not.
- Trigger pads report hit, release, cancel and tap, but no pressure, because `ui` doesn't deliver it.
- Tilt isn't wired to the parallax. Feed `Parallax.toward` any position you like.

## Working on it

`blood check && blood test`. Two rules keep it sharp:

- Draw dithers with `dither` inside `screen`, never as single rectangles. On Windows, `ui` draws at most 4,096 rectangles in a window and drops the rest silently.
- Keep dithers on whole points. `ui` snaps rectangles to pixels but not strokes. A test checks both rules across the gallery.

`art.blood` is generated from TOTEMui's SVGs: `python -I tools/art.py PATH/TO/totemui/packages/svelte/src/lib/assets > art.blood`.

## Credits

TOTEMui is by Iltimas Doha, under the [MIT license](LICENSE-TOTEMUI). Departure Mono is by Helena Zhang, under the [SIL Open Font License 1.1](assets/fonts/OFL.txt).

Created in [T3 Code](https://t3.codes).
