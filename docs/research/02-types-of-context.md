# Research 02: Types of context and where they live

- **Date:** 2026-12-01
- **Used by:** steps 3 and 4 of the README
- **Origin:** sections 4 and 5 of the deleted write-paths note. The examples are rewritten for agent transcripts.

## Types of context

Step 3 labels each survivor with one type.

| # | Type | Example from a transcript | Changes |
|---|---|---|---|
| 1 | Reference | API docs, a library README | Seldom |
| 2 | Evidence | A file read, a grep hit, test output | Each tool call |
| 3 | State | The current branch, a file as it is now | Often |
| 4 | Relational | This function → its caller → its test | When code changes |
| 5 | Trace | "Tried X, it failed with Y" earlier in the session | Each turn |
| 6 | Pattern | "This repo always does Z" | Derived, across sessions |
| 7 | Policy | CLAUDE.md rules, permissions | Seldom |
| 8 | Procedural | Skills, how to run the tests | Seldom |
| 9 | Working | The current prompt and plan | Each turn |

Rules for labelling:

- Give each survivor one type. If two types fit, pick the one that made the chunk necessary.
- Write down survivors that fit no type. They can show a missing type.

## Types of memory

Step 4 builds a store only for the types that survive most.

| Memory | Candidate store | Context types | Answers |
|---|---|---|---|
| Episodic: what happened | Session log in SQLite (as in Pi) | 5, 2 | "What did I try, and what did I see?" |
| Semantic: what is true now | SQL tables or key-value | 1, 3, 7 | "What is the current state? What are the rules?" |
| Associative: what connects | Graph (Relate) | 4 | "What links this function to that failure?" |
| Reflective: what patterns exist | Analytics over many sessions (DuckDB) | 6 | "What usually works in this repo?" |
| Procedural: how to act | Files: skills, CLAUDE.md | 8 | "How do I do X here?" |
| Working: what the model sees now | The context window, built by the harness | 9 | The current turn |

Evidence (type 2) can also come from full-text search, or from the agent running grep itself. Step 4 compares those options at the same token budget.
