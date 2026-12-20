#!/usr/bin/env python3
"""Maze shortest-path solver (make.fun bounty entry, Python 3.13).

A test file holds grid mazes back to back — one empty line between two
mazes, no count line — built of `#` walls and `.`, `S`, `E` open cells.  The
program reads /input/<id>.in (or $MAKEFUN_INPUT_DIR) and writes one answer
line per maze, in file order, to /output/<id>.out ($MAKEFUN_OUTPUT_DIR):
the fewest moves from S to E, or -1 when E cannot be reached.  Run by hand
it falls back to stdin/stdout.

Search: level-synchronous bidirectional BFS over one flat bytearray.

* A single translate() builds the grid: `#` and the LF row separator map to
  0 (wall), `.`, `S` and `E` map to 3 (open).  One zero row above and below
  the body, plus every row's trailing LF column, form a complete wall frame
  around the maze — so the four neighbour probes need no bounds checks and
  no move can wrap around the grid's edge.
* The grid doubles as the visited map: 3 = open and unseen, 1 = tagged by
  the S-side wave, 2 = tagged by the E-side wave.  Each pass expands one
  whole BFS level of the SMALLER frontier.  A probe onto the other wave's
  tag means the waves met, and the answer is the sum of the levels both
  waves have completed at that moment: both waves advance level by level,
  so every cell is first tagged exactly at its true distance from its end,
  and a meeting could not have happened any earlier; the first meeting
  therefore happens at levels summing to the true shortest-path length,
  with no per-cell distance bookkeeping at all.
* A frontier that drains without a meeting means the two ends sit in
  different regions: the answer is -1.
"""

import os
import sys

# translate table for maze bytes: '#'(35) and '\n'(10) -> 0 (wall),
# '.'(46), 'S'(83), 'E'(69) -> 3 (open).  Any other byte (the rules allow
# none) also reads as wall.
_tbl = bytearray(256)
_tbl[46] = 3            # '.'
_tbl[83] = 3            # 'S'
_tbl[69] = 3            # 'E'
TR = bytes(_tbl)


def solve(rows):
    """Fewest S->E moves in one maze; `rows` is its lines, each ending in LF."""
    stride = rows.index(10) + 1        # row length + the LF column
    s = stride + rows.index(b"S")      # the body starts at grid[stride]
    e = stride + rows.index(b"E")
    # wall-free fast path: with no '#' anywhere every cell is open, so the
    # shortest S->E path is exactly the row/column (Manhattan) distance —
    # one C-speed scan replaces a full-grid BFS on the open-grid tests
    if b"#" not in rows:
        rs, cs = divmod(s, stride)
        re_, ce = divmod(e, stride)
        return (rs - re_ if rs > re_ else re_ - rs) + (cs - ce if cs > ce else ce - cs)
    pad = b"\x00" * stride             # the frame's top and bottom rows
    grid = bytearray(pad) + rows.translate(TR) + pad
    grid[s] = 1                        # tagged by the S-side wave
    grid[e] = 2                        # tagged by the E-side wave

    a = [s]                            # S wave's current level
    b = [e]                            # E wave's current level
    da = 0                             # levels the S wave has completed
    db = 0                             # levels the E wave has completed
    g = grid
    w = stride

    while a and b:
        # widen the smaller wave one level; `tag` is its mark, `foe` the
        # other wave's mark
        if len(a) <= len(b):
            cur, tag, foe = a, 1, 2
            da += 1
        else:
            cur, tag, foe = b, 2, 1
            db += 1
        nxt = []
        add = nxt.append
        for u in cur:
            j = u + 1                  # east
            v = g[j]
            if v == 3:
                g[j] = tag
                add(j)
            elif v == foe:
                return da + db
            j = u - 1                  # west
            v = g[j]
            if v == 3:
                g[j] = tag
                add(j)
            elif v == foe:
                return da + db
            j = u + w                  # south
            v = g[j]
            if v == 3:
                g[j] = tag
                add(j)
            elif v == foe:
                return da + db
            j = u - w                  # north
            v = g[j]
            if v == 3:
                g[j] = tag
                add(j)
            elif v == foe:
                return da + db
        if tag == 1:
            a = nxt
        else:
            b = nxt

    # a wave died out without a meeting: E is unreachable from S
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        nm = sorted(names)[0]          # the grader mounts exactly one case
        with open(os.path.join(in_dir, nm), "rb") as f:
            data = f.read()
        out_path = os.path.join(out_dir, nm[:-3] + ".out")
    else:
        data = sys.stdin.buffer.read()  # by hand: pipe stdin to stdout
        out_path = None

    data = data.rstrip(b"\n")          # the file's final LF (nothing follows)
    if data:
        blob = ("\n".join([str(solve(p + b"\n"))
                           for p in data.split(b"\n\n")]) + "\n").encode()
    else:
        blob = b""

    if out_path is not None:
        with open(out_path, "wb") as f:
            f.write(blob)
    else:
        sys.stdout.buffer.write(blob)


main()
