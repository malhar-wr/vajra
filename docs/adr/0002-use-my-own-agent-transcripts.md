# 0002. Use my own agent transcripts as the data

- **Status:** Accepted
- **Date:** 2026-11-30
- **Related:** 0003

## Context

The question is about the next turn of a real agent harness. Synthetic data cannot show what a real turn needs. Real Claude Code transcripts are already on disk in `~/.claude/projects/`: 55 sessions in 8 projects, 86 MB on 2026-11-30.

Transcripts are private. They hold code, file contents and personal details.

## Decision

Use my own Claude Code transcripts as the only data. Keep them and everything derived from them on this machine.

- Read transcripts in place. Do not copy them into the repo.
- Write derived data to `local/`. Git ignores `local/`.
- Commit only code, aggregate numbers and hand-written findings.
- Send transcript content only to the model API used for step 2.

## Consequences

**Good:**

- Real turns, at no cost to collect.
- Step 1 needs no model calls.

**Bad:**

- One person's habits. The results are insight, not a general claim.
- Others cannot rerun the exact numbers. They can run the code on their own transcripts.

## Alternatives

| Alternative | Why we did not choose it |
|---|---|
| Synthetic workforce data (the first plan) | It does not answer a question about harness turns. |
| Public agent trace datasets | Add later to check that the results generalise. |
