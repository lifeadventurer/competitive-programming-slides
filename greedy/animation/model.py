"""The interval instance and exchanges displayed by the silent Manim clip."""

from dataclasses import asdict, dataclass
from itertools import combinations


@dataclass(frozen=True)
class Movie:
    name: str
    start: int
    finish: int


ORIGINAL = (Movie("A", 1, 4), Movie("B", 5, 7), Movie("C", 8, 10))
GREEDY = (Movie("g", 0, 3), Movie("h", 3, 6), Movie("i", 6, 9))
MOVIES = ORIGINAL + GREEDY


def feasible(schedule):
    ordered = sorted(schedule, key=lambda movie: (movie.start, movie.finish))
    return all(a.finish <= b.start for a, b in zip(ordered, ordered[1:]))


def greedy(movies):
    result = []
    for movie in sorted(movies, key=lambda movie: (movie.finish, movie.start)):
        if not result or movie.start >= result[-1].finish:
            result.append(movie)
    return tuple(result)


def optimal_schedules(movies):
    for count in range(len(movies), -1, -1):
        result = [s for s in combinations(movies, count) if feasible(s)]
        if result:
            return result
    raise AssertionError("The empty schedule is feasible")


def build_exchanges():
    assert greedy(MOVIES) == GREEDY
    assert len(ORIGINAL) == len(optimal_schedules(MOVIES)[0]) == 3
    schedule = list(ORIGINAL)
    exchanges = []
    for index, choice in enumerate(GREEDY):
        previous = tuple(schedule)
        replaced = schedule[index]
        boundary = schedule[index - 1].finish if index else float("-inf")
        remaining = [movie for movie in MOVIES if movie.start >= boundary]
        assert choice.finish == min(movie.finish for movie in remaining)
        assert choice.finish <= replaced.finish
        schedule[index] = choice
        assert feasible(schedule) and len(schedule) == 3
        if index + 1 < len(schedule):
            assert choice.finish <= replaced.finish <= schedule[index + 1].start
        exchanges.append({
            "index": index,
            "choice": asdict(choice),
            "replaced": asdict(replaced),
            "before": [asdict(movie) for movie in previous],
            "after": [asdict(movie) for movie in schedule],
        })
    return exchanges


def verify():
    build_exchanges()
    # Independently check the general first-exchange claim on every instance
    # formed from integer endpoints 0..4, including touching intervals and ties.
    universe = tuple(Movie(str(i), a, b) for i, (a, b) in enumerate(combinations(range(5), 2)))
    count = 0
    for mask in range(1 << len(universe)):
        instance = tuple(m for i, m in enumerate(universe) if mask & (1 << i))
        optima = optimal_schedules(instance)
        result = greedy(instance)
        assert len(result) == len(optima[0]) and feasible(result)
        if result:
            for optimum in optima:
                ordered = sorted(optimum, key=lambda movie: movie.start)
                exchanged = (result[0], *ordered[1:])
                assert feasible(exchanged)
                assert len(exchanged) == len(optimum)
        count += 1
    print(f"Verified {count} interval instances, all optimal first exchanges, and all 3 displayed swaps.")


if __name__ == "__main__":
    verify()
