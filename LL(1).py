n = int(input("Enter number of productions: "))
P = {}
for _ in range(n):
    l, r = input("Enter production: ").replace(" ", "").split("=")
    P.setdefault(l, []).append(r)
start = next(iter(P))
N = set(P)
T = {x for l in P for r in P[l] for x in r if x not in N}
T.discard("#")
T.add("$")
FIRST = {x: set() for x in N}
def first(s):
    result = set()
    if not s:
        return {"#"}
    for x in s:
        if x not in N:
            result.add(x)
            break
        result |= FIRST[x] - {"#"}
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
            FIRST[l] |= first("" if r in ("#", "ε") else r)
            if len(FIRST[l]) != old:
                change = True
print("\nFIRST SETS")
for x in P:
    print(x, "=", FIRST[x])
FOLLOW = {x: set() for x in N}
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
                    FOLLOW[x] |= f - {"#"}
                    if "#" in f or i == len(r)-1:
                        FOLLOW[x] |= FOLLOW[l]
                    if len(FOLLOW[x]) != old:
                        change = True
print("\nFOLLOW SETS")
for x in P:
    print(x, "=", FOLLOW[x])
M = {x: {} for x in N}
conflict = False
for l in P:
    for r in P[l]:
        rhs = "" if r in ("#", "ε") else r
        f = first(rhs)
        for x in f - {"#"}:
            if x in M[l] and M[l][x] != rhs:
                conflict = True
            M[l][x] = rhs
        if "#" in f:
            for x in FOLLOW[l]:
                if x in M[l] and M[l][x] != rhs:
                    conflict = True
                M[l][x] = rhs
print("\nLL(1) PARSING TABLE")
print("NT", *sorted(T), sep="\t")
for l in P:
    print(l, end="\t")
    for x in sorted(T):
        print(l + "->" + (M[l][x] or "#")
              if x in M[l] else "-", end="\t")
    print()
if conflict:
    print("\nGrammar is NOT LL(1)")
    exit()
string = input("\nEnter input string: ").replace(" ", "") + "$"
stack = ["$", start]
pos = 0
print("\nPARSING PROCESS")
print("{:<18} {:<15} {}".format("Stack", "Input", "Action"))
while True:
    top = stack[-1]
    x = string[pos]
    st = " ".join(stack)
    if top == x == "$":
        print("{:<18} {:<15} ACCEPT".format(st, string[pos:]))
        print("\nSTRING ACCEPTED")
        break
    if top not in N:
        if top == x:
            print("{:<18} {:<15} MATCH {}".format(
                st, string[pos:], x))
            stack.pop()
            pos += 1
        else:
            print("{:<18} {:<15} ERROR".format(st, string[pos:]))
            print("\nSTRING REJECTED")
            break
    elif x in M[top]:
        rhs = M[top][x]
        print("{:<18} {:<15} {} -> {}".format(
            st, string[pos:], top, rhs or "#"))
        stack.pop()
        for ch in reversed(rhs):
            stack.append(ch)
    else:
        print("{:<18} {:<15} ERROR".format(st, string[pos:]))
        print("\nSTRING REJECTED")
        break
