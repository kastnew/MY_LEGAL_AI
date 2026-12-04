"""Tầng lưu trữ Đồ thị Tri thức Pháp lý (BaseGraphStore + NetworkXGraphStore)."""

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
    extract_article_references,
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

        # Tạo cạnh REFERENCES (viện dẫn chéo) & NEXT_IN_CHAPTER (liền kề)
        for art in articles:
            art_id = art.get("id", "")
            law_id = art.get("law_id", "")
            art_num = str(art.get("article_number", ""))
            refs = extract_article_references(art.get("content", ""), own_article_number=art_num)

            for ref_num in refs:
                target_id = lookup_by_law_num.get((law_id, ref_num))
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
