"""GraphRetriever: Hybrid Seed Retrieval -> Graph Expansion (REFERENCES) -> Graph-Aware Rerank."""

from src.core.reranker import RerankerModel, get_reranker_model
from src.core.schema import RetrievedItem
from src.retrievers.base import BaseRetriever
from src.retrievers.hybrid import HybridRetriever
from src.stores.graph_store import BaseGraphStore, NetworkXGraphStore


class GraphRetriever(BaseRetriever):
    name = "graph_rag"

    def __init__(
        self,
        seed_retriever: BaseRetriever | None = None,
        graph_store: BaseGraphStore | None = None,
        reranker: RerankerModel | None = None,
        seed_k: int = 5,
        max_hops: int = 1,
        citation_boost: float = 0.08,
    ):
        # Dùng Hybrid (không rerank ở vòng seed) để giữ độ phủ rộng rồi rerank 1 lần sau khi mở rộng đồ thị
        self.seed_retriever = seed_retriever or HybridRetriever(use_rerank=False, fusion_k=10)
        self.graph_store = graph_store or NetworkXGraphStore().load()
        self.reranker = reranker or get_reranker_model()
        self.seed_k = seed_k
        self.max_hops = max_hops
        self.citation_boost = citation_boost

    def retrieve(
        self,
        query: str,
        top_k: int = 6,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        seeds = self.seed_retriever.retrieve(query, top_k=self.seed_k, filters=filters)
        if not seeds:
            return []

        candidates: dict[str, RetrievedItem] = {}
        citation_counts: dict[str, int] = {}

        for s in seeds:
            s.role = "primary"
            candidates[s.id] = s

        # Mở rộng các điều luật được viện dẫn trực tiếp từ các đỉnh mồi
        for seed in seeds:
            seed_art_num = seed.metadata.get("article_number", seed.id)
            neighbors = self.graph_store.get_referenced_articles(seed.id, max_hops=self.max_hops)

            for nb in neighbors:
                nb_id = nb["article_id"]
                if filters and not all(nb.get(k) == v for k, v in filters.items()):
                    continue

                citation_counts[nb_id] = citation_counts.get(nb_id, 0) + 1
                seed.related_to.append(f"Điều {nb.get('article_number', '')}")

                if nb_id not in candidates:
                    candidates[nb_id] = RetrievedItem(
                        id=nb_id,
                        text=nb.get("text", ""),
                        metadata={
                            "article_id": nb_id,
                            "law_id": nb.get("law_id", ""),
                            "law_name": nb.get("law_name", ""),
                            "article_number": nb.get("article_number", ""),
                            "article_title": nb.get("article_title", ""),
                            "chapter": nb.get("chapter", ""),
                            "chapter_title": nb.get("chapter_title", ""),
                            "status": nb.get("status", "active"),
                            "effective_date": nb.get("effective_date", ""),
                            "actor_focus": nb.get("actor_focus", "chung"),
                        },
                        role="referenced",
                        related_to=[f"Điều {seed_art_num}"],
                    )
                elif candidates[nb_id].role == "referenced":
                    candidates[nb_id].related_to.append(f"Điều {seed_art_num}")

        all_candidates = list(candidates.values())
        reranked = self.reranker.rerank(query=query, candidates=all_candidates, top_k=len(all_candidates))

        # Graph-Aware Boost: ưu tiên điều luật được nhiều đỉnh mồi dẫn chiếu
        for item in reranked:
            boost = citation_counts.get(item.id, 0) * self.citation_boost
            item.scores_detail["graph_boost"] = boost
            item.score = item.scores_detail.get("rerank", item.score) + boost

        reranked.sort(key=lambda x: x.score, reverse=True)
        return reranked[:top_k]
