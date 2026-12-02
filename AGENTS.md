# AGENTS.md

Vajra is a small experiment, not a product. Read [README.md](README.md) first: the question, the metric, the steps and the findings so far.

## Rules

- **Transcripts are private.** Read `~/.claude/projects/` in place. Write anything derived from it to `local/` only (git ignores it). Never commit, paste or quote transcript content. The README gets aggregate numbers only.
- **Do the steps in order.** Do not build a store before step 3 has labelled the survivors. The data picks the store.
- **Model loops use Sonnet** (`claude-sonnet-5-5`), not Opus. Use the cheapest model that can predict the next action.
- **One script per step:** `steps/stepN_<name>.py`, Python standard library only, run with `python3`. Add a dependency only when a step cannot work without it.
- **Record every result.** When a step produces a number, add it to Findings in the README. A loss is a finding.
- **Delete before you add.** If a change needs a plan, the step is too big.

## Docs

- Decisions: `docs/adr/`. Follow the writing rules in [docs/adr/README.md](docs/adr/README.md).
- Terms: [docs/glossary.md](docs/glossary.md). Use one term for one thing.
- Research: `docs/research/`. Step 3 labels with the types in [research 02](docs/research/02-types-of-context.md).
