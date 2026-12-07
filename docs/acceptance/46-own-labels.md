# Acceptance table — task 46, your own labels and objects

**Status: Living until task 46 merges, then Record.** Written 2026-12-04 on the
maintainer's word: it must be possible to pass one's own function that makes a label or
an object. It applies ADR 0004 §9, *a hook where a rule decides*, to the places that still
took only strings. Rows marked *(default taken)* stand unless vetoed.

```python
ax.plot(np.sin, label=MathTex(r"\sin x", color=RED, font_size=30))
ax.legend(
    label_constructor=lambda s: MathTex(s, font_size=30),
    handle_constructor=lambda artist: Square(0.2, color=artist.get_color()),
)
ax.x.set_formatter(lambda x: Star(color=RED).scale(0.2) if x == 2 else f"{x:g}")
ax.bar_label(bars, fmt=lambda h: DecimalNumber(h, color=GREEN if h > 0 else RED))
ax.scatter(xs, ys, marker=lambda x, y: Dot() if y > 0 else Square(0.1))
```

## OW — own labels and objects

| ID | Row |
|---|---|
| OW-1 | An object the user makes is drawn as it was made: its size and the colours and opacity of its parts are kept, and the library only places it. The user's object itself is not changed or moved where the library needs its own copy (legend, bar, pie, cell and tick labels, markers) *(default taken)* |
| OW-2 | A label may be a `VMobject` as well as a string: `label=` and `set_label` of every artist (shown by the legend), `bar_label(labels=...)` and `PieChart(labels=...)`, where strings and objects may be mixed. `get_label()` returns what was given. Anything else raises `TypeError` naming `label` |
| OW-3 | `fmt=` may be a function of the value, returning a string (MT-1 applies to it) or a `VMobject`: `bar_label` and `label_cells` pass the value, `end_label` passes y, `crosshair` passes x and y. `PieChart(autopct=...)` already took a function of the percentage and may now return a `VMobject`. The function is called again when the value changes, and its new object replaces the old one in place |
| OW-4 | `Axis.set_formatter(function)` may return a `VMobject` for a tick, mixed freely with strings. A tick's object is kept while its value and the formatter stay the same |
| OW-5 | `Legend` and `ax.legend` take `label_constructor`, a function from a label's string to a `VMobject`, under Manim's name for it, and `handle_constructor`, a function from the artist to the `VMobject` drawn beside its label. A label that is an object already (OW-2) does not go through `label_constructor`. `merge` and `split` keep the objects |
| OW-6 | `ax.scatter(marker=function)`: the function gets a point's coordinates and returns the `Mobject` drawn there. `s` and `c` apply on top as for any custom marker |
| OW-7 | Every leaf of a legend stays a library `Leaf` (LG-7), and labels made by functions follow their bars, cells, curves and axes as string labels do |

## CP — copying axes that have a legend

| ID | Row |
|---|---|
| CP-1 | `self.play(Create(curve), FadeIn(ax))` works when `ax` has a legend; it raised `AttributeError: ... '_ranges'`. A copied legend entry refers to the original artist, or to its copy when that was copied along with it, and never copies the artist by itself |
