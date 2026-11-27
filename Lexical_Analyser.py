import re

keywords = ["int", "float", "char", "double", "long", "short", "if", "else",
            "while", "for", "do", "return", "void", "switch", "case",
            "break", "continue"]

token_spec = [
    ("COMMENT", r"//[^\n]*|/\*.*?\*/"),
    ("STRING", r'"(?:\\.|[^"\\\n])*"'),
    ("CHAR", r"'(?:\\.|[^'\\\n])'"),
    ("FLOAT", r"[0-9]+\.[0-9]+(?![A-Za-z0-9_])"),
    ("INT", r"[0-9]+(?![A-Za-z0-9_])"),
    ("ID", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("OP", r"\+\+|--|==|!=|<=|>=|&&|\|\||\+=|-=|\*=|/=|%=|[+\-*/%=<>!&|]"),
    ("SPECIAL", r"[;,(){}\[\].:]"),
    ("SKIP", r"\s+"),
    ("INVALID", r"\S[A-Za-z0-9_]*"),
]

pattern = "|".join(f"(?P<{name}>{regex})" for name, regex in token_spec)

type_names = {
    "STRING": "String Constant",
    "CHAR": "Character Constant",
    "FLOAT": "Constant",
    "INT": "Constant",
    "OP": "Operator",
    "SPECIAL": "Special Symbol",
    "INVALID": "Invalid Token",
}

code = input("Enter a statement: ")

print("\nLEXICAL ANALYSIS")
print(f"{'Token':<20}Type")

for match in re.finditer(pattern, code, re.S):
    kind = match.lastgroup
    token = match.group()

    if kind in ("SKIP", "COMMENT"):
        continue

    if kind == "ID":
        print(f"{token:<20}{'Keyword' if token in keywords else 'Identifier'}")
    else:
        print(f"{token:<20}{type_names[kind]}")
      