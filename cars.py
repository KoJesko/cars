import random
import shutil
import sys
import time

# Lanes on EACH side of the road, from the median outward
HOT_LANES = 2         # carpools free, everyone else pays the toll
HOV_LANES = 2         # carpools only, plus toll payers crossing to and from HOT
HIGHWAY_LANES = 7
FRONTAGE_LANES = 10   # the exits and on-ramps are on the outside lane

UNITS = 6
UNIT_LENGTH = 20      # cells per unit
CARS_PER_LANE = 30
MAX_SPEED = 5
SLOWDOWN = 0.3        # chance a car slows down for no reason
MERGE_EARLY = 5       # cells of warning per lane a car has to cross to exit
MAX_LAPS = 8          # longest trip, in extra laps before exiting
MIN_TOLL = 1          # dollars, when the HOT lanes are empty
MAX_TOLL = 40         # dollars, when they are packed
DELAY = 0.2           # seconds between ticks

# Lane numbers count outward from the median, so lane 0 is the inside HOT lane
FIRST_HOV = HOT_LANES
FIRST_HIGHWAY = FIRST_HOV + HOV_LANES
FIRST_FRONTAGE = FIRST_HIGHWAY + HIGHWAY_LANES
LANES = FIRST_FRONTAGE + FRONTAGE_LANES
OUTSIDE = LANES - 1

ROAD = UNITS * UNIT_LENGTH
EXITS = [unit * UNIT_LENGTH + 5 for unit in range(UNITS)]
ENTRIES = [unit * UNIT_LENGTH + 12 for unit in range(UNITS)]

# A barrier splits the highway from the frontage road. These are the gaps in it,
# as cells within a unit.
SLIP_OFF = range(0, 6)       # highway to frontage
SLIP_ON = range(12, 18)      # frontage to highway


def kind(lane):
    if lane < FIRST_HOV:
        return "HOT"
    if lane < FIRST_HIGHWAY:
        return "HOV"
    if lane < FIRST_FRONTAGE:
        return "highway"
    return "frontage"


class Car:
    def __init__(self, lane, position, favorite):
        self.lane = lane
        self.position = position
        self.speed = random.randint(0, MAX_SPEED)
        self.favorite = favorite            # where it cruises
        self.carpool = kind(favorite) == "HOV"
        self.budget = random.randint(MIN_TOLL, MAX_TOLL)   # most it will pay
        # cells left to drive: distance to a random exit, plus some full laps
        distance = (random.choice(EXITS) - position) % ROAD
        self.to_go = distance + ROAD * random.randint(0, MAX_LAPS)


class Side:
    """One direction of traffic."""

    def __init__(self, name):
        self.name = name
        self.road = [[None] * ROAD for _ in range(LANES)]
        self.cars = []
        self.ramps = [0] * UNITS            # cars waiting at each on-ramp
        self.exited = 0
        self.entered = 0
        self.missed = 0
        self.switches = 0
        self.tolls = 0
        for lane in range(LANES):
            for position in random.sample(range(ROAD), CARS_PER_LANE):
                car = Car(lane, position, lane)
                self.road[lane][position] = car
                self.cars.append(car)


def toll(side):
    """Price goes up as the HOT lanes fill, topping out at a quarter full."""
    if HOT_LANES == 0:
        return MAX_TOLL
    count = sum(car is not None for lane in range(FIRST_HOV) for car in side.road[lane])
    full = min(count / (HOT_LANES * ROAD * 0.25), 1)
    return round(MIN_TOLL + (MAX_TOLL - MIN_TOLL) * full)


def gap_ahead(road, lane, position):
    """Empty cells in front of this spot. Stops counting at MAX_SPEED + 1."""
    gap = 0
    while gap <= MAX_SPEED and road[lane][(position + gap + 1) % ROAD] is None:
        gap += 1
    return gap


def is_safe(road, lane, position):
    """Can a car move into this spot without getting rear-ended?"""
    if road[lane][position] is not None:
        return False
    for distance in range(1, MAX_SPEED + 1):
        behind = road[lane][(position - distance) % ROAD]
        if behind is not None:
            return behind.speed < distance
    return True


def is_allowed(car, lane, price):
    """Lane rules: carpools, tolls and the barrier."""
    if lane < 0 or lane >= LANES:
        return False
    old = kind(car.lane)
    new = kind(lane)
    cell = car.position % UNIT_LENGTH
    if new == "frontage" and old != "frontage" and cell not in SLIP_OFF:
        return False
    if old == "frontage" and new != "frontage" and cell not in SLIP_ON:
        return False
    if new in ("HOV", "HOT") and not car.carpool:
        if old == "highway":                # only if it's headed for HOT and can pay
            return kind(car.favorite) == "HOT" and car.budget >= price
        if new == "HOV":                    # just passing through
            return lane < car.lane or wants_to_exit(car)
    return True


def wants_to_exit(car):
    warning = (OUTSIDE - car.lane + 1) * MERGE_EARLY
    if kind(car.lane) != "frontage":
        warning += UNIT_LENGTH              # may have to wait for a gap in the barrier
    return car.to_go <= warning


def pick_lane(road, car, price):
    """Return the lane this car wants to be in next."""
    def can_take(lane):
        return is_allowed(car, lane, price) and is_safe(road, lane, car.position)

    if wants_to_exit(car):
        return car.lane + 1 if can_take(car.lane + 1) else car.lane

    # Heading for the highway or back: crossing the barrier beats everything else
    if kind(car.lane) == "frontage" and kind(car.favorite) != "frontage":
        return car.lane - 1 if can_take(car.lane - 1) else car.lane

    gap_here = gap_ahead(road, car.lane, car.position)
    if gap_here > car.speed:
        # not stuck, so drift toward its favorite lane
        lane = car.lane
        if car.favorite < lane:
            lane -= 1
        elif car.favorite > lane:
            lane += 1
        if lane != car.lane and can_take(lane):
            if gap_ahead(road, lane, car.position) >= car.speed:
                return lane
        return car.lane

    # stuck, so take whichever side has more room
    best = car.lane
    best_gap = gap_here
    sides = [car.lane - 1, car.lane + 1]
    random.shuffle(sides)
    for lane in sides:
        if can_take(lane) and (kind(lane) == "frontage") == (kind(car.lane) == "frontage"):
            gap = gap_ahead(road, lane, car.position)
            if gap > best_gap:
                best = lane
                best_gap = gap
    return best


def tick(side):
    # 1. Lane changes, one car at a time so two can't take the same spot
    price = toll(side)
    random.shuffle(side.cars)
    for car in side.cars:
        lane = pick_lane(side.road, car, price)
        if lane != car.lane:
            if kind(lane) == "HOV" and kind(car.lane) == "highway" and not car.carpool:
                side.tolls += price
            side.road[car.lane][car.position] = None
            side.road[lane][car.position] = car
            car.lane = lane
            side.switches += 1

    # 2. Speeds, all worked out before anybody moves
    for car in side.cars:
        gap = gap_ahead(side.road, car.lane, car.position)
        car.speed = min(car.speed + 1, MAX_SPEED, gap)
        if car.speed > 0 and random.random() < SLOWDOWN:
            car.speed -= 1

    # 3. Move everyone onto a new road
    new_road = [[None] * ROAD for _ in range(LANES)]
    still_driving = []
    for car in side.cars:
        car.to_go -= car.speed
        if car.to_go <= 0:                  # reached its exit
            if car.lane == OUTSIDE:
                side.exited += 1
                side.ramps[random.randrange(UNITS)] += 1   # comes back later
                continue
            side.missed += 1
            car.to_go += ROAD               # wrong lane, go around again
        car.position = (car.position + car.speed) % ROAD
        new_road[car.lane][car.position] = car
        still_driving.append(car)

    # 4. On-ramps: one car per ramp per tick, if there's room
    for unit in range(UNITS):
        if side.ramps[unit] > 0 and is_safe(new_road, OUTSIDE, ENTRIES[unit]):
            car = Car(OUTSIDE, ENTRIES[unit], random.randrange(LANES))
            car.speed = min(car.speed, 2)
            new_road[OUTSIDE][car.position] = car
            still_driving.append(car)
            side.ramps[unit] -= 1
            side.entered += 1

    side.road = new_road
    side.cars = still_driving


def color(car):
    if car.speed == 0:
        code = 31                           # red
    elif car.speed <= 2:
        code = 33                           # yellow
    else:
        code = 32                           # green
    return f"\033[{code}m{car.speed}\033[0m"


def draw_side(side, westbound):
    """Eastbound runs left to right. Westbound is the same road, flipped both ways."""
    def flip(cells):
        return "".join(reversed(cells) if westbound else cells)

    lines = []
    for lane in range(LANES):
        if lane == FIRST_FRONTAGE:
            barrier = []
            for position in range(ROAD):
                cell = position % UNIT_LENGTH
                barrier.append(" " if cell in SLIP_OFF or cell in SLIP_ON else "=")
            lines.append(" " * 12 + flip(barrier))
        name = kind(lane)
        first = {"HOT": 0, "HOV": FIRST_HOV, "highway": FIRST_HIGHWAY, "frontage": FIRST_FRONTAGE}[name]
        cells = ["." if car is None else color(car) for car in side.road[lane]]
        count = sum(car is not None for car in side.road[lane])
        lines.append(f"{name:8} {lane - first + 1:2} {flip(cells)} {count:3}")
    signs = [" "] * ROAD
    for position in EXITS:
        signs[position] = "X"
    for position in ENTRIES:
        signs[position] = "^"
    lines.append(" " * 12 + flip(signs))
    if westbound:
        lines.reverse()
    return lines


def summary(side):
    speed = sum(car.speed for car in side.cars) / max(len(side.cars), 1)
    return (f"{side.name}  speed {speed:.2f}  on the road {len(side.cars)}  at ramps {sum(side.ramps)}  "
            f"exited {side.exited}  missed {side.missed}  toll ${toll(side)}  collected ${side.tolls:,}")


def draw(west, east, number):
    lines = draw_side(west, True)
    lines.append("<<< west ".ljust(12, "#") + "#" * ROAD + " east >>>")
    lines += draw_side(east, False)
    lines.append(f"tick {number}   X exit   ^ on-ramp   gaps in === are the slip ramps")
    lines.append(summary(west))
    lines.append(summary(east))
    # \033[H jumps to the top left, \033[K clears the rest of each line
    print("\033[H" + "\n".join(line + "\033[K" for line in lines), end="", flush=True)


def check_terminal():
    """The picture falls apart if it doesn't fit, so ask for more room first."""
    columns, rows = shutil.get_terminal_size()
    need_columns = ROAD + 22
    need_rows = 2 * LANES + 8
    if sys.stdout.isatty() and (columns < need_columns or rows < need_rows):
        sys.exit(f"Your terminal is {columns}x{rows} and this needs {need_columns}x{need_rows}. "
                 "Zoom out, or add one more lane to your monitor.")


def main():
    check_terminal()
    random.seed(42)
    west = Side("westbound")
    east = Side("eastbound")
    number = 0
    print("\033[2J", end="")                # clear the screen once
    try:
        while True:
            draw(west, east, number)
            tick(west)
            tick(east)
            number += 1
            time.sleep(DELAY)
    except KeyboardInterrupt:
        print("\nTraffic cleared.")


if __name__ == "__main__":
    main()
