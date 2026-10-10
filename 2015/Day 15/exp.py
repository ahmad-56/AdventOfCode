import re 
import itertools 

user_input = """Butterscotch: capacity -1, durability -2, flavor 6, texture 3, calories 8
Cinnamon: capacity 2, durability 3, flavor -2, texture -1, calories 3"""

lines = user_input.splitlines()
best_total = 0
net = 0
array = []
lines = user_input.splitlines()
for line in lines:
    line = re.split(r'[,\s]+', line)
    #assign values
    ingredient = line[0]
    capacity = line[2]
    durability = line[4]
    flavor = line[6]
    texture = line[8]
    calories = line[-1]

    array.append([ingredient, int(capacity), int(durability), int(flavor), int(texture), int(calories)])

for i1, i2 in itertools.product(range(1, 101), repeat=2):
    if i1 + i2 == 100:
        c = (i1 * array[0][1]) + (i2 * array[1][1])
        d = (i1 * array[0][2]) + (i2 * array[1][2])
        f = (i1 * array[0][3]) + (i2 * array[1][3])
        t = (i1 * array[0][4]) + (i2 * array[1][4])

        if not (c < 0 or d < 0 or f < 0 or t < 0):
            net = c * d * f * t

        if net > best_total:
            best_total = net

print(f"Total Score: {best_total}") #62842880