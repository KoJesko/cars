import random
import time
random.seed(42)
def main():
    x = 100
    print("."*x)
    carsspeed = []
    x = 1
    while (x <= 30):
        x += 1
        carsspeed.append(random.randint(1,5))
    class Car:
            def __init__(self, position, speed):
                self.position = position
                self.speed = speed
    x = 0
    initlocationlist = []
    location = 0
    carlist = []
    while x <= 29:
        while location in initlocationlist:
            location = random.randint(0, 99)
        initlocationlist.append(location)
        carlist.append(Car(location, carsspeed[x]))
        x+=1
    carlist.sort(key=lambda car: car.position)
    tik = 1
    while True:
        tik += 1
        time.sleep(0.01)
        if tik % 10 == 0:
            v = 0
            row = ["."] * 100
            for car in carlist:
                row[car.position] = str(car.speed)
            print("".join(row))
            print()
            j = 30
            while (j >= 1):
                j -= 1
                if (carsspeed[j] < 5 ):
                   carsspeed[j] = carsspeed[j] + 1
                k = (j + 1) % 30
                gap = (carlist[k].position - carlist[j].position - 1) % 100
                if gap < carsspeed[j]:
                    carsspeed[j] = gap
                slowdown = random.randint(1,10)
                if slowdown <= 3:
                    carsspeed[j] -= 1
                if carsspeed[j] < 0:
                    carsspeed[j] = 0
                carlist[j].speed = carsspeed[j]
            j = 0
            while j <= 29:
                 carlist[j].position = (carlist[j].position + carsspeed[j]) % 100
                 j += 1
main()