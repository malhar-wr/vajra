# 0001. Record architecture decisions

- **Status:** Accepted
- **Date:** 2026-11-30
- **Related:** —

## Context

Vajra is a small experiment. Other people will read it, fork it and change it. They must know why the design is as it is. Chat history and memory do not keep this information.

## Decision

Record each architecture decision as an ADR in `docs/adr/`.

- Use the template in `docs/adr/template.md`.
- Write in loose ASD-STE100 style. The rules are in `docs/adr/README.md`.
- Use the terms in `docs/glossary.md`.
- Keep research in `docs/research/`. ADRs refer to research. ADRs do not repeat it.

## Consequences

**Good:**

- A new reader can learn the design in a short time.
- A changed decision keeps its history.

**Bad:**

- Each decision needs a short document. This takes some time.

## Alternatives

| Alternative | Why we did not choose it |
|---|---|
| Decisions in the README only | The README becomes too long. Old decisions get lost. |
| No written decisions | Readers cannot learn why. That is the main purpose of an experiment in the open. |
