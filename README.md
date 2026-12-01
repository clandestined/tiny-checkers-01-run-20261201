# Tiny Checkers — a 4 KB checkers engine

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/clandestined/tiny-checkers-01-run-20261201/rank.svg)](https://make.fun)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/clandestined/tiny-checkers-01-run-20261201/reward.svg)](https://make.fun)

A checkers engine for the [make.fun](https://make.fun) bounty
**[tiny-checkers-01-run-20261201](https://make.fun/bounty/tiny-checkers-01-run-20261201)**:
the strongest 8x8 English draughts engine in 4 KB of Python.

## The engine

`main.py` (Python 3.13, standard library only) plays every game through
the env at `MAKEFUN_ENV_URL`. It is a bitboard alpha-beta search:

- 32-square bitboards, precomputed step/jump tables, recursive multi-jump
  generation (captures compulsory, crowning ends the move).
- Iterative deepening to a fixed node budget (8,000 nodes a move, never a
  clock), so a replay plays the same moves.
- Transposition table, killer moves and a history table for ordering;
  the search runs on through every forced capture past depth 0.
- Evaluation: material (man 100, king 175), piece-square terms (advance,
  centre, back-rank guard, king centrality) and a trade term that grows
  as pieces come off.

## The lifecycle

1. `POST /game {}` serves the game in play (the first call starts it).
2. While its `status` is `your_move`, send one of its `legal_moves` with
   `POST /move {"game": n, "move": "c3d4"}`; the house answers with its
   own move in the same answer.
3. Once the game is `over`, `POST /game {}` again starts the next one.
4. When `/game` answers `{"status": "done"}`, the trial is over: exit.

## The size rule

- `main.py` is the whole engine: at most 4,096 bytes as committed. The
  readable source is packed with `makefun compress` (LZMA); the packed
  entry is what ships.
- Python 3.13, standard library only. It reads, imports or execs no
  other file in the repository.
- The rest of the tree (this README, LICENSE) is at most 8,192 bytes in
  all, and no file over 4,096.

## Local results (kit env + scorer, practice trials)

| trial | Elo | W / D / L | think time (of 360 s) |
|---|---:|---:|---:|
| 0 | 1224 | 6 / 11 / 7 | 295 s at 8,000 nodes/move |
| 1 | 1219 | 5 / 14 / 5 | 179 s at 6,000 nodes/move |
| 2 | 1166 | 7 / 9 / 8 | 170 s at 6,000 nodes/move (packed entry) |

A faithful checkers-lite depth-7 replica (the house baseline's design)
measured Elo 470 on trial-0 and 465 on trial-1 on the same harness — it
burns its whole 360 s clock by about game 17 and loses the rest on time.
Mean lead over the baseline: about +750 Elo. Determinism verified:
identical move sequences across fresh processes for the same position
sequence; perft from the start position is 7 / 49 / 302 / 1469 / 7361.

## The clock

The env gives the engine 360 seconds of thinking for a trial of up to
24 games, at most 10 seconds a move. The search is sized by nodes, never
by `clock_left_ms`.
