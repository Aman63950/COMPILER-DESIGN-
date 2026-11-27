
# Operator Precedence Parser

grammar = {
    "E": ["E+E", "E*E", "i"]
}

# Operator precedence table
precedence = {
    '+': {'+': '>', '*': '<', 'i': '<', '$': '>'},
    '*': {'+': '>', '*': '>', 'i': '<', '$': '>'},
    'i': {'+': '>', '*': '>', '$': '>'},
    '$': {'+': '<', '*': '<', 'i': '<', '$': 'A'}
}

# Input string
string = input("Enter input string: ") + "$"

stack = ["$"]
i = 0

print("\nStack\t\tInput\t\tAction")

while True:

    # Find topmost terminal in stack
    j = len(stack) - 1

    while j >= 0 and stack[j] not in precedence:
        j -= 1

    top = stack[j]
    current = string[i]

    # Check precedence relation
    if current not in precedence.get(top, {}):
        print("String Rejected")
        break

    relation = precedence[top][current]

    # SHIFT operation
    if relation in ("<", "="):
        stack.append(current)

        print(stack, "\t", string[i:], "\tShift")
        i += 1

    # REDUCE operation
    elif relation == ">":

        if stack[-1] == "i":
            stack[-1] = "E"

        elif (len(stack) >= 3 and
              stack[-1] == "E" and
              stack[-2] in ("+", "*") and
              stack[-3] == "E"):

            stack[-3:] = ["E"]

        else:
            print("String Rejected")
            break

        print(stack, "\t", string[i:], "\tReduce")

    # ACCEPT operation
    elif relation == "A":

        if stack == ["$", "E"] and current == "$":
            print("String Accepted")
        else:
            print("String Rejected")

        break
