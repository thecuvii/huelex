# 色辞 · Huelex

[English](README.md) · [完整词库](src/colors.csv) · [参与贡献](CONTRIBUTING.md)

输入色值或颜色表达式，色辞会找出最接近的代表色，给出英文、简体中文和繁体中文名称。也可以输入名字，查回它对应的代表色。色辞用纯 [Pion](https://github.com/AFK-surf/pion) 编写，词库和索引随程序编译，可离线使用，无运行时依赖。

| 输入 | 简体 | 繁體 | English | 代表色 |
| --- | --- | --- | --- | --- |
| `#71AEC9` | 冰川蓝 | 冰川藍 | Glacier Blue | `#71AFC9` |
| `#FC5014` | 丹橘 | 丹橘 | Flame Orange | `#FC4D14` |
| `灰綠` | 鼠尾草绿 | 鼠尾草綠 | Sage Green | `#87A987` |
| `Lilac` | 丁香紫 | 丁香紫 | Lilac | `#BDA3CD` |

## 试用

安装 [Pion 0.3.1](https://github.com/AFK-surf/pion/releases/tag/v0.3.1) 后，在仓库根目录运行示例。

```sh
pionc run --offline examples/lookup -- '#71AEC980'
pionc run --offline examples/lookup -- 'rgb(113 174 201 / 50%)'
pionc run --offline examples/lookup -- 'oklch(72.15% 0.074 226.46)'
pionc run --offline examples/lookup -- 'hsl(198 45% 62%)'
pionc run --offline examples/lookup -- '冰川藍'
pionc run --offline examples/lookup -- 'Sage Green'
```

## 在项目中使用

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

### 解析颜色

`parse(text)` 返回 `Option[ParsedColor]`。上例输入的颜色是 `#71AEC9`，不透明度为 50%，最接近的代表色是冰川蓝 `#71AFC9`。用 `color.rgb` 取输入色的 24 位 sRGB 预览值，`color.alpha` 取 0 到 1 的不透明度，`color.swatch` 取匹配到的代表色和名称。

| 格式 | 示例 |
| --- | --- |
| HEX | `#abc`、`#abcd`、`#71AEC9`、`#71AEC980` |
| RGB | `rgb(113 174 201 / 50%)`、`rgba(113, 174, 201, .5)` |
| HSL、HSV、HWB | `hsl(198 45% 62%)`、`hsv(198 44% 79%)`、`hwb(198 44% 21%)` |
| Oklab、OKLCH | `oklab(.72 -.05 -.05)`、`oklch(72.15% .074 226.46)` |
| CIE Lab、LCH | `lab(68 -16 -20)`、`lch(68 25 232)` |
| Display P3 | `color(display-p3 .1 .9 .5)` |
| 色名或别名 | `Glacier Blue`、`冰川蓝`、`冰川藍`、`灰綠` |

HEX 开头的 `#` 可以省略。四位和八位 HEX 把透明度写在最后，函数写法用 `/ alpha`，传统 RGB 和 HSL 写法也可以用逗号分隔的第四个值。色辞按叠加到背景前的颜色命名，即使不透明度为零也保留颜色。`transparent` 表示全透明的黑色。

色辞用原始坐标匹配色名，仅在生成 24 位 sRGB 预览时裁剪和取整。**导出广色域或高精度颜色时，请保留原始输入。** 输入色名或别名时，返回完全不透明的代表色。

### 变量与计算

```pion
let vars : Map[String, String] = Map::new()
vars.set("--sky", "113 174 201")
let color = huelex::parse("rgb(var(--sky) / calc(25% * 2))", variables=vars)
```

用区分大小写的映射表提供变量。`var(--name, 备用值)` 支持嵌套，缺少变量时使用备用值。通道内的 `calc()` 支持括号、同类单位加减、乘以数字和除以非零数字。`+` 和 `-` 两边要留空格。变量和算式各允许嵌套 16 层，输入与变量展开共用 16 KiB 的长度预算。无效值、循环引用和缺少备用值的未定义变量都会返回 `None`。

### 直接查询

已有数值时可以直接调用以下接口，返回值为 `Option[Swatch]`。每个 `Swatch` 都有 `rgb`、`hex`、`en`、`zh_hans`、`zh_hant`、`aliases` 六个字段。

| 函数 | 输入 |
| --- | --- |
| `nearest(rgb)` | 24 位 sRGB 整数 |
| `from_rgb(r, g, b)` | 三个 0 到 255 的整数 |
| `from_hex(text)` | 三位或六位 HEX，开头的 `#` 可省略 |
| `from_css(text)` | 上表中的不透明 CSS 字面量，不接受色名、HSV、表达式或显式透明度 |
| `from_hsl(h, s, l)`、`from_hsv(h, s, v)`、`from_hwb(h, w, b)` | 色相用度数，其他通道取 0 到 1 |
| `from_oklab(l, a, b)`、`from_oklch(l, c, h)` | 亮度取 0 到 1，色度非负，色相用度数 |
| `from_lab(l, a, b)`、`from_lch(l, c, h)` | CIE D50，亮度取 0 到 100，色度非负，色相用度数 |
| `from_display_p3(r, g, b)` | Display P3 编码后的通道值，各取 0 到 1 |
| `lookup(name)` | 完整色名或别名 |

`palette()` 返回只读的完整词库 `ImmArray[Swatch]`。用 `c.oklch()` 或 `c.hsl()` 读取代表色的坐标。色相用度数表示，灰阶返回 0°。

### 单位

百分比按照 [CSS Color 4](https://www.w3.org/TR/css-color-4/) 换算。在 HSL 和 HWB 字符串里，`45` 和 `45%` 都对应数值接口的 `0.45`。色辞扩展的 `hsv()` 也沿用这一写法。Oklab 的 a、b 轴和 OKLCH 色度的 100% 对应 0.4，CIE Lab 的 a、b 轴对应 125，LCH 色度对应 150。角度可省略单位或使用 `deg`、`grad`、`rad`、`turn`。现代写法中的 `none` 按 0 处理。色相按 360° 循环，其余有界通道越界时返回 `None`。

### 名称查询

名称匹配忽略英文大小写、半角空格、制表符、换行符、连字符和下划线。英文可混用 gray 和 grey，中文可省略末尾的「色」。例如「橘红」「橘紅色」和「丹橘」会查到同一个代表色。两个索引均为只读，可在工作线程中使用。

## 色名从哪里来

[词库](src/colors.csv) 收录了 331 个代表色。中英文分别选词，常见的其他说法收入别名。月白、丹橘等名称在这里采用色辞选定的参考值。不同年代的传统色谱和 CSS 关键字可能采用其他色值。其他语言的项目也可以单独使用 CSV。

每次取色时，色辞先把 sRGB 转为 [Oklab](https://bottosson.github.io/posts/oklab/)，用预先生成的网格排除不可能胜出的颜色，再用原始坐标计算到候选色的距离。距离相同时，取 CSV 中排在前面的颜色。索引原理和全色域验证见[贡献指南](CONTRIBUTING.md#verification)。

## 性能基准

在 Apple M1 Max 上，`nearest(rgb)` 的单次查询耗时中位数为 **65.5 ns**。查询同一份 331 色词库时，网格索引的速度约为逐色扫描的 **6.7 倍**。

| 操作 | 单次查询耗时中位数 | 各轮中位数范围 |
| --- | ---: | ---: |
| `nearest(rgb)` | 65.5 ns | 65.4–67.4 ns |
| `lookup(name)` | 113.8 ns | 113.6–116.7 ns |
| `parse(text)` | 384.1 ns | 383.3–392.0 ns |
| 网格索引 | 66.2 ns | 64.3–67.5 ns |
| 逐色扫描 | 445.2 ns | 439.9–457.1 ns |

`nearest` 和两种搜索算法使用相同的 24 位 sRGB 色值序列，都计入了转换为 Oklab 的时间。两种算法返回命中项的下标，`nearest` 测试会读取代表色的 RGB 值。`lookup` 轮流查询 8 个中英文色名和别名，`parse` 轮流解析 8 个从 HEX 到 Display P3 的色值。具体输入见[基准代码](src/nearest_bench.pion)。计时不含进程启动、词库初始化和界面渲染。

测试环境为 Huelex v0.3.0、macOS 27.4 和 Pion 0.3.1。在仓库根目录运行以下命令 5 轮即可复测。每轮采样 7 次，每次查询 262,144 个色值，取该轮的中位数。表中汇总了这 5 个结果的中位数和范围。

```sh
pionc bench --release --offline --filter 'match ' --filter 'public ' --samples 7 --iters 262144 .
```

## 许可

源码、词库和索引均采用 [MIT 许可](LICENSE)。
