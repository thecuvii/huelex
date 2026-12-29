# Contributing to Huelex

## Editing names

Start with [the CSV](src/colors.csv). It is the source of truth for both languages. Each row describes a reference color and the names a reader might use to find it.

- Use six uppercase sRGB hex digits without a leading `#`. Give the swatch one English name and independently chosen Simplified and Traditional Chinese names. Use the same text in both Chinese columns where appropriate.
- Prefer names that help a reader picture the color. For example, 冰川蓝 and Glacier Blue each suggest a hue. Avoid brand names, jokes and proper names that require outside context.
- Add a spelling or synonym as a pipe-separated alias when it identifies an existing swatch. A broad word like “blue” should have one clear home. Names are exact lookups after normalization.
- Save as UTF-8 with five comma-separated fields per row. Leave the final field empty if there are no aliases. Keep commas, quotation marks, pipes and line breaks out of individual names.
- Include the origin of a proposed color and terms in the change description. Only submit material you can share under the project's MIT license.

Review the swatch next to its nearest neighbors on light and dark backgrounds. Try picking it from similar colors using only the name, in each language. If the name often points to a different swatch, revise the name or merge it as an alias. Check that small changes around a reference still give useful results. Add a focused example in [palette_test.pion](src/palette_test.pion) when correcting a surprising match.

## Verification

[Pion 0.3.1](https://github.com/AFK-surf/pion/releases/tag/v0.3.1) runs the library and examples. Python 3.9+ is only used to regenerate and check the index. Run from the repository root.

```sh
python3 tools/index.py
python3 tools/index.py --check
pionc fmt --check .
pionc check --offline --include-tests .
pionc lint --offline .
pionc test --offline --filter 'palette' --filter 'neighboring' .
pionc test --offline --filter 'color inputs' --filter 'color spaces' --filter 'hex input' .
HUELEX_EXHAUSTIVE=1 pionc test --offline --release --filter 'grid agrees' .
```

Commit the CSV and regenerated [grid](src/grid.bin) together. The generator rejects repeated hex values and ambiguous normalized names. The exhaustive test checks all 16,777,216 possible inputs against a linear scan of the same palette. Without the environment variable the test samples 65,536 points and the grayscale ramp. This checks search correctness. Name quality still needs human review.

### Why the grid is exact

Each cell is a cube in Oklab with side length `s = 1/24`. Let `p` be the nearest swatch to its center `c`. For another swatch `q`, define the squared-distance gap

```text
gap(x) = ||x − q||² − ||x − p||²
gap(x) − gap(c) = 2(x − c) · (p − q)
```

Each coordinate of `x − c` has magnitude at most `s/2`. The gap can therefore decrease by at most `s × (|pL − qL| + |pa − qa| + |pb − qb|)`. The [generator](tools/index.py) drops a candidate only when its gap exceeds this bound plus a rounding allowance. All ties survive. The runtime scans the retained IDs in CSV order and falls back to a full scan for out-of-grid coordinates.

The little-endian file starts with 6,145 unsigned 16-bit offsets for a 24 × 16 × 16 grid, followed by unsigned 16-bit swatch indices. Offsets count indices from the start of that second section. The final offset is the total number of indices.

### Benchmark

```sh
pionc bench --release --offline --filter 'match ' --filter 'public ' --samples 7 --iters 262144 .
```

The matching benchmarks and `nearest` use the same deterministic 24-bit input sequence. Only `lookup` and `parse` include string processing. Their [input sets](src/nearest_bench.pion) are fixed so repeated runs exercise the same mix of names and formats. Times exclude startup, palette initialization and UI work.

See the [README benchmark](README.md#benchmark) for results and the hardware and compiler used. To compare a change, run the same command five times on each revision and compare the medians on the same machine.
