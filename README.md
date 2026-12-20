# maze-solver

Fast Python 3.13 shortest-path solver for grid-maze batches, built for the
make.fun bounty
[u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Th3-Watcher/maze-solver/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Th3-Watcher/maze-solver/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

## Task

A test file holds grid mazes back to back (one empty line between two, no
count line) of `#` walls and `.`, `S`, `E` open cells. For each maze, write
the fewest moves from S to E, or `-1` when E cannot be reached. The grader
runs `python3 -P -s main.py` with the maze file at `/input/<id>.in` and the
answers expected at `/output/<id>.out`; run by hand the program falls back
to stdin/stdout.

## Approach

Level-synchronous **bidirectional BFS** over one flat `bytearray`, stdlib
only, single file:

1. **Padded byte grid** — one `bytes.translate()` maps `#` and the LF row
   separator to 0 (wall) and `.`, `S`, `E` to 3 (open); a zero row above and
   below the body plus each row's trailing LF column form a complete wall
   frame, so the four neighbour probes need no bounds checks and no move can
   wrap around the grid's edge.
2. **Grid-as-visited** — 3 = open and unseen, 1 = tagged by the S-side wave,
   2 = tagged by the E-side wave; no separate visited set competes for cache.
3. **Smaller-frontier expansion** — each pass widens one whole BFS level of
   the smaller wave, cutting the explored volume roughly in half versus a
   one-sided search.
4. **Meet-in-the-middle** — a probe onto the other wave's tag ends the
   search at once; the answer is the sum of both completed levels, with no
   per-cell distance bookkeeping.
5. **Wall-free fast path** — a maze with no `#` has every cell open, so the
   shortest path is exactly the Manhattan distance: one C-speed `in` scan
   replaces the whole BFS on open grids.

A frontier that drains without a meeting means S and E sit in different
regions: `-1`.

## Performance

Stress suite on the build machine (grader CPU is ~10-20x faster), per test,
1.9 s cap each:

| test | class | wall |
|------|-------|------|
| open-2000x200 | wall-free grid, S/E far apart | 0.11 s |
| serp-1999x199 | wall-free serpentine | 0.11 s |
| perfect-599x599 | perfect maze, 357k cells, 37,776-move path | 0.44 s |
| nopath-2000x200 | full wall line across the grid | 0.68 s |
| thin-2x-2000 / pillar / rand37 / small-batch | | ≤0.12 s |

## License

MIT — see [LICENSE](LICENSE).
