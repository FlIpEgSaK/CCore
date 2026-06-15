import sys

print("-Command Quest-")
print("Program Name -> ", sys.argv[0])

if len(sys.argv) == 1:
    print("\nNo arguments provided.")
else:
    print("Arguments received: ", len(sys.argv) - 1)

    i = 1
    while i < len(sys.argv):
        print(f"Your argument nº{i} contains -> {sys.argv[i]}")
        i = i + 1

print(f"\nTotality of arguments: {len(sys.argv)}")
