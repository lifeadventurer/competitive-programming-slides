# Greedy lecture cue sheet

Plan for about five minutes on Movie Festival. Slide numbers refer to the
number printed in the footer; PDF pages refer to the viewer's page field.

| Stage | Slide | PDF pages | Teaching move |
| --- | --- | --- | --- |
| Problem and rule | 25 | 62-65 | State the objective: maximize the number of complete movies. Sort by finish time. |
| Timeline trace | 26 | 66-72 | Reveal the six decisions. Pause on the first touching endpoint. |
| Silent exchange proof | 27 | 73 | Open the 68-second clip. Explain the swap and the unchanged suffix. |
| Code connection | 36 | 99 | Point to the comparison and the two state updates. |

For rehearsal, jump from PDF page 73 to page 99 to practice the code connection,
then return to page 74 (slide 28). During the lecture, continue from the clip to
page 74 and cover the code when you reach slide 36. This preserves the deck's
normal order.

## Timeline trace

Times below are illustrative `(start, finish)` pairs from the clip.

The first view has no selected movies. Advance six times to reveal the decisions.

| Movie | (Start, finish) | Comparison with previous `last_end` | Decision | New `last_end` | Count |
| --- | --- | --- | --- | --- | --- |
| g | (0, 3) | 0 >= 0 | Take | 3 | 1 |
| A | (1, 4) | 1 < 3 | Skip | 3 | 1 |
| h | (3, 6) | 3 >= 3 | Take | 6 | 2 |
| B | (5, 7) | 5 < 6 | Skip | 6 | 2 |
| i | (6, 9) | 6 >= 6 | Take | 9 | 3 |
| C | (8, 10) | 8 < 9 | Skip | 9 | 3 |

Ask before taking h: "g ends at 3 and h starts at 3. Can we take h?"
The answer is yes: `start >= last_end` permits equality.

## Clip pauses and narration

- Around 18 seconds: "Suppose A, B, C is an optimal schedule. Our greedy movie g finishes no later than A. What might replacing A break?"
- Around 28 seconds: "g ends at 3, A ended at 4, and B starts at 5. So B still fits. C stays where it was. We still have three movies."
- Around 39 seconds: "Fix g. We now consider movies starting at or after 3. This is the same kind of problem, so we repeat the argument."
- At the end: "After each choice, some optimal schedule begins with the greedy choices we have fixed so far."

The key claim is existence: an optimal schedule can contain the greedy prefix.
The exchange keeps the schedule valid and preserves its number of movies.

## Code connection

First point to `sort`: the pairs are stored as `{end, start}`, so the loop visits
movies by increasing finish time. This is the ordering justified by the proof.

```cpp
if (start >= last_end) {
  ans++;
  last_end = end;
}
```

Connect the condition to the timeline, `ans++` to adding a movie, and
`last_end = end` to moving the boundary. A skipped movie changes neither value.

Quick check: "With g already chosen and last_end = 3, would h pass if the comparison used >?"
Answer: no. Its start is 3, so the strict comparison rejects a valid touching movie.

## Local playback

Open the presentation and click the clip link once in the PDF viewer you will
use for class. If the viewer does not open it, open the MP4 directly. Keep the
`animation/` directory beside `greedy.pdf` when moving the lecture files.

The handout has the static trace and three proof states, so students can follow
the argument without playing the video.

## Files in this pack

- [Presentation](greedy.pdf)
- [Handout](greedy_handout.pdf)
- [Silent clip](animation/greedy_exchange.mp4)
