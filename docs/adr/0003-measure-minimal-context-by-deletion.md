# 0003. Find the minimal sufficient context by deletion

- **Status:** Accepted
- **Date:** 2026-11-30
- **Related:** 0002

## Context

To score a store, you need to know what the turn actually needed. No label for this exists. The transcript shows what the agent did next. It does not show which context caused it.

## Decision

Delete context chunks until the next action changes. The chunks that remain are the minimal sufficient context.

- Pick turns that went right: the next action was an edit or command that the session kept.
- Split the context into chunks: one tool result, one message or one file read.
- Delete one chunk. Ask a small model for the next action. Keep the deletion if the action still matches. Otherwise put the chunk back.
- An action matches if the tool name and its main target (file path or command) are the same.
- Run each check 3 times. Count a match only if most runs match.
- Start with 20 turns.

## Consequences

**Good:**

- Gives a label for each turn: what it needed.
- The labels show which store to build.

**Bad:**

- "Same next action" stands in for task success. It is not the same thing.
- The result depends on the order of deletion. Delete the largest chunks first, so the order is the same on every run.
- Costs model calls: about chunks × 3 for each turn.

## Alternatives

| Alternative | Why we did not choose it |
|---|---|
| Ask a model which context mattered | It guesses. Deletion measures. |
| Run each task to completion for each deletion | Too slow and too costly for a first pass. |
