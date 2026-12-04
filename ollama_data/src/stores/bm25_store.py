"""Quản lý chỉ mục BM25 tiếng Việt (build, lưu ổ cứng, nạp lại và tìm kiếm)."""

import pickle
from pathlib import Path

from rank_bm25 import BM25Okapi
from tqdm import tqdm

from src.config import settings
from src.core.schema import Chunk, RetrievedItem
from src.ingestion.preprocessor import tokenize_vietnamese


class BM25Store:
    """Lưu trữ và tìm kiếm từ khóa BM25Okapi trên tập chunks."""

    def __init__(self, index_file: Path = settings.bm25_index_file):
        self.index_file = Path(index_file)
        self.bm25: BM25Okapi | None = None
        self.chunks: list[Chunk] = []

    def build(self, chunks: list[Chunk], show_progress: bool = True) -> None:
        self.chunks = chunks
        iterator = tqdm(chunks, desc="Tokenize BM25") if show_progress else chunks
        tokenized_corpus = [tokenize_vietnamese(c.text) for c in iterator]
        self.bm25 = BM25Okapi(tokenized_corpus)

    def save(self, index_file: Path | None = None) -> Path:
        target = Path(index_file or self.index_file)
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "wb") as f:
            pickle.dump({"bm25": self.bm25, "chunks": self.chunks}, f)
        return target

    def load(self, index_file: Path | None = None) -> "BM25Store":
        target = Path(index_file or self.index_file)
        if not target.exists():
            raise FileNotFoundError(f"Không tìm thấy BM25 index: {target}")
        with open(target, "rb") as f:
            payload = pickle.load(f)
        self.bm25 = payload["bm25"]
        self.chunks = payload["chunks"]
        return self

    def search(
        self,
        query: str,
        top_k: int = 20,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        if self.bm25 is None:
            self.load()

        tokenized_query = tokenize_vietnamese(query)
        if not tokenized_query:
            return []

        scores = self.bm25.get_scores(tokenized_query)
        sorted_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)

        results: list[RetrievedItem] = []
        for idx in sorted_indices:
            if scores[idx] <= 0:
                break
            chunk = self.chunks[idx]
            if filters and not all(chunk.metadata.get(k) == v for k, v in filters.items()):
                continue
            results.append(
                RetrievedItem(
                    id=chunk.id,
                    text=chunk.text,
                    metadata=chunk.metadata,
                    score=float(scores[idx]),
                    scores_detail={"bm25": float(scores[idx])},
                )
            )
            if len(results) >= top_k:
                break
        return results
