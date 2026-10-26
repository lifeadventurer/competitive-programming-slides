# Greedy: the exchange argument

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

## Lecture sequence

The presentation introduces Movie Festival, walks through the timeline, then
links to this clip. The handout includes a static trace and three proof states:
compare, exchange, and repeat. Both use the same movie labels and times as the
animation.

Keep this `animation/` directory beside `greedy.pdf` when copying lecture
materials so the relative video link continues to work.

## Files

- `greedy_exchange.mp4`: final silent 1080p, 30 fps video.
- `greedy_exchange.png`: preview image.
- `scene.py`: animation and timing.
- `model.py`: displayed instance, validated exchanges, exhaustive small-case check.
- `greedy_exchange.chapters.json`: measured chapter times and displayed schedules.

## Render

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

## Suggested lecture pauses

Pause around 18 seconds, when `f(g) <= f(A)` appears, to ask what replacing A
could break. After the swap, point out that B and C have not moved. Around
28 seconds, use the expanded inequality to explain why they still fit. At the
green boundary around 39 seconds, ask students to identify the remaining
problem before playing the next exchange.
