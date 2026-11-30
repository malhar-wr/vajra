# Vajra⚡️ — Aha! Moment For Agents

Lightning doesn't search the whole sky. Neither should your agent.

> **What is the smallest context that still gets the next turn right, and what kind of store would serve it?**

Every agent harness (Claude Code, Codex, Pi) spends the start of a task gathering context, then carries it turn after turn. Vajra measures how much of that context the next turn actually needs. Then it lets the answer, not a preference, decide whether a graph, SQL or anything else should store it.

> **Status:** experiment. No code yet. Step 1 is next.

## Why so simple

> "Context engineering is the delicate art and science of filling the context window with just the right information for the next step."
> — Andrej Karpathy, June 2025

> "Too much or too irrelevant and the LLM costs might go up and performance might come down."
> — Andrej Karpathy, same post

> "The first step to training a neural net is to not touch any neural net code at all and instead begin by thoroughly inspecting your data."
> — Andrej Karpathy, [A Recipe for Training Neural Networks](https://karpathy.github.io/2019/04/25/recipe/)

> "Don't start off trying to design and build the perfect system. Instead, build and train a basic system quickly—perhaps in just a few days."
> — Andrew Ng, *Machine Learning Yearning*, ch. 13

> "Possibly the most common error of a smart engineer is to optimise a thing that should not exist."
> — Elon Musk, Starbase tour, 2021

> Delete any part or process you can. If you do not end up adding back at least 10% of them, you didn't delete enough.
> — Musk's algorithm, as told by Walter Isaacson in *Elon Musk* (2023)

In Vajra terms: look at real transcripts before you design a store. Measure before you build. Delete context until the turn breaks.

## The metric

> **Context idiot index = tokens in context ÷ tokens in the minimal sufficient context**

The *minimal sufficient context* for a turn is what's left after deleting everything that doesn't change the agent's next action. An index of 1 is perfect. Nobody measures this per turn today.

## The data

My own agent sessions: Claude Code transcripts in `~/.claude/projects/`. They're real and already on disk, and they **never leave this machine**. Everything derived from them goes in `local/`, which git ignores. See [ADR 0002](docs/adr/0002-use-my-own-agent-transcripts.md).

## The steps

Do them in order. A step is done when its number is in [Findings](#findings).

| # | Step | How | Number it produces |
|---|---|---|---|
| 1 | **Measure the step-zero tax** | Parse transcripts. Count the tokens and tool calls spent exploring (reads, searches) before the first edit or answer. No model calls. | Median step-zero tokens per task |
| 2 | **Delete until it breaks** | Take 20 turns that went right. Delete context chunks one at a time. After each deletion, ask a small model for the next action. Stop when it no longer matches. See [ADR 0003](docs/adr/0003-measure-minimal-context-by-deletion.md). | Context idiot index |
| 3 | **Look at what survived** | By hand. Label each surviving chunk: recent state, keyword hit, chain of relations, similar past task. | The share of each label |
| 4 | **Build only the store the survivors ask for** | Recent state → SQLite. Keyword hits → full-text search. Chains of relations → a graph (Relate). Similar past tasks → embeddings. Serve its context and compare it with the oracle at the same budget. | Index for each store |
| 5 | **Wire the winner into a harness** | A hook or an MCP server. Automate last. | Tokens saved per task |

## Rules

- No store before step 3. The data picks the store.
- Use the cheapest model that can predict the next action.
- A loss is a finding. If the graph doesn't help, write that down.
- Keep each step to an evening or a weekend. If a step needs a plan, it's too big.

## Findings

| Step | Result | Surprise |
|---|---|---|
| 1 | — | — |

**Docs:** [decisions](docs/adr/README.md) · [glossary](docs/glossary.md) · [research](docs/research/01-are-context-graphs-worth-it.md)

## Licence

To be decided (likely MIT or Apache-2.0).
