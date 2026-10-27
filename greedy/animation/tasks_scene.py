"""Silent backward task scheduling, with the movie clip's exact visual style."""

import json
from pathlib import Path

from manim import (
    BLACK, BLUE_C, GREEN_C, GREY_B, GREY_D, WHITE, YELLOW,
    UP, PI, Create, FadeIn, FadeOut, Indicate, LaggedStart,
    Rectangle, Scene, SurroundingRectangle, Swap, TransformFromCopy,
    VGroup, Write,
)

from scene import label, math
from tasks_model import TASKS, build_trace, proof_cases, trace_data


class TasksAndDeadlines(Scene):
    """Fill days 3, 2, 1 using a persistent maximum-reward pool, then exchange."""

    DAY_X = {1: -3.4, 2: 0.0, 3: 3.4}
    SLOT_Y = -1.35
    POOL_Y = 0.25

    def caption(self, text, color=WHITE):
        return label(text, size=31, color=color).move_to([0, -3.24, 0])

    def say(self, text, color=WHITE):
        following = self.caption(text, color)
        self.play(FadeOut(self.note), FadeIn(following), run_time=0.5)
        self.note = following

    def mark(self, name, **values):
        self.chapters.append({"name": name, "time": round(self.time, 3), **values})

    def input_task(self, task, x):
        result = math(task.name, "(", str(task.deadline), ",", str(task.reward), ")", size=32)
        return result.set_color(BLUE_C).move_to([x, 1.62, 0])

    def pool_task(self, task, x):
        return math(task.name, "(", str(task.deadline), ",", str(task.reward), ")", size=36).set_color(BLUE_C).move_to([x, self.POOL_Y, 0])

    def scheduled_task(self, task, day, color=GREEN_C, y=None):
        return math(task.name, ":", str(task.reward), size=35).set_color(color).move_to(
            [self.DAY_X[day], self.SLOT_Y if y is None else y, 0]
        )

    def pool_heading(self, day):
        return label(rf"Available for day {day}: $d\ge {day}$", size=30).move_to([0, 0.92, 0])

    def reward(self, values):
        if not values:
            value = r"\text{Total reward: }0"
        elif len(values) == 1:
            value = rf"\text{{Total reward: }}{values[0]}"
        else:
            value = r"\text{Total reward: }" + "+".join(map(str, values)) + "=" + str(sum(values))
        return math(value, size=36).move_to([0, -2.42, 0])

    def construct(self):
        self.camera.background_color = BLACK
        self.chapters = []
        trace = build_trace()
        tasks = {task.name: task for task in TASKS}

        title = label("Tasks and deadlines", size=48).move_to([0, 3.25, 0])
        subtitle = label("One day per task. Maximize total reward.", size=29, color=GREY_B).move_to([0, 2.64, 0])
        legend = label(r"$(d,r)$: deadline, reward", size=26, color=GREY_B).move_to([0, 2.14, 0])
        source = {task.name: self.input_task(task, x) for task, x in zip(TASKS, (-4.65, -1.55, 1.55, 4.65))}
        self.note = self.caption("Each task may finish on or before its deadline.")
        self.play(Write(title), run_time=1.3)
        self.play(FadeIn(subtitle), FadeIn(legend), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(t) for t in source.values()], lag_ratio=0.2), FadeIn(self.note), run_time=1.5)
        self.wait(2.5)

        slots = {day: Rectangle(width=2.8, height=0.9, stroke_color=GREY_D, stroke_width=2).move_to([x, self.SLOT_Y, 0]) for day, x in self.DAY_X.items()}
        days = {day: label(f"Day {day}", size=29, color=GREY_B).move_to([x, -0.64, 0]) for day, x in self.DAY_X.items()}
        self.play(Create(VGroup(*slots.values())), FadeIn(VGroup(*days.values())), run_time=1.0)
        total = self.reward([])
        self.play(Write(total), run_time=0.7)
        self.say("Fill the days from right to left.")
        self.wait(2)
        self.mark("setup")

        pool = {}
        heading = self.pool_heading(3)
        self.play(FadeIn(heading), slots[3].animate.set_stroke(YELLOW, width=3), days[3].animate.set_color(YELLOW), run_time=0.8)
        for name, x in (("A", -1.75), ("B", 1.75)):
            pool[name] = self.pool_task(tasks[name], x)
        self.play(*[TransformFromCopy(source[name], token) for name, token in pool.items()], run_time=1.5)
        self.play(source["A"].animate.set_opacity(0.16), source["B"].animate.set_opacity(0.16), run_time=0.5)
        self.mark("day_3_pool", available=[task.name for task in trace[0].available])
        self.say("C cannot use day 3: its deadline is 2.")
        self.play(Indicate(source["C"][2], color=YELLOW, scale_factor=1), run_time=1.0)
        self.wait(2.5)

        chosen = SurroundingRectangle(pool["A"], color=YELLOW, buff=0.15)
        self.play(Create(chosen), pool["A"].animate.set_color(YELLOW), run_time=0.7)
        self.say("Choose A: 40 is the largest available reward.")
        self.wait(1.5)
        scheduled = {3: self.scheduled_task(tasks["A"], 3)}
        self.play(TransformFromCopy(pool["A"], scheduled[3]), FadeOut(pool["A"]), FadeOut(chosen), run_time=1.6)
        del pool["A"]
        updated = self.reward([40])
        self.play(FadeOut(total), FadeIn(updated), slots[3].animate.set_stroke(GREEN_C), days[3].animate.set_color(GREEN_C), run_time=0.6)
        total = updated
        self.mark("day_3_filled", task="A", total=40)
        self.wait(2)

        next_heading = self.pool_heading(2)
        self.play(FadeOut(heading), FadeIn(next_heading), slots[2].animate.set_stroke(YELLOW, width=3), days[2].animate.set_color(YELLOW), run_time=0.8)
        heading = next_heading
        pool["C"] = self.pool_task(tasks["C"], -1.75)
        self.play(TransformFromCopy(source["C"], pool["C"]), run_time=1.3)
        self.play(source["C"].animate.set_opacity(0.16), run_time=0.4)
        self.say("Add C. Keep the unused task B in the pool.")
        self.mark("day_2_pool", available=[task.name for task in trace[1].available])
        self.wait(2.7)
        chosen = SurroundingRectangle(pool["C"], color=YELLOW, buff=0.15)
        self.play(Create(chosen), pool["C"].animate.set_color(YELLOW), run_time=0.6)
        self.say("Choose C: 70 is better than 30.")
        self.wait(1.3)
        scheduled[2] = self.scheduled_task(tasks["C"], 2)
        self.play(TransformFromCopy(pool["C"], scheduled[2]), FadeOut(pool["C"]), FadeOut(chosen), run_time=1.5)
        del pool["C"]
        updated = self.reward([40, 70])
        self.play(FadeOut(total), FadeIn(updated), slots[2].animate.set_stroke(GREEN_C), days[2].animate.set_color(GREEN_C), run_time=0.6)
        total = updated
        self.mark("day_2_filled", task="C", total=110)
        self.wait(2)

        next_heading = self.pool_heading(1)
        self.play(FadeOut(heading), FadeIn(next_heading), slots[1].animate.set_stroke(YELLOW, width=3), days[1].animate.set_color(YELLOW), run_time=0.8)
        heading = next_heading
        pool["D"] = self.pool_task(tasks["D"], -1.75)
        self.play(TransformFromCopy(source["D"], pool["D"]), run_time=1.3)
        self.play(source["D"].animate.set_opacity(0.16), run_time=0.4)
        self.say("B still fits: a deadline is the last allowed day.")
        self.play(Indicate(pool["B"][2], color=YELLOW, scale_factor=1), run_time=1)
        self.mark("day_1_pool", available=[task.name for task in trace[2].available])
        self.wait(3)
        chosen = SurroundingRectangle(pool["B"], color=YELLOW, buff=0.15)
        self.play(Create(chosen), pool["B"].animate.set_color(YELLOW), run_time=0.6)
        self.say("Choose B: 30 is better than 10.")
        self.wait(1.4)
        scheduled[1] = self.scheduled_task(tasks["B"], 1)
        self.play(TransformFromCopy(pool["B"], scheduled[1]), FadeOut(pool["B"]), FadeOut(chosen), run_time=1.5)
        del pool["B"]
        updated = self.reward([40, 70, 30])
        self.play(FadeOut(total), FadeIn(updated), slots[1].animate.set_stroke(GREEN_C), days[1].animate.set_color(GREEN_C), run_time=0.6)
        total = updated
        self.mark("schedule_complete", schedule={"1": "B", "2": "C", "3": "A"}, total=140)
        self.wait(2)
        self.say("All days are filled. D is left unused.")
        self.play(pool["D"].animate.set_color(GREY_B).set_opacity(0.4), run_time=0.7)
        self.wait(2.5)

        # A small exchange proof follows the trace, with the day slots fixed.
        proof_subtitle = label("Why is the best available choice safe?", size=29, color=GREY_B).move_to(subtitle)
        self.play(FadeOut(legend), FadeOut(VGroup(*source.values())), FadeOut(heading), FadeOut(pool["D"]),
                  FadeOut(subtitle), FadeIn(proof_subtitle), run_time=0.8)
        self.say("Suppose an optimal schedule puts A earlier and B on day 3.")
        self.play(FadeOut(scheduled[1]), FadeOut(scheduled[2]), FadeOut(scheduled[3]),
                  VGroup(*slots.values()).animate.shift(1.35 * UP),
                  VGroup(*days.values()).animate.shift(1.35 * UP), run_time=1)
        alternative = {
            1: self.scheduled_task(tasks["A"], 1, YELLOW, y=0),
            2: self.scheduled_task(tasks["C"], 2, GREEN_C, y=0),
            3: self.scheduled_task(tasks["B"], 3, BLUE_C, y=0),
        }
        deadlines = math(r"1\le3\le d(B)", size=34).move_to([0, 2.0, 0])
        self.play(FadeIn(VGroup(*alternative.values())), Write(deadlines), run_time=1)
        self.mark("exchange_before", schedule={"1": "A", "2": "C", "3": "B"}, total=140)
        self.wait(3)
        self.say("Swap A into day 3. B still fits on day 1.")
        self.play(FadeOut(VGroup(*days.values())), run_time=0.25)
        self.play(Swap(alternative[1], alternative[3], path_arc=PI / 2), run_time=2.8)
        self.play(FadeIn(VGroup(*days.values())), alternative[1].animate.set_color(GREEN_C),
                  alternative[3].animate.set_color(GREEN_C), run_time=0.6)
        self.mark("exchange_after", schedule={"1": "B", "2": "C", "3": "A"}, total=140)
        self.say("Same tasks, same reward, still feasible.", GREEN_C)
        self.wait(3)

        # Show the absent-task case separately, without an unrelated total or
        # the already-scheduled A from the first case remaining on screen.
        self.say("Other case: suppose A were unused.")
        calendar = VGroup(*slots.values(), *days.values(), *alternative.values())
        self.play(FadeOut(calendar), FadeOut(total), FadeOut(deadlines), run_time=0.7)
        unused = self.pool_task(tasks["A"], -2.6).move_to([-2.6, 0, 0]).set_color(YELLOW)
        unused_label = label("Unused", size=29, color=YELLOW).move_to([-2.6, 0.76, 0])
        replacement_slot = Rectangle(width=2.8, height=0.9, stroke_color=BLUE_C, stroke_width=2).move_to([2.6, 0, 0])
        replacement_day = label("Day 3", size=29, color=GREY_B).move_to([2.6, 0.76, 0])
        old_task = self.scheduled_task(tasks["B"], 3, BLUE_C, y=0).move_to([2.6, 0, 0])
        replacement_deadline = math(r"d(A)=3\ge3", size=34).move_to([0, 1.8, 0])
        comparison = math("40", ">", "30", size=38).move_to([0, -1.35, 0])
        comparison[0].set_color(YELLOW)
        comparison[2].set_color(BLUE_C)
        self.play(FadeIn(VGroup(unused, unused_label, replacement_slot, replacement_day, old_task)),
                  Write(replacement_deadline), FadeIn(comparison), run_time=0.8)
        self.mark("replacement_before", day=3, old_task="B", unused_task="A", gain=10)
        self.wait(1.5)
        self.say("A fits day 3 and has a higher reward: 40 beats 30.")
        new_task = self.scheduled_task(tasks["A"], 3, GREEN_C, y=0).move_to([2.6, 0, 0])
        self.play(TransformFromCopy(unused, new_task), FadeOut(unused), FadeOut(unused_label), FadeOut(old_task),
                  replacement_slot.animate.set_stroke(GREEN_C), run_time=1.6)
        self.mark("replacement_after", day=3, task="A", gain=10)
        self.say("The other days stay fixed. The reward increases.", GREEN_C)
        self.wait(2.5)
        self.say("Return to the greedy schedule: total reward 140.")
        self.play(FadeOut(VGroup(replacement_slot, replacement_day, new_task,
                                replacement_deadline, comparison)), run_time=0.6)
        self.play(FadeIn(calendar), FadeIn(total), run_time=0.7)
        takeaway = label("Move backward. Keep all unused eligible tasks.", size=33).move_to([0, -1.12, 0])
        self.play(Write(takeaway), run_time=1.3)
        self.say("Choose the maximum reward from the available pool.", GREEN_C)
        self.mark("takeaway")
        self.wait(5)

        destination = Path(self.renderer.file_writer.movie_file_path).with_suffix(".chapters.json")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps({
            "duration": round(self.time, 3), "audio": False,
            "style": "Black; Computer Modern; classic BLUE_C, YELLOW, GREEN_C",
            "tasks": [{"name": t.name, "deadline": t.deadline, "reward": t.reward} for t in TASKS],
            "chapters": self.chapters, "trace": trace_data(), "proof_cases": proof_cases(),
        }, indent=2) + "\n")
