"""Tầng lưu trữ Đồ thị Tri thức Pháp lý (BaseGraphStore + NetworkXGraphStore)."""

import math
import pickle
import re
from abc import ABC, abstractmethod
from collections import Counter
from pathlib import Path

import networkx as nx

from src.config import settings
from src.ingestion.preprocessor import (
    article_to_text,
    detect_actor_focus,
    extract_article_references_with_law,
)


class BaseGraphStore(ABC):
    """Interface chung cho mọi Graph Store (NetworkX, Neo4j, hoặc Graph nâng cao)."""

    @abstractmethod
    def build(self, articles: list[dict]) -> None:
        raise NotImplementedError

    @abstractmethod
    def save(self, path: Path | None = None) -> Path:
        raise NotImplementedError

    @abstractmethod
    def load(self, path: Path | None = None) -> "BaseGraphStore":
        raise NotImplementedError

    @abstractmethod
    def get_article_node(self, article_id: str) -> dict | None:
        raise NotImplementedError

    @abstractmethod
    def get_referenced_articles(self, article_id: str, max_hops: int = 1) -> list[dict]:
        raise NotImplementedError


class NetworkXGraphStore(BaseGraphStore):
    """Đồ thị có hướng NetworkX cho các văn bản quy phạm pháp luật Việt Nam."""

    def __init__(self, graph_file: Path = settings.graph_file):
        self.graph_file = Path(graph_file)
        self.graph: nx.DiGraph = nx.DiGraph()

    def build(self, articles: list[dict]) -> None:
        g = nx.DiGraph()
        # Ánh xạ (law_id, article_number) -> article_id để nối cạnh REFERENCES chính xác theo bộ luật
        lookup_by_law_num: dict[tuple[str, str], str] = {}
        articles_by_chapter: dict[tuple[str, str], list[tuple[int, str]]] = {}

        for art in articles:
            art_id = art.get("id", "")
            law_id = art.get("law_id", "")
            law_name = art.get("law_name", "")
            art_num = str(art.get("article_number", ""))
            chapter = art.get("chapter") or ""
            chapter_title = art.get("chapter_title") or ""

            if not art_id:
                continue

            lookup_by_law_num[(law_id, art_num)] = art_id

            # Node Law
            law_node = f"law::{law_id}"
            if not g.has_node(law_node):
                g.add_node(
                    law_node,
                    node_type="Law",
                    law_id=law_id,
                    law_name=law_name,
                    status=art.get("status", "active"),
                )

            # Node Chapter
            chap_node = f"chapter::{law_id}::{chapter}" if chapter else None
            if chap_node and not g.has_node(chap_node):
                g.add_node(
                    chap_node,
                    node_type="Chapter",
                    law_id=law_id,
                    chapter=chapter,
                    chapter_title=chapter_title,
                )
                g.add_edge(chap_node, law_node, relation="PART_OF_LAW")

            # Node Article
            g.add_node(
                art_id,
                node_type="Article",
                article_id=art_id,
                law_id=law_id,
                law_name=law_name,
                article_number=art_num,
                article_title=art.get("article_title", ""),
                chapter=chapter,
                chapter_title=chapter_title,
                status=art.get("status", "active"),
                effective_date=art.get("effective_date") or "",
                actor_focus=detect_actor_focus(art),
                text=article_to_text(art),
            )

            if chap_node:
                g.add_edge(art_id, chap_node, relation="PART_OF_CHAPTER")
                match = re.search(r"\d+", art_num)
                num_sort = int(match.group()) if match else 0
                articles_by_chapter.setdefault((law_id, chapter), []).append((num_sort, art_id))
            else:
                g.add_edge(art_id, law_node, relation="PART_OF_LAW")

            # Nodes Concept (tags & keywords)
            for concept in set((art.get("tags") or []) + (art.get("keywords") or [])):
                c_node = f"concept::{concept}"
                if not g.has_node(c_node):
                    g.add_node(c_node, node_type="Concept", name=concept)
                g.add_edge(art_id, c_node, relation="HAS_CONCEPT")

            # Nodes Clause (Khoản)
            for clause in art.get("clauses") or []:
                c_num = str(clause.get("clause_number", "")).strip()
                c_content = (clause.get("content") or "").strip()
                if not c_num or not c_content:
                    continue
                c_id = f"{art_id}::khoan-{c_num}"
                c_text = f"Văn bản: {law_name}\nĐiều {art_num}: {art.get('article_title', '')} (Khoản {c_num})\n{c_content}"
                g.add_node(
                    c_id,
                    node_type="Clause",
                    clause_id=c_id,
                    article_id=art_id,
                    clause_number=c_num,
                    law_id=law_id,
                    law_name=law_name,
                    article_number=art_num,
                    article_title=art.get("article_title", ""),
                    chapter=chapter,
                    chapter_title=chapter_title,
                    status=art.get("status", "active"),
                    effective_date=art.get("effective_date") or "",
                    actor_focus=detect_actor_focus(art),
                    text=c_text,
                )
                g.add_edge(art_id, c_id, relation="HAS_CLAUSE")

        # Tạo cạnh REFERENCES (viện dẫn chéo) & NEXT_IN_CHAPTER (liền kề)
        for art in articles:
            art_id = art.get("id", "")
            law_id = art.get("law_id", "")
            art_num = str(art.get("article_number", ""))
            refs = extract_article_references_with_law(
                art.get("content", ""),
                own_law_id=law_id,
                own_article_number=art_num,
            )

            for target_law_id, ref_num in refs:
                target_id = lookup_by_law_num.get((target_law_id, ref_num))
                if target_id and target_id != art_id:
                    g.add_edge(art_id, target_id, relation="REFERENCES")

            for rel_id in art.get("related_articles") or []:
                if g.has_node(rel_id) and rel_id != art_id:
                    g.add_edge(art_id, rel_id, relation="REFERENCES")

        for items in articles_by_chapter.values():
            items.sort(key=lambda x: x[0])
            for idx in range(len(items) - 1):
                u, v = items[idx][1], items[idx + 1][1]
                g.add_edge(u, v, relation="NEXT_IN_CHAPTER")

        self.graph = g

    def save(self, path: Path | None = None) -> Path:
        target = Path(path or self.graph_file)
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "wb") as f:
            pickle.dump(self.graph, f)
        return target

    def load(self, path: Path | None = None) -> "NetworkXGraphStore":
        target = Path(path or self.graph_file)
        if not target.exists():
            raise FileNotFoundError(f"Không tìm thấy file đồ thị: {target}")
        with open(target, "rb") as f:
            self.graph = pickle.load(f)
        return self

    def get_article_node(self, article_id: str) -> dict | None:
        if not self.graph.has_node(article_id):
            return None
        data = self.graph.nodes[article_id]
        return data if data.get("node_type") == "Article" else None

    def get_referenced_articles(self, article_id: str, max_hops: int = 1) -> list[dict]:
        """Lấy các điều luật được `article_id` viện dẫn trực tiếp (theo cạnh REFERENCES)."""
        if not self.graph.has_node(article_id):
            return []

        visited = {article_id}
        frontier = [article_id]
        collected: list[dict] = []

        for _ in range(max_hops):
            next_frontier = []
            for curr in frontier:
                for _, target, edge_data in self.graph.out_edges(curr, data=True):
                    if edge_data.get("relation") != "REFERENCES" or target in visited:
                        continue
                    node_data = self.get_article_node(target)
                    if node_data:
                        visited.add(target)
                        next_frontier.append(target)
                        collected.append(node_data)
            frontier = next_frontier
            if not frontier:
                break

        return collected

    def get_article_clauses(self, article_id: str) -> list[dict]:
        """Lấy danh sách các Khoản (Clause) của một Điều luật, sắp xếp theo số khoản."""
        if not self.graph.has_node(article_id):
            return []
        clauses: list[dict] = []
        for _, target, edge_data in self.graph.out_edges(article_id, data=True):
            if edge_data.get("relation") == "HAS_CLAUSE":
                node_data = self.graph.nodes[target]
                if node_data.get("node_type") == "Clause":
                    clauses.append(node_data)

        def _sort_key(c: dict) -> tuple[int, str]:
            m = re.search(r"\d+", str(c.get("clause_number", "")))
            return (int(m.group()) if m else 0, str(c.get("clause_number", "")))

        clauses.sort(key=_sort_key)
        return clauses

    def _compute_concept_weights(
        self,
        min_weight: float = 0.2,
        max_weight: float = 1.0,
    ) -> dict[str, float]:
        """Tính trọng số HAS_CONCEPT theo độ hiếm: concept càng hiếm (ít điều dùng) trọng số càng cao."""
        concept_degrees: dict[str, int] = {
            nid: self.graph.in_degree(nid)
            for nid, d in self.graph.nodes(data=True)
            if d.get("node_type") == "Concept"
        }
        if not concept_degrees:
            return {}
        max_deg = max(max(concept_degrees.values()), 2)
        log_max = math.log(max_deg)

        weights: dict[str, float] = {}
        for cid, deg in concept_degrees.items():
            rarity = 1.0 - (math.log(max(deg, 1)) / log_max)
            w = min_weight + (max_weight - min_weight) * rarity
            weights[cid] = max(min_weight, min(max_weight, w))
        return weights

    def personalized_pagerank(
        self,
        seed_scores: dict[str, float],
        alpha: float = 0.85,
        ref_weight: float = 1.0,
        next_weight: float = 0.4,
        concept_min_weight: float = 0.2,
        concept_max_weight: float = 1.0,
    ) -> dict[str, float]:
        """Chạy Weighted Personalized PageRank trên đồ thị (Article + Concept), trả về {article_id: ppr_score}."""
        valid_seeds = {k: max(float(v), 1e-6) for k, v in seed_scores.items() if self.graph.has_node(k)}
        if not valid_seeds:
            return {}

        concept_weights = self._compute_concept_weights(
            min_weight=concept_min_weight,
            max_weight=concept_max_weight,
        )

        # Dựng đồ thị lan truyền chỉ gồm Article và Concept (loại bỏ Clause/Chapter/Law)
        prop_graph = nx.DiGraph()
        for nid, d in self.graph.nodes(data=True):
            if d.get("node_type") in {"Article", "Concept"}:
                prop_graph.add_node(nid)

        for u, v, d in self.graph.edges(data=True):
            rel = d.get("relation")
            if rel == "REFERENCES":
                prop_graph.add_edge(u, v, weight=ref_weight)
                prop_graph.add_edge(v, u, weight=ref_weight * 0.6)
            elif rel == "NEXT_IN_CHAPTER":
                prop_graph.add_edge(u, v, weight=next_weight)
                prop_graph.add_edge(v, u, weight=next_weight)
            elif rel == "HAS_CONCEPT":
                cw = concept_weights.get(v, concept_min_weight)
                prop_graph.add_edge(u, v, weight=cw)
                prop_graph.add_edge(v, u, weight=cw)

        total_seed = sum(valid_seeds.values())
        personalization = {nid: valid_seeds.get(nid, 0.0) / total_seed for nid in prop_graph.nodes()}

        ppr_all = nx.pagerank(
            prop_graph,
            alpha=alpha,
            personalization=personalization,
            weight="weight",
        )

        return {
            nid: float(score)
            for nid, score in ppr_all.items()
            if self.graph.nodes[nid].get("node_type") == "Article"
        }

    def get_stats(self) -> dict:
        node_types = Counter(d.get("node_type", "Unknown") for _, d in self.graph.nodes(data=True))
        edge_types = Counter(d.get("relation", "Unknown") for _, _, d in self.graph.edges(data=True))

        ref_in_degree = Counter()
        for _, v, d in self.graph.edges(data=True):
            if d.get("relation") == "REFERENCES":
                ref_in_degree[v] += 1

        top_cited = [
            {
                "id": nid,
                "article_number": self.graph.nodes[nid].get("article_number"),
                "article_title": self.graph.nodes[nid].get("article_title"),
                "law_name": self.graph.nodes[nid].get("law_name"),
                "citations": count,
            }
            for nid, count in ref_in_degree.most_common(10)
        ]

        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "node_types": dict(node_types),
            "edge_types": dict(edge_types),
            "top_cited_articles": top_cited,
        }
