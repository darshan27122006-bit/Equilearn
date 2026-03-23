line = "Lorem ipsum dolor sit, amet consectetur adipisicing elit. Tempore nobis culpa nihil ratione in sed aliquid ex minus consequatur adipisci."
count=0
words= line.split()
for word in words:
    for ch in word:
        if ch== "l" or ch== "L":
            count+=1
print("The count of L is:" ,count)
