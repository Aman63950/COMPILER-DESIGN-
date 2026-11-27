
from collections import defaultdict, deque

n = int(input("Enter number of productions: "))
P = defaultdict(list)

# Read grammar
for _ in range(n):
    l, r = input("Enter production: ").replace(" ", "").split("=")
    for p in r.split("|"):
        P[l].append(tuple("" if p in ("#", "ε") else p))

start = next(iter(P))
aug = start + "'"
P[aug] = [(start,)]

N = set(P)
T = {x for l in P for r in P[l] for x in r if x not in N}
T.add("$")

# FIRST sets
FIRST = {x: {x} for x in T}
FIRST.update({x: set() for x in N})

def first(s):
    if not s:
        return {"#"}

    result = set()
    for x in s:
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
            FIRST[l] |= first(r)
            if len(FIRST[l]) != old:
                change = True

# FOLLOW sets
FOLLOW = {x: set() for x in N}
FOLLOW[start].add("$")

change = True
while change:
    change = False
    for l in P:
        for r in P[l]:
            for i, x in enumerate(r):
                if x in N:
                    f = first(r[i+1:])
                    old = len(FOLLOW[x])
                    FOLLOW[x] |= f - {"#"}
                    if "#" in f:
                        FOLLOW[x] |= FOLLOW[l]
                    if len(FOLLOW[x]) != old:
                        change = True

# Closure
def closure(items):
    items = set(items)
    change = True

    while change:
        change = False
        for l, r, d in list(items):
            if d < len(r) and r[d] in N:
                for p in P[r[d]]:
                    item = (r[d], p, 0)
                    if item not in items:
                        items.add(item)
                        change = True

    return frozenset(items)

# GOTO
def goto(items, x):
    return closure({
        (l, r, d+1)
        for l, r, d in items
        if d < len(r) and r[d] == x
    })

# Construct LR(0) states
states = [closure({(aug, (start,), 0)})]
trans = {}
q = deque([0])

while q:
    i = q.popleft()

    for x in T | N:
        s = goto(states[i], x)

        if s:
            if s not in states:
                states.append(s)
                q.append(len(states)-1)

            trans[i, x] = states.index(s)

# Display states
print("\nLR(0) STATES")
for i, s in enumerate(states):
    print("\nI", i)
    for l, r, d in sorted(s):
        r = list(r)
        r.insert(d, ".")
        print(l, "->", "".join(r))

# Construct SLR(1) parsing table
A, G = defaultdict(dict), defaultdict(dict)
PL = [(l, r) for l in P if l != aug for r in P[l]]

def add(i, x, v):
    if x in A[i] and A[i][x] != v:
        print("SLR(1) CONFLICT!")
        raise SystemExit
    A[i][x] = v

for i, s in enumerate(states):
    for l, r, d in s:
        if d < len(r):
            x = r[d]
            j = trans[i, x]

            if x in T and x != "$":
                add(i, x, ("s", j))
            elif x in N:
                G[i][x] = j

        elif l == aug:
            add(i, "$", ("acc",))

        else:
            for x in FOLLOW[l]:
                add(i, x, ("r", PL.index((l, r))+1))

# Display parsing table
cols = sorted(T) + sorted(N - {aug})

print("\nSLR(1) PARSING TABLE")
print("State", *cols, sep="\t")

for i in range(len(states)):
    row = []
    for x in cols:
        if x in A[i]:
            v = A[i][x]
            if v[0] == "s":
                row.append("s" + str(v[1]))
            elif v[0] == "r":
                row.append("r" + str(v[1]))
            else:
                row.append("acc")
        else:
            row.append(str(G[i][x]) if x in G[i] else "-")

    print(i, *row, sep="\t")

# Parse input string
string = input("\nEnter input string: ").replace(" ", "") + "$"
stack = [0]
pos = 0

print("\nPARSING PROCESS")
print("{:<18} {:<15} {}".format("Stack", "Input", "Action"))

while True:
    i, x = stack[-1], string[pos]
    action = A[i].get(x)

    st = " ".join(map(str, stack))
    remaining = string[pos:]

    if action is None:
        print("{:<18} {:<15} ERROR".format(st, remaining))
        print("\nSTRING REJECTED")
        break

    if action[0] == "s":
        print("{:<18} {:<15} SHIFT {}".format(
            st, remaining, action[1]))
        stack.extend([x, action[1]])
        pos += 1

    elif action[0] == "r":
        l, r = PL[action[1]-1]

        print("{:<18} {:<15} REDUCE {} -> {}".format(
            st, remaining, l, "".join(r) or "#"))

        for _ in range(2 * len(r)):
            stack.pop()

        stack.extend([l, G[stack[-1]][l]])

    else:
        print("{:<18} {:<15} ACCEPT".format(
            st, remaining))
        print("\nSTRING ACCEPTED")
        break
