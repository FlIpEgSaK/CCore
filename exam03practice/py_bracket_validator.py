def py_bracket_validator(string:str) -> bool:
    dist = {"[":"]", "{":"}", "(":")"}
    lst = []

    for s in string:
        if s in dist:
            lst.append(s)
        elif s in dist.values():
            if lst and dist[lst.pop()] == s:
                continue
            else:
                return False
    return len(lst) == 0
    
def main():
    if py_bracket_validator(input("type here:")) == False:
        print("False")
    else:
        print(True)
    return 0

if __name__ == "__main__":
    main()