"""Module đánh giá Retrieval (không gọi Ollama) cho các phương án RAG."""

from src.evaluation.metrics import (
    aggregate_metrics,
    compute_case_metrics,
    extract_unique_article_ids,
)
from src.evaluation.runner import (
    DEFAULT_DATASET_PATH,
    DEFAULT_OUTPUT_DIR,
    export_comparison_reports,
    load_cases,
    print_eval_summary,
    run_retrieval_eval,
)

__all__ = [
    "DEFAULT_DATASET_PATH",
    "DEFAULT_OUTPUT_DIR",
    "aggregate_metrics",
    "compute_case_metrics",
    "export_comparison_reports",
    "extract_unique_article_ids",
    "load_cases",
    "print_eval_summary",
    "run_retrieval_eval",
]
