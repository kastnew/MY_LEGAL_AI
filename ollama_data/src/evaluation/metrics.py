"""Các hàm tính độ đo đánh giá Retrieval trên bộ tình huống pháp lý."""

import math
from typing import Iterable

from src.core.schema import RetrievedItem


def extract_unique_article_ids(
    items: Iterable[RetrievedItem],
    top_k: int | None = None,
) -> list[str]:
    """Quy đổi danh sách RetrievedItem về article_id và khử trùng lặp giữ thứ hạng đầu."""
    seen: set[str] = set()
    unique_ids: list[str] = []
    for item in items:
        meta = item.metadata or {}
        art_id = meta.get("article_id") or item.id.split("_chunk_")[0]
        if not art_id or art_id in seen:
            continue
        seen.add(art_id)
        unique_ids.append(art_id)
        if top_k is not None and len(unique_ids) >= top_k:
            break
    return unique_ids


def _compute_ndcg(
    retrieved_ids: list[str],
    relevance_grades: dict[str, int | float],
    k: int,
) -> float:
    if not relevance_grades or k <= 0:
        return 0.0

    dcg = 0.0
    for idx, art_id in enumerate(retrieved_ids[:k], start=1):
        rel = float(relevance_grades.get(art_id, 0.0))
        if rel > 0:
            dcg += (2.0**rel - 1.0) / math.log2(idx + 1)

    ideal_rels = sorted((float(v) for v in relevance_grades.values() if v > 0), reverse=True)[:k]
    idcg = sum((2.0**rel - 1.0) / math.log2(idx + 1) for idx, rel in enumerate(ideal_rels, start=1))
    return (dcg / idcg) if idcg > 0 else 0.0


def compute_case_metrics(
    retrieved_ids: list[str],
    case: dict,
    k: int,
) -> dict[str, float]:
    """Tính đầy đủ 7 độ đo Retrieval cho 1 tình huống tại ngưỡng K."""
    r_k = retrieved_ids[:k]
    r_set = set(r_k)

    gold_list = case.get("gold_article_ids") or []
    gold_set = set(gold_list)
    grades = case.get("relevance_grades") or {gid: 1 for gid in gold_list}

    hits_gold = len(r_set & gold_set)
    recall = (hits_gold / len(gold_set)) if gold_set else 0.0
    precision = (hits_gold / k) if k > 0 else 0.0
    f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

    rr = 0.0
    for rank, art_id in enumerate(r_k, start=1):
        if art_id in gold_set:
            rr = 1.0 / rank
            break

    ndcg = _compute_ndcg(r_k, grades, k)
    hit_rate = 1.0 if hits_gold >= 1 else 0.0
    full_set = 1.0 if (gold_set and gold_set.issubset(r_set)) else 0.0

    return {
        "recall": recall,
        "precision": precision,
        "f1": f1,
        "mrr": rr,
        "ndcg": ndcg,
        "hit_rate": hit_rate,
        "full_set": full_set,
        "matched": float(hits_gold),
    }


def aggregate_metrics(
    case_rows: list[dict],
    k_values: tuple[int, ...] = (3, 5, 10),
) -> dict[str, float]:
    """Tính trung bình các độ đo trên một tập các tình huống."""
    n = len(case_rows)
    if n == 0:
        return {"num_cases": 0, "avg_latency_ms": 0.0}

    summary: dict[str, float] = {
        "num_cases": n,
        "avg_latency_ms": round(sum(r.get("latency_ms", 0.0) for r in case_rows) / n, 2),
    }

    metric_names = (
        "recall",
        "precision",
        "f1",
        "mrr",
        "ndcg",
        "hit_rate",
        "full_set",
        "matched",
    )
    for k in k_values:
        k_key = str(k)
        for m in metric_names:
            val = sum(r["metrics"][k_key][m] for r in case_rows) / n
            summary[f"{m}@{k}"] = round(val, 4)

    return summary
