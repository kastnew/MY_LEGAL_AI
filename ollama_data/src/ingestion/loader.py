"""Đọc và gộp dữ liệu điều luật từ các thư mục raw JSON (thay thế sol.py)."""

import json
import re
from pathlib import Path

from src.config import settings


def _article_sort_key(article: dict) -> tuple:
    law_name = article.get("law_name", "")
    num_str = str(article.get("article_number", ""))
    match = re.search(r"\d+", num_str)
    num_val = int(match.group()) if match else 0
    return (law_name, num_val, num_str)


def _load_json_items(file_path: Path) -> list[dict]:
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)]
    return []


def merge_raw_articles(
    raw_dir: Path = settings.raw_data_dir,
    output_file: Path = settings.merged_file,
) -> list[dict]:
    """Gộp tất cả điều luật từ các thư mục con trong `data/raw/`, khử trùng lặp theo `id`."""
    if not raw_dir.exists():
        raise FileNotFoundError(f"Không tìm thấy thư mục raw: {raw_dir}")

    json_files = sorted(raw_dir.rglob("*.json"))
    if not json_files:
        raise FileNotFoundError(f"Không có file .json nào trong {raw_dir}")

    unique: dict[str, dict] = {}
    for file_path in json_files:
        for item in _load_json_items(file_path):
            key = (
                item.get("id")
                or f"{item.get('law_id', '')}_{item.get('article_number', '')}"
                or item.get("checksum")
            )
            if key and key not in unique:
                unique[key] = item

    merged = sorted(unique.values(), key=_article_sort_key)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)

    return merged


def load_articles(merged_file: Path = settings.merged_file) -> list[dict]:
    """Đọc danh sách điều luật đã gộp từ `articles_merged.json`."""
    if not merged_file.exists():
        raise FileNotFoundError(f"Không tìm thấy file đã gộp: {merged_file}")

    with open(merged_file, "r", encoding="utf-8") as f:
        return json.load(f)
