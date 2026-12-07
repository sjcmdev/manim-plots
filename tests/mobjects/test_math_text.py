"""Math in every label, rows MT of `docs/acceptance/45-math-text.md`.

The oracle is Manim's own `Tex`: a label must have its glyph count and its size.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
import pytest
from manim import BLUE, RED, MathTex, Tex, Text, ValueTracker, VGroup

import manim_plots as mp

MATH = r"$\frac{\alpha}{2}$ m"
PLAIN = "alpha"


def axes() -> Any:
    return mp.Axes(x_range=(0, 4, 1), y_range=(0, 4, 1), x_length=6, y_length=4)


def glyphs(label: Any) -> int:
    return len([m for m in label.family_members_with_points() if len(m.points)])


def assert_set_as(label: Any, native: Any) -> None:
    assert glyphs(label) == glyphs(native)
    assert label.width == pytest.approx(native.width, abs=1e-4)
    assert label.height == pytest.approx(native.height, abs=1e-4)


def legend(s: str) -> Any:
    ax = axes()
    _curve = ax.plot(np.sin, label=s)
    return ax.legend().entries[0].label


def annotate(s: str) -> Any:
    return axes().annotate(s, (1, 1)).text


def end_label(s: str) -> Any:
    ax = axes()
    return ax.end_label(ax.plot(lambda x: x / 2), s)


def bar_label(s: str) -> Any:
    ax = axes()
    return ax.bar_label(ax.bar([1], [2]), [s])[0]


def pie_label(s: str) -> Any:
    texts = mp.PieChart([1, 2], labels=[s, "b"]).texts
    assert texts is not None
    return texts[0]


def text_3d(s: str) -> Any:
    return mp.ThreeDAxes().text(0, 0, 0, s, font_size=24)


def pie_percentage(s: str) -> Any:
    texts = mp.PieChart([1, 2], autopct=lambda _: s).autotexts
    assert texts is not None
    return texts[0]


TEXT: list[Callable[[str], Any]] = [
    legend,
    annotate,
    end_label,
    bar_label,
    pie_label,
    pie_percentage,
    text_3d,
]


@pytest.mark.parametrize("make", TEXT, ids=lambda f: f.__name__)
def test_mt2_a_text_label_sets_math_with_latex(make):
    assert_set_as(make(MATH), Tex(MATH, font_size=36))


@pytest.mark.parametrize("make", TEXT, ids=lambda f: f.__name__)
def test_mt1_a_text_label_without_math_is_unchanged(make):
    assert_set_as(make(PLAIN), Text(PLAIN, font_size=24))


def test_mt2_category_names():
    ax = axes()
    _bars = ax.bar([MATH, "b"], [1, 2])
    label = next(iter(ax.x.numbers))
    assert_set_as(label, Tex(MATH, font_size=1.5 * ax.x.font_size))


def test_mt2_the_offset_label():
    class Offset:
        def format_ticks(self, values: Any) -> Any:
            return mp.Labels([f"{v:g}" for v in values], offset=r"$\times 10^3$")

    ax = axes()
    ax.x.formatter = Offset()
    ax.x.add_numbers()
    size = 1.5 * ax.x.font_size
    assert_set_as(ax.x.offset_label, Tex(r"$\times 10^3$", font_size=size))
    first = ax.x.offset_label
    ax.x.add_numbers()
    assert ax.x.offset_label is first  # re-made only when the string changes (DT-5)


MATHTEX: dict[str, Callable[[Any, str], Any]] = {
    "x title": lambda ax, s: ax.get_x_axis_label(s),
    "y title": lambda ax, s: ax.get_axis_labels("x", s)[1],
    "graph": lambda ax, s: ax.get_graph_label(ax.plot(lambda x: x / 2), s, x_val=1),
}


@pytest.mark.parametrize("name", list(MATHTEX))
def test_mt3_a_math_label_accepts_dollars(name):
    assert_set_as(MATHTEX[name](axes(), MATH), Tex(MATH))


def test_mt3_a_z_title_accepts_dollars():
    label = mp.ThreeDAxes().get_axis_labels("x", "y", MATH)[2]
    assert glyphs(label) == glyphs(Tex(MATH))


def test_mt3_a_colorbar_label_accepts_dollars():
    ax = axes()
    bar = mp.Colorbar(ax, colorscale="viridis", vmin=0, vmax=1, label=MATH)
    assert glyphs(bar.submobjects[-1]) == glyphs(Tex(MATH))


def test_mt3_tick_labels_accept_dollars():
    ax = axes()
    ax.x.set_ticks([(1, MATH)])
    ax.x.add_numbers()
    (label,) = ax.x.numbers
    assert_set_as(label, Tex(MATH, font_size=ax.x.font_size))


def test_mt3_dollars_inside_text_stay_in_math_mode():
    label = axes().get_x_axis_label(r"x^2 \text{ for $n$}")
    assert glyphs(label) == 6


def test_mt4_a_format_with_math_follows_its_value():
    ax = axes()
    bars = ax.bar([1], [2])
    (label,) = ax.bar_label(bars, fmt="$h = {:.1f}$")
    assert_set_as(label, Tex("$h = 2.0$", font_size=36))
    bars.set_data(x=[1], height=[3.5])
    label.update()
    assert_set_as(label, Tex("$h = 3.5$", font_size=36))


def test_mt4_an_end_label_and_a_crosshair_follow_their_values():
    ax = axes()
    t = ValueTracker(1)
    cross = ax.crosshair(t, 2, fmt="$x = {:.1f}, {:.1f}$")
    curve = ax.plot(lambda x: x / 2)
    end = ax.end_label(curve, fmt="$y = {:.1f}$")
    assert_set_as(end, Tex("$y = 2.0$", font_size=36))
    assert_set_as(cross.readout, Tex("$x = 1.0, 2.0$", font_size=36))
    t.set_value(3)
    cross.update()
    assert_set_as(cross.readout, Tex("$x = 3.0, 2.0$", font_size=36))


def test_mt4_cell_labels():
    ax = axes()
    plot = ax.imshow([[1.0, 2.0]])
    labels = plot.label_cells(fmt="${:.1f}$", font_size=24)
    assert_set_as(labels[0], Tex("$1.0$", font_size=36))
    assert_set_as(labels[1], Tex("$2.0$", font_size=36))


def test_mt5_text_only_options_are_left_out():
    chart = mp.PieChart(
        [1, 2], labels=[MATH, "b"], text_config={"weight": "BOLD", "font": "Arial"}
    )
    assert chart.texts is not None
    assert_set_as(chart.texts[0], Tex(MATH, font_size=36))


@pytest.mark.parametrize("make", [legend, annotate])
def test_mt6_letters_outside_ascii_beside_math(make):
    assert glyphs(make("prędkość $v$")) == 9


def test_mt6_an_axis_title_with_letters_outside_ascii():
    assert glyphs(axes().get_x_axis_label("prędkość $v$")) == 9


def test_mt1_a_label_given_as_a_mobject_keeps_its_colours():
    ax = axes()
    parts = VGroup(MathTex("a", color=RED), MathTex("b", color=BLUE)).arrange()
    end = ax.end_label(ax.plot(lambda x: x / 2), parts)
    seen = [m.get_fill_color() for m in end.family_members_with_points()]
    assert seen == [RED, BLUE]
    assert all(m.get_fill_opacity() == 1 for m in end.family_members_with_points())


def test_mt4_a_label_set_again_keeps_its_colour():
    ax = axes()
    bars = ax.bar([1], [2])
    (label,) = ax.bar_label(bars, fmt="$h = {:.1f}$")
    label.set_color(RED)
    bars.set_data(x=[1], height=[3.5])
    label.update()
    glyphs_now = label.family_members_with_points()
    assert {m.get_fill_color() for m in glyphs_now} == {RED}
