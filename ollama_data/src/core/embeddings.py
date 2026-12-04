"""Wrapper singleton cho model Embedding (mặc định BAAI/bge-m3), tự động dùng GPU FP16 nếu có."""

import torch
from sentence_transformers import SentenceTransformer

from src.config import settings


def _default_device() -> str:
    return "cuda" if torch.cuda.is_available() else "cpu"


class EmbeddingModel:
    """Quản lý SentenceTransformer và đảm bảo chỉ load 1 lần trên RAM/VRAM."""

    def __init__(
        self,
        model_name: str = settings.embedding_model,
        device: str | None = None,
    ):
        self.model_name = model_name
        self.device = device or _default_device()
        self._model: SentenceTransformer | None = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            model_kwargs = {"torch_dtype": torch.float16} if self.device.startswith("cuda") else None
            self._model = SentenceTransformer(
                self.model_name,
                device=self.device,
                model_kwargs=model_kwargs,
            )
        return self._model

    def encode(
        self,
        texts: list[str],
        batch_size: int = 16,
        show_progress_bar: bool = False,
        normalize_embeddings: bool = True,
    ):
        return self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress_bar,
            normalize_embeddings=normalize_embeddings,
        )

    def encode_query(self, query: str) -> list[float]:
        emb = self.encode([query], show_progress_bar=False, normalize_embeddings=True)
        return emb[0].tolist()


_EMBEDDING_CACHE: dict[str, EmbeddingModel] = {}


def get_embedding_model(model_name: str = settings.embedding_model) -> EmbeddingModel:
    if model_name not in _EMBEDDING_CACHE:
        _EMBEDDING_CACHE[model_name] = EmbeddingModel(model_name=model_name)
    return _EMBEDDING_CACHE[model_name]
