"""The user's own labels and objects, rows OW and CP of
`docs/acceptance/46-own-labels.md`.

The oracle is the user's object: what is drawn must have its size and its colours.
"""

from __future__ import annotations

import copy
from typing import Any

import numpy as np
import pytest
from manim import (
    BLUE,
    GREEN,
    RED,
    RIGHT,
    Circle,
    Create,
    Dot,
    FadeIn,
    MathTex,
    Scene,
    Square,
    Tex,
    ValueTracker,
    VGroup,
    tempconfig,
)

import manim_plots as mp
from manim_plots.mobjects.leaves import Leaf

from .helpers import RUN


def axes() -> Any:
    return mp.Axes(x_range=(0, 4, 1), y_range=(0, 4, 1), x_length=6, y_length=4)


def drawn(mob: Any) -> list[Any]:
    return [m for m in mob.family_members_with_points() if len(m.points)]


def assert_drawn_as(label: Any, made: Any) -> None:
    assert len(drawn(label)) == len(drawn(made))
    assert label.width == pytest.approx(made.width, abs=1e-4)
    assert label.height == pytest.approx(made.height, abs=1e-4)
    for ours, theirs in zip(drawn(label), drawn(made), strict=True):
        assert ours.get_fill_color() == theirs.get_fill_color()
        assert ours.get_fill_opacity() == pytest.approx(theirs.get_fill_opacity())
        assert ours.get_stroke_color() == theirs.get_stroke_color()
        assert ours.get_stroke_width() == pytest.approx(theirs.get_stroke_width())


def two_colours(scale: float = 1.0) -> Any:
    """Make an object whose parts differ, with points of its own on one of them."""
    parts = VGroup(Dot(color=RED), Square(0.3, color=BLUE)).arrange(RIGHT)
    return parts.scale(scale)


def by_value(*values: float) -> Any:
    """Make an object whose size and colour follow the value."""
    last = values[-1]
    return Circle(0.1 * last, color=GREEN if last > 2 else RED, fill_opacity=0.5)


# --- OW-2 ----------------------------------------------------------------------------


def test_ow2_an_artists_label_may_be_an_object():
    ax = axes()
    made = two_colours()
    before = made.get_center().copy()
    curve = ax.plot(lambda x: x / 2, label=made)
    dots = ax.scatter([1], [1], label="dots")
    assert curve.get_label() is made
    legend = ax.legend()
    assert_drawn_as(legend.entries[0].label, made)
    np.testing.assert_allclose(made.get_center(), before)
    assert all(isinstance(m, Leaf) for m in drawn(legend))
    curve.set_label(MathTex("x"))
    assert_drawn_as(ax.legend().entries[0].label, MathTex("x"))
    assert dots.get_label() == "dots"


def test_ow2_bar_labels_mix_strings_and_objects():
    ax = axes()
    bars = ax.bar([1, 2], [1, 2])
    made = two_colours()
    labels = ax.bar_label(bars, [made, "$b$"])
    assert_drawn_as(labels[0], made)
    assert len(drawn(labels[1])) == 1
    assert labels[0].get_bottom()[1] == pytest.approx(ax.c2p(1, 1)[1] + 0.1, abs=1e-6)
    bars.set_data(x=[1, 2], height=[3, 2])
    assert labels[0].get_bottom()[1] == pytest.approx(ax.c2p(1, 3)[1] + 0.1, abs=1e-6)
    assert_drawn_as(labels[0], made)


def test_ow2_pie_labels_mix_strings_and_objects():
    made = two_colours()
    chart = mp.PieChart([1, 2], labels=[made, "b"])
    assert chart.texts is not None
    assert_drawn_as(chart.texts[0], made)


@pytest.mark.parametrize("label", [3, ["a"], lambda: "a"])
def test_ow2_anything_else_raises(label):
    with pytest.raises(TypeError, match="label"):
        axes().plot(np.sin, label=label)


def test_ow2_a_fixed_bar_label_keeps_a_colour_set_later():
    ax = axes()
    bars = ax.bar([1, 2], [1, 2])
    labels = ax.bar_label(bars, [two_colours(), "b"])
    labels.set_color(GREEN)
    bars.set_data(x=[1, 2], height=[3, 3])
    labels.update()
    assert {m.get_fill_color() for m in drawn(labels)} == {GREEN}


def test_ow2_an_end_label_is_the_users_own_object():
    ax = axes()
    made = two_colours()
    assert ax.end_label(ax.plot(lambda x: x / 2), made) is made
    assert_drawn_as(made, two_colours())


# --- OW-3 ----------------------------------------------------------------------------


def test_ow3_a_bar_labels_function_gets_the_height():
    ax = axes()
    bars = ax.bar([1, 2], [1, 3])
    labels = ax.bar_label(bars, fmt=by_value)
    assert_drawn_as(labels[0], by_value(1))
    assert_drawn_as(labels[1], by_value(3))
    first = labels[0]
    bars.set_data(x=[1, 2], height=[3.5, 3])
    labels.update()
    assert labels[0] is first
    assert_drawn_as(first, by_value(3.5))
    assert first.get_bottom()[1] == pytest.approx(ax.c2p(1, 3.5)[1] + 0.1, abs=1e-6)


def test_ow3_a_function_may_return_a_string():
    ax = axes()
    bars = ax.bar([1], [2])
    (label,) = ax.bar_label(bars, fmt=lambda h: f"$h_{{{h:g}}}$")
    assert_drawn_as(label, Tex("$h_{2}$", font_size=36))


def test_ow3_cell_labels():
    plot = axes().imshow([[1.0, 3.0]])
    labels = plot.label_cells(fmt=by_value)
    assert_drawn_as(labels[0], by_value(1))
    assert_drawn_as(labels[1], by_value(3))
    # A new function replaces the labels, although no value changed.
    assert_drawn_as(plot.label_cells(fmt=two_colours)[1], two_colours(3))


def test_ow3_an_end_label_gets_y():
    ax = axes()
    curve = ax.plot(lambda x: 3 * x / 4)
    end = ax.end_label(curve, fmt=by_value)
    assert_drawn_as(end, by_value(3))
    assert end.get_left()[0] == pytest.approx(ax.c2p(4, 3)[0] + 0.15, abs=1e-4)


def test_ow3_a_crosshair_gets_x_and_y():
    ax = axes()
    t = ValueTracker(1)
    seen: list[tuple[float, float]] = []

    def readout(x: float, y: float) -> Any:
        seen.append((x, y))
        return by_value(x)

    cross = ax.crosshair(t, 2, fmt=readout)
    assert seen[0] == (1, 2)
    assert_drawn_as(cross.readout, by_value(1))
    t.set_value(3)
    cross.update()
    assert seen[-1] == (3, 2)
    assert_drawn_as(cross.readout, by_value(3))


def test_ow3_text_that_reads_the_same_is_not_made_again():
    ax = axes()
    t = ValueTracker(1)
    cross = ax.crosshair(t, 2)
    before = drawn(cross.readout)
    t.set_value(1.001)
    cross.update()
    assert all(a is b for a, b in zip(drawn(cross.readout), before, strict=True))
    t.set_value(1.5)
    cross.update()
    assert cross.readout.text == "(1.50, 2.00)"


def test_ow3_pie_percentages():
    chart = mp.PieChart([1, 3], autopct=lambda p: by_value(p / 25))
    assert chart.autotexts is not None
    assert_drawn_as(chart.autotexts[0], by_value(1))
    assert_drawn_as(chart.autotexts[1], by_value(3))
    chart.set_data([3, 1])
    assert_drawn_as(chart.autotexts[0], by_value(3))


# --- OW-4 ----------------------------------------------------------------------------


def test_ow4_a_tick_formatter_may_return_objects():
    ax = axes()
    ax.x.add_numbers()
    ax.x.set_formatter(lambda x: two_colours() if x == 2 else f"{x:g}")
    labels = {round(n.get_value()): n for n in ax.x.numbers}
    assert_drawn_as(labels[2], two_colours())
    assert len(drawn(labels[1])) == 1
    x = ax.c2p(2, 0)[0]
    assert labels[2].get_center()[0] == pytest.approx(x, abs=1e-6)
    ax.shift(RIGHT)
    assert labels[2].get_center()[0] == pytest.approx(x + 1, abs=1e-6)


def test_ow4_a_ticks_object_is_kept_through_a_range_change():
    ax = axes()
    ax.x.add_numbers()
    ax.x.set_formatter(lambda x: two_colours())
    before = {round(n.get_value()): drawn(n) for n in ax.x.numbers}
    ax.x.range = (0, 6)
    after = {round(n.get_value()): drawn(n) for n in ax.x.numbers}
    assert all(a is b for a, b in zip(before[2], after[2], strict=True))


# --- OW-5 ----------------------------------------------------------------------------


def test_ow5_a_legend_takes_functions_for_labels_and_handles():
    ax = axes()
    a = ax.plot(lambda x: x / 2, label=r"\frac{x}{2}", color=RED)
    b = ax.plot(lambda x: x / 4, label=two_colours())

    def label(text: str) -> Any:
        return MathTex(text, font_size=30, color=GREEN)

    def handle(artist: Any) -> Any:
        return Square(0.2, color=artist.get_color(), fill_opacity=1)

    legend = ax.legend(label_constructor=label, handle_constructor=handle)
    first, second = legend.entries
    assert (first.artist, second.artist) == (a, b)
    assert_drawn_as(first.label, label(r"\frac{x}{2}"))
    assert_drawn_as(first.handle, handle(a))
    assert_drawn_as(second.label, two_colours())
    assert all(isinstance(m, Leaf) for m in drawn(legend))
    for part, entry in zip(legend.split(), legend.entries, strict=True):
        assert_drawn_as(part.entries[0].label, entry.label)
        assert_drawn_as(part.entries[0].handle, entry.handle)
    free = mp.Legend(a, label_constructor=label, handle_constructor=handle)
    assert_drawn_as(free.entries[0].handle, handle(a))


# --- OW-6 ----------------------------------------------------------------------------


def test_ow6_a_marker_may_be_a_function_of_the_point():
    ax = axes()

    def marker(x: float, y: float) -> Any:
        return Dot(color=RED) if y > 1 else Square(0.1 * x, color=BLUE)

    dots = ax.scatter([1, 2, 3], [1, 2, 1], marker=marker, label="dots")
    for mob, (x, y) in zip(dots, [(1, 1), (2, 2), (3, 1)], strict=True):
        assert_drawn_as(mob, marker(x, y))
        np.testing.assert_allclose(mob.get_center(), ax.c2p(x, y), atol=1e-6)
    ax.shift(RIGHT)
    np.testing.assert_allclose(dots[0].get_center(), ax.c2p(1, 1), atol=1e-6)
    assert_drawn_as(ax.legend().entries[0].handle, marker(1, 1))


def test_ow6_without_points_the_function_is_not_called():
    def marker(x: float, y: float) -> Any:
        raise AssertionError

    with pytest.warns(mp.ManimPlotsWarning, match="empty"):
        assert len(axes().scatter([], [], marker=marker)) == 0


# --- CP-1 ----------------------------------------------------------------------------


def test_cp1_a_curve_is_created_while_its_axes_with_a_legend_fade_in():
    class Shot(Scene):
        def construct(self) -> None:
            ax = axes()
            curve = ax.plot(lambda x: x / 2, label="half")
            ax.legend()
            self.play(Create(curve), FadeIn(ax), run_time=0.2)
            assert ax.get_legend().entries[0].artist is curve

    with tempconfig(RUN):
        Shot().render()


def test_cp1_a_copied_entry_does_not_copy_its_artist():
    ax = axes()
    curve = ax.plot(lambda x: x / 2, label="half")
    ax.legend()
    assert ax.copy().get_legend().entries[0].artist is curve
    both = copy.deepcopy([curve, ax])
    assert both[1].get_legend().entries[0].artist is both[0]
