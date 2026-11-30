# Architecture decision records

This folder keeps the architecture decisions for Vajra. One file holds one decision.

## Index

| ADR | Title | Status |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-use-my-own-agent-transcripts.md) | Use my own agent transcripts as the data | Accepted |
| [0003](0003-measure-minimal-context-by-deletion.md) | Find the minimal sufficient context by deletion | Accepted |

## How to add an ADR

1. Copy [`template.md`](template.md).
2. Give it the next number and a short title.
3. Set the status to `Proposed`.
4. After agreement, set the status to `Accepted`.
5. Do not edit an accepted ADR. To change a decision, write a new ADR. Set the old status to `Superseded by NNNN`.
6. Add the ADR to the index above.

## Writing rules

ADRs use a loose form of ASD-STE100 (Simplified Technical English):

- Write one idea in one sentence.
- Keep sentences short: 20 words or fewer for instructions, 25 or fewer for descriptions.
- Use the active voice.
- Use the imperative for instructions ("Write the event." not "The event should be written.").
- Use the terms in the [glossary](../glossary.md) and use one term for one thing.
- Do not use idioms or metaphors in a decision. A metaphor can help in the context section only.
- Use tables and lists for data.
