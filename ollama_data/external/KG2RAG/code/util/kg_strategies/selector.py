"""Các chiến lược chọn top_k và rerank nội bộ cụm cho KG2RAG.

TODO: Khi thử phương án mới (ví dụ: gt_remaining, early_stop),
viết hàm mới tại đây và đăng ký vào SELECT_STRATEGIES.

Chữ ký hàm chuẩn:
    def my_selector(
        cand_ids_lists: list[list[str]],
        scores: list[float],
        sorted_seqs: list[int],
        node_map: dict,
        query_str: str,
        topk: int,
        reranker: Any,
        config: dict,
    ) -> tuple[list[str], list[dict]]:
        ...
        return wanted_ctxs, debug_clusters
"""

from typing import Any, Callable, Dict

SELECT_STRATEGIES: Dict[str, Callable[..., Any]] = {}
