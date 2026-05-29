# Finite Automata Analyzer

A terminal program that lets you interactively build a finite automaton and automatically classifies it as a **DFA**, **NFA**, or **ε-NFA** with a clear explanation.

## Requirements

- Python 3.10+
- No external dependencies

## Usage

```bash
python fa_analyzer.py
```

## How It Works

The program walks you through four steps:

1. **Define the automaton** — enter states, alphabet, initial state, and final states
2. **Fill the transition table** — prompted cell by cell: `δ(state, symbol) →`
3. **Review** — see the completed table before analysis
4. **Results** — classification with reason, full table, and summary

After results are shown you can reset and analyze another FA or exit.

## Transition Table Input

| What you type | Meaning |
|---|---|
| `q1` | Single destination (DFA-style) |
| `q1, q2` | Multiple destinations (NFA-style) |
| *(empty / Enter)* | No transition — ∅ |

## Epsilon (ε)

All of these are accepted as epsilon when entering the alphabet:

```
eps   epsilon   ε   e
```

Any of them will be normalized to `ε` internally.

## Classification Rules

| Type | Condition |
|---|---|
| **ε-NFA** | Alphabet contains `ε`, or any transition is defined on `ε` |
| **NFA** | Any state has 0 or more than 1 transition on a non-ε symbol |
| **DFA** | Every state has exactly 1 transition for every symbol |

The result panel shows the exact reason, e.g.:

```
NFA – state 'q1' has 2 transitions on 'a' → {q0, q2}
```

## Examples

### DFA — binary strings ending in 1

```
States:        q0, q1
Alphabet:      0, 1
Initial:       q0
Final:         q1

δ(q0, 0) → q0      δ(q0, 1) → q1
δ(q1, 0) → q0      δ(q1, 1) → q1
```

### NFA — strings containing 'ab'

```
States:        q0, q1, q2
Alphabet:      a, b
Initial:       q0
Final:         q2

δ(q0, a) → q0, q1    δ(q0, b) → q0
δ(q1, a) →           δ(q1, b) → q2
δ(q2, a) → q2        δ(q2, b) → q2
```

### ε-NFA — epsilon closure example

```
States:        q0, q1, q2
Alphabet:      a, eps
Initial:       q0
Final:         q2

δ(q0, a)   → q1      δ(q0, eps) → q2
δ(q1, a)   → q1      δ(q1, eps) →
δ(q2, a)   →         δ(q2, eps) →
```

## Table Legend

| Marker | Meaning |
|---|---|
| `→` | Initial state |
| `*` | Final / accepting state |
| `→*` | Both initial and final |
| `∅` | No transition defined |

Unreachable states (not reachable from the initial state) are flagged in the summary.
