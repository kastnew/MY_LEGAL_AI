"""Quản lý cấu hình đường dẫn và siêu tham số cho toàn bộ hệ thống."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _resolve_path(env_val: str | None, default: Path) -> Path:
    if not env_val:
        return default
    p = Path(env_val)
    return p if p.is_absolute() else (BASE_DIR / p).resolve()


@dataclass(frozen=True)
class Settings:
    base_dir: Path = BASE_DIR
    data_dir: Path = BASE_DIR / "data"
    raw_data_dir: Path = BASE_DIR / "data" / "raw"
    processed_dir: Path = BASE_DIR / "data" / "processed"
    merged_file: Path = BASE_DIR / "data" / "processed" / "articles_merged.json"

    vector_db_dir: Path = BASE_DIR / "data" / "vector_db"
    chroma_normal_dir: Path = BASE_DIR / "data" / "vector_db" / "chroma"
    chroma_article_dir: Path = BASE_DIR / "data" / "vector_db" / "chroma_1"
    collection_name: str = "laws"

    bm25_dir: Path = BASE_DIR / "data" / "bm25"
    bm25_index_file: Path = BASE_DIR / "data" / "bm25" / "bm25_index.pkl"

    graph_dir: Path = BASE_DIR / "data" / "graph"
    graph_file: Path = BASE_DIR / "data" / "graph" / "legal_kg.pkl"

    output_dir: Path = _resolve_path(os.getenv("OUTPUT_DIR"), BASE_DIR / "outputs")

    ollama_host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    model_name: str = os.getenv("MODEL_NAME", "llama3.1:8b")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
    reranker_model: str = os.getenv("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3")

    chunk_size: int = 500
    chunk_overlap: int = 50
    rrf_k: int = 60
    llm_temperature: float = 0.2
    llm_num_ctx: int = 8192

    kg2_graph_strategy: str = os.getenv("KG2_GRAPH_STRATEGY", "default")
    kg2_group_strategy: str = os.getenv("KG2_GROUP_STRATEGY", "flat_all")
    kg2_select_strategy: str = os.getenv("KG2_SELECT_STRATEGY", "flat_rerank")


settings = Settings()
