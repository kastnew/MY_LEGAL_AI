"""Tầng truy xuất (Retrievers) theo mô hình Plug & Play."""

from importlib import import_module

_LAZY_IMPORTS = {
    "BaseRetriever": ("src.retrievers.base", "BaseRetriever"),
    "DenseRetriever": ("src.retrievers.dense", "DenseRetriever"),
    "GraphRetriever": ("src.retrievers.graph", "GraphRetriever"),
    "HybridRetriever": ("src.retrievers.hybrid", "HybridRetriever"),
    "reciprocal_rank_fusion": ("src.retrievers.hybrid", "reciprocal_rank_fusion"),
    "BM25Retriever": ("src.retrievers.sparse", "BM25Retriever"),
}

__all__ = [
    "BaseRetriever",
    "DenseRetriever",
    "BM25Retriever",
    "HybridRetriever",
    "GraphRetriever",
    "reciprocal_rank_fusion",
]


def __getattr__(name: str):
    if name in _LAZY_IMPORTS:
        module_name, attr_name = _LAZY_IMPORTS[name]
        return getattr(import_module(module_name), attr_name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
