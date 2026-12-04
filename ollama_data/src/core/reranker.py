"""Wrapper singleton cho Cross-Encoder Reranker (mặc định BAAI/bge-reranker-v2-m3), tự động dùng GPU FP16 nếu có."""

import torch
from sentence_transformers import CrossEncoder

from src.config import settings
from src.core.schema import RetrievedItem


def _default_device() -> str:
    return "cuda" if torch.cuda.is_available() else "cpu"


class RerankerModel:
    """Chấm điểm lại danh sách ứng viên theo cặp (query, text)."""

    def __init__(
        self,
        model_name: str = settings.reranker_model,
        max_length: int = 512,
        device: str | None = None,
    ):
        self.model_name = model_name
        self.max_length = max_length
        self.device = device or _default_device()
        self._model: CrossEncoder | None = None

    @property
    def model(self) -> CrossEncoder:
        if self._model is None:
            model_kwargs = {"torch_dtype": torch.float16} if self.device.startswith("cuda") else None
            self._model = CrossEncoder(
                self.model_name,
                max_length=self.max_length,
                device=self.device,
                model_kwargs=model_kwargs,
            )
        return self._model

    def rerank(
        self,
        query: str,
        candidates: list[RetrievedItem],
        top_k: int = 5,
    ) -> list[RetrievedItem]:
        if not candidates:
            return []

        pairs = [[query, item.text] for item in candidates]
        scores = self.model.predict(pairs)

        for item, score in zip(candidates, scores):
            s = float(score)
            item.scores_detail["rerank"] = s
            item.score = s

        ranked = sorted(candidates, key=lambda x: x.score, reverse=True)
        return ranked[:top_k]

    def compute_score(
        self,
        pairs: list[tuple[str, str]] | list[list[str]],
    ) -> list[float]:
        """Chấm điểm danh sách cặp (query, text) — tương thích giao diện FlagReranker cho KG2RAG."""
        if not pairs:
            return []
        scores = self.model.predict([[q, t] for q, t in pairs])
        return [float(s) for s in scores]


_RERANKER_CACHE: dict[str, RerankerModel] = {}


def get_reranker_model(model_name: str = settings.reranker_model) -> RerankerModel:
    if model_name not in _RERANKER_CACHE:
        _RERANKER_CACHE[model_name] = RerankerModel(model_name=model_name)
    return _RERANKER_CACHE[model_name]
