# 色辞 · Huelex

[English](README.md) · [完整词库](src/colors.csv) · [参与贡献](CONTRIBUTING.md)

输入 RGB、HEX、OKLCH 或 HSL 色值，色辞会找出最接近的代表色，给出英文、简体中文和繁体中文名称。也可以输入名字，查回它对应的代表色。色辞用纯 [Pion](https://github.com/AFK-surf/pion) 编写，词库和索引随程序编译，可离线使用，无运行时依赖。

| 输入 | 简体 | 繁體 | English | 代表色 |
| --- | --- | --- | --- | --- |
| `#71AEC9` | 冰川蓝 | 冰川藍 | Glacier Blue | `#71AFC9` |
| `#FC5014` | 丹橘 | 丹橘 | Flame Orange | `#FC4D14` |
| `灰綠` | 鼠尾草绿 | 鼠尾草綠 | Sage Green | `#87A987` |
| `Lilac` | 丁香紫 | 丁香紫 | Lilac | `#BDA3CD` |

## 试用

安装 [Pion 0.3.1](https://github.com/AFK-surf/pion/releases/tag/v0.3.1) 后，在仓库根目录运行示例。

```sh
pionc run --offline examples/lookup -- '#71AEC9'
pionc run --offline examples/lookup -- 'oklch(72.15% 0.074 226.46)'
pionc run --offline examples/lookup -- 'hsl(198 45% 62%)'
pionc run --offline examples/lookup -- '冰川藍'
pionc run --offline examples/lookup -- 'Sage Green'
```

## 在项目中使用

```sh
pionc add huelex --git https://github.com/thecuvii/huelex.git --tag v0.1.0
```

上面的 v0.1.0 支持 RGB、HEX 和名称查询。要使用此版本源码中的 OKLCH 和 HSL 接口，可在相邻项目中运行 `pionc add huelex --path ../huelex`。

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

| 函数 | 用途 |
| --- | --- |
| `nearest(rgb : Int)` | 匹配 `0x000000` 至 `0xFFFFFF` 之间的整数色值 |
| `from_hex(hex : String)` | 匹配三位或六位十六进制色值，开头的 `#` 可省略 |
| `from_oklch(l, c, h)` | 按 OKLCH 查找，亮度取 0 至 1，色度为非负数，色相用度数 |
| `from_hsl(h, s, l)` | 按 HSL 查找，色相用度数，饱和度和亮度取 0 至 1 |
| `from_css(text)` | 解析 HEX、`oklch()` 或 `hsl()` 字面量 |
| `lookup(name : String)` | 按完整色名或别名查代表色 |
| `palette()` | 取得只读的完整词库 `ImmArray[Swatch]` |

所有匹配函数均返回 `Option[Swatch]`。输入无效或查不到名称时返回 `None`。传入整数前请先去掉透明度通道，带透明度的 HEX 字符串会被拒绝。

每个 `Swatch` 都有 `rgb`、`hex`、`en`、`zh_hans`、`zh_hant`、`aliases` 六个字段。**绘制、复制和导出时请保留输入色值。** 例如 `#71AEC9` 和 `#71AFC9` 都叫冰川蓝，查到的 `hex` 都是代表色 `#71AFC9`。

### OKLCH 与 HSL

```pion
let blue = huelex::from_oklch(0.7215, 0.074, 226.46)
let same = huelex::from_hsl(198.0, 0.45, 0.62)
let css = huelex::from_css("hsl(198deg 45% 62%)")
```

三种写法都匹配冰川蓝。用 `c.oklch()` 或 `c.hsl()` 读取代表色的坐标，分别返回 `{ l, c, h }` 和 `{ h, s, l }`。数值接口使用 `Double`，色相按 360° 循环，灰阶返回 0°。OKLCH 直接在 Oklab 中匹配，保留超出 sRGB 色域的色度。亮度为 0 或 1 时分别匹配黑色和白色。

`from_css` 支持空格分隔的三通道写法和传统的 `hsl(198, 45%, 62%)`。按 [CSS Color 4](https://www.w3.org/TR/css-color-4/) 的比例，HSL 中的 `45` 和 `45%` 均对应数值接口的 `0.45`，OKLCH 的色度 `100%` 对应 `0.4`。角度可省略单位或使用 `deg`、`grad`、`rad`、`turn`。现代写法中的 `none` 按 0 处理。超出接口范围的值、透明度、变量和表达式返回 `None`。

### 名称查询

名称匹配忽略英文大小写、半角空格、制表符、换行符、连字符和下划线。英文可混用 gray 和 grey，中文可省略末尾的「色」。例如「橘红」「橘紅色」和「丹橘」会查到同一个代表色。两个索引均为只读，可在工作线程中使用。

## 色名从哪里来

[词库](src/colors.csv) 收录了 331 个代表色。中英文分别选词，常见的其他说法收入别名。月白、丹橘等名称在这里采用色辞选定的参考值。不同年代的传统色谱和 CSS 关键字可能采用其他色值。其他语言的项目也可以单独使用 CSV。

每次取色时，色辞先把 sRGB 转为 [Oklab](https://bottosson.github.io/posts/oklab/)，用预先生成的网格排除不可能胜出的颜色，再用原始坐标计算到候选色的距离。距离相同时，取 CSV 中排在前面的颜色。索引原理、全色域验证和性能测试命令见[贡献指南](CONTRIBUTING.md#verification)。

## 许可

源码、词库和索引均采用 [MIT 许可](LICENSE)。
