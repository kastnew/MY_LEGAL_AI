"""Tiền xử lý văn bản pháp lý tiếng Việt, tách từ BM25 và trích xuất tham chiếu điều luật."""

import re
from underthesea import word_tokenize


_REF_PATTERN = re.compile(r"[Đđ]iều\s+(\d+[a-zA-Z]?)\b")
_LAW_MENTION_PATTERN = re.compile(r"(Bộ luật\s+[^\n.;,]{2,40}|Luật\s+[^\n.;,]{2,40})", re.IGNORECASE)

_KNOWN_LAW_IDS = {
    "bộ luật dân sự": "91/2015/QH13",
    "bộ luật lao động": "45/2019/QH14",
}


def article_to_text(article: dict) -> str:
    """Chuyển 1 điều luật JSON thành text hoàn chỉnh kèm ngữ cảnh tên luật & tiêu đề."""
    parts = []
    law_name = article.get("law_name", "")
    article_number = article.get("article_number", "")
    article_title = article.get("article_title", "")
    content = article.get("content", "")

    if law_name:
        parts.append(f"Văn bản: {law_name}")
    if article_number:
        parts.append(f"Điều {article_number}: {article_title}")
    if content:
        parts.append(content)

    return "\n".join(parts).strip()


def tokenize_vietnamese(text: str) -> list[str]:
    """Tách từ tiếng Việt cho BM25, giữ nguyên cụm từ ghép nối bằng '_' (vd: sa_thải)."""
    text = text.lower().strip()
    if not text:
        return []
    segmented = word_tokenize(text, format="text")
    return [tok for tok in segmented.split() if tok.strip()]


def extract_article_references(content: str, own_article_number: str = "") -> list[str]:
    """Trích xuất danh sách số Điều luật được viện dẫn trong nội dung điều luật."""
    if not content:
        return []
    found = _REF_PATTERN.findall(content)
    seen: list[str] = []
    for num in found:
        if num != str(own_article_number) and num not in seen:
            seen.append(num)
    return seen


def extract_article_references_with_law(
    content: str,
    own_law_id: str,
    own_article_number: str = "",
) -> list[tuple[str, str]]:
    """Trích xuất các cặp `(target_law_id, article_number)` được viện dẫn, phân biệt dẫn chiếu liên bộ luật."""
    if not content:
        return []

    seen: list[tuple[str, str]] = []
    matches = list(_REF_PATTERN.finditer(content))
    for idx, match in enumerate(matches):
        num = match.group(1)
        next_start = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
        trailing = content[match.end() : min(next_start, match.end() + 80)]
        trailing = re.split(r"[.;\n]", trailing, maxsplit=1)[0]

        target_law_id: str | None = own_law_id
        law_match = _LAW_MENTION_PATTERN.search(trailing)
        if law_match:
            mention = law_match.group(1).lower()
            if "bộ luật này" in mention:
                target_law_id = own_law_id
            else:
                matched_known = next(
                    (lid for prefix, lid in _KNOWN_LAW_IDS.items() if prefix in mention),
                    None,
                )
                target_law_id = matched_known

        if not target_law_id:
            continue
        if target_law_id == own_law_id and num == str(own_article_number):
            continue

        pair = (target_law_id, num)
        if pair not in seen:
            seen.append(pair)
    return seen


def detect_actor_focus(article: dict) -> str:
    """Xác định nhanh chủ thể chính của điều luật để giảm nhầm lẫn NLĐ vs NSDLĐ."""
    title = (article.get("article_title") or "").lower()
    if "người sử dụng lao động" in title:
        return "người sử dụng lao động"
    if "người lao động" in title:
        return "người lao động"
    return "chung"
