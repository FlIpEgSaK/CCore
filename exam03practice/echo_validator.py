def shadow_merge(list1: list[int], list2: list[int]) -> list[int]:
    x = 0
    y = 0
    res = []
    while x < len(list1) and y < len(list2):
        if list1[x] <= list2[y]:
            res.append(list1[x])
            x +=1
        else:
            res.append(list2[y])
            y +=1
    res.extend(list1[x:])
    res.extend(list2[y:])
    return res

def inter(s1: str, s2: str) -> str:
    res = []
    for x in s1:
        if x in s2 and x not in res:
                res.append(x)
    return "".join(res)

def number_base_converter(number: str, from_base: int, to_base: int) -> str:
    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if not (2 <= from_base <= 36) or not (2 <= to_base <= 36):
        return "ERROR"
    if not number:
        return "ERROR"
    try:
        nbr = int(number, from_base)
    except ValueError:
        return "ERROR"
    if nbr == 0:
        return "0"
    res = []
    while nbr > 0:
        remainder = nbr % to_base
        res.append(digits[remainder])
        nbr //= to_base
    return "".join(reversed(res))

def cryptic_sorter(strings: list[str]) -> list[str]:
    lst = strings[:]
    vowels = "AEIOUaeiou"
    n = len(lst)
    x = 0
    while x < n - 1:
        for y in range(n - x - 1):
            if len(lst[y]) > len(lst[y + 1]):
                lst[y], lst[y + 1] = lst[y + 1], lst[y]
            elif len(lst[y]) == len(lst[y + 1]):
                if lst[y].lower() > lst[y + 1].lower():
                    lst[y], lst[y + 1] = lst[y + 1], lst[y]
                elif lst[y].lower() == lst[y + 1].lower():
                    w = 0
                    q = 0
                    for s in lst[y]:
                        if s in vowels:
                            q +=1
                    for s in lst[y + 1]:
                        if s in vowels:
                            w +=1
                    if q > w:
                        lst[y], lst[y + 1] = lst[y + 1], lst[y]
        x +=1
    return lst

def hidenp(small: str, big: str) -> bool:
    x = 0
    s = 0
    if small == "":
        return True
    while s < len(big):
        while x < len(small) and s < len(big):
            if big[s] == small[x]:
                x +=1
                s +=1
            else:
                s +=1
        if x == len(small):
            return True
  
    return False

def shadow_merge(list1: list[int], list2: list[int]) -> list[int]:
    i = 0
    j = 0
    res = []
    while i < len(list1):
        while j < len(list2) and i < len(list1):
            if list1[i] < list2[j]:
                res.append(list1[i])
                i +=1
            else:
                res.append(list2[j])
                j +=1
        if j == len(list2):
            res.extend(list1[i:])
            return res
    res.extend(list1[i:])
    res.extend(list2[j:])
    return res
    
            
print(shadow_merge([1,3,5], [2,4,6]))
print(shadow_merge([1], [2,3,4]))
print(shadow_merge([1,1,2], []))
print(shadow_merge([], [1,2,3]))
print(shadow_merge([1,2,3], [4,5,6]))
print(shadow_merge([1,2,3,0, 3737237923973937297], [4,5,6]))
print(shadow_merge([-3927391,5747532,3387429], [-498234,-7845,6]))