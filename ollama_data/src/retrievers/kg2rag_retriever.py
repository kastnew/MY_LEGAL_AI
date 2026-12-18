"""KG2RAGRetriever: Adapter tích hợp thuật toán lõi KG2RAG vào LegalRAGPipeline của my_legal_ai."""

import json
import math
import sys
from collections import Counter
from pathlib import Path

from llama_index.core.schema import NodeWithScore, QueryBundle, TextNode

from src.config import settings
from src.core.embeddings import EmbeddingModel, get_embedding_model
from src.core.reranker import RerankerModel, get_reranker_model
from src.core.schema import RetrievedItem
from src.retrievers.base import BaseRetriever
from src.retrievers.hybrid import reciprocal_rank_fusion
from src.retrievers.sparse import BM25Retriever
from src.stores.vector_store import ChromaDBManager

KG2RAG_CODE_DIR = settings.base_dir / "external" / "KG2RAG" / "code"
if str(KG2RAG_CODE_DIR) not in sys.path:
    sys.path.insert(0, str(KG2RAG_CODE_DIR))

from util.kg_post_processor import (  # noqa: E402
    GraphFilterPostProcessor,
    KGRetrievePostProcessor,
    NaivePostprocessor,
)


class KG2RAGRetriever(BaseRetriever):
    """Giữ nguyên pipeline mở rộng + MST + rerank cụm của KG2RAG, dùng chung model FP16 & ChromaDB của my_legal_ai."""

    name = "kg2rag"

    def __init__(
        self,
        vector_store: ChromaDBManager | None = None,
        embedding_model: EmbeddingModel | None = None,
        reranker: RerankerModel | None = None,
        kg_triplets_path: Path | None = None,
        articles_path: Path | None = None,
        seed_k: int = 12,
        use_tpt: bool = False,
        seed_mode: str = "hybrid",
        bm25_k: int = 20,
        dense_k: int = 20,
        apply_naive_order: bool = False,
        sparse_retriever: BM25Retriever | None = None,
        graph_strategy: str | None = None,
        group_strategy: str | None = None,
        select_strategy: str | None = None,
        strategy_config: dict | None = None,
    ):
        self.vector_store = vector_store or ChromaDBManager()
        self.embedding_model = embedding_model or get_embedding_model()
        self.reranker = reranker or get_reranker_model()
        self.seed_k = seed_k
        self.use_tpt = use_tpt
        self.seed_mode = seed_mode
        self.bm25_k = bm25_k
        self.dense_k = dense_k
        self.apply_naive_order = apply_naive_order
        self.sparse_retriever = sparse_retriever
        self.graph_strategy = graph_strategy or settings.kg2_graph_strategy
        self.group_strategy = group_strategy or settings.kg2_group_strategy
        self.select_strategy = select_strategy or settings.kg2_select_strategy
        self.strategy_config = strategy_config or {}

        triplets_file = Path(kg_triplets_path) if kg_triplets_path else (settings.graph_dir / "legal_kg_triplets.json")
        articles_file = Path(articles_path) if articles_path else settings.merged_file

        self.doc2kg: dict[str, dict[str, list[list[str]]]] = {}
        if triplets_file.exists():
            with open(triplets_file, "r", encoding="utf-8") as f:
                self.doc2kg = json.load(f)

        self.articles_by_id: dict[str, dict] = {}
        self.chunks_index: dict[str, dict[str, str]] = {}
        self.ents: set[str] = set()
        self.art_tags: dict[str, set[str]] = {}
        tag_doc_freq: Counter = Counter()

        with open(articles_file, "r", encoding="utf-8") as f:
            articles_data = json.load(f)

        for art in articles_data:
            art_id = art["id"]
            self.articles_by_id[art_id] = art
            self.ents.add(art_id)
            tags = {t.strip() for t in (art.get("tags") or []) if t and t.strip()}
            self.art_tags[art_id] = tags
            for t in tags:
                tag_doc_freq[t] += 1
            text = (
                f"{art.get('law_name', '')} - Điều {art.get('article_number', '')} "
                f"({art.get('article_title', '')}):\n{art.get('content', '')}"
            )
            self.chunks_index[art_id] = {"0": text}

        num_arts = max(1, len(articles_data))
        self.tag_idf: dict[str, float] = {
            t: math.log((num_arts + 1) / (df + 1)) + 1.0
            for t, df in tag_doc_freq.items()
        }

        ent_freq: Counter = Counter()
        for seq_map in self.doc2kg.values():
            seen_ents: set[str] = set()
            for triplets in seq_map.values():
                for h, _, t in triplets:
                    seen_ents.add(h.strip().lower())
                    seen_ents.add(t.strip().lower())
            for e in seen_ents:
                ent_freq[e] += 1
        self.entity_doc_freq: dict[str, int] = dict(ent_freq)

        self._base_strategy_config: dict = {
            "art_tags": self.art_tags,
            "tag_idf": self.tag_idf,
            "entity_doc_freq": self.entity_doc_freq,
        }
        self.strategy_config = {**self._base_strategy_config, **self.strategy_config}

        self._kg_expand_pp = KGRetrievePostProcessor(
            ents=self.ents,
            doc2kg=self.doc2kg,
            chunks_index=self.chunks_index,
        )
        self._naive_pp = NaivePostprocessor()
        self.last_trace: dict = {}

    def set_strategies(
        self,
        graph_strategy: str | None = None,
        group_strategy: str | None = None,
        select_strategy: str | None = None,
        strategy_config: dict | None = None,
        seed_mode: str | None = None,
        apply_naive_order: bool | None = None,
    ) -> None:
        """Đổi nhanh phương án KG2 mà không cần load lại embedding/reranker."""
        if graph_strategy is not None:
            self.graph_strategy = graph_strategy
        if group_strategy is not None:
            self.group_strategy = group_strategy
        if select_strategy is not None:
            self.select_strategy = select_strategy
        if strategy_config is not None:
            self.strategy_config = {**self._base_strategy_config, **strategy_config}
        if seed_mode is not None:
            self.seed_mode = seed_mode
        if apply_naive_order is not None:
            self.apply_naive_order = apply_naive_order

    def _get_sparse_retriever(self) -> BM25Retriever:
        if self.sparse_retriever is None:
            self.sparse_retriever = BM25Retriever()
        return self.sparse_retriever

    def order_for_llm(self, items: list[RetrievedItem]) -> list[RetrievedItem]:
        """Gom nhóm điều luật bằng NaivePostprocessor ngay trước bước đưa context vào LLM."""
        if not items:
            return items
        item_map = {item.id: item for item in items}
        nodes = [
            NodeWithScore(node=TextNode(id_=f"{item.id}##0", text=item.text), score=float(item.score))
            for item in items
        ]
        ordered = self._naive_pp.postprocess_nodes(nodes)
        result: list[RetrievedItem] = []
        for n in ordered:
            art_id = n.node.id_.split("##", 1)[0]
            orig = item_map.get(art_id)
            if orig is not None:
                result.append(
                    RetrievedItem(
                        id=orig.id,
                        text=n.node.text,
                        metadata=orig.metadata,
                        score=orig.score,
                        role=orig.role,
                        scores_detail=orig.scores_detail,
                    )
                )
        return result

    def _format_art_label(self, art_id: str) -> str:
        art = self.articles_by_id.get(art_id, {})
        if not art:
            return art_id
        return f"Điều {art.get('article_number', '?')} ({art.get('law_name', '')})"

    def print_last_trace(self) -> None:
        """In chi tiết toàn bộ luồng xử lý của query gần nhất: Seed -> KG Expansion -> Các nhóm MST & điểm -> Final."""
        t = self.last_trace
        if not t:
            print("Chưa có dữ liệu trace (hãy chạy retrieve/pipeline.run trước).")
            return

        print("=" * 70)
        print(f"TRACE KG2RAG | Query: {t.get('query', '')}")
        print("=" * 70)

        print(f"\n[BƯỚC 1] SEED RETRIEVAL (Dense bge-m3, top {len(t['seeds'])}):")
        for idx, (art_id, score) in enumerate(t["seeds"], start=1):
            print(f"  {idx:2d}. {self._format_art_label(art_id)} [{art_id}] | dense={score:.4f}")

        print(f"\n[BƯỚC 2] MỞ RỘNG KG 1-HOP (KGRetrievePostProcessor, thêm {len(t['expanded'])} điều):")
        if not t["expanded"]:
            print("  (Không mở rộng thêm điều nào)")
        for idx, (art_id, score) in enumerate(t["expanded"], start=1):
            print(f"  +{idx:2d}. {self._format_art_label(art_id)} [{art_id}] | inherited_score={score:.4f}")

        clusters = t.get("clusters", [])
        print(f"\n[BƯỚC 3] PHÂN NHÓM MST & CHẤM ĐIỂM CỤM ({len(clusters)} nhóm, tổng {t.get('num_wccs', 0)} thành phần liên thông):")
        if t.get("mentioned_ents"):
            print(f"  Thực thể khớp câu hỏi: {t['mentioned_ents']}")
        for c in clusters:
            print(f"  --- Nhóm {c['group']} (Điểm Rerank cả nhóm = {c['cluster_rerank_score']:.4f} | {len(c['members'])} điều) ---")
            for cid, m_score in c["members"]:
                art_id = cid.split("##", 1)[0]
                tag = "seed" if art_id in t["seed_ids"] else "expanded"
                print(f"      - {self._format_art_label(art_id)} [{tag}] | score={m_score:.4f}")

        print(f"\n[BƯỚC 4] KẾT QUẢ CUỐI CÙNG ĐƯA VÀO LLM (top {len(t['final'])}):")
        for idx, (art_id, role, score) in enumerate(t["final"], start=1):
            print(f"  {idx:2d}. {self._format_art_label(art_id)} [{role}] | score={score:.4f}")
        print("=" * 70)

    def retrieve(
        self,
        query: str,
        top_k: int = 6,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        query_emb = self.embedding_model.encode_query(query)
        if self.seed_mode == "hybrid":
            dense_hits = self.vector_store.query(
                query_embedding=query_emb,
                top_k=self.dense_k,
                filters=filters,
            )
            bm25_hits = self._get_sparse_retriever().retrieve(
                query=query,
                top_k=self.bm25_k,
                filters=filters,
            )
            seeds = reciprocal_rank_fusion(
                [bm25_hits, dense_hits],
                k=settings.rrf_k,
                top_k=self.seed_k,
            )
        else:
            seeds = self.vector_store.query(
                query_embedding=query_emb,
                top_k=self.seed_k,
                filters=filters,
            )
        if not seeds:
            return []

        seed_ids = {s.id for s in seeds}
        seed_nodes = [
            NodeWithScore(
                node=TextNode(id_=f"{s.id}##0", text=self.chunks_index.get(s.id, {}).get("0", s.text)),
                score=float(s.score),
            )
            for s in seeds
        ]

        query_bundle = QueryBundle(query_str=query)
        expanded_nodes = self._kg_expand_pp.postprocess_nodes(seed_nodes, query_bundle=query_bundle)

        filter_pp = GraphFilterPostProcessor(
            topk=top_k,
            use_tpt=self.use_tpt,
            ents=self.ents,
            doc2kg=self.doc2kg,
            chunks_index=self.chunks_index,
            reranker=self.reranker,
            graph_strategy=self.graph_strategy,
            group_strategy=self.group_strategy,
            select_strategy=self.select_strategy,
            strategy_config=self.strategy_config,
        )
        filtered_nodes = filter_pp.postprocess_nodes(expanded_nodes, query_bundle=query_bundle)
        ordered_nodes = (
            self._naive_pp.postprocess_nodes(filtered_nodes, query_bundle=query_bundle)
            if self.apply_naive_order
            else filtered_nodes
        )

        results: list[RetrievedItem] = []
        for rank, node in enumerate(ordered_nodes):
            art_id = node.node.id_.split("##", 1)[0]
            art = self.articles_by_id.get(art_id, {})
            if filters and art and not all(art.get(k) == v for k, v in filters.items()):
                continue

            results.append(
                RetrievedItem(
                    id=art_id,
                    text=node.node.text,
                    metadata={
                        "article_id": art_id,
                        "law_id": art.get("law_id", ""),
                        "law_name": art.get("law_name", ""),
                        "article_number": art.get("article_number", ""),
                        "article_title": art.get("article_title", ""),
                        "chapter": art.get("chapter", ""),
                        "chapter_title": art.get("chapter_title", ""),
                        "status": art.get("status", "active"),
                        "effective_date": art.get("effective_date", ""),
                        "actor_focus": art.get("actor_focus", "chung"),
                    },
                    score=float(node.score or (len(ordered_nodes) - rank)),
                    role="primary" if art_id in seed_ids else "referenced",
                )
            )

        final_results = results[:top_k]
        self.last_trace = {
            "query": query,
            "seed_ids": seed_ids,
            "seeds": [(s.id, float(s.score)) for s in seeds],
            "expanded": [
                (n.node.id_.split("##", 1)[0], float(n.score or 0.0))
                for n in expanded_nodes[len(seed_nodes) :]
            ],
            "num_wccs": filter_pp.last_debug.get("num_wccs", 0),
            "mentioned_ents": filter_pp.last_debug.get("mentioned_ents", []),
            "clusters": filter_pp.last_debug.get("clusters", []),
            "final": [(r.id, r.role, float(r.score)) for r in final_results],
        }
        return final_results
