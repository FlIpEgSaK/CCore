import sys

scores: list[int] = []

i = 1
while i < len(sys.argv):
    try:
        score = int(sys.argv[i])
        scores.append(score)
    except ValueError:
        print(f"Invalid Score: {sys.argv[i]}")
    i = i + 1

print("==== Score Stats ====")

if len(sys.argv) == 1:
    print("No Scores Provided!")
elif len(scores) == 0:
    print("No Valid Scores Provided!")
else:
    total = sum(scores)
    average = total / len(scores)
    highest = max(scores)
    lowest = min(scores)
    Srange = highest - lowest

    print(f"Scores:{scores}   ({len(scores)})")
    print(f"Total Score: [{total}]")
    print(f"Average Score: [{average}]")
    print(f"Highest Score Provided: [{highest}]")
    print(f"Lowest Score Provided: [{lowest}]")
    print(f"Range In-Between Scores: [{Srange}]")
