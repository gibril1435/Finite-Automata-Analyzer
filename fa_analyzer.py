import os
import sys

EPSILON = "e"
EPSILON_INPUTS = {"eps", "epsilon", "e", "ε"}


def clear():
    os.system("cls" if os.name == "nt" else "clear")

def normalize_symbol(sym):
    return EPSILON if sym.strip().lower() in EPSILON_INPUTS else sym.strip()

def prompt(text):
    return input(f"  {text}: ").strip()

def ok(msg):
    print(f"  [ok] {msg}")

def err(msg):
    print(f"  [!]  {msg}")

def section(title):
    print()
    print(title)
    print("-" * len(title))
    print()

def banner():
    print()
    print("  Finite Automata Analyzer")
    print("  ========================")
    print()


# Input Collection 

def collect_states():
    while True:
        raw = prompt("States (comma-separated, e.g. q0,q1,q2)")
        if not raw:
            err("States cannot be empty.")
            continue
        states = [s.strip() for s in raw.split(",") if s.strip()]
        if not states:
            err("Enter at least one state.")
            continue
        seen, dupes = set(), []
        for s in states:
            if s.lower() in seen:
                dupes.append(s)
            seen.add(s.lower())
        if dupes:
            err(f"Duplicate state(s): {', '.join(dupes)}.")
            continue
        ok(f"States: {', '.join(states)}")
        return states


def collect_alphabet():
    while True:
        raw = prompt("Alphabet (comma-separated, use 'eps' or 'e' for epsilon)")
        if not raw:
            err("Alphabet cannot be empty.")
            continue
        symbols = [normalize_symbol(s) for s in raw.split(",") if s.strip()]
        if not symbols:
            err("Enter at least one symbol.")
            continue
        seen, unique = set(), []
        for s in symbols:
            if s.lower() not in seen:
                seen.add(s.lower())
                unique.append(s)
        ok(f"Alphabet: {', '.join(unique)}")
        return unique


def collect_initial(states):
    lookup = {s.lower(): s for s in states}
    while True:
        raw = prompt("Initial state")
        if not raw:
            err("Initial state is required.")
            continue
        if raw.lower() not in lookup:
            err(f"'{raw}' is not a valid state. Choose from: {', '.join(states)}")
            continue
        initial = lookup[raw.lower()]
        ok(f"Initial state: {initial}")
        return initial


def collect_final(states):
    lookup = {s.lower(): s for s in states}
    while True:
        raw = prompt("Final/accepting states (comma-separated)")
        if not raw:
            err("At least one final state is required.")
            continue
        entries = [e.strip() for e in raw.split(",") if e.strip()]
        invalid = [e for e in entries if e.lower() not in lookup]
        if invalid:
            err(f"Invalid state(s): {', '.join(invalid)}. Valid: {', '.join(states)}")
            continue
        finals = list(dict.fromkeys(lookup[e.lower()] for e in entries))
        ok(f"Final states: {', '.join(finals)}")
        return finals


# Transition Table 

def build_transitions(states, alphabet):
    lookup = {s.lower(): s for s in states}
    table = {s: {sym: [] for sym in alphabet} for s in states}

    print()
    print("  Fill in each cell. One state for DFA-style (q1),")
    print("  multiple states for NFA-style (q1,q2), or leave blank for no transition.")
    print()

    for state in states:
        for symbol in alphabet:
            while True:
                raw = input(f"  d({state}, {symbol}) -> ").strip()
                if not raw:
                    table[state][symbol] = []
                    break
                parts = [p.strip() for p in raw.split(",") if p.strip()]
                invalid = [p for p in parts if p.lower() not in lookup]
                if invalid:
                    err(f"Invalid state(s): {', '.join(invalid)}. Valid: {', '.join(states)}")
                    continue
                table[state][symbol] = [lookup[p.lower()] for p in parts]
                break
        print()

    return table


# Table Rendering 

def render_table(states, alphabet, transitions, initial, finals):
    # Compute column widths
    state_width = max(len(s) + 3 for s in states)   # +3 for markers like "-> "
    state_width = max(state_width, 7)
    col_widths = []
    for sym in alphabet:
        cells = [",".join(transitions[s][sym]) or "-" for s in states]
        w = max(len(sym), max(len(c) for c in cells), 4)
        col_widths.append(w + 2)

    def row(cells, widths):
        return "  " + "  ".join(c.ljust(w) for c, w in zip(cells, widths))

    def divider(widths):
        return "  " + "  ".join("-" * w for w in widths)

    header = ["State".ljust(state_width)] + [alphabet[i].ljust(col_widths[i]) for i in range(len(alphabet))]
    all_widths = [state_width] + col_widths

    lines = []
    lines.append(divider(all_widths))
    lines.append(row(header, all_widths))
    lines.append(divider(all_widths))

    for state in states:
        marker = ""
        if state == initial and state in finals:
            marker = "->*"
        elif state == initial:
            marker = "->"
        elif state in finals:
            marker = "*"

        label = (marker + " " + state).strip().ljust(state_width)
        cells = [label]
        for sym in alphabet:
            dest = transitions[state][sym]
            cell = ",".join(dest) if dest else "-"
            cells.append(cell.ljust(col_widths[alphabet.index(sym)]))
        lines.append(row(cells, all_widths))

    lines.append(divider(all_widths))
    return "\n".join(lines)


# FA Classification 

def analyze(states, alphabet, transitions):
    has_eps_alpha = EPSILON in alphabet
    eps_state = next((s for s in states if transitions[s].get(EPSILON)), None)

    if has_eps_alpha or eps_state:
        if eps_state:
            dest = ",".join(transitions[eps_state][EPSILON])
            return "e-NFA", f"state '{eps_state}' has a transition on epsilon -> {{{dest}}}"
        return "e-NFA", "the alphabet contains epsilon"

    for state in states:
        for sym in alphabet:
            n = len(transitions[state][sym])
            if n == 0:
                return "NFA", f"state '{state}' has no transition on '{sym}'"
            if n > 1:
                dest = ",".join(transitions[state][sym])
                return "NFA", f"state '{state}' has {n} transitions on '{sym}' -> {{{dest}}}"

    return "DFA", "every state has exactly 1 transition for every symbol"


def find_unreachable(states, alphabet, transitions, initial):
    visited = {initial}
    queue = [initial]
    while queue:
        cur = queue.pop()
        for sym in alphabet:
            for nxt in transitions[cur][sym]:
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
    return [s for s in states if s not in visited]


# Results 

def show_results(states, alphabet, transitions, initial, finals):
    fa_type, reason = analyze(states, alphabet, transitions)
    unreachable = find_unreachable(states, alphabet, transitions, initial)

    section("Transition Table")
    print(render_table(states, alphabet, transitions, initial, finals))
    print()
    print("  Legend:  ->  initial state    *  final state    -  no transition")

    section("Result")
    type_labels = {
        "DFA":   "DFA   - Deterministic Finite Automaton",
        "NFA":   "NFA   - Non-deterministic Finite Automaton",
        "e-NFA": "e-NFA - Epsilon Non-deterministic Finite Automaton",
    }
    print(f"  Type:    {type_labels[fa_type]}")
    print(f"  Reason:  {reason}")

    section("Summary")
    print(f"  States        : {', '.join(states)} ({len(states)} total)")
    print(f"  Alphabet      : {', '.join(alphabet)}")
    print(f"  Initial state : {initial}")
    print(f"  Final states  : {', '.join(finals)}")
    print(f"  FA type       : {fa_type}")
    if unreachable:
        print(f"  Unreachable   : {', '.join(unreachable)} (not reachable from {initial})")
    print()


# Main 

def run_once():
    banner()

    section("Define Automaton")
    states = collect_states()
    print()
    alphabet = collect_alphabet()
    print()
    initial = collect_initial(states)
    print()
    finals = collect_final(states)

    print()
    input("  Press Enter to fill in the transition table...")

    clear()
    banner()
    section("Transition Table Input")
    transitions = build_transitions(states, alphabet)

    print("  Completed table:")
    print()
    print(render_table(states, alphabet, transitions, initial, finals))
    print()
    print("  Legend:  ->  initial    *  final    -  no transition")
    print()
    input("  Press Enter to see the analysis...")

    clear()
    banner()
    show_results(states, alphabet, transitions, initial, finals)


def main():
    while True:
        clear()
        try:
            run_once()
        except KeyboardInterrupt:
            print("\n\n  Goodbye!")
            sys.exit(0)

        resp = input("  Analyze another FA? (y/n) [y]: ").strip().lower()
        if resp in ("n", "no"):
            print()
            print("  Goodbye!")
            print()
            break


if __name__ == "__main__":
    main()
