"""CLI hỏi đáp pháp lý tương tác (load model 1 lần, hỏi nhiều câu liên tiếp).

Ví dụ:
    python scripts/ask.py --mode graph
    python scripts/ask.py --mode hard --top-k 5
"""

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src.config import settings
from src.pipeline import LegalRAGPipeline
from src.utils.exporter import save_result


def build_pipeline(mode: str) -> LegalRAGPipeline:
    if mode == "normal":
        from src.retrievers.dense import DenseRetriever
        from src.stores.vector_store import ChromaDBManager

        retriever = DenseRetriever(vector_store=ChromaDBManager(settings.chroma_normal_dir))
    elif mode == "hard":
        from src.retrievers.hybrid import HybridRetriever

        retriever = HybridRetriever()
    elif mode == "graph":
        from src.retrievers.graph import GraphRetriever

        retriever = GraphRetriever()
    elif mode == "kg2rag":
        from src.retrievers.kg2rag_retriever import KG2RAGRetriever

        retriever = KG2RAGRetriever()
    else:
        raise ValueError(f"Mode không hợp lệ: {mode}")
    return LegalRAGPipeline(retriever=retriever)


def main():
    parser = argparse.ArgumentParser(description="Hỏi đáp Pháp lý Việt Nam (Normal / Hard / GraphRAG / KG2RAG)")
    parser.add_argument("--mode", choices=["normal", "hard", "graph", "kg2rag"], default="graph")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--save", action="store_true", help="Lưu kết quả ra thư mục outputs/")
    args = parser.parse_args()

    print(f"⏳ Đang khởi tạo pipeline mode='{args.mode}' (chỉ load model 1 lần)...")
    pipeline = build_pipeline(args.mode)
    print("✅ Sẵn sàng! Gõ 'exit' hoặc 'quit' để thoát.\n")

    while True:
        try:
            query = input("❓ Câu hỏi pháp lý: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nTạm biệt!")
            break

        if not query or query.lower() in {"exit", "quit"}:
            print("Tạm biệt!")
            break

        result = pipeline.run(query=query, top_k=args.top_k, verbose=True)
        print("\n" + "=" * 60)
        print("CÂU TRẢ LỜI (IRAC)")
        print("=" * 60)
        print(result.answer)
        print("=" * 60 + "\n")

        if args.save:
            out_path = save_result(result)
            print(f"💾 Đã lưu kết quả tại: {out_path}\n")


if __name__ == "__main__":
    main()
