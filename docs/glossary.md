# Glossary

Vajra docs use these terms. Use one term for one thing.

| Term | Meaning |
|---|---|
| **Context** | Everything in the model's input for one turn. |
| **Turn** | One model call and the action that it produces. |
| **Harness** | The program that runs an agent and builds its context. For example Claude Code, Codex or Pi. |
| **Step zero** | The exploration (reads, searches) that a harness does before its first edit or answer. |
| **Step-zero tax** | The tokens and tool calls spent on step zero. |
| **Chunk** | One piece of context that can be deleted: a tool result, a message or a file read. |
| **Next-action match** | The model's next action has the same tool name and main target (file path or command) as the real one. |
| **Minimal sufficient context** | The chunks that remain after you delete every chunk whose deletion keeps a next-action match. |
| **Survivor** | A chunk in the minimal sufficient context. |
| **Context type** | One of the 9 kinds of context in [research 02](research/02-types-of-context.md): reference, evidence, state, relational, trace, pattern, policy, procedural, working. |
| **Context idiot index** | Tokens in context ÷ tokens in the minimal sufficient context. 1 is perfect. |
| **Store** | Where context is kept between turns. For example SQLite, a full-text index, a graph or embeddings. |
| **Access path** | How context gets from a store to a turn: the harness injects it, or the agent queries for it with a tool. |
