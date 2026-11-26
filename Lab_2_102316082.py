import re

# Augmented Grammar

grammar = [
    ("E'", ("E",)),
    ("E", ("E", "+", "T")),
    ("E", ("T",)),
    ("T", ("T", "*", "F")),
    ("T", ("F",)),
    ("F", ("(", "E", ")")),
    ("F", ("id",))
]

non_terminals = ["E", "T", "F"]
terminals = ["(", "id", "+", "*", ")"]

follow = {
    "E": {"+", ")", "$"},
    "T": {"+", "*", ")", "$"},
    "F": {"+", "*", ")", "$"}
}


# Step 1: Closure Function

def closure(items):
    items = set(items)

    while True:
        new_items = set(items)

        for p, dot in items:
            lhs, rhs = grammar[p]

            if dot < len(rhs):
                symbol = rhs[dot]

                for i, (left, right) in enumerate(grammar):
                    if left == symbol:
                        new_items.add((i, 0))

        if new_items == items:
            return frozenset(items)

        items = new_items


# GOTO Function

def goto(items, symbol):
    moved = set()

    for p, dot in items:
        lhs, rhs = grammar[p]

        if dot < len(rhs) and rhs[dot] == symbol:
            moved.add((p, dot + 1))

    return closure(moved)


# Generate Canonical LR(0) Item Sets

states = [closure({(0, 0)})]
transitions = {}

for i, state in enumerate(states):
    for symbol in non_terminals + terminals:

        next_state = goto(state, symbol)

        if not next_state:
            continue

        if next_state not in states:
            states.append(next_state)

        j = states.index(next_state)
        transitions[i, symbol] = j


# Display LR(0) Item Sets

print("Canonical LR(0) Item Sets")

for i, state in enumerate(states):
    print(f"\nI{i}:")

    for p, dot in sorted(state):
        lhs, rhs = grammar[p]
        symbols = list(rhs)
        symbols.insert(dot, ".")

        print(lhs, "->", " ".join(symbols))


# Step 2: Generate ACTION and GOTO Tables

action_table = {}
goto_table = {}


def add_action(key, value):
    if key in action_table:
        if action_table[key] != value:
            raise ValueError("SLR Conflict")

    action_table[key] = value


for i, state in enumerate(states):

    for p, dot in state:
        lhs, rhs = grammar[p]

        if dot < len(rhs):
            symbol = rhs[dot]
            j = transitions[i, symbol]

            # Shift Action
            if symbol in terminals:
                add_action((i, symbol), f"s{j}")

            # GOTO Entry
            elif symbol in non_terminals:
                goto_table[i, symbol] = j

        # Accept Action
        elif p == 0:
            add_action((i, "$"), "acc")

        # Reduce Action
        else:
            for symbol in follow[lhs]:
                add_action((i, symbol), f"r{p}")


# Display ACTION and GOTO Tables

columns = ["id", "+", "*", "(", ")", "$"]

print("\nACTION and GOTO Table")
print("State\t" + "\t".join(columns + non_terminals))

for i in range(len(states)):
    row = [
        action_table.get((i, s), "-")
        for s in columns
    ]

    row += [
        str(goto_table.get((i, s), "-"))
        for s in non_terminals
    ]

    print(str(i) + "\t" + "\t".join(row))


# Step 3: Shift-Reduce Parsing

def parse(expression):
    tokens = re.findall(r"id|[+*()]|\S", expression)

    if any(token not in terminals for token in tokens):
        return False

    tokens.append("$")

    stack = [0]
    i = 0

    print("\nParsing Steps")
    print(f"{'Stack':<35}{'Input':<25}Action")

    while True:
        state = stack[-1]
        token = tokens[i]

        action = action_table.get((state, token))

        stack_text = " ".join(map(str, stack))
        input_text = " ".join(tokens[i:])

        print(f"{stack_text:<35}{input_text:<25}{action}")

        # Error
        if action is None:
            return False

        # Accept
        if action == "acc":
            return True

        # Shift
        elif action.startswith("s"):
            next_state = int(action[1:])

            stack.append(token)
            stack.append(next_state)
            i += 1

        # Reduce
        elif action.startswith("r"):
            p = int(action[1:])
            lhs, rhs = grammar[p]

            for _ in range(2 * len(rhs)):
                stack.pop()

            state = stack[-1]

            stack.append(lhs)
            stack.append(goto_table[state, lhs])


# Main Program

expression = input("\nEnter expression: ")

if parse(expression):
    print("\nAccept")
else:
    print("\nReject")