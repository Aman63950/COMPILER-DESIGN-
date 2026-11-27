n = int(input("Enter number of productions: "))
P = {}
for i in range(n):
    l, r = input("Enter production: ").replace(" ", "").split("=")
    P.setdefault(l, []).append(r)
N = set(P)
FIRST = {x: set() for x in N}
FOLLOW = {x: set() for x in N}
def first(s):
    result = set()
    if not s:
        return {"#"}
    for x in s:
        if x not in N:
            result.add(x)
            break
        result.update(FIRST[x] - {"#"})
        if "#" not in FIRST[x]:
            break
    else:
        result.add("#")
    return result
change = True
while change:
    change = False
    for l in P:
        for r in P[l]:
            old = len(FIRST[l])
            FIRST[l].update(first("" if r in ("#", "ε") else r))
            if old != len(FIRST[l]):
                change = True
start = next(iter(P))
FOLLOW[start].add("$")
change = True
while change:
    change = False
    for l in P:
        for r in P[l]:
            if r in ("#", "ε"):
                continue
            for i, x in enumerate(r):
                if x in N:
                    f = first(r[i+1:])
                    old = len(FOLLOW[x])
                    FOLLOW[x].update(f - {"#"})
                    if "#" in f or i == len(r)-1:
                        FOLLOW[x].update(FOLLOW[l])
                    if old != len(FOLLOW[x]):
                        change = True
print("\nFIRST SETS")
for x in P:
    print("FIRST(", x, ") =", FIRST[x])
print("\nFOLLOW SETS")
for x in P:
    print("FOLLOW(", x, ") =", FOLLOW[x])
