"""Runner độc lập cho KG2RAG trên dữ liệu pháp lý Việt Nam (dùng llama3.1:8b, BAAI/bge-m3, BAAI/bge-reranker-v2-m3)."""

import argparse
import json
import os
import sys
from pathlib import Path

import torch

from llama_index.core import PromptTemplate, Settings, StorageContext, VectorStoreIndex, load_index_from_storage
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.response_synthesizers import ResponseMode
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core.schema import TextNode
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.ollama import Ollama

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.core.reranker import get_reranker_model
from util.kg_post_processor import (
    GraphFilterPostProcessor,
    KGRetrievePostProcessor,
    NaivePostprocessor,
)
from util.kg_response_synthesizer import get_response_synthesizer


LEGAL_QA_TEMPLATE = (
    "Thông tin pháp luật tham khảo:\n"
    "{context_str}\n"
    "---------------------\n"
    "Dựa vào các quy định pháp luật nêu trên, hãy phân tích tình huống và trả lời câu hỏi theo cấu trúc IRAC "
    "(Issue - Vấn đề pháp lý, Rule - Căn cứ pháp luật, Application - Áp dụng, Conclusion - Kết luận).\n"
    "Câu hỏi: {query_str}\n"
    "Trả lời:\n"
)


def build_or_load_index(articles: list[dict], persist_dir: str | None) -> tuple[VectorStoreIndex, dict, set]:
    doc_chunks: list[TextNode] = []
    chunks_index: dict[str, dict[str, str]] = {}
    ents: set[str] = set()

    for art in articles:
        art_id = art["id"]
        ents.add(art_id)
        text = f"{art.get('law_name', '')} - Điều {art.get('article_number', '')} ({art.get('article_title', '')}): {art.get('content', '')}"
        chunks_index[art_id] = {"0": text}
        doc_chunks.append(TextNode(text=text, id_=f"{art_id}##0"))

    if persist_dir and os.path.exists(persist_dir):
        sc = StorageContext.from_defaults(persist_dir=persist_dir)
        index = load_index_from_storage(sc)
    else:
        index = VectorStoreIndex(doc_chunks, show_progress=True)
        if persist_dir:
            os.makedirs(persist_dir, exist_ok=True)
            index.storage_context.persist(persist_dir=persist_dir)

    return index, chunks_index, ents


def main(args: argparse.Namespace) -> None:
    with open(args.data_path, "r", encoding="utf-8") as f:
        articles = json.load(f)

    with open(args.kg_path, "r", encoding="utf-8") as f:
        doc2kg = json.load(f)

    Settings.llm = Ollama(
        model=args.model_name,
        base_url=args.ollama_host,
        request_timeout=300.0,
        additional_kwargs={"num_gpu": 99},
    )
    embed_device = "cuda" if torch.cuda.is_available() else "cpu"
    Settings.embed_model = HuggingFaceEmbedding(model_name=args.embed_model_name, device=embed_device)

    index, chunks_index, ents = build_or_load_index(articles, args.persist_dir)
    retriever = VectorIndexRetriever(index=index, similarity_top_k=args.top_k)

    response_synthesizer = get_response_synthesizer(
        response_mode=ResponseMode.COMPACT,
        text_qa_template=PromptTemplate(LEGAL_QA_TEMPLATE),
    )

    # Dùng chung singleton RerankerModel (FP16) của my_legal_ai để không tốn thêm VRAM
    reranker = get_reranker_model(args.reranker)

    kg_pp1 = KGRetrievePostProcessor(ents=ents, doc2kg=doc2kg, chunks_index=chunks_index)
    kg_pp2 = GraphFilterPostProcessor(
        topk=args.top_k,
        use_tpt=args.use_tpt,
        ents=ents,
        doc2kg=doc2kg,
        chunks_index=chunks_index,
        reranker=reranker,
    )
    naive_pp = NaivePostprocessor()

    engine = RetrieverQueryEngine(
        retriever=retriever,
        response_synthesizer=response_synthesizer,
        node_postprocessors=[kg_pp1, kg_pp2, naive_pp],
    )

    response = engine.query(args.query)
    print(response.response)

    if args.result_path:
        os.makedirs(os.path.dirname(args.result_path), exist_ok=True)
        sources = [n.node.id_ for n in response.source_nodes]
        with open(args.result_path, "w", encoding="utf-8") as f:
            json.dump({"query": args.query, "answer": response.response, "sources": sources}, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chạy KG2RAG độc lập cho dữ liệu pháp lý Việt Nam")
    parser.add_argument("--data_path", type=str, default=str(PROJECT_ROOT / "data" / "processed" / "articles_merged.json"))
    parser.add_argument("--kg_path", type=str, default=str(PROJECT_ROOT / "data" / "graph" / "legal_kg_triplets.json"))
    parser.add_argument("--persist_dir", type=str, default=str(PROJECT_ROOT / "data" / "vector_db" / "kg2rag_index"))
    parser.add_argument("--result_path", type=str, default=str(PROJECT_ROOT / "outputs" / "kg2rag_result.json"))
    parser.add_argument("--query", type=str, required=True)
    parser.add_argument("--model_name", type=str, default=os.getenv("MODEL_NAME", "llama3.1:8b"))
    parser.add_argument("--ollama_host", type=str, default=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
    parser.add_argument("--embed_model_name", type=str, default="BAAI/bge-m3")
    parser.add_argument("--reranker", type=str, default="BAAI/bge-reranker-v2-m3")
    parser.add_argument("--top_k", type=int, default=6)
    parser.add_argument("--use_tpt", action="store_true")
    main(parser.parse_args())
