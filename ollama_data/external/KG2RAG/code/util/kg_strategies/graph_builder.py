"""Các chiến lược dựng đồ thị và tính trọng số cạnh cho KG2RAG."""

import re
import unicodedata
from collections import Counter
from typing import Any, Callable, Dict, List, Set

import networkx as nx


def _strip_accents(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _tokenize_norm(text: str) -> Set[str]:
    norm = _strip_accents(text.lower())
    return {tok for tok in re.findall(r"[a-z0-9]+", norm) if len(tok) >= 2}


def _soft_token_overlap(span: str, query_tokens: Set[str]) -> float:
    span_tokens = _tokenize_norm(span)
    if not span_tokens or not query_tokens:
        return 0.0
    return len(span_tokens & query_tokens) / len(span_tokens)


def _split_node_id(node_id: str) -> tuple[str, str]:
    if "##" in node_id:
        return tuple(node_id.split("##", 1))  # type: ignore[return-value]
    return node_id, "0"


def _compute_local_entity_freq(nodes: List[Any], doc2kg: dict) -> Counter:
    freq: Counter = Counter()
    for node in nodes:
        ent, seq_str = _split_node_id(node.node.id_)
        seen_in_art: Set[str] = set()
        for h, _, t in doc2kg.get(ent, {}).get(seq_str, []):
            seen_in_art.add(h.strip().lower())
            seen_in_art.add(t.strip().lower())
        for e in seen_in_art:
            freq[e] += 1
    return freq


def _pick_best_tag(
    art_tags: Set[str],
    query_slug: str,
    tag_idf: Dict[str, float],
    min_tag_idf: float,
) -> str | None:
    if not art_tags:
        return None
    matched = [t for t in art_tags if t in query_slug and tag_idf.get(t, 1.0) >= min_tag_idf]
    if matched:
        return max(matched, key=lambda t: tag_idf.get(t, 1.0))
    specific = [t for t in art_tags if tag_idf.get(t, 1.0) >= min_tag_idf]
    candidates = specific if specific else list(art_tags)
    return max(candidates, key=lambda t: tag_idf.get(t, 1.0))


def build_tag_rel_graph(
    nodes: List[Any],
    query_str: str,
    doc2kg: Dict[str, Dict[str, List[List[str]]]],
    config: Dict[str, Any],
) -> tuple[nx.MultiGraph, Set[str]]:
    """Phương án 2: Tách đỉnh Hub theo tag chủ đề + trọng số cạnh kết hợp rel và tags."""
    art_tags_map: Dict[str, Set[str]] = config.get("art_tags", {})
    tag_idf: Dict[str, float] = config.get("tag_idf", {})
    global_ent_freq: Dict[str, int] = config.get("entity_doc_freq", {})

    hub_global_thresh = int(config.get("hub_global_threshold", 25))
    hub_local_thresh = int(config.get("hub_local_threshold", max(4, len(nodes) // 4)))
    min_tag_idf = float(config.get("min_tag_idf", 0.5))
    alpha = float(config.get("alpha_node_score", 1.0))
    beta = float(config.get("beta_rel", 0.35))
    gamma = float(config.get("gamma_tag", 0.35))

    query_tokens = _tokenize_norm(query_str)
    query_slug = "_".join(re.findall(r"[a-z0-9]+", _strip_accents(query_str.lower())))
    local_freq = _compute_local_entity_freq(nodes, doc2kg)

    def is_hub(entity_name: str) -> bool:
        key = entity_name.strip().lower()
        return (
            global_ent_freq.get(key, 0) >= hub_global_thresh
            or local_freq.get(key, 0) >= hub_local_thresh
        )

    g = nx.MultiGraph()
    mentioned_ents: Set[str] = set()
    hub_nodes_set: Set[str] = set()

    for node in nodes:
        ent, seq_str = _split_node_id(node.node.id_)
        triplets = doc2kg.get(ent, {}).get(seq_str, [])
        if not triplets:
            continue

        tags = art_tags_map.get(ent, set())
        best_tag = _pick_best_tag(tags, query_slug, tag_idf, min_tag_idf)

        matched_tags = [t for t in tags if t in query_slug]
        tag_score = sum(tag_idf.get(t, 1.0) for t in matched_tags if tag_idf.get(t, 1.0) >= min_tag_idf)
        # Chuẩn hóa nhẹ để không lấn át hoàn toàn node.score
        tag_boost = min(1.0, tag_score / 3.0) if tag_score > 0 else 0.0

        base_score = float(node.score or 0.0)

        for h, r, t in triplets:
            h, r, t = h.strip(), r.strip(), t.strip()
            h_is_hub = is_hub(h)
            t_is_hub = is_hub(t)

            h_node = f"{h}::{best_tag}" if (h_is_hub and best_tag) else h
            t_node = f"{t}::{best_tag}" if (t_is_hub and best_tag) else t
            if h_is_hub:
                hub_nodes_set.add(h_node)
            if t_is_hub:
                hub_nodes_set.add(t_node)

            rel_sim = max(
                _soft_token_overlap(r, query_tokens),
                _soft_token_overlap(f"{h} {r} {t}", query_tokens),
            )
            edge_weight = alpha * base_score + beta * rel_sim + gamma * tag_boost
            g.add_edge(h_node, t_node, rel=r, source=node.node.id_, weight=edge_weight)

            if not h_is_hub and _soft_token_overlap(h, query_tokens) >= 0.75:
                mentioned_ents.add(h_node)
            if not t_is_hub and _soft_token_overlap(t, query_tokens) >= 0.75:
                mentioned_ents.add(t_node)

            if _soft_token_overlap(r, query_tokens) >= 0.6:
                if h_node in mentioned_ents and not t_is_hub:
                    mentioned_ents.add(t_node)
                if t_node in mentioned_ents and not h_is_hub:
                    mentioned_ents.add(h_node)

    # Chỉ nối cooccurrence giữa các thực thể chuyên biệt (không nối lại các nhánh hub đã tách)
    non_hub_mentioned = [e for e in mentioned_ents if e not in hub_nodes_set]
    for i in range(len(non_hub_mentioned)):
        for j in range(i + 1, len(non_hub_mentioned)):
            u, v = non_hub_mentioned[i], non_hub_mentioned[j]
            if not g.has_edge(u, v):
                g.add_edge(u, v, rel="cooccurrence", source="query", weight=0.0)

    return g, mentioned_ents


GRAPH_STRATEGIES: Dict[str, Callable[..., Any]] = {
    "tag_rel_graph": build_tag_rel_graph,
}
