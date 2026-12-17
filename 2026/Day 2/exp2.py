# plan: rearrange and use the old function created
global distance, waypoints
waypoints = "roygbv"
distance = {
    "r" : 0,
    "o" : 1,
    "y" : 2,
    "g" : 3,
    "b" : 4,
    "v" : 5
}

def dist(program):
    global distance, waypoints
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
    return travel    

def rearrange(program):
    new_waypoints = "rvbgyo"
    new = ""
    for i in range(6):
        new += new_waypoints[i] * program.count(new_waypoints[i])
    return new

program = "rybryb" # 32
new_program = rearrange(program)
print(dist(new_program))