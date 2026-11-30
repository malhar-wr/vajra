# Research 01: Are context graphs worth it for agents?

- **Date:** 2026-11-30
- **Used by:** step 4 of the README

## Short answer

Sometimes. A graph helps when the questions follow relations across entities (more than one hop) and the edges come from clean sources. It does not help with single-hop lookups, and it is costly when an LLM must extract the graph from prose. Many of the strong positive results come from graph vendors.

## Three meanings of "context graph"

| Meaning | Evidence |
|---|---|
| Knowledge graph for retrieval (GraphRAG) | Mixed. Wins on multi-hop questions. Loses or ties on single-hop lookups. Global search can use about 331k tokens per question, against about 900 for vector retrieval. |
| Graph memory for agents (Zep, Mem0, Cognee) | Weak. Simple stores match or beat it on LoCoMo and LongMemEval. Letta reports 74% on LoCoMo with plain files. |
| Decision-trace graph (Foundation Capital) | A thesis. No empirical evaluation found. Critics: past decisions become policy without review, and bad data gives bad precedent. |

## What this means for Vajra

- The competitor is not only vector search. It is an agent that explores with grep or SQL by itself.
- Do not assume a graph. Build one only if step 3 shows survivors that are chains of relations.
- Compare every store at the same token budget.

## Sources

- [GraphRAG vs vector RAG accuracy gap (FalkorDB, GraphRAG-Bench)](https://www.falkordb.com/reference/graphrag-vs-vector-rag-accuracy-gap/)
- [Vector RAG vs GraphRAG (Neo4j)](https://neo4j.com/blog/agentic-ai/vector-rag-vs-graphrag/)
- [GraphRAG vs RAG vs agentic retrieval](https://www.conceptualise.de/en/blog/graphrag-vs-vector-rag-vs-agentic-retrieval)
- [GraphRAG index and query cost](https://www.beri.net/article/graphrag-vs-vector-rag-indexing-query-cost-lightrag-lazygraphrag-2026)
- [VectorRAG beats GraphRAG for SMEs (arXiv 2608.00006)](https://arxiv.org/pdf/2608.00006)
- [State of AI agent memory 2026 (Mem0)](https://mem0.ai/blog/state-of-ai-agent-memory-2026)
- [ENGRAM (arXiv 2511.12960)](https://arxiv.org/pdf/2511.12960)
- [Context graphs (Foundation Capital)](https://foundationcapital.com/ideas/context-graphs-ais-trillion-dollar-opportunity)
- [Design flaws of context graphs (FlexRule)](https://www.flexrule.com/articles/context-graphs-design-flaws-for-ai-agents/)
- [From decision traces to world models (Cognee)](https://www.cognee.ai/blog/deep-dives/context-graphs-world-models-and-behavioral-validation)
