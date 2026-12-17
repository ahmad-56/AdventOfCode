inputfile = "input.txt"

array = []
countarray = []
with open(inputfile) as f:
    lines = f.read().splitlines()
    for num in lines:
        count = lines.count(num)
        if int(num) not in array:
            array.append(int(num))
            countarray.append(count)

total = 1
tries = 0
while tries < 3:
    index = countarray.index(max(countarray))
    count_max = countarray.pop(index)
    array_max = array.pop(index)
    total *= array_max
    print(array_max)
    tries += 1

print(f"IDs Total: {total}")