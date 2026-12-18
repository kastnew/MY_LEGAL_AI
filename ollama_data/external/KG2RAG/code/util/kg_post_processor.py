import string
from typing import Any, Dict, List, Optional, Set

import networkx as nx
from llama_index.core.bridge.pydantic import Field
from llama_index.core.postprocessor.types import BaseNodePostprocessor
from llama_index.core.schema import NodeWithScore, QueryBundle, TextNode

from util.kg_strategies import GRAPH_STRATEGIES, GROUP_STRATEGIES, SELECT_STRATEGIES


def ngram_overlap(span: str, sent: str, n: int = 3) -> float:
    while (len(span) < n) or (len(sent) < n):
        n -= 1
    if n <= 0:
        return 0.0
    span = span.lower()
    sent = sent.lower()
    span_tokens = "".join(token for token in span.split() if token not in string.punctuation)
    sent_tokens = "".join(token for token in sent.split() if token not in string.punctuation)
    if len(span_tokens) < n or len(sent_tokens) < n:
        return 0.0
    span_ngrams = {span_tokens[i : i + n] for i in range(len(span_tokens) - n + 1)}
    sent_ngrams = {sent_tokens[i : i + n] for i in range(len(sent_tokens) - n + 1)}
    overlap = span_ngrams.intersection(sent_ngrams)
    return float((len(overlap) + 0.01) / (len(span_ngrams) + 0.01))


def _split_node_id(node_id: str) -> tuple[str, str]:
    if "##" in node_id:
        ent, seq_str = node_id.split("##", 1)
        return ent, seq_str
    return node_id, "0"


class NaivePostprocessor(BaseNodePostprocessor):
    """Sắp xếp lại các đoạn theo cùng điều luật/thực thể và thứ tự tuần tự."""

    @classmethod
    def class_name(cls) -> str:
        return "NaivePostprocessor"

    def _postprocess_nodes(
        self,
        nodes: List[NodeWithScore],
        query_bundle: Optional[QueryBundle] = None,
    ) -> List[NodeWithScore]:
        entity_order: Dict[str, int] = {}
        sorted_nodes = []
        for node in nodes:
            ent, seq_str = _split_node_id(node.node.id_)
            ctx_seq = int(seq_str) if seq_str.isdigit() else 0
            if ent not in entity_order:
                entity_order[ent] = len(entity_order)
            sorted_nodes.append((ent, ctx_seq, node))

        sorted_nodes.sort(key=lambda x: (entity_order[x[0]], x[1]))
        ordered = [node for _, _, node in sorted_nodes]

        prev_ent = ""
        for i in range(len(ordered)):
            temp_ent, _ = _split_node_id(ordered[i].node.id_)
            prefix = temp_ent + ": "
            if prev_ent == temp_ent and ordered[i].node.text.startswith(prefix):
                ordered[i].node.text = ordered[i].node.text[len(prefix) :]
            if i < len(ordered) - 1:
                next_ent, _ = _split_node_id(ordered[i + 1].node.id_)
                if next_ent != temp_ent:
                    ordered[i].node.text += "\n"
            prev_ent = temp_ent

        return ordered


class KGRetrievePostProcessor(BaseNodePostprocessor):
    """Mở rộng các đoạn ứng viên 1-hop dựa trên thực thể chung trong Knowledge Graph."""

    ents: Set[str] = Field
    doc2kg: Dict[str, Dict[str, List[List[str]]]] = Field
    chunks_index: Dict[str, Dict[str, str]] = Field
    max_expanded_per_entity: int = 5

    @classmethod
    def class_name(cls) -> str:
        return "KGRetrievePostprocessor"

    def _postprocess_nodes(
        self,
        nodes: List[NodeWithScore],
        query_bundle: Optional[QueryBundle] = None,
    ) -> List[NodeWithScore]:
        if not nodes:
            return []

        top_k = len(nodes)
        retrieved_ids: Set[str] = set()
        retrieved_ents: Set[str] = set()
        highly_related_ents: Set[str] = set()

        textid2score: Dict[str, float] = {}
        ent_count: Dict[str, int] = {}
        ent_score: Dict[str, float] = {}

        # Chỉ mục ngược: tên thực thể (h/t chuẩn hóa) -> tập article_id (ent) chứa thực thể đó
        kg_entity_to_docs: Dict[str, Set[str]] = {}
        for doc_ent, seq_map in self.doc2kg.items():
            for triplets in seq_map.values():
                for h, _, t in triplets:
                    kg_entity_to_docs.setdefault(h.strip().lower(), set()).add(doc_ent)
                    kg_entity_to_docs.setdefault(t.strip().lower(), set()).add(doc_ent)

        for i, node in enumerate(nodes):
            node_id = node.node.id_
            retrieved_ids.add(node_id)
            score = float(node.score or 0.0)
            textid2score[node_id] = score
            entity, _ = _split_node_id(node_id)

            if (i < (top_k // 2)) and (entity in retrieved_ents):
                highly_related_ents.add(entity)
            retrieved_ents.add(entity)

            ent_count[entity] = ent_count.get(entity, 0) + 1
            ent_score[entity] = ent_score.get(entity, 0.0) + score

        sorted_ents = sorted(ent_count.keys(), key=lambda x: (ent_score[x] / ent_count[x]), reverse=True)
        for i in range(min(2, len(sorted_ents))):
            highly_related_ents.add(sorted_ents[i])

        # Mở rộng 1-hop qua thực thể chung (h hoặc t)
        related_ents: Set[str] = set(retrieved_ents)
        for node in nodes:
            entity, seq_str = _split_node_id(node.node.id_)
            node_score = float(node.score or 0.0)
            if (entity not in self.doc2kg) or (seq_str not in self.doc2kg[entity]):
                continue
            for h, _, t in self.doc2kg[entity][seq_str]:
                for kg_ent in (h.strip().lower(), t.strip().lower()):
                    linked_docs = kg_entity_to_docs.get(kg_ent, set())
                    # Tránh nút hub quá phổ biến kéo hàng trăm điều luật nhiễu
                    if len(linked_docs) > self.max_expanded_per_entity * 4:
                        continue
                    for target_doc in list(linked_docs)[: self.max_expanded_per_entity]:
                        if target_doc not in self.ents or target_doc in retrieved_ents:
                            continue
                        related_ents.add(target_doc)
                        ent_count[target_doc] = ent_count.get(target_doc, 0) + 1
                        ent_score[target_doc] = ent_score.get(target_doc, 0.0) + node_score

        additional_ids: Set[str] = set()
        avg_score = float(sum(float(n.score or 0.0) for n in nodes) / len(nodes))
        filtered_retrieved_ents = retrieved_ents - highly_related_ents

        for ent in related_ents - filtered_retrieved_ents:
            if (ent not in self.chunks_index) or (len(self.chunks_index[ent]) == 0) or (ent not in self.doc2kg):
                continue
            for seq_str in self.chunks_index[ent]:
                ctx_id = f"{ent}##{seq_str}"
                if ctx_id in retrieved_ids:
                    continue
                additional_ids.add(ctx_id)
                textid2score[ctx_id] = 0.0
                if ent in ent_score:
                    textid2score[ctx_id] += (ent_score[ent] + avg_score) / (ent_count[ent] + 1)

        added_nodes: List[NodeWithScore] = []
        for ctx_id in additional_ids:
            ent, seq_str = _split_node_id(ctx_id)
            if ent in self.chunks_index and seq_str in self.chunks_index[ent]:
                ctx_text = self.chunks_index[ent][seq_str]
                text_node = TextNode(id_=ctx_id, text=ctx_text)
                added_nodes.append(NodeWithScore(node=text_node, score=textid2score[ctx_id]))

        added_nodes.sort(key=lambda x: float(x.score or 0.0), reverse=True)
        return nodes + added_nodes


class GraphFilterPostProcessor(BaseNodePostprocessor):
    """Dựng đồ thị con theo query -> MST -> Rerank cả cụm bằng Cross-Encoder dùng chung."""

    topk: int = Field
    use_tpt: bool = Field(default=False)
    ents: Set[str] = Field
    doc2kg: Dict[str, Dict[str, List[List[str]]]] = Field
    chunks_index: Dict[str, Dict[str, str]] = Field
    reranker: Any = Field
    graph_strategy: str = Field(default="default")
    group_strategy: str = Field(default="wcc_mst")
    select_strategy: str = Field(default="orig_break")
    strategy_config: Dict[str, Any] = Field(default_factory=dict)
    last_debug: Dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def class_name(cls) -> str:
        return "GraphFilterPostprocessor"

    def _build_graph(
        self,
        nodes: List[NodeWithScore],
        query_str: str,
    ) -> tuple[nx.MultiGraph, Set[str]]:
        if self.graph_strategy in GRAPH_STRATEGIES:
            return GRAPH_STRATEGIES[self.graph_strategy](
                nodes=nodes,
                query_str=query_str,
                doc2kg=self.doc2kg,
                config=self.strategy_config,
            )

        ents: Set[str] = set()
        rels: Set[str] = set()
        g = nx.MultiGraph()

        for node in nodes:
            ent, _ = _split_node_id(node.node.id_)
            ents.add(ent)

        for node in nodes:
            ent, seq_str = _split_node_id(node.node.id_)
            if (ent not in self.doc2kg) or (seq_str not in self.doc2kg[ent]) or (len(self.doc2kg[ent][seq_str]) == 0):
                continue
            node_weight = float(node.score or 0.0)
            for h, r, t in self.doc2kg[ent][seq_str]:
                h, r, t = h.strip(), r.strip(), t.strip()
                ents.add(h)
                ents.add(t)
                rels.add(r)
                g.add_edge(h, t, rel=r, source=node.node.id_, weight=node_weight)

        mentioned_ents = {ent for ent in ents if ngram_overlap(ent, query_str) >= 0.90}
        mentioned_rels = {rel for rel in rels if ngram_overlap(rel, query_str) >= 0.90}

        for node in nodes:
            ent, seq_str = _split_node_id(node.node.id_)
            if (ent not in self.doc2kg) or (seq_str not in self.doc2kg[ent]):
                continue
            for h, r, t in self.doc2kg[ent][seq_str]:
                if (h in mentioned_ents) and (r in mentioned_rels) and (t not in mentioned_ents):
                    mentioned_ents.add(t)
                if (t in mentioned_ents) and (r in mentioned_rels) and (h not in mentioned_ents):
                    mentioned_ents.add(h)

        mentioned_ents_list = list(mentioned_ents)
        for i in range(len(mentioned_ents_list)):
            for j in range(i + 1, len(mentioned_ents_list)):
                u, v = mentioned_ents_list[i], mentioned_ents_list[j]
                if not g.has_edge(u, v):
                    g.add_edge(u, v, rel="cooccurrence", source="query", weight=0.0)

        return g, mentioned_ents

    def _group_and_prune(
        self,
        g: nx.MultiGraph,
        query_str: str,
    ) -> tuple[List[List[str]], int]:
        if self.group_strategy in GROUP_STRATEGIES:
            return GROUP_STRATEGIES[self.group_strategy](
                g=g,
                query_str=query_str,
                topk=self.topk,
                config=self.strategy_config,
            )

        wccs = list(nx.connected_components(g))
        sorted_wccs = sorted(wccs, key=len, reverse=True)
        cand_ids_lists: List[List[str]] = []

        for wcc in sorted_wccs:
            if len(wcc) > 1:
                subgraph = g.subgraph(wcc)
                mst = nx.maximum_spanning_tree(subgraph, weight="weight")
                cand_ctx_list = [
                    edge_data["source"]
                    for _, _, edge_data in mst.edges(data=True)
                    if edge_data["source"] != "query"
                ]
                if cand_ctx_list:
                    cand_ids_lists.append(list(dict.fromkeys(cand_ctx_list)))
            else:
                sorted_edges = sorted(g.subgraph(wcc).edges(data=True), key=lambda x: x[2]["weight"], reverse=True)
                for _, _, edge_data in sorted_edges:
                    if edge_data["source"] != "query":
                        cand_ids_lists.append([edge_data["source"]])
                        break

        return cand_ids_lists, len(wccs)

    def _build_cluster_texts(
        self,
        cand_ids_lists: List[List[str]],
        node_map: Dict[str, NodeWithScore],
    ) -> List[str]:
        max_repr = self.strategy_config.get("max_repr_docs")
        cand_strs: List[str] = []
        for cand_ids_list in cand_ids_lists:
            repr_ids = cand_ids_list
            if isinstance(max_repr, int) and max_repr > 0 and len(cand_ids_list) > max_repr:
                repr_ids = sorted(
                    cand_ids_list,
                    key=lambda cid: float(node_map[cid].score or 0.0) if cid in node_map else 0.0,
                    reverse=True,
                )[:max_repr]
            ctx_str = ""
            tpt_str = ""
            for cand_id in repr_ids:
                cand_ent, seq_str = _split_node_id(cand_id)
                ctx_str += self.chunks_index.get(cand_ent, {}).get(seq_str, "") + "\n"
                if self.use_tpt and (cand_ent in self.doc2kg) and (seq_str in self.doc2kg[cand_ent]):
                    triplets = self.doc2kg[cand_ent][seq_str][:3]
                    if triplets:
                        tpt_part = ", ".join(f"{h} {r} {t}" for h, r, t in triplets)
                        tpt_str = f"{tpt_str}; {tpt_part}" if tpt_str else tpt_part
            if self.use_tpt and tpt_str:
                ctx_str = f"{ctx_str.strip()}\nThông tin liên quan: {tpt_str}."
            cand_strs.append(ctx_str.strip())
        return cand_strs

    def _select_topk(
        self,
        cand_ids_lists: List[List[str]],
        scores: List[float],
        sorted_seqs: List[int],
        node_map: Dict[str, NodeWithScore],
        query_str: str,
    ) -> tuple[List[str], List[Dict[str, Any]]]:
        if self.select_strategy in SELECT_STRATEGIES:
            return SELECT_STRATEGIES[self.select_strategy](
                cand_ids_lists=cand_ids_lists,
                scores=scores,
                sorted_seqs=sorted_seqs,
                node_map=node_map,
                query_str=query_str,
                topk=self.topk,
                reranker=self.reranker,
                config=self.strategy_config,
            )

        # Baseline KG2RAG gốc: cộng dồn cả cụm, hễ cụm tiếp theo làm vượt topk thì break ngay
        wanted_ctxs: List[str] = []
        debug_clusters: List[Dict[str, Any]] = []
        for rank_idx, seq in enumerate(sorted_seqs, start=1):
            raw_ids = cand_ids_lists[seq]
            cluster_score = float(scores[seq])
            debug_clusters.append(
                {
                    "group": rank_idx,
                    "cluster_rerank_score": cluster_score,
                    "members": [
                        (cid, float(node_map[cid].score or 0.0) if cid in node_map else 0.0)
                        for cid in raw_ids
                    ],
                }
            )
            if len(set(wanted_ctxs) | set(raw_ids)) > self.topk:
                break
            for cid in raw_ids:
                if cid not in wanted_ctxs:
                    wanted_ctxs.append(cid)

        return wanted_ctxs, debug_clusters

    def _postprocess_nodes(
        self,
        nodes: List[NodeWithScore],
        query_bundle: Optional[QueryBundle] = None,
    ) -> List[NodeWithScore]:
        if not nodes:
            return []

        query_str = query_bundle.query_str if query_bundle else ""
        node_map = {n.node.id_: n for n in nodes}

        # Mốc đối chứng không cụm: chấm Cross-Encoder phẳng lên toàn bộ ứng viên
        if self.group_strategy == "flat_all" or self.select_strategy == "flat_rerank":
            scores = self.reranker.compute_score([(query_str, n.node.text) for n in nodes])
            ranked = sorted(zip(nodes, scores), key=lambda x: float(x[1]), reverse=True)
            wanted_nodes: List[NodeWithScore] = []
            for n, s in ranked[: min(self.topk, len(ranked))]:
                wanted_nodes.append(NodeWithScore(node=n.node, score=float(s)))
            self.last_debug = {
                "num_wccs": 0,
                "mentioned_ents": [],
                "clusters": [],
                "strategies": {
                    "graph": self.graph_strategy,
                    "group": self.group_strategy,
                    "select": self.select_strategy,
                },
            }
            return wanted_nodes

        g, mentioned_ents = self._build_graph(nodes, query_str)
        cand_ids_lists, num_wccs = self._group_and_prune(g, query_str)
        cand_strs = self._build_cluster_texts(cand_ids_lists, node_map)

        if not cand_strs:
            scores = self.reranker.compute_score([(query_str, node.node.text) for node in nodes])
            sorted_seqs = sorted(range(len(scores)), key=lambda x: scores[x], reverse=True)
            return [
                NodeWithScore(node=nodes[i].node, score=float(scores[i]))
                for i in sorted_seqs[: min(self.topk, len(sorted_seqs))]
            ]

        scores = self.reranker.compute_score([(query_str, cand_str) for cand_str in cand_strs])
        sorted_seqs = sorted(range(len(scores)), key=lambda x: scores[x], reverse=True)

        wanted_ctxs, debug_clusters = self._select_topk(
            cand_ids_lists=cand_ids_lists,
            scores=scores,
            sorted_seqs=sorted_seqs,
            node_map=node_map,
            query_str=query_str,
        )

        self.last_debug = {
            "num_wccs": num_wccs,
            "mentioned_ents": sorted(mentioned_ents),
            "clusters": debug_clusters,
            "strategies": {
                "graph": self.graph_strategy,
                "group": self.group_strategy,
                "select": self.select_strategy,
            },
        }

        if len(wanted_ctxs) < max(1, self.topk // 2):
            remaining_nodes = [n for n in nodes if n.node.id_ not in wanted_ctxs]
            if remaining_nodes:
                rem_scores = self.reranker.compute_score([(query_str, n.node.text) for n in remaining_nodes])
                rem_sorted = sorted(range(len(rem_scores)), key=lambda x: rem_scores[x], reverse=True)
                for seq in rem_sorted:
                    wanted_ctxs.append(remaining_nodes[seq].node.id_)
                    if len(wanted_ctxs) >= self.topk:
                        break

        # Nếu dùng margin_rerank (hoặc bật sort_by_selected_score), cập nhật điểm & giữ nguyên thứ tự xếp hạng
        if self.select_strategy == "margin_rerank" or self.strategy_config.get("sort_by_selected_score", False):
            score_by_id: Dict[str, float] = {}
            for c in debug_clusters:
                for cid, sc in c.get("members", []):
                    if cid not in score_by_id or float(sc) > score_by_id[cid]:
                        score_by_id[cid] = float(sc)
            return [
                NodeWithScore(
                    node=node_map[cid].node,
                    score=score_by_id.get(cid, float(node_map[cid].score or 0.0)),
                )
                for cid in wanted_ctxs
                if cid in node_map
            ]

        return [node_map[cid] for cid in wanted_ctxs if cid in node_map]
