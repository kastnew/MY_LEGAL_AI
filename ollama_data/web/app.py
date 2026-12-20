"""FastAPI Web Server & API cho Hệ thống Tư vấn Pháp lý Việt Nam (My Legal AI).

Chạy từ thư mục ollama_data:
    python web/app.py
hoặc:
    uvicorn web.app:app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import json
import sys
import threading
import traceback
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import settings
from src.core.schema import RetrievedItem

STATIC_DIR = Path(__file__).resolve().parent / "static"

METHODS_META: list[dict[str, str]] = [
    {
        "id": "graph",
        "name": "Legal GraphRAG",
        "short_name": "GraphRAG",
        "badge": "Khuyên dùng",
        "description": "Hybrid Seed + Weighted PPR trên Đồ thị Pháp lý + Rerank cấp Khoản.",
    },
    {
        "id": "kg2rag",
        "name": "KG2RAG",
        "short_name": "KG2RAG",
        "badge": "KG Triplets",
        "description": "Mở rộng Knowledge Graph bộ ba (h, r, t) + Minimum Spanning Tree + Rerank.",
    },
    {
        "id": "hard",
        "name": "Hybrid RAG (RAG_HARD)",
        "short_name": "Hybrid RAG",
        "badge": "BM25 + Dense",
        "description": "Chunk theo Điều luật, kết hợp BM25 + Dense bge-m3 + RRF + Cross-Encoder.",
    },
    {
        "id": "normal",
        "name": "Naive Vector RAG",
        "short_name": "Naive RAG",
        "badge": "Baseline",
        "description": "Tìm kiếm ngữ nghĩa thuần túy trên các đoạn cắt 500 ký tự.",
    },
]


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Câu hỏi hoặc tình huống pháp lý")
    mode: Literal["normal", "hard", "graph", "kg2rag"] = "graph"
    top_k: int = Field(default=5, ge=1, le=15)
    active_only: bool = True


class AppState:
    """Quản lý cache bài viết pháp luật, đồ thị và các pipeline theo chế độ."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._pipelines: dict[str, Any] = {}
        self._articles_list: list[dict[str, Any]] = []
        self._articles_by_id: dict[str, dict[str, Any]] = {}
        self._articles_by_law_num: dict[tuple[str, str], dict[str, Any]] = {}
        self._graph_store: Any = None
        self._data_loaded = False

    def ensure_data_loaded(self) -> None:
        if self._data_loaded:
            return
        with self._lock:
            if self._data_loaded:
                return
            if settings.merged_file.exists():
                with open(settings.merged_file, "r", encoding="utf-8") as f:
                    self._articles_list = json.load(f)
                for art in self._articles_list:
                    art_id = art.get("id", "")
                    if art_id:
                        self._articles_by_id[art_id] = art
                    law_id = str(art.get("law_id", ""))
                    art_num = str(art.get("article_number", ""))
                    if law_id and art_num:
                        self._articles_by_law_num[(law_id, art_num)] = art

            if settings.graph_file.exists():
                try:
                    from src.stores.graph_store import NetworkXGraphStore

                    self._graph_store = NetworkXGraphStore().load(settings.graph_file)
                except Exception:
                    self._graph_store = None
            self._data_loaded = True

    def get_pipeline(self, mode: str) -> Any:
        if mode in self._pipelines:
            return self._pipelines[mode]
        with self._lock:
            if mode in self._pipelines:
                return self._pipelines[mode]
            from src.pipeline import LegalRAGPipeline

            if mode == "normal":
                from src.retrievers.dense import DenseRetriever
                from src.stores.vector_store import ChromaDBManager

                retriever = DenseRetriever(vector_store=ChromaDBManager(settings.chroma_normal_dir))
            elif mode == "hard":
                from src.retrievers.hybrid import HybridRetriever

                retriever = HybridRetriever()
            elif mode == "graph":
                from src.retrievers.graph import GraphRetriever

                retriever = GraphRetriever()
            elif mode == "kg2rag":
                from src.retrievers.kg2rag_retriever import KG2RAGRetriever

                retriever = KG2RAGRetriever()
            else:
                raise ValueError(f"Mode không hợp lệ: {mode}")

            pipeline = LegalRAGPipeline(retriever=retriever)
            self._pipelines[mode] = pipeline
            return pipeline

    def resolve_article(self, item: RetrievedItem) -> dict[str, Any] | None:
        self.ensure_data_loaded()
        meta = item.metadata or {}

        candidates = [
            meta.get("article_id"),
            item.id,
            item.id.split("##", 1)[0] if "##" in item.id else None,
            item.id.split("_chunk_", 1)[0] if "_chunk_" in item.id else None,
        ]
        for cid in candidates:
            if cid and cid in self._articles_by_id:
                return self._articles_by_id[cid]

        law_id = str(meta.get("law_id", ""))
        art_num = str(meta.get("article_number", ""))
        if law_id and art_num:
            return self._articles_by_law_num.get((law_id, art_num))
        return None

    def get_article_by_id(self, article_id: str) -> dict[str, Any] | None:
        self.ensure_data_loaded()
        return self._articles_by_id.get(article_id)

    def get_related_articles_summary(self, art: dict[str, Any]) -> list[dict[str, Any]]:
        """Lấy danh sách tóm tắt các điều luật liên quan (từ metadata + cạnh REFERENCES của đồ thị)."""
        self.ensure_data_loaded()
        art_id = art.get("id", "")
        related_ids: list[str] = []
        seen: set[str] = {art_id}

        # 1. Từ đồ thị NetworkX (cạnh REFERENCES đi ra)
        if self._graph_store is not None and art_id:
            for ref_node in self._graph_store.get_referenced_articles(art_id, max_hops=1):
                rid = ref_node.get("article_id", "")
                if rid and rid not in seen:
                    seen.add(rid)
                    related_ids.append(rid)

        # 2. Từ trường related_articles trong JSON
        for ref in art.get("related_articles") or []:
            rid = str(ref)
            if rid in self._articles_by_id and rid not in seen:
                seen.add(rid)
                related_ids.append(rid)

        summaries: list[dict[str, Any]] = []
        for rid in related_ids:
            target = self._articles_by_id.get(rid)
            if not target:
                continue
            summaries.append(
                {
                    "id": target.get("id"),
                    "law_id": target.get("law_id", ""),
                    "law_name": target.get("law_name", ""),
                    "article_number": target.get("article_number", ""),
                    "article_title": target.get("article_title", ""),
                    "status": target.get("status", "active"),
                }
            )
        return summaries

    def format_full_article(self, art: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": art.get("id"),
            "law_id": art.get("law_id", ""),
            "law_name": art.get("law_name", ""),
            "law_type": art.get("law_type", ""),
            "article_number": art.get("article_number", ""),
            "article_title": art.get("article_title", ""),
            "part": art.get("part") or "",
            "part_title": art.get("part_title") or "",
            "chapter": art.get("chapter") or "",
            "chapter_title": art.get("chapter_title") or "",
            "section": art.get("section") or "",
            "section_title": art.get("section_title") or "",
            "content": art.get("content", ""),
            "clauses": art.get("clauses") or [],
            "effective_date": art.get("effective_date") or "",
            "expiry_date": art.get("expiry_date") or "",
            "status": art.get("status", "active"),
            "tags": art.get("tags") or [],
            "keywords": art.get("keywords") or [],
            "source_url": art.get("source_url") or "",
            "related_articles_info": self.get_related_articles_summary(art),
        }

    def serialize_source(self, item: RetrievedItem) -> dict[str, Any]:
        art = self.resolve_article(item)
        meta = item.metadata or {}

        if art is not None:
            full_art = self.format_full_article(art)
        else:
            full_art = {
                "id": meta.get("article_id") or item.id,
                "law_id": meta.get("law_id", ""),
                "law_name": meta.get("law_name", ""),
                "law_type": "",
                "article_number": meta.get("article_number", ""),
                "article_title": meta.get("article_title", ""),
                "part": "",
                "part_title": "",
                "chapter": meta.get("chapter", ""),
                "chapter_title": meta.get("chapter_title", ""),
                "section": "",
                "section_title": "",
                "content": item.text,
                "clauses": [],
                "effective_date": meta.get("effective_date", ""),
                "expiry_date": "",
                "status": meta.get("status", "active"),
                "tags": [],
                "keywords": [],
                "source_url": "",
                "related_articles_info": [],
            }

        return {
            "source_id": item.id,
            "role": item.role,
            "related_to": list(dict.fromkeys(item.related_to or [])),
            "score": round(float(item.score), 4),
            "scores_detail": {k: round(float(v), 4) for k, v in (item.scores_detail or {}).items()},
            "retrieved_snippet": item.text,
            "clause_number": meta.get("clause_number", ""),
            "actor_focus": meta.get("actor_focus", ""),
            "article": full_art,
        }


state = AppState()

app = FastAPI(title="My Legal AI - Hệ thống Tư vấn Pháp lý Việt Nam")
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Không tìm thấy giao diện index.html")
    return FileResponse(index_file)


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    return Response(status_code=204)


@app.get("/api/health")
def health() -> dict[str, Any]:
    state.ensure_data_loaded()
    return {
        "status": "ok",
        "articles_count": len(state._articles_list),
        "loaded_modes": list(state._pipelines.keys()),
        "model_name": settings.model_name,
        "ollama_host": settings.ollama_host,
    }


@app.get("/api/methods")
def list_methods() -> dict[str, Any]:
    return {"methods": METHODS_META}


@app.post("/api/query")
def run_query(req: QueryRequest) -> dict[str, Any]:
    query_text = req.query.strip()
    if not query_text:
        raise HTTPException(status_code=400, detail="Vui lòng nhập câu hỏi pháp lý.")

    try:
        pipeline = state.get_pipeline(req.mode)
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Lỗi khởi tạo phương pháp '{req.mode}': {exc}") from exc

    filters = {"status": "active"} if req.active_only else None

    try:
        result = pipeline.run(query=query_text, top_k=req.top_k, filters=filters, verbose=False)
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Lỗi khi xử lý truy vấn: {exc}") from exc

    return {
        "query": result.query,
        "mode": req.mode,
        "retriever_name": result.mode,
        "answer": result.answer,
        "metadata": result.metadata,
        "sources": [state.serialize_source(item) for item in result.sources],
    }


@app.get("/api/articles")
def search_articles(
    q: str = Query(default="", description="Từ khóa tìm kiếm theo số điều, tiêu đề hoặc nội dung"),
    law_id: str = Query(default="", description="Lọc theo mã văn bản"),
    limit: int = Query(default=30, ge=1, le=100),
) -> dict[str, Any]:
    state.ensure_data_loaded()
    q_low = q.strip().lower()
    law_filter = law_id.strip().lower()

    results: list[dict[str, Any]] = []
    laws_map: dict[str, str] = {}

    for art in state._articles_list:
        lid = str(art.get("law_id", ""))
        lname = str(art.get("law_name", ""))
        if lid and lid not in laws_map:
            laws_map[lid] = lname

        if law_filter and lid.lower() != law_filter:
            continue

        if q_low:
            haystack = " ".join(
                [
                    f"điều {art.get('article_number', '')}",
                    str(art.get("article_title", "")),
                    lname,
                    str(art.get("content", "")),
                ]
            ).lower()
            if q_low not in haystack:
                continue

        results.append(
            {
                "id": art.get("id"),
                "law_id": lid,
                "law_name": lname,
                "article_number": art.get("article_number", ""),
                "article_title": art.get("article_title", ""),
                "chapter": art.get("chapter") or "",
                "chapter_title": art.get("chapter_title") or "",
                "status": art.get("status", "active"),
                "preview": (art.get("content") or "")[:220],
            }
        )
        if len(results) >= limit:
            break

    return {
        "total_returned": len(results),
        "laws": [{"law_id": k, "law_name": v} for k, v in sorted(laws_map.items())],
        "articles": results,
    }


@app.get("/api/articles/{article_id}")
def get_article(article_id: str) -> dict[str, Any]:
    art = state.get_article_by_id(article_id)
    if art is None:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy điều luật: {article_id}")
    return state.format_full_article(art)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("web.app:app", host="127.0.0.1", port=8000, reload=False)
