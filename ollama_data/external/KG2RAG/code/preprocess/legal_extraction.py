"""Trích xuất Knowledge Graph dạng bộ ba (head, relation, tail) từ articles_merged.json bằng Ollama (llama3.1:8b)."""

import argparse
import json
import os
from pathlib import Path

from llama_index.llms.ollama import Ollama
from tqdm import tqdm


DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parents[4] / "data" / "processed" / "articles_merged.json"
)
DEFAULT_OUT_PATH = (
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


def extract_triplets(llm: Ollama, ctx: str) -> list[list[str]]:
    """Gọi LLM trích xuất các bộ ba (h, r, t) trực tiếp từ nội dung điều luật."""
    query = (
        "Hãy trích xuất các bộ ba thông tin (Chủ thể##Quan hệ##Đối tượng) trực tiếp từ văn bản pháp luật sau theo đúng định dạng ví dụ. "
        "Chỉ dùng từ ngữ có trong văn bản, không thêm lời giải thích, không xuống dòng.\n"
        f"{'-' * 20}\n"
        "Văn bản: Bộ luật Lao động 2019 - Điều 41 (Nghĩa vụ của người sử dụng lao động khi đơn phương chấm dứt hợp đồng lao động trái pháp luật): "
        "Phải nhận người lao động trở lại làm việc theo hợp đồng lao động đã giao kết; phải trả tiền lương, đóng bảo hiểm xã hội, bảo hiểm y tế, bảo hiểm thất nghiệp trong những ngày người lao động không được làm việc và phải trả thêm cho người lao động một khoản tiền ít nhất bằng 02 tháng tiền lương theo hợp đồng lao động.\n"
        "Bộ ba:<Người sử dụng lao động##phải nhận lại##người lao động trở lại làm việc>$$"
        "<Người sử dụng lao động##phải trả##tiền lương trong những ngày không được làm việc>$$"
        "<Người sử dụng lao động##phải trả thêm##ít nhất 02 tháng tiền lương>$$\n"
        f"{'-' * 20}\n"
        "Văn bản: Bộ luật Lao động 2019 - Điều 36 (Quyền đơn phương chấm dứt hợp đồng lao động của người sử dụng lao động): "
        "Khi đơn phương chấm dứt hợp đồng lao động, người sử dụng lao động phải báo trước cho người lao động ít nhất 45 ngày đối với hợp đồng lao động không xác định thời hạn; ít nhất 30 ngày đối với hợp đồng lao động xác định thời hạn có thời hạn từ 12 tháng đến 36 tháng.\n"
        "Bộ ba:<Người sử dụng lao động##phải báo trước##ít nhất 45 ngày đối với hợp đồng không xác định thời hạn>$$"
        "<Người sử dụng lao động##phải báo trước##ít nhất 30 ngày đối với hợp đồng từ 12 tháng đến 36 tháng>$$\n"
        f"{'-' * 20}\n"
        f"Văn bản: {ctx}\n"
        "Bộ ba:"
    )

    try:
        resp = llm.complete(query).text.strip()
    except Exception as e:
        print(f"\n[Cảnh báo] Lỗi/Timeout khi gọi Ollama: {e}")
        return []
    triplets: set[tuple[str, str, str]] = set()
    ctx_lower = ctx.lower()

    for triplet_text in resp.split("$$"):
        triplet_text = triplet_text.strip()
        if len(triplet_text) <= 6:
            continue
        if triplet_text.startswith("<") and triplet_text.endswith(">"):
            triplet_text = triplet_text[1:-1]
        tokens = triplet_text.split("##")
        if len(tokens) != 3:
            continue

        h, r, t = (tok.strip() for tok in tokens)
        if not h or not r or not t or h == t:
            continue
        h_low, r_low, t_low = h.lower(), r.lower(), t.lower()
        if any(tok in h_low or tok in t_low or tok in r_low for tok in NOISE_TOKENS):
            continue
        if (r_low not in ctx_lower) and (t_low not in ctx_lower):
            continue

        triplets.add((h, r, t))

    return [[h, r, t] for (h, r, t) in sorted(triplets)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Trích xuất KG bộ ba tiếng Việt cho KG2RAG")
    parser.add_argument("--data_path", type=str, default=str(DEFAULT_DATA_PATH))
    parser.add_argument("--out_path", type=str, default=str(DEFAULT_OUT_PATH))
    parser.add_argument("--model_name", type=str, default=os.getenv("MODEL_NAME", "llama3.1:8b"))
    parser.add_argument("--ollama_host", type=str, default=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
    parser.add_argument("--request_timeout", type=float, default=300.0)
    parser.add_argument("--num_gpu", type=int, default=99, help="Số layer đẩy lên GPU (99 = toàn bộ GPU)")
    parser.add_argument("--save_every", type=int, default=10)
    args = parser.parse_args()

    with open(args.data_path, "r", encoding="utf-8") as f:
        articles = json.load(f)

    out_path = Path(args.out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    doc2kg: dict[str, dict[str, list[list[str]]]] = {}
    if out_path.exists():
        with open(out_path, "r", encoding="utf-8") as f:
            doc2kg = json.load(f)

    llm = Ollama(
        model=args.model_name,
        base_url=args.ollama_host,
        request_timeout=args.request_timeout,
        temperature=0.0,
        context_window=4096,
        additional_kwargs={
            "num_gpu": args.num_gpu,
            "num_predict": 256,
        },
    )

    pending_articles = [
        art for art in articles
        if art["id"] not in doc2kg and art.get("content", "").strip()
    ]
    print(f"Đã có sẵn: {len(doc2kg)} điều | Còn cần trích xuất: {len(pending_articles)}/{len(articles)} điều")

    newly_extracted = 0
    for idx, art in enumerate(tqdm(pending_articles, desc="Trích xuất bộ ba KG")):
        art_id = art["id"]
        law_name = art.get("law_name", "")
        art_num = art.get("article_number", "")
        art_title = art.get("article_title", "")
        content = art.get("content", "").strip()

        ctx_text = f"{law_name} - Điều {art_num} ({art_title}): {content}"
        ext_triplets = extract_triplets(llm, ctx_text)
        doc2kg[art_id] = {"0": ext_triplets}
        if ext_triplets:
            newly_extracted += 1

        if (idx + 1) % args.save_every == 0:
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(doc2kg, f, ensure_ascii=False, indent=2)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc2kg, f, ensure_ascii=False, indent=2)

    print(f"Hoàn tất! Đã trích xuất mới {newly_extracted} điều luật -> {out_path}")


if __name__ == "__main__":
    main()
