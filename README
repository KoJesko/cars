# Phantom traffic jam simulator

A terminal simulation of traffic jams that form for no reason. Thirty cars drive around a one-lane ring road, and each one occasionally slows down at random. That's enough to cause jams, which then crawl backwards while the cars drive forwards.

It uses the Nagel-Schreckenberg traffic model from 1992.

## Running it

You need Python 3 and nothing else.

```
python cars.py
```

Press Ctrl+C to stop.

## Reading the output

Each line is the whole road at one moment, with newer lines at the bottom. A `.` is an empty cell. A digit is a car, and the number is its speed from 0 (stopped) to 5.

```
.1.....2..2......3.....30000......3.....4...........5.....5.....4.....5.1000.1..1..0.1..2.1.1.1..100
1..2.....2...3......3..0000.1.........4......5...........5....4.....4..1000.1.1...20...2.1.10..1.00.
.1....3.....3....4....2000.1..2............5......5..........4.....5.1.000.10...2.00....10.0.1..10.1
1..2.....3.....3....3.000.1..2..2...............5......5..........50.0.00.10.1...10.1...00..1..20.1.
..2...3.....3......4.100.1..2..2...3.................5......5.....0.1.10.100...2.0.1..2.0.1...20.1.1
```

Cars move left to right, and the road wraps, so a car leaving the right edge comes back on the left. Look at the block of zeros about a quarter of the way across: it moves left as you read down. Cars at the front pull away while new ones stop at the back.

## How it works

The road has 100 cells, and each cell holds at most one car. On every tick, each car does this:

1. Speeds up by 1, to a maximum of 5.
2. Slows down if needed so it can't reach the car ahead.
3. Has a 30% chance of slowing by 1 more, but never below 0.
4. Moves forward by its speed.

All the speeds are worked out before any car moves, so every car reacts to the same version of the road.

## Changing things

The settings are written directly into `cars.py`:

- **Playback speed:** the road updates once per second. Change `tik % 10` to `tik % 1` for ten updates per second.
- **Random seed:** `random.seed(42)` gives the same run every time. Delete that line for a different run each time.
- **Slowdown chance:** `slowdown <= 3` means 3 in 10. Lower it for smoother traffic.
- **Number of cars:** 30 is hardcoded in several places, including the two loops that stop at 29, so change them all together.

## Reference

K. Nagel and M. Schreckenberg, "A cellular automaton model for freeway traffic," *Journal de Physique I*, 2 (1992), 2221-2229.