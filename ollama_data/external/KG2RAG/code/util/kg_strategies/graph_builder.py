"""Các chiến lược dựng đồ thị và tính trọng số cạnh cho KG2RAG.

TODO: Khi thử phương án mới (ví dụ: boost trọng số theo query, phạt cạnh hub),
viết hàm mới tại đây và đăng ký vào GRAPH_STRATEGIES.

Chữ ký hàm chuẩn:
    def my_graph_builder(
        nodes: list[NodeWithScore],
        query_str: str,
        doc2kg: dict,
        config: dict,
    ) -> tuple[nx.MultiGraph, set[str]]:
        ...
        return g, mentioned_ents
"""

from typing import Any, Callable, Dict

GRAPH_STRATEGIES: Dict[str, Callable[..., Any]] = {}
