"""Retrieval-only check for the 2025 FTMM proposal/skripsi guide chunks (exp-057)."""

from __future__ import annotations

import csv
import json
import os
import sys
import time
from pathlib import Path

os.environ["TOKENIZERS_PARALLELISM"] = "false"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.engine.base import get_ollama_client
from src.engine.normalizer import get_academic_normalizer
from src.knowledge.regulation_retriever import get_regulation_retriever

EXP_DIR = Path("docs/exp-057_panduan_skripsi_2025")
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")
QUERIES = [
    ("Q1", "setelah sempro boleh langsung semhas?", ["10 minggu", "Sidang Skripsi"]),
    ("Q2", "berapa lama jeda sempro ke sidang skripsi?", ["10 minggu"]),
    ("Q3", "minimal bimbingan untuk sidang skripsi berapa kali?", ["12 kali"]),
    ("Q4", "kapan batas revisi proposal setelah seminar proposal?", ["21 hari"]),
    ("Q5", "semhas itu apa", ["Sidang Skripsi"]),
]


def main() -> None:
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    normalizer = get_academic_normalizer()
    retriever = get_regulation_retriever()
    client = get_ollama_client()

    rows: list[dict] = []
    traces: list[dict] = []
    for i, (qid, question, keywords) in enumerate(QUERIES, start=1):
        normalized = normalizer.normalize(question).normalized_query
        resp = client.embed(model=EMBED_MODEL, input=normalized, keep_alive=-1)
        vec = resp["embeddings"][0]
        hits = retriever.retrieve(normalized, top_k=3, query_vec=vec)
        top3 = " ".join(h["chunk"] for h in hits[:3]).lower()
        top1 = hits[0]["chunk"].lower() if hits else ""
        hit1 = all(k.lower() in top1 for k in keywords)
        hit3 = all(k.lower() in top3 for k in keywords)
        row = {
            "id": qid,
            "question": question,
            "normalized": normalized,
            "expected_keywords": ";".join(keywords),
            "hit_at_1": hit1,
            "hit_at_3": hit3,
            "top1_score": round(hits[0]["score"], 4) if hits else 0.0,
            "top1_title": hits[0]["regulation"].get("title", "") if hits else "",
        }
        rows.append(row)
        traces.append(
            {
                **row,
                "hits": [
                    {
                        "rank": rank,
                        "score": round(h["score"], 4),
                        "id": h["regulation"].get("id"),
                        "title": h["regulation"].get("title"),
                        "contains_keywords": all(k.lower() in h["chunk"].lower() for k in keywords),
                    }
                    for rank, h in enumerate(hits, start=1)
                ],
            }
        )
        print(f"\rEvaluate {i}/{len(QUERIES)} {qid} hit@3={hit3}", end="", flush=True)
    print()

    with open(EXP_DIR / "benchmark_metrics.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "question", "normalized", "expected_keywords", "hit_at_1", "hit_at_3", "top1_score", "top1_title"])
        writer.writeheader()
        writer.writerows(rows)
    with open(EXP_DIR / "benchmark_raw_traces.jsonl", "w", encoding="utf-8") as f:
        for trace in traces:
            f.write(json.dumps(trace, ensure_ascii=False) + "\n")
    summary = {
        "experiment": "exp-057_panduan_skripsi_2025",
        "retrieval_only": True,
        "n": len(rows),
        "hit_at_1_pct": round(100 * sum(r["hit_at_1"] for r in rows) / len(rows), 2),
        "hit_at_3_pct": round(100 * sum(r["hit_at_3"] for r in rows) / len(rows), 2),
        "embed_model": EMBED_MODEL,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    (EXP_DIR / "benchmark_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Done: Hit@1 {summary['hit_at_1_pct']}%, Hit@3 {summary['hit_at_3_pct']}% (n={len(rows)})")


if __name__ == "__main__":
    main()
