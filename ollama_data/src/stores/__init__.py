"""Tầng lưu trữ chỉ mục: Vector (ChromaDB), Sparse (BM25) và Graph (NetworkX / BaseGraphStore)."""

from importlib import import_module

_LAZY_IMPORTS = {
    "BM25Store": ("src.stores.bm25_store", "BM25Store"),
    "BaseGraphStore": ("src.stores.graph_store", "BaseGraphStore"),
    "NetworkXGraphStore": ("src.stores.graph_store", "NetworkXGraphStore"),
    "ChromaDBManager": ("src.stores.vector_store", "ChromaDBManager"),
}

__all__ = [
    "ChromaDBManager",
    "BM25Store",
    "BaseGraphStore",
    "NetworkXGraphStore",
]


def __getattr__(name: str):
    if name in _LAZY_IMPORTS:
        module_name, attr_name = _LAZY_IMPORTS[name]
        return getattr(import_module(module_name), attr_name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
