# Drawing the FPS counter

The circle and the stats pill use the same square cell. The pill places four
cells side by side: the current FPS, average, minimum and maximum. Rust draws
one image in memory. The [graphics backend](graphics.md#buffers-and-release)
copies it into a buffer and submits it to SurfaceFlinger. Dragging the counter
moves the layer without redrawing the text.

## Size and position

The [launcher](../../src/main.rs) reads `wm density` at startup. An override
wins over physical density. Divide the reported dpi by 160, then round each
dimension separately. If neither reading works, the fallback is 2.225.

| Dimension | Calculation | Infinix, 356 dpi | OPPO, 320 dpi |
|---|---|---:|---:|
| Circle diameter and cell height | `round(56 × density)` | 125 px | 112 px |
| Pill width | Four rounded cells | 500 px | 448 px |
| Number size | `round(17 × density)` | 38 px | 34 px |
| Label size | `round(8 × density)` | 18 px | 16 px |

The [renderer](../../src/render.rs) centers a string by adding the glyphs'
advance widths. It places the number baseline halfway down the cell plus half
the ink height of `0`. The label baseline sits at 80.7% of the cell height
plus half the ink height of `H`. Using fixed reference characters keeps the
baseline steady as the digits change.

## Text and color

The renderer tries `Roboto-Regular.ttf`, `RobotoStatic-Regular.ttf` and
`DroidSans.ttf` in that order under `/system/fonts/`. If none loads, the
log says `shapes only`. For a blank circle, check the `font=` line before
investigating FPS callbacks. A visible `--` means the renderer has text but
no current sample. See [Focus and FPS](fps.md) for `N/A` and task changes.

The vendored [fontdue configuration](../../vendor/fontdue/Cargo.toml) uses
[ttf-parser](../../vendor/ttf-parser/Cargo.toml) without variable font axes.
It uses the font's default outlines. The system's choice of a sans-serif
family or a lighter weight in another app need not look the same. Glyph
coverage is cached by character and pixel size.

[Formatting](../../src/fps.rs) rounds positive halfway values up. In decimal
mode, `59.25` becomes `59.3`. With `--color` the **unrounded** sample sets the
main number's color: green at 55 or above, amber at 30 or above, red below
30. This explains how a rounded `55` can still be amber. The stats stay
white. The event loop skips a redraw when the displayed values, color and
layout are unchanged.

## Checking the pixels

The background is `#2D2D2D`. The renderer calculates coverage from the distance
to the circle or rounded edge, then scales both color and alpha. A corner
outside the shape is fully transparent. The packed image stores RGBA bytes,
so red is the low byte of each little-endian word. The [row copy](../../shim/fps_shim.cpp)
uses the hardware buffer's stride, which may exceed the image width.

The [first comparison](../evidence/prototypes.md#m1d-text-completion-2026-12-21-pass)
checked the rows occupied by the digits and label. Different live values made
whole-image differences misleading. The [later visual checks](../evidence/m6k.md#m6k-masked-visuals)
use synthetic values and mask the surrounding app. They test the rendered
counter independently of the foreground app's frame rate.

[All guides](README.md) · [Device results](../m6k-runtime.md#what-was-measured)
