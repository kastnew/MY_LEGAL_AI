"""Các chiến lược chọn top_k và rerank nội bộ cụm cho KG2RAG."""

from typing import Any, Callable, Dict, List


def select_gt_topk_rerank(
    cand_ids_lists: List[List[str]],
    scores: List[float],
    sorted_seqs: List[int],
    node_map: Dict[str, Any],
    query_str: str,
    topk: int,
    reranker: Any,
    config: Dict[str, Any],
) -> tuple[List[str], List[Dict[str, Any]]]:
    """Chiến lược 2 tầng: nếu cụm > topk (hoặc > slot còn lại) thì rerank nội bộ cụm rồi cắt lấy topk."""
    rerank_by_remaining = bool(config.get("rerank_by_remaining", False))
    stop_when_full = bool(config.get("stop_when_full", True))

    wanted_ctxs: List[str] = []
    debug_clusters: List[Dict[str, Any]] = []

    for rank_idx, seq in enumerate(sorted_seqs, start=1):
        raw_ids = cand_ids_lists[seq]
        cluster_score = float(scores[seq])
        remaining = max(0, topk - len(wanted_ctxs))
        if stop_when_full and remaining == 0:
            break

        item_scores: Dict[str, float] = {}
        threshold = remaining if rerank_by_remaining else topk

        if len(raw_ids) > threshold and remaining > 0:
            c_nodes = [node_map[cid] for cid in raw_ids if cid in node_map]
            if c_nodes:
                c_scores = reranker.compute_score([(query_str, n.node.text) for n in c_nodes])
                for n, s in zip(c_nodes, c_scores):
                    item_scores[n.node.id_] = float(s)
            cluster_ids = sorted(raw_ids, key=lambda cid: item_scores.get(cid, -1e9), reverse=True)
        else:
            for cid in raw_ids:
                if cid in node_map:
                    item_scores[cid] = float(node_map[cid].score or 0.0)
            cluster_ids = sorted(raw_ids, key=lambda cid: item_scores.get(cid, 0.0), reverse=True)

        debug_clusters.append(
            {
                "group": rank_idx,
                "cluster_rerank_score": cluster_score,
                "members": [(cid, item_scores.get(cid, 0.0)) for cid in cluster_ids],
            }
        )

        if len(wanted_ctxs) < topk:
            for cid in cluster_ids:
                if cid not in wanted_ctxs:
                    wanted_ctxs.append(cid)
                    if len(wanted_ctxs) >= topk:
                        break

    return wanted_ctxs, debug_clusters


def select_margin_rerank(
    cand_ids_lists: List[List[str]],
    scores: List[float],
    sorted_seqs: List[int],
    node_map: Dict[str, Any],
    query_str: str,
    topk: int,
    reranker: Any,
    config: Dict[str, Any],
) -> tuple[List[str], List[Dict[str, Any]]]:
    """Rerank 1 batch các cụm top đầu + điểm lai (CE + Cluster) + Margin Pruning + Fallback."""
    margin_ratio = float(config.get("margin_ratio", 0.65))
    min_score = float(config.get("min_score", 0.15))
    lambda_ce = float(config.get("lambda_ce", 0.75))
    max_pool = int(config.get("max_rerank_pool", max(topk * 3, 18)))

    # 1. Gom ứng viên từ các cụm đầu tiên (theo thứ tự cluster_score) đến tối đa max_pool điều
    selected_seqs: List[int] = []
    pool_ids: List[str] = []
    pool_set: set[str] = set()
    for seq in sorted_seqs:
        selected_seqs.append(seq)
        for cid in cand_ids_lists[seq]:
            if cid in node_map and cid not in pool_set:
                pool_set.add(cid)
                pool_ids.append(cid)
        if len(pool_ids) >= max_pool:
            break

    if not pool_ids:
        return [], []

    # 2. Chấm Cross-Encoder 1 batch duy nhất cho toàn bộ ứng viên trong các cụm top đầu
    ce_list = reranker.compute_score([(query_str, node_map[cid].node.text) for cid in pool_ids])
    ce_scores: Dict[str, float] = {cid: float(s) for cid, s in zip(pool_ids, ce_list)}

    # 3. Điểm lai + Margin Pruning trong từng cụm
    kept_candidates: Dict[str, float] = {}
    fallback_candidates: Dict[str, float] = {}
    debug_clusters: List[Dict[str, Any]] = []

    for rank_idx, seq in enumerate(selected_seqs, start=1):
        raw_ids = [cid for cid in cand_ids_lists[seq] if cid in ce_scores]
        if not raw_ids:
            continue
        cluster_score = float(scores[seq])
        s_max = max(ce_scores[cid] for cid in raw_ids)
        thresh = max(min_score, margin_ratio * s_max)

        final_map: Dict[str, float] = {}
        for cid in raw_ids:
            final_map[cid] = lambda_ce * ce_scores[cid] + (1.0 - lambda_ce) * cluster_score

        ordered_ids = sorted(raw_ids, key=lambda cid: final_map[cid], reverse=True)
        debug_clusters.append(
            {
                "group": rank_idx,
                "cluster_rerank_score": cluster_score,
                "margin_threshold": round(thresh, 4),
                "members": [(cid, final_map[cid]) for cid in ordered_ids],
            }
        )

        for cid in ordered_ids:
            f_score = final_map[cid]
            if ce_scores[cid] >= thresh:
                if cid not in kept_candidates or f_score > kept_candidates[cid]:
                    kept_candidates[cid] = f_score
            else:
                if cid not in fallback_candidates or f_score > fallback_candidates[cid]:
                    fallback_candidates[cid] = f_score

    # 4. Xếp hạng toàn bộ điều vượt ngưỡng theo điểm lai giảm dần; nếu thiếu topk thì bù từ fallback
    wanted_ctxs = [
        cid for cid, _ in sorted(kept_candidates.items(), key=lambda x: x[1], reverse=True)
    ][:topk]

    if len(wanted_ctxs) < topk:
        wanted_set = set(wanted_ctxs)
        for cid, _ in sorted(fallback_candidates.items(), key=lambda x: x[1], reverse=True):
            if cid not in wanted_set:
                wanted_ctxs.append(cid)
                wanted_set.add(cid)
                if len(wanted_ctxs) >= topk:
                    break

    return wanted_ctxs, debug_clusters


SELECT_STRATEGIES: Dict[str, Callable[..., Any]] = {
    "gt_topk_rerank": select_gt_topk_rerank,
    "margin_rerank": select_margin_rerank,
}
