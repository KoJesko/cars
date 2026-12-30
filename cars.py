import random
import time

LANES = 21            # lane 0 is the far left, the last lane has the ramps
UNITS = 6
UNIT_LENGTH = 20      # cells per unit
CARS_PER_LANE = 30
MAX_SPEED = 5
SLOWDOWN = 0.3        # chance a car slows down for no reason
MERGE_EARLY = 5       # cells of warning per lane a car has to cross to exit
MAX_LAPS = 8          # longest trip, in extra laps before exiting
DELAY = 0.2           # seconds between ticks

ROAD = UNITS * UNIT_LENGTH
RIGHT = LANES - 1
EXITS = [unit * UNIT_LENGTH + 5 for unit in range(UNITS)]
ENTRIES = [unit * UNIT_LENGTH + 12 for unit in range(UNITS)]


class Car:
    def __init__(self, lane, position):
        self.lane = lane
        self.position = position
        self.speed = random.randint(0, MAX_SPEED)
        self.favorite = random.randrange(LANES)   # where it cruises
        # cells left to drive: distance to a random exit, plus some full laps
        distance = (random.choice(EXITS) - position) % ROAD
        self.to_go = distance + ROAD * random.randint(0, MAX_LAPS)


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


def wants_to_exit(car):
    lanes_to_cross = RIGHT - car.lane
    return car.to_go <= (lanes_to_cross + 1) * MERGE_EARLY


def pick_lane(road, car):
    """Return the lane this car wants to be in next."""
    if wants_to_exit(car):
        if car.lane < RIGHT and is_safe(road, car.lane + 1, car.position):
            return car.lane + 1
        return car.lane

    best = car.lane
    best_gap = gap_ahead(road, car.lane, car.position)
    if best_gap > car.speed:
        # not stuck, so drift toward its favorite lane
        lane = car.lane
        if car.favorite < lane:
            lane -= 1
        elif car.favorite > lane:
            lane += 1
        if lane != car.lane and is_safe(road, lane, car.position):
            if gap_ahead(road, lane, car.position) >= car.speed:
                return lane
        return car.lane
    sides = [car.lane - 1, car.lane + 1]
    random.shuffle(sides)
    for lane in sides:
        if 0 <= lane < LANES and is_safe(road, lane, car.position):
            gap = gap_ahead(road, lane, car.position)
            if gap > best_gap:
                best = lane
                best_gap = gap
    return best


def setup():
    road = [[None] * ROAD for _ in range(LANES)]
    cars = []
    for lane in range(LANES):
        for position in random.sample(range(ROAD), CARS_PER_LANE):
            car = Car(lane, position)
            road[lane][position] = car
            cars.append(car)
    ramps = [0] * UNITS                     # cars waiting at each on-ramp
    return road, cars, ramps


def tick(road, cars, ramps, stats):
    # 1. Lane changes, one car at a time so two can't take the same spot
    random.shuffle(cars)
    for car in cars:
        lane = pick_lane(road, car)
        if lane != car.lane:
            road[car.lane][car.position] = None
            road[lane][car.position] = car
            car.lane = lane
            stats["switches"] += 1

    # 2. Speeds, all worked out before anybody moves
    for car in cars:
        gap = gap_ahead(road, car.lane, car.position)
        car.speed = min(car.speed + 1, MAX_SPEED, gap)
        if car.speed > 0 and random.random() < SLOWDOWN:
            car.speed -= 1

    # 3. Move everyone onto a new road
    new_road = [[None] * ROAD for _ in range(LANES)]
    still_driving = []
    stats["moved"] = 0
    for car in cars:
        stats["moved"] += car.speed
        car.to_go -= car.speed
        if car.to_go <= 0:                  # reached its exit
            if car.lane == RIGHT:
                stats["exited"] += 1
                ramps[random.randrange(UNITS)] += 1   # comes back later
                continue
            stats["missed"] += 1
            car.to_go += ROAD               # wrong lane, go around again
        car.position = (car.position + car.speed) % ROAD
        new_road[car.lane][car.position] = car
        still_driving.append(car)

    # 4. On-ramps: one car per ramp per tick, if there's room
    for unit in range(UNITS):
        if ramps[unit] > 0 and is_safe(new_road, RIGHT, ENTRIES[unit]):
            car = Car(RIGHT, ENTRIES[unit])
            car.speed = min(car.speed, 2)
            new_road[RIGHT][car.position] = car
            still_driving.append(car)
            ramps[unit] -= 1
            stats["entered"] += 1

    return new_road, still_driving


def color(car):
    if car.speed == 0:
        code = 31                           # red
    elif car.speed <= 2:
        code = 33                           # yellow
    else:
        code = 32                           # green
    return f"\033[{code}m{car.speed}\033[0m"


def draw(road, cars, ramps, stats, number):
    lines = []
    header = "".join(f"|unit {unit + 1}".ljust(UNIT_LENGTH) for unit in range(UNITS))
    lines.append("        " + header)
    for lane in range(LANES):
        row = "".join("." if car is None else color(car) for car in road[lane])
        count = sum(car is not None for car in road[lane])
        lines.append(f"lane {lane + 1:2} {row} {count:3} cars")
    signs = [" "] * ROAD
    for position in EXITS:
        signs[position] = "X"
    for position in ENTRIES:
        signs[position] = "^"
    lines.append("        " + "".join(signs) + "  X exit, ^ on-ramp")
    speed = stats["moved"] / max(len(cars), 1)
    lines.append("")
    lines.append(f"tick {number}   on the road {len(cars)}   waiting at ramps {sum(ramps)}   average speed {speed:.2f}")
    lines.append(f"exited {stats['exited']}   entered {stats['entered']}   missed their exit {stats['missed']}   lane switches {stats['switches']}")
    # \033[H jumps to the top left, \033[K clears the rest of each line
    print("\033[H" + "\n".join(line + "\033[K" for line in lines), flush=True)


def main():
    random.seed(42)
    road, cars, ramps = setup()
    stats = {"exited": 0, "entered": 0, "missed": 0, "switches": 0, "moved": 0}
    number = 0
    print("\033[2J", end="")                # clear the screen once
    try:
        while True:
            draw(road, cars, ramps, stats, number)
            road, cars = tick(road, cars, ramps, stats)
            number += 1
            time.sleep(DELAY)
    except KeyboardInterrupt:
        print("\nTraffic cleared.")


if __name__ == "__main__":
    main()