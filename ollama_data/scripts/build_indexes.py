"""Script build toàn bộ dữ liệu và chỉ mục (Merge JSON, ChromaDB, BM25, Knowledge Graph).

Ví dụ sử dụng:
    python scripts/build_indexes.py --bm25 --graph
    python scripts/build_indexes.py --all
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
from src.core.embeddings import get_embedding_model
from src.ingestion.chunker import ArticleChunker, FixedSizeChunker
from src.ingestion.loader import load_articles, merge_raw_articles
from src.stores.bm25_store import BM25Store
from src.stores.graph_store import NetworkXGraphStore
from src.stores.vector_store import ChromaDBManager


def main():
    parser = argparse.ArgumentParser(description="Build dữ liệu & index cho Legal RAG / GraphRAG")
    parser.add_argument("--merge", action="store_true", help="Gộp lại raw JSON thành articles_merged.json")
    parser.add_argument("--vector", action="store_true", help="Build Vector DB theo từng Điều (chroma_1)")
    parser.add_argument("--vector-normal", action="store_true", help="Build Vector DB cắt nhỏ 500 ký tự (chroma)")
    parser.add_argument("--bm25", action="store_true", help="Build và lưu BM25 index")
    parser.add_argument("--graph", action="store_true", help="Build và lưu Legal Knowledge Graph")
    parser.add_argument("--all", action="store_true", help="Chạy tất cả bước trên")
    args = parser.parse_args()

    if not any([args.merge, args.vector, args.vector_normal, args.bm25, args.graph, args.all]):
        parser.print_help()
        return

    if args.merge or args.all:
        print("🔄 Đang gộp dữ liệu từ data/raw/...")
        articles = merge_raw_articles()
        print(f"✅ Đã gộp {len(articles)} điều luật -> {settings.merged_file}")
    else:
        articles = load_articles()
        print(f"📖 Đã load {len(articles)} điều luật từ {settings.merged_file}")

    article_chunks = None
    if args.vector or args.bm25 or args.all:
        article_chunks = ArticleChunker().chunk(articles)
        print(f"✂️  ArticleChunker: {len(article_chunks)} chunks")

    if args.bm25 or args.all:
        print("⏳ Đang build BM25 index...")
        bm25_store = BM25Store()
        bm25_store.build(article_chunks)
        saved_path = bm25_store.save()
        print(f"✅ Đã lưu BM25 index -> {saved_path}")

    if args.graph or args.all:
        print("🕸️  Đang build Legal Knowledge Graph...")
        graph_store = NetworkXGraphStore()
        graph_store.build(articles)
        saved_path = graph_store.save()
        stats = graph_store.get_stats()
        print(f"✅ Đã lưu Graph -> {saved_path}")
        print(f"   Nodes: {stats['total_nodes']} ({stats['node_types']})")
        print(f"   Edges: {stats['total_edges']} ({stats['edge_types']})")

    if args.vector or args.vector_normal or args.all:
        embed_model = get_embedding_model()

        if args.vector or args.all:
            print(f"🧠 Đang embedding {len(article_chunks)} article chunks cho chroma_1...")
            embs = embed_model.encode([c.text for c in article_chunks], show_progress_bar=True)
            count = ChromaDBManager(persist_dir=settings.chroma_article_dir).rebuild(article_chunks, embs)
            print(f"✅ Đã nạp {count} chunks vào {settings.chroma_article_dir}")

        if args.vector_normal or args.all:
            fixed_chunks = FixedSizeChunker().chunk(articles)
            print(f"🧠 Đang embedding {len(fixed_chunks)} fixed chunks cho chroma...")
            embs = embed_model.encode([c.text for c in fixed_chunks], show_progress_bar=True)
            count = ChromaDBManager(persist_dir=settings.chroma_normal_dir).rebuild(fixed_chunks, embs)
            print(f"✅ Đã nạp {count} chunks vào {settings.chroma_normal_dir}")


if __name__ == "__main__":
    main()
