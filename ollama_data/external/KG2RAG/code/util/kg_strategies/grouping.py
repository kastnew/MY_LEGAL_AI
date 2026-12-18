"""Các chiến lược xử lý Hub, phân nhóm và tỉa đồ thị (MST / Community Detection) cho KG2RAG."""

from typing import Any, Callable, Dict, List, Set

import networkx as nx


def _extract_mst_sources(subgraph: nx.Graph) -> List[str]:
    if subgraph.number_of_nodes() > 1:
        mst = nx.maximum_spanning_tree(subgraph, weight="weight")
        sources = [
            edge_data["source"]
            for _, _, edge_data in mst.edges(data=True)
            if edge_data.get("source") != "query"
        ]
        if sources:
            return list(dict.fromkeys(sources))
        # Fallback nếu toàn bộ cạnh MST đều là cạnh giả 'query'
        real_edges = [
            (d.get("weight", 0.0), d["source"])
            for _, _, d in subgraph.edges(data=True)
            if d.get("source") != "query"
        ]
        real_edges.sort(key=lambda x: x[0], reverse=True)
        return list(dict.fromkeys(src for _, src in real_edges))

    sorted_edges = sorted(
        subgraph.edges(data=True),
        key=lambda x: x[2].get("weight", 0.0),
        reverse=True,
    )
    for _, _, edge_data in sorted_edges:
        if edge_data.get("source") != "query":
            return [edge_data["source"]]
    return []


def _split_large_component(
    subgraph: nx.Graph,
    max_cluster_size: int,
    resolution: float,
) -> List[nx.Graph]:
    """Dùng Louvain tách cụm lớn thành các tiểu cụm mật độ cao."""
    if subgraph.number_of_nodes() <= max_cluster_size or subgraph.number_of_edges() == 0:
        return [subgraph]

    # Đảm bảo trọng số dương cho Louvain
    pos_graph = nx.Graph()
    for u, v, data in subgraph.edges(data=True):
        w = max(1e-4, float(data.get("weight", 0.0)))
        if pos_graph.has_edge(u, v):
            pos_graph[u][v]["weight"] = max(pos_graph[u][v]["weight"], w)
        else:
            pos_graph.add_edge(u, v, weight=w)

    if pos_graph.number_of_edges() == 0:
        return [subgraph]

    communities = nx.community.louvain_communities(
        pos_graph,
        weight="weight",
        resolution=resolution,
        seed=42,
    )
    if len(communities) <= 1:
        return [subgraph]
    return [subgraph.subgraph(comm) for comm in communities]


def group_hub_louvain_mst(
    g: nx.MultiGraph,
    query_str: str,
    topk: int,
    config: Dict[str, Any],
) -> tuple[List[List[str]], int]:
    """Phương án 1: Tạm loại đỉnh Hub trước WCC -> tách cụm lớn bằng Louvain -> MST."""
    del query_str  # Thuần cấu trúc đồ thị
    hub_degree_thresh = int(config.get("hub_degree_threshold", max(6, g.number_of_nodes() // 5)))
    max_cluster_size = int(config.get("max_cluster_size", max(topk + 2, 6)))
    louvain_resolution = float(config.get("louvain_resolution", 1.2))

    # Đếm số điều luật khác nhau gắn với mỗi đỉnh để phát hiện Hub chính xác hơn bậc MultiGraph
    node_sources: Dict[str, Set[str]] = {}
    for u, v, data in g.edges(data=True):
        src = data.get("source")
        if src == "query":
            continue
        node_sources.setdefault(u, set()).add(src)
        node_sources.setdefault(v, set()).add(src)

    hubs = {n for n, srcs in node_sources.items() if len(srcs) >= hub_degree_thresh}
    non_hub_nodes = [n for n in g.nodes() if n not in hubs]

    cand_ids_lists: List[List[str]] = []
    seen_sources: Set[str] = set()

    # 1. Phân nhóm trên phần đồ thị đã bỏ Hub để tránh các chủ đề bị nối chéo qua Hub
    pruned_g = g.subgraph(non_hub_nodes)
    wccs = list(nx.connected_components(pruned_g))
    sorted_wccs = sorted(wccs, key=len, reverse=True)

    for wcc in sorted_wccs:
        sub = pruned_g.subgraph(wcc)
        for sub_comm in _split_large_component(sub, max_cluster_size, louvain_resolution):
            sources = _extract_mst_sources(sub_comm)
            if sources:
                cand_ids_lists.append(sources)
                seen_sources.update(sources)

    # 2. Thu hồi các điều luật chỉ gắn với Hub (chưa xuất hiện ở cụm nào) thành nhóm nhỏ riêng
    orphan_edges_by_src: Dict[str, float] = {}
    for _, _, data in g.edges(data=True):
        src = data.get("source")
        if src and src != "query" and src not in seen_sources:
            w = float(data.get("weight", 0.0))
            if src not in orphan_edges_by_src or w > orphan_edges_by_src[src]:
                orphan_edges_by_src[src] = w

    for src, _ in sorted(orphan_edges_by_src.items(), key=lambda x: x[1], reverse=True):
        cand_ids_lists.append([src])

    return cand_ids_lists, len(wccs)


GROUP_STRATEGIES: Dict[str, Callable[..., Any]] = {
    "hub_louvain_mst": group_hub_louvain_mst,
}
