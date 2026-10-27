# Greedy animations

Silent Manim clips for live teaching, using the same black background,
Computer Modern typography, and classic 3b1b colors.

## Movie Festival: the exchange argument

A silent, 68-second, 1080p/30 fps Manim short in 16:9 for live teaching. The clip
transforms an optimal three-movie schedule into the earliest-finish greedy
schedule, one exchange at a time. There is no voiceover, music, or audio track.

[Watch or download the clip](greedy_exchange.mp4)

![Exchange proof preview](greedy_exchange.png)

The visual style uses a pure black background, Computer Modern text and math
through Manim's `TexTemplateLibrary.threeb1b`, and the classic Manim palette:
blue for the original optimal schedule, yellow for the next greedy choice,
and green for the committed prefix. No UI cards or decorative backgrounds.

The first exchange is deliberately slow. The unchanged later intervals remain
fixed while the first movie is replaced. The inequality
`f(g) <= f(A) <= s(B)` explains why the suffix still fits. Two further exchanges
show how the same argument repeats. Touching endpoints are allowed.

### Lecture sequence

The presentation introduces Movie Festival, walks through the timeline, then
links to this clip. The handout includes a static trace and three proof states:
compare, exchange, and repeat. Both use the same movie labels and times as the
animation.

Keep this `animation/` directory beside `greedy.pdf` when copying lecture
materials so the relative video link continues to work.

### Files

- `greedy_exchange.mp4`: final silent 1080p, 30 fps video.
- `greedy_exchange.png`: preview image.
- `scene.py`: animation and timing.
- `model.py`: displayed instance, validated exchanges, exhaustive small-case check.
- `greedy_exchange.chapters.json`: measured chapter times and displayed schedules.

### Render

Run from this directory. Install LaTeX and dvisvgm, then prepare a Python
environment with the version used for this render:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Render the final video:

```sh
PYTHONPATH=. .venv/bin/manim \
  -qh --fps 30 --disable_caching --media_dir media scene.py GreedyExchange
```

The generated video is `media/videos/scene/1080p30/GreedyExchange.mp4`.
Use `-ql --fps 15` for a draft. Intermediate render files are ignored by Git;
the final MP4, poster, and matching chapter metadata are committed.

With FFmpeg installed, package the 1080p render for playback and refresh its
matching metadata and preview. These commands replace the existing exports:

```sh
ffmpeg -v error -i media/videos/scene/1080p30/GreedyExchange.mp4 \
  -map 0:v:0 -c:v copy -an -movflags +faststart \
  -metadata title='Why earliest finish? The greedy exchange argument' \
  -y greedy_exchange.mp4
cp media/GreedyExchange.chapters.json greedy_exchange.chapters.json
ffmpeg -v error -ss 33 -i greedy_exchange.mp4 -frames:v 1 -y greedy_exchange.png
```

To check the algorithm and proof independently of Manim:

```sh
python3 model.py
```

This checks all 1,024 interval instances on integer endpoints 0 through 4,
every optimal first exchange in those instances, and all three displayed swaps.

### Suggested lecture pauses

Pause around 18 seconds, when `f(g) <= f(A)` appears, to ask what replacing A
could break. After the swap, point out that B and C have not moved. Around
28 seconds, use the expanded inequality to explain why they still fit. At the
green boundary around 39 seconds, ask students to identify the remaining
problem before playing the next exchange.

## Tasks and deadlines: backward scheduling

[Watch or download the clip](tasks_deadlines.mp4)

![Backward scheduling preview](tasks_deadlines.png)

A silent, 85-second short for the slides' unit-time deadline/reward scheduling example:
`A(3,40)`, `B(3,30)`, `C(2,70)`, `D(1,10)`. Each pair is `(deadline, reward)`.
The calendar fills days 3, 2, 1 with A, C, B for a total reward of 140.

The available pool keeps B while C and D become eligible. C cannot use day 3,
and B can still use day 1 because its deadline is the last allowed day.
Yellow marks the current day and choice; green marks fixed assignments.
The ending shows two cases separately. If A is scheduled earlier, swap it
with B on day 3. B can still meet its deadline on the earlier day. If A is
unused, place it into day 3 instead of B for a larger reward, with all other
days fixed. The clip then returns to the completed 140-reward schedule.

### Files and rendering

- `tasks_scene.py`: `TasksAndDeadlines`, using the movie scene's text helpers.
- `tasks_model.py`: persistent-pool trace and independent forward-day DP checks.
- `tasks_deadlines.mp4`: final silent 1080p/30 fps clip.
- `tasks_deadlines.png`: preview.
- `tasks_deadlines.chapters.json`: measured chapter times and exact task states.

Use the environment described above. From this directory:

```sh
PYTHONPATH=. .venv/bin/manim -qh --fps 30 --disable_caching \
  --media_dir media/tasks_deadlines tasks_scene.py TasksAndDeadlines
ffmpeg -v error -i media/tasks_deadlines/videos/tasks_scene/1080p30/TasksAndDeadlines.mp4 \
  -map 0:v:0 -c:v copy -an -movflags +faststart \
  -metadata title='Tasks and deadlines: backward greedy scheduling' \
  -y tasks_deadlines.mp4
cp media/tasks_deadlines/videos/tasks_scene/1080p30/TasksAndDeadlines.chapters.json tasks_deadlines.chapters.json
ffmpeg -v error -ss 52 -i tasks_deadlines.mp4 -frames:v 1 -y tasks_deadlines.png
```

Use `-ql --fps 15` for a draft. Run `python3 tasks_model.py` to check all
7,381 instances of up to four tasks with deadlines 1 through 3 and rewards
0 through 2. The independent DP verifies both the final reward and the
existence of an optimal completion after every fixed greedy choice.
Each quality's chapter metadata is written beside its video, so a later
draft cannot overwrite the timing data for the 1080p export.

### Suggested lecture pauses

Pause around 15 seconds to ask why C cannot use day 3, around 28 seconds to
point out that B stays in the pool, and around 42 seconds to ask why B can
still use day 1. Around 58 seconds, ask students to predict the swap. Around
70 seconds, pause on the separate case where A is unused before showing
the replacement.
