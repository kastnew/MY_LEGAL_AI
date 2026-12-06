"""Định dạng danh sách kết quả truy xuất thành ngữ cảnh cho LLM (Flat hoặc Subgraph)."""

from src.core.schema import RetrievedItem


class ContextFormatter:
    """Hỗ trợ format ngữ cảnh phẳng (Normal/Hard) và phân cấp đồ thị (GraphRAG)."""

    @staticmethod
    def format(retrieved: list[RetrievedItem], style: str = "auto") -> str:
        if not retrieved:
            return ""

        has_graph_roles = any(
            item.role != "primary" or item.related_to for item in retrieved
        )
        use_graph_style = style == "subgraph" or (style == "auto" and has_graph_roles)

        parts: list[str] = []
        for idx, item in enumerate(retrieved, 1):
            meta = item.metadata
            clause_suffix = f" (Khoản {meta['clause_number']})" if meta.get("clause_number") else ""
            citation = f"Điều {meta.get('article_number', '?')}{clause_suffix} {meta.get('law_name', '')} ({meta.get('law_id', '')})"

            if not use_graph_style:
                parts.append(
                    f"--- Điều luật {idx} ---\n"
                    f"Căn cứ: {citation}\n"
                    f"Trích dẫn:\n{item.text}\n"
                )
            else:
                chapter_info = meta.get("chapter", "")
                chapter_title = meta.get("chapter_title", "")
                chap_str = f"{chapter_info} - {chapter_title}".strip(" -")
                if item.role == "primary":
                    role_label = "ĐIỀU LUẬT CHÍNH"
                elif item.related_to:
                    role_label = f"ĐIỀU LUẬT ĐƯỢC DẪN CHIẾU (từ {', '.join(item.related_to)})"
                else:
                    role_label = "ĐIỀU LUẬT MỞ RỘNG QUA ĐỒ THỊ (PPR)"
                header = f"--- Điều luật {idx} [{role_label}] ---\nCăn cứ: {citation}"
                if chap_str:
                    header += f"\nPhân cấp: {chap_str}"
                if item.role == "primary" and item.related_to:
                    header += f"\nDẫn chiếu tới: {', '.join(dict.fromkeys(item.related_to))}"
                parts.append(f"{header}\nTrích dẫn:\n{item.text}\n")

        return "\n".join(parts)
