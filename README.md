# Huelex · 色辞

[中文说明](README.zh-CN.md) · [Palette](src/colors.csv) · [Contributing](CONTRIBUTING.md)

Give an RGB, hex, OKLCH or HSL color a name in English, Simplified Chinese and Traditional Chinese. Look up a name to get its reference color. Huelex is a pure [Pion](https://github.com/AFK-surf/pion) library with an embedded palette and no runtime dependencies.

| Input | English | 简体 | 繁體 | Reference |
| --- | --- | --- | --- | --- |
| `#71AEC9` | Glacier Blue | 冰川蓝 | 冰川藍 | `#71AFC9` |
| `#FC5014` | Flame Orange | 丹橘 | 丹橘 | `#FC4D14` |
| `灰綠` | Sage Green | 鼠尾草绿 | 鼠尾草綠 | `#87A987` |
| `Lilac` | Lilac | 丁香紫 | 丁香紫 | `#BDA3CD` |

## Try it

With [Pion 0.3.1](https://github.com/AFK-surf/pion/releases/tag/v0.3.1) installed, run the example from the repository root.

```sh
pionc run --offline examples/lookup -- '#71AEC9'
pionc run --offline examples/lookup -- 'oklch(72.15% 0.074 226.46)'
pionc run --offline examples/lookup -- 'hsl(198 45% 62%)'
pionc run --offline examples/lookup -- '冰川藍'
pionc run --offline examples/lookup -- 'Sage Green'
```

## Use it in a project

```sh
pionc add huelex --git https://github.com/thecuvii/huelex.git --tag v0.2.0
```

```pion
import "huelex"

pub fn main(world : World) -> Int {
  if huelex::from_css("oklch(72.15% 0.074 226.46)") is Some(c) {
    io_println(world, c.en + " · " + c.zh_hans + " · " + c.zh_hant)
  }
  if huelex::lookup("橘紅色") is Some(c) {
    io_println(world, c.hex)
  }
  0
}
```

```text
Glacier Blue · 冰川蓝 · 冰川藍
#FC4D14
```

| Function | Returns |
| --- | --- |
| `nearest(rgb : Int)` | Closest swatch for `0x000000` through `0xFFFFFF` |
| `from_hex(hex : String)` | Closest swatch for three or six hex digits, with or without `#` |
| `from_oklch(l, c, h)` | OKLCH with lightness in [0, 1], nonnegative chroma and hue in degrees |
| `from_hsl(h, s, l)` | HSL with hue in degrees and saturation and lightness in [0, 1] |
| `from_css(text)` | An opaque hex, `oklch()` or `hsl()` literal |
| `lookup(name : String)` | Swatch for a complete name or alias |
| `palette()` | All swatches as an `ImmArray[Swatch]` |

All matching functions return `Option[Swatch]`. Invalid input and unknown names return `None`. Remove alpha before passing packed colors. Hex strings with alpha are rejected.

A `Swatch` has `rgb`, `hex`, `en`, `zh_hans`, `zh_hant` and `aliases`. Its RGB and hex values belong to the named reference. **Keep your original color** for painting, copying and export. Many nearby inputs deliberately share a name.

### OKLCH and HSL

```pion
let blue = huelex::from_oklch(0.7215, 0.074, 226.46)
let same = huelex::from_hsl(198.0, 0.45, 0.62)
let css = huelex::from_css("hsl(198deg 45% 62%)")
```

All three match Glacier Blue. Read the reference coordinates with `c.oklch()` for `{ l, c, h }` or `c.hsl()` for `{ h, s, l }`. Numeric inputs are `Double` values. Hues wrap every 360 degrees. Grays report zero hue. OKLCH matches directly in Oklab, preserving chroma outside sRGB. Lightness 0 and 1 select black and white respectively.

`from_css` accepts three space-separated channels and legacy `hsl(198, 45%, 62%)`. Following [CSS Color 4](https://www.w3.org/TR/css-color-4/) scales, HSL saturation `45` and `45%` both correspond to `0.45` in the numeric API. For OKLCH chroma, `100%` means `0.4`. Angles support bare degrees, `deg`, `grad`, `rad` and `turn`. Modern syntax treats `none` as zero. Out-of-range channels, alpha, variables and expressions return `None`.

### Name lookup

Name matching ignores ASCII letter case, spaces, tabs, line breaks, hyphens and underscores. It also accepts `grey` for `gray` and an optional final `色` in Chinese. The embedded indexes are read-only and can be used from Pion workers.

## How it works

Huelex converts sRGB to [Oklab](https://bottosson.github.io/posts/oklab/) and compares squared Euclidean distances. A precomputed grid rules out candidates that cannot win anywhere in the query's cell. The remaining candidates compete at the original coordinates. Equal distances favor the first row in the CSV.

The [palette](src/colors.csv) contains 331 editorial references. Colors such as 月白 and 丹橘 are choices for this palette. Historical color names and CSS keywords may have different values elsewhere. The CSV can also be used independently of Pion.

See the [verification notes](CONTRIBUTING.md#verification) for the grid proof and the exhaustive comparison against a linear scan.

## Benchmark

On an Apple M1 Max, `nearest(rgb)` took **64.9 ns per call**. For the same 331-color palette, the grid search was **6.7× as fast** as a linear scan.

| Operation | Median per query | Range of run medians |
| --- | ---: | ---: |
| Public `nearest(rgb)` | 64.9 ns | 64.9–65.1 ns |
| Grid search | 65.6 ns | 63.1–67.7 ns |
| Linear scan | 442.3 ns | 439.3–447.3 ns |

All three [benchmarks](src/nearest_bench.pion) convert the same sequence of 24-bit sRGB colors to Oklab. The two search benchmarks return the index of the closest match. The public API benchmark reads the matched swatch’s RGB value. Timings exclude startup, palette initialization, text parsing and UI rendering.

We ran Huelex v0.2.0 on macOS 27.4 with Pion 0.3.1. To reproduce, run this command five times from the repository root. Each run reports the median of seven samples of 262,144 queries each. The table summarizes those five medians.

```sh
pionc bench --release --offline --filter 'match ' --filter 'public nearest' --samples 7 --iters 262144 .
```

## License

[MIT](LICENSE) covers the code, palette and generated index.
