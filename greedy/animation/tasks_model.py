"""Unit-time deadline scheduling and independent checks for the animation.

Rewards are nonnegative. A task may occupy any positive integer day up to
and including its deadline, and each day holds at most one task.
"""

from dataclasses import asdict, dataclass
from heapq import heappop, heappush
from itertools import product


@dataclass(frozen=True)
class Task:
    name: str
    deadline: int
    reward: int


TASKS = (Task("A", 3, 40), Task("B", 3, 30), Task("C", 2, 70), Task("D", 1, 10))


@dataclass(frozen=True)
class Step:
    day: int
    added: tuple[Task, ...]
    available: tuple[Task, ...]
    chosen: Task | None
    remaining: tuple[Task, ...]
    total: int


def build_trace(tasks=TASKS):
    tasks = tuple(tasks)
    assert len({task.name for task in tasks}) == len(tasks)
    assert all(task.deadline >= 1 and task.reward >= 0 for task in tasks)
    ordered = sorted(tasks, key=lambda task: (-task.deadline, -task.reward, task.name))
    pending = 0
    pool = []
    total = 0
    trace = []
    for day in range(max((task.deadline for task in tasks), default=0), 0, -1):
        added = []
        while pending < len(ordered) and ordered[pending].deadline >= day:
            task = ordered[pending]
            heappush(pool, (-task.reward, task.name, task))
            added.append(task)
            pending += 1
        available = tuple(item[2] for item in sorted(pool))
        chosen = heappop(pool)[2] if pool else None
        if chosen is not None:
            total += chosen.reward
        remaining = tuple(item[2] for item in sorted(pool))
        trace.append(Step(day, tuple(added), available, chosen, remaining, total))
    return tuple(trace)


def optimal_reward(tasks, horizon=None):
    """Independent forward-day bitmask DP, used only to check the model."""
    tasks = tuple(tasks)
    if horizon is None:
        horizon = max((task.deadline for task in tasks), default=0)
    best = {0: 0}
    for day in range(1, horizon + 1):
        following = dict(best)  # Leaving a day empty is allowed.
        for mask, reward in best.items():
            for i, task in enumerate(tasks):
                if not mask & (1 << i) and day <= task.deadline:
                    new_mask = mask | (1 << i)
                    following[new_mask] = max(following.get(new_mask, 0), reward + task.reward)
        best = following
    return max(best.values())


def trace_data():
    return [asdict(step) for step in build_trace()]


def proof_cases():
    """Feasible witness schedules for the two illustrated exchange cases."""
    by_name = {task.name: task for task in TASKS}
    cases = [
        ("swap", {1: "A", 2: "C", 3: "B"}, {1: "B", 2: "C", 3: "A"}),
        ("replace", {1: "D", 2: "C", 3: "B"}, {1: "D", 2: "C", 3: "A"}),
    ]
    return [
        {
            "name": name,
            "before": before,
            "after": after,
            "before_reward": sum(by_name[job].reward for job in before.values()),
            "after_reward": sum(by_name[job].reward for job in after.values()),
        }
        for name, before, after in cases
    ]


def verify():
    trace = build_trace()
    assert [(s.day, s.chosen.name, s.total) for s in trace] == [(3, "A", 40), (2, "C", 110), (1, "B", 140)]
    assert [t.name for t in trace[1].available] == ["C", "B"]
    assert [t.name for t in trace[2].available] == ["B", "D"]
    assert trace[-1].remaining == (TASKS[3],)
    assert optimal_reward(TASKS) == 140
    # The swap preserves an optimal completion. The separate unused-task case
    # improves a candidate schedule, so such a candidate cannot be optimal.
    by_name = {task.name: task for task in TASKS}
    cases = proof_cases()
    for case in cases:
        for schedule in (case["before"], case["after"]):
            assert len(set(schedule.values())) == len(schedule)
            assert all(day <= by_name[name].deadline for day, name in schedule.items())
        assert case["after_reward"] >= case["before_reward"]
    assert cases[0]["before_reward"] == cases[0]["after_reward"] == 140
    assert "A" not in cases[1]["before"].values()
    assert cases[1]["before"][3] == "B" and cases[1]["after"][3] == "A"
    assert cases[1]["before"][1] == cases[1]["after"][1]
    assert cases[1]["before"][2] == cases[1]["after"][2]
    assert cases[1]["after_reward"] - cases[1]["before_reward"] == 40 - 30 == 10

    count = 0
    kinds = tuple(product(range(1, 4), range(3)))
    for n in range(5):
        for values in product(kinds, repeat=n):
            tasks = tuple(Task(chr(65 + i), deadline, reward) for i, (deadline, reward) in enumerate(values))
            optimum = optimal_reward(tasks)
            steps = build_trace(tasks)
            assert (steps[-1].total if steps else 0) == optimum
            selected = set()
            running = 0
            for step in steps:
                expected = {task for task in tasks if task not in selected and task.deadline >= step.day}
                assert set(step.available) == expected
                if step.chosen:
                    assert step.chosen in expected
                    assert step.chosen.reward == max(task.reward for task in expected)
                    selected.add(step.chosen)
                    running += step.chosen.reward
                assert step.total == running
                assert set(step.remaining) == expected - selected
                # Every fixed greedy suffix still admits an optimal completion.
                remaining = tuple(task for task in tasks if task not in selected)
                assert running + optimal_reward(remaining, step.day - 1) == optimum
            count += 1
    print(f"Verified {count:,} small task instances, optimal completions after every choice, and the displayed 140-reward schedule.")


if __name__ == "__main__":
    verify()
