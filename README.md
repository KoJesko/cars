# Just One More Lane

A 21-lane highway simulator. Vibe coded, like most highways.

![630 cars, 21 lanes, everyone in the right six](shot.png)

## Why 21 lanes

20 had traffic.

## Installation

Demolish a neighborhood, then:

```
python cars.py
```

No dependencies. No transit either. You need Python 3 and a terminal at least 140 columns wide. If yours is too narrow, widen it. That always works.

Ctrl+C clears traffic instantly and is the only thing that ever has.

## What you're looking at

Each digit is a car, and the number is its speed.

| Color | Meaning |
|---|---|
| Green | Moving |
| Yellow | Moving, but complaining |
| Red | Lives here now |

`X` is an exit. `^` is an on-ramp. There are six of each, and everyone needs the one they're about to miss.

## Driver behavior

- Speeds up until something is in the way.
- Brakes for no reason 30% of the time.
- Has a favorite lane and will cross traffic to get back to it.
- Remembers its exit exactly too late.
- Does another full lap after missing it, rather than admit anything.

There are no crashes. This is the least realistic part.

## Traffic study

We averaged four runs of 600 ticks each, starting with 30 cars per lane.

| Lanes | Average speed | Missed exits |
|---|---|---|
| 1 | 1.65 | 0 |
| 3 | 1.79 | 49 |
| 21 | 1.54 | 521 |
| 22 | 1.55 | 532 |
| 26 | 1.47 | 601 |

The 22nd lane made traffic 0.01 faster. We recommend a 23rd.

The one-lane road beat the 21-lane road, and nobody on it missed an exit. This finding has been sent back for further study.

## Configuration

The settings are at the top of `cars.py`.

| Setting | What it does |
|---|---|
| `LANES` | Raise this whenever you feel sad |
| `CARS_PER_LANE` | Induced demand |
| `SLOWDOWN` | How many drivers are looking at their phones |
| `MERGE_EARLY` | Set to 0 for New Jersey |
| `MAX_LAPS` | Set to 0 and everyone goes home at once. Nobody gets home. |

## Known issues

- By tick 600, lanes 2 and 3 are empty and lane 21 has 74 cars in it. Working as designed by the state.
- The first version gridlocked completely, with four lanes packed solid at speed 0. We called it a soft launch.
- Has never heard of a train.

## Roadmap

- [x] 21 lanes
- [ ] 22 lanes
- [ ] Ask why
- [ ] 23 lanes

## Contributing

Pull requests that add lanes will be merged. Pull requests that merge will be cut off.

## Credits

The driving rules come from the Nagel-Schreckenberg traffic model (1992). They only needed one lane to make their point.

The code was written by an AI that has never been in a car.