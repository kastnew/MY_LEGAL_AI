"""Lưu kết quả hỏi đáp pháp lý ra file .txt hoặc .json trong outputs/."""

from datetime import datetime
from pathlib import Path

from src.config import settings
from src.core.schema import AnswerResult


def save_result(
    result: AnswerResult,
    filename: str | None = None,
    output_dir: Path = settings.output_dir,
) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not filename:
        filename = f"{result.mode}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    elif not filename.endswith(".txt"):
        filename += ".txt"

    filepath = output_dir / filename
    if filepath.exists():
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = output_dir / f"{filepath.stem}_{ts}.txt"

    lines = [
        "=" * 60,
        f"QUERY (mode: {result.mode})",
        "=" * 60,
        result.query,
        "",
        "=" * 60,
        "CÂU TRẢ LỜI",
        "=" * 60,
        result.answer,
        "",
        "=" * 60,
        "NGUỒN THAM KHẢO",
        "=" * 60,
    ]
    for idx, src in enumerate(result.sources, 1):
        meta = src.metadata
        lines.append(
            f"{idx}. Điều {meta.get('article_number')} - {meta.get('article_title')} "
            f"[{src.role}]"
        )
        lines.append(f"   Văn bản: {meta.get('law_name')} ({meta.get('law_id')})")
        lines.append(f"   Score:   {src.score:.4f} | Detail: {src.scores_detail}\n")

    lines.extend([
        "=" * 60,
        "METADATA",
        "=" * 60,
        f"Mode:          {result.mode}",
        f"Model:         {result.metadata.get('model', settings.model_name)}",
        f"Retrieval ms:  {result.metadata.get('retrieval_ms', 'N/A')}",
        f"Generation ms: {result.metadata.get('generation_ms', 'N/A')}",
        f"Thời gian:     {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    ])

    filepath.write_text("\n".join(lines), encoding="utf-8")
    return filepath
