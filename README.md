# Huelex · 色辞

[中文说明](README.zh-CN.md) · [Palette](src/colors.csv) · [Contributing](CONTRIBUTING.md)

Give a 24-bit sRGB color a name in English, Simplified Chinese and Traditional Chinese. Look up a name to get its reference color. Huelex is a pure [Pion](https://github.com/AFK-surf/pion) library with an embedded palette and no runtime dependencies.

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
pionc run --offline examples/lookup -- '冰川藍'
pionc run --offline examples/lookup -- 'Sage Green'
```

## Use it in a project

```sh
pionc add huelex --git https://github.com/thecuvii/huelex.git --tag v0.1.0
```

```pion
import "huelex"

pub fn main(world : World) -> Int {
  if huelex::nearest(0x71AEC9) is Some(c) {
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
| `lookup(name : String)` | Swatch for a complete name or alias |
| `palette()` | All swatches as an `ImmArray[Swatch]` |

The first three functions return `Option[Swatch]`. Invalid input and unknown names return `None`. Remove alpha before passing packed colors. Hex strings with alpha are rejected.

A `Swatch` has `rgb`, `hex`, `en`, `zh_hans`, `zh_hant` and `aliases`. Its RGB and hex values belong to the named reference. **Keep your original color** for painting, copying and export. Many nearby inputs deliberately share a name.

Name matching ignores ASCII letter case, spaces, tabs, line breaks, hyphens and underscores. It also accepts `grey` for `gray` and an optional final `色` in Chinese. The embedded indexes are read-only and can be used from Pion workers.

## How it works

Huelex converts sRGB to [Oklab](https://bottosson.github.io/posts/oklab/) and compares squared Euclidean distances. A precomputed grid rules out candidates that cannot win anywhere in the query's cell. The remaining candidates compete at the original coordinates. Equal distances favor the first row in the CSV.

The [palette](src/colors.csv) contains 331 editorial references. Colors such as 月白 and 丹橘 are choices for this palette. Historical color names and CSS keywords may have different values elsewhere. The CSV can also be used independently of Pion.

See the [verification notes](CONTRIBUTING.md#verification) for the grid proof, exhaustive comparison and benchmark commands.

## License

[MIT](LICENSE) covers the code, palette and generated index.
