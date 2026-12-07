# Acceptance table — task 45, math in every label

**Status: Living until task 45 merges, then Record.** Written 2026-12-04 after a user's
report that `$...$` in a legend was drawn as plain text. The same gap was found in the
library's other labels, so one rule now covers them all. It extends LG-8 of task 12.

Modules: `mobjects/leaves.py` (the rule), and every module that makes text.

## MT — math text

| ID | Row |
|---|---|
| MT-1 | A string *has math* when its unescaped `$` are even in number and not zero (LG-8). Wherever the library takes a string to draw, one with math is set with LaTeX, as Manim's `Tex` sets it. A string without math is drawn as before |
| MT-2 | Labels that are otherwise Manim's `Text` — legends, `annotate` in 2D and 3D, `ThreeDAxes.text`, `end_label`, `bar_label`, `label_cells`, the crosshair's readout, pie labels and percentages, category names, an axis's offset label — set math at `1.5 * font_size`, which gives its letters the height of `Text`'s |
| MT-3 | Labels that are otherwise `MathTex` — axis titles, `get_graph_label`, a colorbar's label, the T and secant labels, tick labels from a formatter or `set_ticks` — raised a LaTeX error on `$`. They now set it as `Tex` at the same `font_size`. Dollars inside `\text{...}` belong to the math around them and do not count here |
| MT-4 | A label made from a format, such as `fmt="$y = {:.1f}$"`, is set again with LaTeX when its value changes |
| MT-5 | Options only `Text` has (`font`, `weight`, `slant`, ...) are left out for a label with math, so labels with and without it can share one style |
| MT-6 | Letters outside ASCII work beside math, as in `"prędkość $v$"`: Manim's default LaTeX template lacks them, so such a label adds the T1 font encoding to it. A template the user has changed is left alone |
