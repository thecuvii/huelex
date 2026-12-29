# Huelex · 色辞

[中文说明](README.zh-CN.md) · [Palette](src/colors.csv) · [Contributing](CONTRIBUTING.md)

Give a color a name in English, Simplified Chinese and Traditional Chinese. Look up a name to get its reference color. Huelex is a pure [Pion](https://github.com/AFK-surf/pion) library with an embedded palette and no runtime dependencies.

| Input | English | 简体 | 繁體 | Reference |
| --- | --- | --- | --- | --- |
| `#71AEC9` | Glacier Blue | 冰川蓝 | 冰川藍 | `#71AFC9` |
| `#FC5014` | Flame Orange | 丹橘 | 丹橘 | `#FC4D14` |
| `灰綠` | Sage Green | 鼠尾草绿 | 鼠尾草綠 | `#87A987` |
| `Lilac` | Lilac | 丁香紫 | 丁香紫 | `#BDA3CD` |

## Try it

With [Pion 0.3.1](https://github.com/AFK-surf/pion/releases/tag/v0.3.1) installed, run the example from the repository root.

```sh
pionc run --offline examples/lookup -- '#71AEC980'
pionc run --offline examples/lookup -- 'rgb(113 174 201 / 50%)'
pionc run --offline examples/lookup -- 'oklch(72.15% 0.074 226.46)'
pionc run --offline examples/lookup -- 'hsl(198 45% 62%)'
pionc run --offline examples/lookup -- '冰川藍'
pionc run --offline examples/lookup -- 'Sage Green'
```

## Use it in a project

```sh
pionc add huelex --git https://github.com/thecuvii/huelex.git --tag v0.3.0
```

```pion
import "huelex"

pub fn main(world : World) -> Int {
  if huelex::parse("rgb(113 174 201 / 50%)") is Some(color) {
    let c = color.swatch
    io_println(world, c.en + " · " + c.zh_hans + " · " + c.zh_hant)
    assert(color.rgb == 0x71AEC9 && color.alpha == 0.5)
    assert(c.hex == "#71AFC9")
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

### Parse a color

`parse(text)` returns `Option[ParsedColor]`. The input above is `#71AEC9` at 50% opacity. Its nearest named swatch is Glacier Blue, `#71AFC9`. Use `color.rgb` for the input’s 24-bit sRGB preview, `color.alpha` for opacity from 0 to 1 and `color.swatch` for the name.

| Format | Examples |
| --- | --- |
| HEX | `#abc`, `#abcd`, `#71AEC9`, `#71AEC980` |
| RGB | `rgb(113 174 201 / 50%)`, `rgba(113, 174, 201, .5)` |
| HSL, HSV, HWB | `hsl(198 45% 62%)`, `hsv(198 44% 79%)`, `hwb(198 44% 21%)` |
| Oklab, OKLCH | `oklab(.72 -.05 -.05)`, `oklch(72.15% .074 226.46)` |
| CIE Lab, LCH | `lab(68 -16 -20)`, `lch(68 25 232)` |
| Display P3 | `color(display-p3 .1 .9 .5)` |
| Name or alias | `Glacier Blue`, `冰川蓝`, `冰川藍`, `灰綠` |

Hex accepts an optional `#`. Alpha comes last in four- and eight-digit hex. Functional colors accept `/ alpha` or a fourth comma-separated value in legacy RGB and HSL syntax. The name describes the uncomposited color, even at zero opacity. `transparent` is transparent black.

Matching uses the original coordinates before clipping and rounding the preview to sRGB. **Keep the original input for wide-gamut or high-precision export.** A name or alias resolves to its reference RGB at full opacity.

### Variables and arithmetic

```pion
let vars : Map[String, String] = Map::new()
vars.set("--sky", "113 174 201")
let color = huelex::parse("rgb(var(--sky) / calc(25% * 2))", variables=vars)
```

Pass a case-sensitive map for `var(--name, fallback)`. Huelex resolves nested variables and fallbacks locally. Channel-level `calc()` supports parentheses, addition and subtraction of like units, multiplication by a number and division by a nonzero number. Put spaces around `+` and `-`. Variable expansion and math nesting each allow 16 levels. Input and variable expansion share a 16 KiB budget. Invalid values, cycles and missing variables without a fallback return `None`.

### Direct lookups

If you already have numeric channels, skip parsing. The matching functions below return `Option[Swatch]`. A swatch has `rgb`, `hex`, `en`, `zh_hans`, `zh_hant` and `aliases` fields.

| Function | Input |
| --- | --- |
| `nearest(rgb)` | Packed 24-bit sRGB integer |
| `from_rgb(r, g, b)` | Three integers from 0 to 255 |
| `from_hex(text)` | Three or six hex digits, with or without `#` |
| `from_css(text)` | An opaque CSS literal in one of the formats above, excluding names, HSV, expressions and explicit alpha |
| `from_hsl(h, s, l)`, `from_hsv(h, s, v)`, `from_hwb(h, w, b)` | Hue in degrees, other channels in [0, 1] |
| `from_oklab(l, a, b)`, `from_oklch(l, c, h)` | Lightness in [0, 1], nonnegative chroma, hue in degrees |
| `from_lab(l, a, b)`, `from_lch(l, c, h)` | CIE D50, lightness in [0, 100], nonnegative chroma, hue in degrees |
| `from_display_p3(r, g, b)` | Gamma-encoded Display P3 channels in [0, 1] |
| `lookup(name)` | Complete name or alias |

`palette()` returns all references as an `ImmArray[Swatch]`. Read a swatch’s coordinates with `c.oklch()` or `c.hsl()`. Both report hue in degrees, with 0° for grays.

### Units

Huelex follows the [CSS Color 4](https://www.w3.org/TR/css-color-4/) percentage scales. In HSL and HWB strings, `45` and `45%` both mean `0.45` in the numeric API. Huelex’s `hsv()` extension uses the same convention. For Oklab axes and OKLCH chroma, 100% means 0.4. For CIE Lab axes it means 125, and for LCH chroma it means 150. Angles accept bare degrees, `deg`, `grad`, `rad` and `turn`. Modern syntax treats `none` as zero. Hue wraps, while out-of-range bounded channels return `None`.

### Name lookup

Name matching ignores ASCII letter case, spaces, tabs, line breaks, hyphens and underscores. It also accepts `grey` for `gray` and an optional final `色` in Chinese. The embedded indexes are read-only and can be used from Pion workers.

## How it works

Huelex converts sRGB to [Oklab](https://bottosson.github.io/posts/oklab/) and compares squared Euclidean distances. A precomputed grid rules out candidates that cannot win anywhere in the query's cell. The remaining candidates compete at the original coordinates. Equal distances favor the first row in the CSV.

The [palette](src/colors.csv) contains 331 editorial references. Colors such as 月白 and 丹橘 are choices for this palette. Historical color names and CSS keywords may have different values elsewhere. The CSV can also be used independently of Pion.

See the [verification notes](CONTRIBUTING.md#verification) for the grid proof and the exhaustive comparison against a linear scan.

## Benchmark

On an Apple M1 Max, `nearest(rgb)` took **65.5 ns per call**. For the same 331-color palette, the grid search was **6.7× as fast** as a linear scan.

| Operation | Median per query | Range of run medians |
| --- | ---: | ---: |
| `nearest(rgb)` | 65.5 ns | 65.4–67.4 ns |
| `lookup(name)` | 113.8 ns | 113.6–116.7 ns |
| `parse(text)` | 384.1 ns | 383.3–392.0 ns |
| Grid search | 66.2 ns | 64.3–67.5 ns |
| Linear scan | 445.2 ns | 439.9–457.1 ns |

`nearest` and both search algorithms convert the same sequence of 24-bit sRGB colors to Oklab. The algorithms return a palette index, while the `nearest` benchmark reads the matched RGB value. `lookup` cycles through eight English and Chinese names and aliases. `parse` cycles through eight literals from hex to Display P3. See the [benchmark inputs](src/nearest_bench.pion). Timings exclude startup, palette initialization and UI rendering.

We ran Huelex v0.3.0 on macOS 27.4 with Pion 0.3.1. To reproduce, run this command five times from the repository root. Each run reports the median of seven samples of 262,144 queries each. The table summarizes those five medians.

```sh
pionc bench --release --offline --filter 'match ' --filter 'public ' --samples 7 --iters 262144 .
```

## License

[MIT](LICENSE) covers the code, palette and generated index.
