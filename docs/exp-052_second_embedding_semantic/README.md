# Exp-052 — Second-Embedding Semantic Similarity

Recompute semantic similarity (reference vs Hybrid system answer, 449 items from the
Exp-046 traces) with a second embedding model (`qwen3-embedding:0.6b`) and compare
against the primary model (`nomic-embed-text-v2-moe`) recomputed on identical texts.
Script: `scripts/evaluate_second_embedding_semantic.py`. No generation is run.
