"""Silent, classic 3b1b-style explanation of the interval exchange argument.

Render from this directory with the existing lecture Manim environment:
    PYTHONPATH=. /path/to/manim -qh --fps 30 --disable_caching \
        --media_dir media scene.py GreedyExchange
"""

import json
from pathlib import Path

from manim import (
    BLACK, BLUE_C, GREEN_C, GREY_B, GREY_D, WHITE, YELLOW,
    DOWN, RIGHT, UP, BraceBetweenPoints, Create, DashedLine,
    FadeIn, FadeOut, Indicate, LaggedStart, Line, MathTex,
    Rectangle, Scene, Tex, TexTemplateLibrary,
    TransformFromCopy, VGroup, Write, config,
)

from model import GREEDY, ORIGINAL, build_exchanges


config.background_color = BLACK
config.frame_height = 8
config.frame_width = 128 / 9
TEMPLATE = TexTemplateLibrary.threeb1b


def label(value, size=30, color=WHITE, max_width=12.6):
    text = Tex(value, tex_template=TEMPLATE, font_size=size, color=color)
    if text.width > max_width:
        text.scale_to_fit_width(max_width)
    return text


def math(*parts, size=34):
    return MathTex(*parts, tex_template=TEMPLATE, font_size=size)


class GreedyExchange(Scene):
    """An optimal schedule can be transformed to begin with each greedy choice."""

    X0 = -4.65
    UNIT = 0.89
    OPT_Y = 0.65
    GREEDY_Y = -0.90
    BAR_HEIGHT = 0.58

    def x(self, time):
        return self.X0 + self.UNIT * time

    def bar(self, movie, y, color):
        body = Rectangle(
            width=self.UNIT * (movie.finish - movie.start),
            height=self.BAR_HEIGHT,
            stroke_color=color, stroke_width=2.5,
            fill_color=color, fill_opacity=0.27,
        ).move_to([(self.x(movie.start) + self.x(movie.finish)) / 2, y, 0])
        name = math(movie.name, size=30).set_color(color).move_to(body)
        return VGroup(body, name)

    def caption(self, value, color=WHITE):
        return label(value, size=31, color=color).move_to([0, -3.23, 0])

    def say(self, value, color=WHITE, run_time=0.5):
        new = self.caption(value, color)
        self.play(FadeOut(self.note), FadeIn(new), run_time=run_time)
        self.note = new

    def mark(self, name, **data):
        self.marks.append({"name": name, "time": round(self.time, 3), **data})

    def construct(self):
        self.camera.background_color = BLACK
        self.marks = []
        exchanges = build_exchanges()

        title = label("Why earliest finish?", size=48).move_to([0, 3.20, 0])
        subtitle = label("Watch as many non-overlapping movies as possible.", size=29, color=GREY_B)
        subtitle.move_to([0, 2.58, 0])
        self.play(Write(title), run_time=1.5)
        self.play(FadeIn(subtitle), run_time=0.7)
        self.wait(2)
        self.mark("setup")

        axis = VGroup(Line([self.x(0), 1.65, 0], [self.x(11), 1.65, 0], color=GREY_D))
        for t in range(12):
            axis.add(Line([self.x(t), 1.58, 0], [self.x(t), 1.72, 0], color=GREY_B, stroke_width=1.2))
            axis.add(math(str(t), size=22).set_color(GREY_B).move_to([self.x(t), 1.98, 0]))
        optimal_label = label("Optimal", size=28, color=BLUE_C).move_to([-5.90, self.OPT_Y, 0])
        greedy_label = label("Greedy", size=28, color=YELLOW).move_to([-5.90, self.GREEDY_Y, 0])
        bars = [self.bar(movie, self.OPT_Y, BLUE_C) for movie in ORIGINAL]
        self.note = self.caption("Start with any optimal schedule.")
        self.play(Create(axis), FadeIn(optimal_label), FadeIn(self.note), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(bar, shift=0.12 * UP) for bar in bars], lag_ratio=0.25), run_time=1.6)
        self.wait(3)

        choice = self.bar(GREEDY[0], self.GREEDY_Y, YELLOW)
        self.play(FadeIn(greedy_label), Create(choice), run_time=1.1)
        self.say("The greedy movie finishes earliest.")
        self.wait(2.8)
        self.mark("compare_first", schedule=exchanges[0]["before"])

        old_finish = DashedLine([self.x(4), -1.32, 0], [self.x(4), 1.44, 0], color=BLUE_C, stroke_width=1.5)
        new_finish = DashedLine([self.x(3), -1.32, 0], [self.x(3), 1.44, 0], color=YELLOW, stroke_width=2)
        comparison = math("f(g)", r"\le", "f(A)", size=38).move_to([0, -2.04, 0])
        comparison[0].set_color(YELLOW)
        comparison[2].set_color(BLUE_C)
        notation = label(r"$f$: finish time\qquad $s$: start time", size=25, color=GREY_B)
        notation.move_to([0, -2.62, 0])
        self.play(Create(old_finish), Create(new_finish), Write(comparison), FadeIn(notation), run_time=1.2)
        self.wait(3)
        self.say("Replace the first movie with the greedy movie.")
        replacement = self.bar(GREEDY[0], self.OPT_Y, YELLOW)
        self.play(FadeOut(bars[0]), TransformFromCopy(choice, replacement), run_time=2.4)
        bars[0] = replacement
        self.mark("first_swap", schedule=exchanges[0]["after"])
        self.wait(2.5)

        # The untouched suffix is kept at its original coordinates throughout.
        chain = math("f(g)", r"\le", "f(A)", r"\le", "s(B)", size=38).move_to([0, -2.04, 0])
        chain[0].set_color(YELLOW)
        chain[2].set_color(BLUE_C)
        chain[4].set_color(BLUE_C)
        free_space = BraceBetweenPoints(
            [self.x(3), 0.13, 0], [self.x(5), 0.13, 0], direction=DOWN,
            color=GREEN_C, buff=0.06,
        )
        self.play(FadeOut(comparison), FadeIn(chain), Create(free_space), run_time=0.9)
        self.say("Every later movie still fits.")
        self.play(
            Indicate(bars[1], color=GREEN_C, scale_factor=1),
            Indicate(bars[2], color=GREEN_C, scale_factor=1),
            run_time=1.4,
        )
        self.wait(4)
        same_count = label("Same count. Still optimal.", size=33, color=GREEN_C).move_to([0, -2.62, 0])
        self.play(FadeOut(notation), FadeIn(same_count), run_time=0.7)
        self.wait(3)
        self.mark("first_proof_complete")

        self.play(FadeOut(chain), FadeOut(same_count), FadeOut(free_space),
                  FadeOut(old_finish), FadeOut(new_finish), run_time=0.6)
        self.say("Fix this choice. Repeat on the remaining intervals.")
        self.play(bars[0].animate.set_color(GREEN_C), choice.animate.set_opacity(0.16), run_time=0.8)
        frontier = DashedLine([self.x(3), -1.40, 0], [self.x(3), 1.42, 0], color=GREEN_C, stroke_width=2)
        self.play(Create(frontier), run_time=0.7)
        self.wait(2.5)
        self.mark("remaining_problem")

        # Repeat with h; the committed green prefix and C never move.
        next_choice = self.bar(GREEDY[1], self.GREEDY_Y, YELLOW)
        self.play(FadeIn(next_choice), run_time=0.8)
        second_chain = math("f(h)", r"\le", "f(B)", r"\le", "s(C)", size=38).move_to([0, -2.04, 0])
        second_chain[0].set_color(YELLOW)
        second_chain[2].set_color(BLUE_C)
        second_chain[4].set_color(BLUE_C)
        self.play(Write(second_chain), run_time=0.9)
        self.wait(2.5)
        second_replacement = self.bar(GREEDY[1], self.OPT_Y, YELLOW)
        self.play(FadeOut(bars[1]), TransformFromCopy(next_choice, second_replacement), run_time=1.9)
        bars[1] = second_replacement
        self.mark("second_swap", schedule=exchanges[1]["after"])
        self.say("Again: same count, and the rest still fits.")
        self.wait(2.8)
        self.play(FadeOut(second_chain), bars[1].animate.set_color(GREEN_C),
                  next_choice.animate.set_opacity(0.16),
                  frontier.animate.shift(self.UNIT * 3 * RIGHT), run_time=1)
        self.wait(1)

        last_choice = self.bar(GREEDY[2], self.GREEDY_Y, YELLOW)
        self.play(FadeIn(last_choice), run_time=0.8)
        final_comparison = math("f(i)", r"\le", "f(C)", size=38).move_to([0, -2.04, 0])
        final_comparison[0].set_color(YELLOW)
        final_comparison[2].set_color(BLUE_C)
        self.play(Write(final_comparison), run_time=0.8)
        self.wait(1.6)
        final_replacement = self.bar(GREEDY[2], self.OPT_Y, YELLOW)
        self.play(FadeOut(bars[2]), TransformFromCopy(last_choice, final_replacement), run_time=1.8)
        bars[2] = final_replacement
        self.mark("third_swap", schedule=exchanges[2]["after"])
        self.play(bars[2].animate.set_color(GREEN_C), run_time=0.7)
        self.say("The greedy schedule has the same optimal count.", GREEN_C)
        self.wait(3)

        self.play(FadeOut(final_comparison), FadeOut(frontier), FadeOut(choice),
                  FadeOut(next_choice), FadeOut(last_choice), FadeOut(greedy_label),
                  FadeOut(optimal_label), FadeOut(subtitle), run_time=0.8)
        answer = label("An optimal schedule can start with the greedy choice.", size=34)
        answer.move_to([0, -1.25, 0])
        repeat = label("Repeat the exchange on the remaining intervals.", size=30, color=GREY_B)
        repeat.move_to([0, -1.95, 0])
        self.play(Write(answer), run_time=1.6)
        self.play(FadeIn(repeat), run_time=0.7)
        self.mark("takeaway")
        self.wait(5)

        self.duration = round(self.time, 3)
        destination = Path(config.media_dir) / "GreedyExchange.chapters.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps({
            "duration": self.duration,
            "audio": False,
            "style": "Black; Computer Modern; classic BLUE_C, YELLOW, GREEN_C",
            "chapters": self.marks,
            "exchanges": exchanges,
        }, indent=2) + "\n")
