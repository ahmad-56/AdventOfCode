inputfile = "input.txt"
with open(inputfile) as f:
    program = f.readline().strip()
    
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
    position = waypoints.index(target)
print(travel)