# NFA for (a/b)*abb

nfa = {
    0: {"e": {1, 7}},
    1: {"e": {2, 4}},
    2: {"a": {3}},
    3: {"e": {6}},
    4: {"b": {5}},
    5: {"e": {6}},
    6: {"e": {1, 7}},
    7: {"a": {8}},
    8: {"b": {9}},
    9: {"b": {10}},
    10: {}
}

alphabet = ["a", "b"]
start = 0
final = 10

def epsilon_closure(states):
    closure = set(states)
    stack = list(states)

    while stack:
        state = stack.pop()

        for next_state in nfa[state].get("e", set()):
            if next_state not in closure:
                closure.add(next_state)
                stack.append(next_state)

    return frozenset(closure)


def move(states, symbol):
    result = set()

    for state in states:
        result.update(nfa[state].get(symbol, set()))

    return result


def build_dfa():
    initial = epsilon_closure({start})

    states = [initial]
    dfa = {}

    for state in states:
        dfa[state] = {}

        for symbol in alphabet:
            new_state = epsilon_closure(
                move(state, symbol)
            )

            if new_state not in states:
                states.append(new_state)

            dfa[state][symbol] = new_state

    accepting = {
        state for state in states
        if final in state
    }

    return dfa, initial, accepting


def minimize(dfa, initial, accepting):
    groups = [
        accepting,
        set(dfa) - accepting
    ]
    groups = [g for g in groups if g]

    while True:
        group_id = {
            state: i
            for i, group in enumerate(groups)
            for state in group
        }

        new_groups = []

        for group in groups:
            buckets = {}

            for state in group:
                signature = tuple(
                    group_id[dfa[state][symbol]]
                    for symbol in alphabet
                )

                buckets.setdefault(
                    signature, set()
                ).add(state)

            new_groups.extend(buckets.values())

        if new_groups == groups:
            break

        groups = new_groups

    minimized = {}

    for i, group in enumerate(groups):
        state = next(iter(group))

        minimized[i] = {
            symbol: group_id[dfa[state][symbol]]
            for symbol in alphabet
        }

    new_final = {group_id[s] for s in accepting}

    return minimized, group_id[initial], new_final


def accepts(dfa, state, accepting, text):
    for char in text:
        if char not in alphabet:
            return False

        state = dfa[state][char]

    return state in accepting


dfa, initial, accepting = build_dfa()

print("DFA states:", len(dfa))

dfa, initial, accepting = minimize(
    dfa, initial, accepting
)

print("Minimized DFA states:", len(dfa))
print("Transition table:", dfa)

text = input("Enter string: ")

if accepts(dfa, initial, accepting, text):
    print("Accept")
else:
    print("Not Accepted")