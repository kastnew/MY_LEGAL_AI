"""Quản lý Vector Database (ChromaDB) dùng chung cho RAG_normal, RAG_HARD và GraphRAG."""

from pathlib import Path

import chromadb
from tqdm import tqdm

from src.config import settings
from src.core.schema import Chunk, RetrievedItem


class ChromaDBManager:
    """Đọc, nạp theo batch và truy vấn ChromaDB collection."""

    def __init__(
        self,
        persist_dir: Path = settings.chroma_article_dir,
        collection_name: str = settings.collection_name,
    ):
        self.persist_dir = Path(persist_dir)
        self.collection_name = collection_name
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.persist_dir))
        self._collection = None

    @property
    def collection(self):
        if self._collection is None:
            self._collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def count(self) -> int:
        return self.collection.count()

    def rebuild(
        self,
        chunks: list[Chunk],
        embeddings,
        batch_size: int = 200,
    ) -> int:
        """Xóa collection cũ (nếu có), tạo mới và nạp toàn bộ chunks theo batch."""
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass

        self._collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

        total = len(chunks)
        for i in tqdm(range(0, total, batch_size), desc="Nạp vào ChromaDB"):
            end = min(i + batch_size, total)
            batch_chunks = chunks[i:end]
            self._collection.add(
                ids=[c.id for c in batch_chunks],
                documents=[c.text for c in batch_chunks],
                embeddings=embeddings[i:end].tolist(),
                metadatas=[c.metadata for c in batch_chunks],
            )
        return self._collection.count()

    def query(
        self,
        query_embedding: list[float],
        top_k: int = 10,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        kwargs = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"],
        }
        if filters:
            if len(filters) > 1 and not any(k.startswith("$") for k in filters):
                kwargs["where"] = {"$and": [{k: v} for k, v in filters.items()]}
            else:
                kwargs["where"] = filters

        results = self.collection.query(**kwargs)
        items: list[RetrievedItem] = []
        if not results.get("ids") or not results["ids"][0]:
            return items

        for doc_id, doc, meta, dist in zip(
            results["ids"][0],
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            similarity = 1.0 - float(dist)
            items.append(
                RetrievedItem(
                    id=doc_id,
                    text=doc,
                    metadata=meta,
                    score=similarity,
                    scores_detail={"dense_distance": float(dist), "dense_sim": similarity},
                )
            )
        return items
