import csv
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

os.environ["TOKENIZERS_PARALLELISM"] = "false"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from src.engine.base import get_ollama_client
from src.knowledge.regulation_retriever import RegulationRetriever

EXP_DIR = Path("docs/exp-055_webkb_wisuda_retrieval")
GOLD_PATH = Path("/home/primarizki/project/FTMM_Compass_chatbot_eval/web_kb_categorized/web_eval_gold.jsonl")
GT_MASTER = Path("data/ground_truth/gt_master.json")
GT_WISUDA = Path("data/ground_truth/gt_wisuda.json")
BASELINE_INDEX = Path("data/faiss/backup_pre055/ftmm_regulations.faiss")
BASELINE_META = Path("data/faiss/backup_pre055/ftmm_regulations_meta.json")
EMBED_MODEL = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text-v2-moe")

ALLOWED_KATEGORI = {
    "akademik", "regulasi", "faq", "program_studi", "profil_fakultas",
    "kemahasiswaan", "fasilitas", "mutu", "penelitian", "pengabdian",
    "kerjasama", "sdgs", "profil_staf",
}
STOPWORDS = {
    "adalah", "dengan", "untuk", "pada", "yang", "dan", "atau", "dalam",
    "dapat", "harus", "sesuai", "antara", "mahasiswa", "semester",
}


def embed_all(queries: list[str], client) -> np.ndarray:
    vecs = []
    for i in range(0, len(queries), 32):
        batch = queries[i : i + 32]
        resp = client.embed(model=EMBED_MODEL, input=batch, keep_alive=-1)
        arr = np.array(resp["embeddings"], dtype=np.float32)
        arr /= np.where(np.linalg.norm(arr, axis=1, keepdims=True) == 0, 1.0, np.linalg.norm(arr, axis=1, keepdims=True))
        vecs.append(arr)
        print(f"\rEmbed {min(i + 32, len(queries))}/{len(queries)}", end="", flush=True)
    print()
    return np.vstack(vecs)


def answer_overlap(answer: str, chunks: list[str]) -> float:
    words = {w for w in re.findall(r"[a-z]{5,}", answer.lower()) if w not in STOPWORDS}
    if not words:
        return 0.0
    haystack = " ".join(chunks).lower()
    return sum(1 for w in words if w in haystack) / len(words)


def evaluate(retriever: RegulationRetriever, dataset: list[dict], vectors: np.ndarray, kind: str) -> list[dict]:
    traces = []
    for i, item in enumerate(dataset):
        hits = retriever.retrieve(item["question"], top_k=5, query_vec=vectors[i])
        hit3 = False
        hit5 = False
        if kind == "web_gold":
            hit3 = any(h["regulation"]["id"].endswith(item["target_chunk"]) for h in hits[:3])
            hit5 = any(h["regulation"]["id"].endswith(item["target_chunk"]) for h in hits)
        elif kind == "wisuda":
            top3 = " ".join(h["chunk"].lower() for h in hits[:3])
            hit3 = any(kw.lower() in top3 for kw in item["expected_keywords"])
            top5 = " ".join(h["chunk"].lower() for h in hits)
            hit5 = any(kw.lower() in top5 for kw in item["expected_keywords"])
        else:
            overlap = answer_overlap(item["answer"], [h["chunk"] for h in hits[:3]])
            hit3 = overlap >= 0.35
            hit5 = hit3
        traces.append(
            {
                "id": item["id"],
                "kind": kind,
                "hit_at_3": hit3,
                "hit_at_5": hit5,
                "top1_id": hits[0]["regulation"]["id"] if hits else "",
                "top1_topic": hits[0]["regulation"].get("topic", "") if hits else "",
                "top1_score": round(hits[0]["score"], 4) if hits else 0.0,
            }
        )
        print(f"\r{kind} {i + 1}/{len(dataset)}", end="", flush=True)
    print()
    return traces


def main() -> None:
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    gold = [json.loads(l) for l in GOLD_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
    web_gold = [
        {"id": g["id"], "question": g["query"], "target_chunk": g["target_chunk"]}
        for g in gold
        if g.get("_uid_status") == "ok" and g["kategori"] in ALLOWED_KATEGORI and g.get("target_chunk")
    ]
    wisuda = json.loads(GT_WISUDA.read_text(encoding="utf-8"))
    gt_reg = [
        {"id": x["id"], "question": x["question"], "answer": x["answer"]}
        for x in json.loads(GT_MASTER.read_text(encoding="utf-8"))
        if x.get("source_type") == "Regulasi Akademik"
    ]
    datasets = {"web_gold": web_gold, "wisuda": wisuda, "gt_regulasi": gt_reg}
    all_queries = [item["question"] for ds in datasets.values() for item in ds]
    t0 = time.perf_counter()
    vectors = embed_all(all_queries, get_ollama_client())
    embed_ms = (time.perf_counter() - t0) * 1000

    new_retriever = RegulationRetriever()
    new_retriever.load()
    retrievers = {"new": new_retriever}
    if BASELINE_INDEX.exists():
        baseline = RegulationRetriever(index_path=BASELINE_INDEX, meta_path=BASELINE_META)
        baseline.load()
        retrievers["baseline"] = baseline

    results: dict = {"embed_model": EMBED_MODEL, "embed_ms_total": round(embed_ms, 1), "arms": {}}
    all_traces = []
    offset = 0
    slices = {}
    for kind, ds in datasets.items():
        slices[kind] = vectors[offset : offset + len(ds)]
        offset += len(ds)
    for arm, retriever in retrievers.items():
        results["arms"][arm] = {}
        for kind, ds in datasets.items():
            traces = evaluate(retriever, ds, slices[kind], kind)
            for t in traces:
                t["arm"] = arm
            all_traces.extend(traces)
            results["arms"][arm][kind] = {
                "n": len(ds),
                "hit_at_3": round(sum(t["hit_at_3"] for t in traces) / max(len(ds), 1), 4),
                "hit_at_5": round(sum(t["hit_at_5"] for t in traces) / max(len(ds), 1), 4),
            }
            topics = Counter(t["top1_topic"] for t in traces)
            results["arms"][arm][kind]["top1_topics"] = dict(topics.most_common(8))

    with open(EXP_DIR / "benchmark_raw_traces.jsonl", "w", encoding="utf-8") as f:
        for t in all_traces:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    (EXP_DIR / "benchmark_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    with open(EXP_DIR / "benchmark_metrics.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["arm", "dataset", "n", "hit_at_3", "hit_at_5"])
        for arm, kinds in results["arms"].items():
            for kind, m in kinds.items():
                writer.writerow([arm, kind, m["n"], m["hit_at_3"], m["hit_at_5"]])

    lines = [
        "# exp-055 — Mini-eval Retrieval Web KB + Wisuda (Hit@k)",
        "",
        f"Embedding: `{EMBED_MODEL}` lokal, retrieval-only (tanpa generator/Jev). Indeks baru 797 chunk vs baseline 262 chunk.",
        "",
        "| Arm | Dataset | n | Hit@3 | Hit@5 |",
        "|---|---|---|---|---|",
    ]
    for arm, kinds in results["arms"].items():
        for kind, m in kinds.items():
            lines.append(f"| {arm} | {kind} | {m['n']} | {m['hit_at_3']:.2%} | {m['hit_at_5']:.2%} |")
    lines += [
        "",
        "Batas: `gt_regulasi` Hit@3 memakai overlap kata jawaban ≥0.35 sebagai proksi kata kunci, bukan penilaian manusia. "
        "GT wisuda adalah berkas lokal `data/ground_truth/gt_wisuda.json`, belum tersinkron ke Google Sheet GT_MASTER.",
        "",
    ]
    (EXP_DIR / "benchmark_summary.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(results["arms"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
