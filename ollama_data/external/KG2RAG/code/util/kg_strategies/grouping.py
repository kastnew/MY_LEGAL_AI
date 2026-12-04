"""Các chiến lược xử lý Hub, phân nhóm và tỉa đồ thị (MST / Community Detection) cho KG2RAG.

TODO: Khi thử phương án mới (ví dụ: no_hub_mst, louvain_mst),
viết hàm mới tại đây và đăng ký vào GROUP_STRATEGIES.

Chữ ký hàm chuẩn:
    def my_grouping(
        g: nx.MultiGraph,
        query_str: str,
        topk: int,
        config: dict,
    ) -> tuple[list[list[str]], int]:
        ...
        return cand_ids_lists, num_wccs
"""

from typing import Any, Callable, Dict

GROUP_STRATEGIES: Dict[str, Callable[..., Any]] = {}
