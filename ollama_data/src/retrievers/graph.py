"""GraphRetriever: Hybrid Seed -> Weighted PPR (Article + Concept) -> Clause Rerank -> Article Aggregation."""

from collections import defaultdict

from src.core.reranker import RerankerModel, get_reranker_model
from src.core.schema import RetrievedItem
from src.retrievers.base import BaseRetriever
from src.retrievers.hybrid import HybridRetriever
from src.stores.graph_store import NetworkXGraphStore


class GraphRetriever(BaseRetriever):
    name = "graph_rag"

    def __init__(
        self,
        seed_retriever: BaseRetriever | None = None,
        graph_store: NetworkXGraphStore | None = None,
        reranker: RerankerModel | None = None,
        seed_k: int = 5,
        max_hops: int = 1,
        ppr_alpha: float = 0.85,
        ppr_top_n: int = 8,
        ref_weight: float = 1.0,
        next_weight: float = 0.4,
        concept_min_weight: float = 0.2,
        concept_max_weight: float = 1.0,
        ppr_boost_weight: float = 0.15,
        clause_expand_min_clauses: int = 2,
        promote_article_min_clauses: int = 2,
        promote_norm_rerank_threshold: float = 0.55,
    ):
        # Dùng Hybrid (không rerank ở vòng seed) để giữ độ phủ rộng rồi rerank 1 lần ở cấp Khoản
        self.seed_retriever = seed_retriever or HybridRetriever(use_rerank=False, fusion_k=10)
        self.graph_store = graph_store or NetworkXGraphStore().load()
        self.reranker = reranker or get_reranker_model()
        self.seed_k = seed_k
        self.max_hops = max_hops
        self.ppr_alpha = ppr_alpha
        self.ppr_top_n = ppr_top_n
        self.ref_weight = ref_weight
        self.next_weight = next_weight
        self.concept_min_weight = concept_min_weight
        self.concept_max_weight = concept_max_weight
        self.ppr_boost_weight = ppr_boost_weight
        self.clause_expand_min_clauses = clause_expand_min_clauses
        self.promote_article_min_clauses = promote_article_min_clauses
        self.promote_norm_rerank_threshold = promote_norm_rerank_threshold
        self.last_trace: dict = {}

    @staticmethod
    def _matches_filters(node_data: dict, filters: dict | None) -> bool:
        if not filters:
            return True
        return all(node_data.get(k) == v for k, v in filters.items())

    @staticmethod
    def _build_article_metadata(art_id: str, node_data: dict) -> dict:
        return {
            "article_id": art_id,
            "law_id": node_data.get("law_id", ""),
            "law_name": node_data.get("law_name", ""),
            "article_number": node_data.get("article_number", ""),
            "article_title": node_data.get("article_title", ""),
            "chapter": node_data.get("chapter", ""),
            "chapter_title": node_data.get("chapter_title", ""),
            "status": node_data.get("status", "active"),
            "effective_date": node_data.get("effective_date", ""),
            "actor_focus": node_data.get("actor_focus", "chung"),
        }

    def retrieve(
        self,
        query: str,
        top_k: int = 6,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        # 1. Seed Retrieval
        seeds = self.seed_retriever.retrieve(query, top_k=self.seed_k, filters=filters)
        if not seeds:
            self.last_trace = {"query": query, "seeds": [], "ppr_expanded": [], "clauses_count": 0, "final": []}
            return []

        article_candidates: dict[str, RetrievedItem] = {}
        seed_scores: dict[str, float] = {}
        for s in seeds:
            s.role = "primary"
            article_candidates[s.id] = s
            seed_scores[s.id] = max(float(s.score), 1e-6)

        # 2. Weighted Personalized PageRank
        ppr_scores = self.graph_store.personalized_pagerank(
            seed_scores=seed_scores,
            alpha=self.ppr_alpha,
            ref_weight=self.ref_weight,
            next_weight=self.next_weight,
            concept_min_weight=self.concept_min_weight,
            concept_max_weight=self.concept_max_weight,
        )

        # Ghi nhận quan hệ viện dẫn trực tiếp từ seed để hiển thị ngữ cảnh nếu có
        seed_ref_map: dict[str, list[str]] = defaultdict(list)
        for seed in seeds:
            seed_art_num = seed.metadata.get("article_number", seed.id)
            for nb in self.graph_store.get_referenced_articles(seed.id, max_hops=1):
                nb_id = nb["article_id"]
                seed.related_to.append(f"Điều {nb.get('article_number', '')}")
                seed_ref_map[nb_id].append(f"Điều {seed_art_num}")

        # Lấy top M điều mở rộng từ PPR (ngoài tập seeds)
        sorted_ppr = sorted(
            ((aid, sc) for aid, sc in ppr_scores.items() if aid not in article_candidates),
            key=lambda x: x[1],
            reverse=True,
        )

        ppr_expanded_trace: list[tuple[str, float]] = []
        for aid, ppr_val in sorted_ppr:
            if len(ppr_expanded_trace) >= self.ppr_top_n:
                break
            node_data = self.graph_store.get_article_node(aid)
            if not node_data or not self._matches_filters(node_data, filters):
                continue

            related_from = list(dict.fromkeys(seed_ref_map.get(aid, [])))
            role = "referenced" if related_from else "expanded"
            article_candidates[aid] = RetrievedItem(
                id=aid,
                text=node_data.get("text", ""),
                metadata=self._build_article_metadata(aid, node_data),
                scores_detail={"ppr": ppr_val},
                role=role,
                related_to=related_from,
            )
            ppr_expanded_trace.append((aid, ppr_val))

        for aid, item in article_candidates.items():
            item.scores_detail["ppr"] = ppr_scores.get(aid, 0.0)

        # 3. Bung xuống cấp Clause (Khoản) để không bị cắt cụt 512 tokens ở Reranker
        rerank_candidates: list[RetrievedItem] = []
        for aid, art_item in article_candidates.items():
            clauses = self.graph_store.get_article_clauses(aid)
            if len(clauses) >= self.clause_expand_min_clauses:
                for cl in clauses:
                    meta = {**art_item.metadata, "clause_number": cl.get("clause_number", "")}
                    rerank_candidates.append(
                        RetrievedItem(
                            id=cl["clause_id"],
                            text=cl.get("text", ""),
                            metadata=meta,
                            scores_detail={"ppr": art_item.scores_detail.get("ppr", 0.0)},
                            role=art_item.role,
                            related_to=list(art_item.related_to),
                        )
                    )
            else:
                rerank_candidates.append(art_item)

        # 4. Cross-Encoder Rerank + kết hợp điểm PPR
        reranked = self.reranker.rerank(
            query=query,
            candidates=rerank_candidates,
            top_k=len(rerank_candidates),
        )

        raw_reranks = [it.scores_detail.get("rerank", it.score) for it in reranked]
        min_r, max_r = min(raw_reranks), max(raw_reranks)
        span_r = (max_r - min_r) if max_r > min_r else 1.0
        max_ppr = max((it.scores_detail.get("ppr", 0.0) for it in reranked), default=0.0)

        for it in reranked:
            raw_r = it.scores_detail.get("rerank", it.score)
            norm_r = (raw_r - min_r) / span_r if max_r > min_r else 1.0
            norm_ppr = (it.scores_detail.get("ppr", 0.0) / max_ppr) if max_ppr > 0 else 0.0
            it.scores_detail["norm_rerank"] = norm_r
            it.scores_detail["norm_ppr"] = norm_ppr
            it.score = (1.0 - self.ppr_boost_weight) * norm_r + self.ppr_boost_weight * norm_ppr

        # 5. Gom nhóm theo Điều: nếu >= N khoản đạt điểm cao thì nâng cấp lấy cả Điều
        grouped: dict[str, list[RetrievedItem]] = defaultdict(list)
        for it in reranked:
            aid = it.metadata.get("article_id", it.id)
            grouped[aid].append(it)

        aggregated: list[RetrievedItem] = []
        for aid, items in grouped.items():
            items.sort(key=lambda x: x.score, reverse=True)
            best = items[0]
            high_clauses = [
                it for it in items
                if it.scores_detail.get("norm_rerank", 0.0) >= self.promote_norm_rerank_threshold
            ]

            if len(items) > 1 and len(high_clauses) >= self.promote_article_min_clauses:
                art_node = self.graph_store.get_article_node(aid)
                full_text = art_node.get("text", best.text) if art_node else best.text
                matched_nums = [str(c.metadata.get("clause_number", "")) for c in high_clauses if c.metadata.get("clause_number")]
                meta = self._build_article_metadata(aid, art_node) if art_node else dict(best.metadata)
                meta.pop("clause_number", None)
                meta["matched_clauses"] = matched_nums
                aggregated.append(
                    RetrievedItem(
                        id=aid,
                        text=full_text,
                        metadata=meta,
                        score=best.score,
                        scores_detail={**best.scores_detail, "promoted_article": 1.0},
                        role=best.role,
                        related_to=list(best.related_to),
                    )
                )
            else:
                aggregated.append(best)

        aggregated.sort(key=lambda x: x.score, reverse=True)
        final_results = aggregated[:top_k]

        self.last_trace = {
            "query": query,
            "seeds": [(s.id, round(s.score, 4)) for s in seeds],
            "ppr_expanded": [(aid, round(sc, 5)) for aid, sc in ppr_expanded_trace],
            "clauses_count": len(rerank_candidates),
            "final": [
                {
                    "id": it.id,
                    "article_number": it.metadata.get("article_number"),
                    "clause_number": it.metadata.get("clause_number"),
                    "matched_clauses": it.metadata.get("matched_clauses"),
                    "role": it.role,
                    "score": round(it.score, 4),
                    "rerank": round(it.scores_detail.get("rerank", 0.0), 4),
                    "ppr": round(it.scores_detail.get("ppr", 0.0), 5),
                }
                for it in final_results
            ],
        }
        return final_results

    def print_last_trace(self) -> None:
        """In chi tiết luồng xử lý của câu hỏi gần nhất (Seed -> PPR -> Clause Rerank -> Final)."""
        t = self.last_trace
        if not t:
            print("Chưa có dữ liệu trace.")
            return
        print("=" * 65)
        print(f"TRACE WEIGHTED PPR + CLAUSE GRAPHRAG | {t.get('query', '')}")
        print("=" * 65)
        print(f"[1] Hybrid Seeds ({len(t['seeds'])}): {t['seeds']}")
        print(f"[2] Weighted PPR Expanded ({len(t['ppr_expanded'])}): {t['ppr_expanded']}")
        print(f"[3] Số ứng viên đưa vào Clause Rerank: {t['clauses_count']}")
        print("[4] Kết quả cuối cùng sau gom nhóm Điều:")
        for i, f in enumerate(t["final"], 1):
            extra = (
                f"Khoản {f['clause_number']}"
                if f.get("clause_number")
                else (f"Cả Điều (trúng Khoản {', '.join(f['matched_clauses'])})" if f.get("matched_clauses") else "Cả Điều")
            )
            print(
                f"  {i}. Điều {f['article_number']} ({extra}) [{f['role']}] "
                f"final={f['score']} | rerank={f['rerank']} | ppr={f['ppr']}"
            )
