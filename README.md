# Just One More Lane

A 42-lane highway simulator, 21 in each direction. Vibe coded, like most highways.

![1,260 cars on 42 lanes, nearly all of them on the frontage road](shot.png)

## Why 42 lanes

21 had traffic.

## The lanes

This is one side, from the outside in. The other side is the same thing, but late for something else.

| Lanes | Type | Who it's for |
|---|---|---|
| 10 | Frontage | Everyone, forever |
| 7 | Highway | People who found the slip ramp |
| 2 | HOV | Carpools, and toll payers on their way to the HOT lanes |
| 2 | HOT | Anyone willing to pay up to $40 to avoid the above |

A barrier (`===`) separates the highway from the frontage road. You can only cross it at the gaps.

## Installation

Demolish a neighborhood, then:

```
python cars.py
```

No dependencies. No transit either. You need Python 3 and a terminal at least 142 columns wide and 50 rows tall. If yours is too small, widen it. That always works.

Ctrl+C clears traffic instantly and is the only thing that ever has.

## What you're looking at

Each digit is a car, and the number is its speed.

| Color | Meaning |
|---|---|
| Green | Moving |
| Yellow | Moving, but complaining |
| Red | Lives here now |

`X` is an exit. `^` is an on-ramp. There are six of each per direction, and everyone needs the one they're about to miss.

## Driver behavior

- Speeds up until something is in the way.
- Brakes for no reason 30% of the time.
- Has a favorite lane and will cross traffic to get back to it.
- Pays the toll, reaches the HOT lane, and starts looking for its exit.
- Remembers its exit exactly too late.
- Does another full lap after missing it, rather than admit anything.

There are no crashes. This is the least realistic part.

## Traffic study

We averaged four runs of 600 ticks each, in both directions, starting with 30 cars per lane. Top speed is 5.

| Lane type | Average speed |
|---|---|
| HOV | 3.66 |
| HOT | 3.03 |
| Highway | 1.99 |
| Frontage | 1.16 |

The HOT lanes are slower than the HOV lanes. You are paying for the view.

Each direction collected an average of $269 in tolls per run. At that rate the road pays for itself shortly after the sun burns out.

We also tried an eighth highway lane. The average speed for the whole road went from 1.53 to 1.50. We recommend a ninth.

## Configuration

The settings are at the top of `cars.py`.

| Setting | What it does |
|---|---|
| `HIGHWAY_LANES` | Raise this whenever you feel sad |
| `FRONTAGE_LANES` | Set to 10 for Texas |
| `MAX_TOLL` | Set to whatever the bridge costs now |
| `CARS_PER_LANE` | Induced demand |
| `SLOWDOWN` | How many drivers are looking at their phones |
| `MERGE_EARLY` | Set to 0 for New Jersey |
| `MAX_LAPS` | Set to 0 and everyone goes home at once. Nobody gets home. |

## Known issues

- The four HOV and HOT lanes on each side are nearly empty. This is a policy.
- The frontage road has more lanes than the highway and is slower. This is also a policy.
- The first version gridlocked completely, with four lanes packed solid at speed 0. We called it a soft launch.
- Has never heard of a train.

## Roadmap

- [x] 21 lanes
- [x] 42 lanes
- [ ] Ask why
- [ ] 43 lanes

## Contributing

Pull requests that add lanes will be merged. Pull requests that merge will be cut off.

## Credits

The driving rules come from the Nagel-Schreckenberg traffic model (1992). They only needed one lane to make their point.

The code was written by an AI that has never been in a car.