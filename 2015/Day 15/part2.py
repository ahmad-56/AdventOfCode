import re 
import itertools 

user_input = """Sprinkles: capacity 2, durability 0, flavor -2, texture 0, calories 3
Butterscotch: capacity 0, durability 5, flavor -3, texture 0, calories 3
Chocolate: capacity 0, durability 0, flavor 5, texture -1, calories 8
Candy: capacity 0, durability -1, flavor 0, texture 5, calories 8"""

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

for i1, i2, i3, i4 in itertools.product(range(1, 101), repeat=4):
    if i1 + i2 + i3 + i4 == 100:
        c = (i1 * array[0][1]) + (i2 * array[1][1]) + (i3 * array[2][1]) + (i4 * array[3][1])
        d = (i1 * array[0][2]) + (i2 * array[1][2]) + (i3 * array[2][2]) + (i4 * array[3][2])
        f = (i1 * array[0][3]) + (i2 * array[1][3]) + (i3 * array[2][3]) + (i4 * array[3][3])
        t = (i1 * array[0][4]) + (i2 * array[1][4]) + (i3 * array[2][4]) + (i4 * array[3][4])
        cal = (i1 * array[0][-1]) + (i2 * array[1][-1]) + (i3 * array[2][-1]) + (i4 * array[3][-1])

        if not (c < 0 or d < 0 or f < 0 or t < 0) and cal == 500:
            net = c * d * f * t

        if net > best_total:
            best_total = net

print(f"Total Score: {best_total}")