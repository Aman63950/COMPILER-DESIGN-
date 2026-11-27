from collections import defaultdict, deque
n = int(input("Enter number of productions: "))
P = defaultdict(list)
for _ in range(n):
    l, r = input("Enter production: ").replace(" ", "").split("=")
    P[l].append(tuple("" if r in ("#", "ε") else r))
start = next(iter(P))
N = set(P)
T = {x for l in P for r in P[l] for x in r if x not in N}
T.add("$")
aug = start + "'"
P[aug] = [(start,)]
N.add(aug)
FIRST = {x: {x} for x in T}
FIRST.update({x: set() for x in N})
def first(s):
    if not s:
        return {"#"}
    result = set()
    for x in s:
        result |= FIRST.get(x, {x}) - {"#"}
        if "#" not in FIRST.get(x, {x}):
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
def closure(items):
    items = set(items)
    change = True
    while change:
        change = False
        for l, r, d, a in list(items):
            if d < len(r) and r[d] in N:
                B = r[d]
                for p in P[B]:
                    for b in first(r[d+1:] + (a,)) - {"#"}:
                        item = (B, p, 0, b)
                        if item not in items:
                            items.add(item)
                            change = True
    return frozenset(items)
def goto(items, x):
    return closure({
        (l, r, d+1, a)
        for l, r, d, a in items
        if d < len(r) and r[d] == x
    })
states = [closure({(aug, (start,), 0, "$")})]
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
groups, mapping, L = {}, {}, []
for i, s in enumerate(states):
    c = frozenset((l, r, d) for l, r, d, a in s)
    if c not in groups:
        groups[c] = len(L)
        L.append(set())
    j = groups[c]
    mapping[i] = j
    L[j].update(s)
L = [frozenset(s) for s in L]
LT = {(mapping[i], x): mapping[j] for (i, x), j in trans.items()}
print("\nLALR(1) STATES")
for i, s in enumerate(L):
    print("\nI", i)
    for l, r, d, a in sorted(s):
        r = list(r)
        r.insert(d, ".")
        print(l, "->", "".join(r), ",", a)
A, G = defaultdict(dict), defaultdict(dict)
PL = [(l, r) for l in P if l != aug for r in P[l]]
def add(i, x, v):
    if x in A[i] and A[i][x] != v:
        print("LALR(1) CONFLICT!")
        raise SystemExit
    A[i][x] = v
for i, s in enumerate(L):
    for l, r, d, a in s:
        if d < len(r):
            x = r[d]
            j = LT[i, x]
            if x in T and x != "$":
                add(i, x, ("s", j))
            elif x in N:
                G[i][x] = j
        elif l == aug:
            add(i, "$", ("acc",))
        else:
            add(i, a, ("r", PL.index((l, r))+1))
cols = sorted(T) + sorted(N - {aug})
print("\nLALR(1) PARSING TABLE")
print("State", *cols, sep="\t")
for i in range(len(L)):
    row = []
    for x in cols:
        if x in A[i]:
            v = A[i][x]
            row.append("s"+str(v[1]) if v[0] == "s"
                       else "r"+str(v[1]) if v[0] == "r"
                       else "acc")
        else:
            row.append(str(G[i][x]) if x in G[i] else "-")
    print(i, *row, sep="\t")
string = input("\nEnter input string: ").replace(" ", "") + "$"
stack = [0]
pos = 0
print("\nPARSING PROCESS")
print("Stack\t\tInput\t\tAction")
while True:
    i, x = stack[-1], string[pos]
    action = A[i].get(x)
    print(stack, "\t", string[pos:], end="\t")
    if action is None:
        print("ERROR")
        print("STRING REJECTED")
        break
    if action[0] == "s":
        print("SHIFT", action[1])
        stack.extend([x, action[1]])
        pos += 1
    elif action[0] == "r":
        l, r = PL[action[1]-1]
        print("REDUCE", l, "->", "".join(r) or "#")
        for _ in range(2*len(r)):
            stack.pop()
        stack.extend([l, G[stack[-1]][l]])
    else:
        print("ACCEPT")
        print("STRING ACCEPTED")
        break
