"""Script tạm thời: trích xuất bù các điều luật đang thiếu hoặc rỗng [] vào legal_kg_triplets.json (JSON mode + retry)."""

import argparse
import json
import os
import re
from pathlib import Path

from llama_index.llms.ollama import Ollama
from tqdm import tqdm


DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parents[4] / "data" / "processed" / "articles_merged.json"
)
DEFAULT_KG_PATH = (
    Path(__file__).resolve().parents[4] / "data" / "graph" / "legal_kg_triplets.json"
)

NOISE_TOKENS = (
    "không có",
    "không rõ",
    "không xác định",
    "null",
    "none",
    "n/a",
    "unknown",
)


def _clean_triplets(raw_triplets: list[list[str]], ctx: str) -> list[list[str]]:
    triplets: set[tuple[str, str, str]] = set()
    ctx_lower = ctx.lower()

    for item in raw_triplets:
        if not isinstance(item, (list, tuple)) or len(item) != 3:
            continue
        h, r, t = (str(tok).strip().strip("<>\"'") for tok in item)
        if not h or not r or not t or h == t:
            continue
        h_low, r_low, t_low = h.lower(), r.lower(), t.lower()
        if any(tok in h_low or tok in t_low or tok in r_low for tok in NOISE_TOKENS):
            continue
        # Cho phép giữ bộ ba ngay cả khi LLM diễn đạt lại từ ngữ so với nguyên văn
        # if (h_low not in ctx_lower) and (r_low not in ctx_lower) and (t_low not in ctx_lower):
        #     continue
        triplets.add((h, r, t))

    return [[h, r, t] for (h, r, t) in sorted(triplets)]


def parse_triplets(resp: str, ctx: str) -> list[list[str]]:
    """Parse linh hoạt: ưu tiên JSON array [[h, r, t], ...], fallback sang <h##r##t>, | hoặc (h, r, t)."""
    raw: list[list[str]] = []

    # 1. Thử parse JSON array
    json_match = re.search(r"\[\s*\[.*\]\s*\]", resp, flags=re.DOTALL)
    if json_match:
        try:
            parsed = json.loads(json_match.group(0))
            if isinstance(parsed, list):
                raw.extend(parsed)
        except Exception:
            pass

    # 2. Fallback: <h##r##t> hoặc dòng có ##
    if not raw:
        matches = re.findall(r"<([^<>]+)>", resp)
        if not matches:
            matches = [seg.strip() for seg in re.split(r"\$\$|\n+", resp) if "##" in seg]
        for item in matches:
            tokens = item.split("##")
            if len(tokens) == 3:
                raw.append(tokens)

    # 3. Fallback: dòng phân tách bằng | hoặc dấu phẩy trong ngoặc ()
    if not raw:
        for line in resp.splitlines():
            line = line.strip().lstrip("-*•0123456789. ")
            if "|" in line:
                tokens = [x.strip() for x in line.split("|")]
                if len(tokens) == 3:
                    raw.append(tokens)
            elif line.startswith("(") and line.endswith(")"):
                tokens = [x.strip() for x in line[1:-1].split(",")]
                if len(tokens) == 3:
                    raw.append(tokens)

    return _clean_triplets(raw, ctx)


def extract_for_text(llm: Ollama, ctx: str, retry_llm: Ollama | None = None) -> list[list[str]]:
    prompt = (
        "Hãy trích xuất các bộ ba tri thức [Chủ thể, Quan hệ, Đối tượng] từ điều luật tiếng Việt dưới đây.\n"
        "QUY TẮC BẮT BUỘC:\n"
        "- Chỉ trả về DUY NHẤT một mảng JSON hợp lệ gồm các mảng 3 chuỗi: [[\"Chủ thể\", \"Quan hệ\", \"Đối tượng\"], ...].\n"
        "- Dùng đúng từ ngữ xuất hiện trong điều luật, trích từ 2 đến 8 bộ ba quan trọng nhất.\n"
        "- Không giải thích, không thêm chữ ngoài JSON.\n\n"
        "Ví dụ:\n"
        "Văn bản: Bộ luật Dân sự 2015 - Điều 36: Cá nhân có quyền xác định lại giới tính.\n"
        "JSON: [[\"Cá nhân\", \"có quyền\", \"xác định lại giới tính\"]]\n\n"
        f"Văn bản: {ctx}\n"
        "JSON:"
    )

    for attempt, model in enumerate([llm] + ([retry_llm] if retry_llm else []), start=1):
        try:
            resp = model.complete(prompt).text.strip()
        except Exception as e:
            print(f"\n[Cảnh báo] Lỗi/Timeout (lần {attempt}): {e}")
            continue
        triplets = parse_triplets(resp, ctx)
        if triplets:
            return triplets

    return []


def split_long_article(art: dict, max_chars: int = 3500) -> list[str]:
    header = f"{art.get('law_name', '')} - Điều {art.get('article_number', '')} ({art.get('article_title', '')}):"
    content = art.get("content", "").strip()
    full_text = f"{header} {content}"
    if len(full_text) <= max_chars:
        return [full_text]

    clauses = art.get("clauses") or []
    if clauses:
        parts = []
        buf = header
        for cl in clauses:
            cl_text = f"\nKhoản {cl.get('clause_number', '')}: {cl.get('content', '').strip()}"
            if len(buf) + len(cl_text) > max_chars and buf != header:
                parts.append(buf)
                buf = header + cl_text
            else:
                buf += cl_text
        if buf != header:
            parts.append(buf)
        if parts:
            return parts

    chunks: list[str] = []
    buf = header
    for para in content.split("\n"):
        para = para.strip()
        if not para:
            continue
        if len(buf) + len(para) + 1 > max_chars and buf != header:
            chunks.append(buf)
            buf = f"{header} {para}"
        else:
            buf = f"{buf} {para}"
    if buf != header:
        chunks.append(buf)
    return chunks or [full_text[:max_chars]]


def main() -> None:
    parser = argparse.ArgumentParser(description="Trích xuất bù các điều luật đang thiếu hoặc rỗng bộ ba")
    parser.add_argument("--data_path", type=str, default=str(DEFAULT_DATA_PATH))
    parser.add_argument("--kg_path", type=str, default=str(DEFAULT_KG_PATH))
    parser.add_argument("--model_name", type=str, default=os.getenv("MODEL_NAME", "llama3.1:8b"))
    parser.add_argument("--ollama_host", type=str, default=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
    parser.add_argument("--request_timeout", type=float, default=300.0)
    parser.add_argument("--num_gpu", type=int, default=99)
    parser.add_argument("--save_every", type=int, default=10)
    args = parser.parse_args()

    with open(args.data_path, "r", encoding="utf-8") as f:
        articles = json.load(f)

    kg_path = Path(args.kg_path)
    kg_path.parent.mkdir(parents=True, exist_ok=True)

    doc2kg: dict[str, dict[str, list[list[str]]]] = {}
    if kg_path.exists():
        with open(kg_path, "r", encoding="utf-8") as f:
            doc2kg = json.load(f)

    pending_articles = [
        art for art in articles
        if art.get("content", "").strip()
        and len(doc2kg.get(art["id"], {}).get("0", [])) == 0
    ]
    print(f"Tổng điều luật: {len(articles)} | Đã có bộ ba: {len(articles) - len(pending_articles)} | Còn thiếu: {len(pending_articles)}")

    if not pending_articles:
        print("Tất cả các điều luật đều đã có bộ ba!")
        return

    llm_main = Ollama(
        model=args.model_name,
        base_url=args.ollama_host,
        request_timeout=args.request_timeout,
        temperature=0.0,
        context_window=6144,
        additional_kwargs={"num_gpu": args.num_gpu, "num_predict": 384},
    )
    llm_retry = Ollama(
        model=args.model_name,
        base_url=args.ollama_host,
        request_timeout=args.request_timeout,
        temperature=0.3,
        context_window=6144,
        additional_kwargs={"num_gpu": args.num_gpu, "num_predict": 384},
    )

    filled_count = 0
    for idx, art in enumerate(tqdm(pending_articles, desc=f"Trích xuất bù {len(pending_articles)} điều còn lại")):
        art_id = art["id"]
        merged_triplets: set[tuple[str, str, str]] = set()

        for chunk_text in split_long_article(art):
            for h, r, t in extract_for_text(llm_main, chunk_text, retry_llm=llm_retry):
                merged_triplets.add((h, r, t))

        triplets_list = [[h, r, t] for (h, r, t) in sorted(merged_triplets)]
        doc2kg[art_id] = {"0": triplets_list}
        if triplets_list:
            filled_count += 1

        if (idx + 1) % args.save_every == 0:
            with open(kg_path, "w", encoding="utf-8") as f:
                json.dump(doc2kg, f, ensure_ascii=False, indent=2)

    with open(kg_path, "w", encoding="utf-8") as f:
        json.dump(doc2kg, f, ensure_ascii=False, indent=2)

    still_empty = sum(1 for v in doc2kg.values() if len(v.get("0", [])) == 0)
    print(f"Hoàn tất! Đã bổ sung thêm {filled_count}/{len(pending_articles)} điều luật.")
    print(f"Còn lại chưa có bộ ba: {still_empty} điều -> {kg_path}")


if __name__ == "__main__":
    main()
