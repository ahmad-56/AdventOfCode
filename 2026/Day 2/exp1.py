# plan: create a single string of waypoints and loop around it like a circular array

program = "obbvb" # 16
# "roygbv" - 11
# "vbgyor" - 30
# "vvvvvv" - 35

waypoints = "roygbv"
distance = {
    "r" : 0,
    "o" : 1,
    "y" : 2,
    "g" : 3,
    "b" : 4,
    "v" : 5
}

position = 0
travel = 0
for i in range(len(program)):
    target = program[i]
    pos = distance[target] - position
    if pos <= 0:
        pos += 6
    travel += pos
    print(f"At: {waypoints[position]}, T: {target}, next: {pos}")
    position = waypoints.index(target)
print(travel)