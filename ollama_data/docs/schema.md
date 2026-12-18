ollama_data/
├── .env                          # Cấu hình môi trường (OLLAMA_HOST, MODEL_NAME, paths)
├── requirements.txt              # Danh sách thư viện chuẩn của dự án
│
├── data/                         # Dữ liệu thô & các chỉ mục đã build (tách khỏi code)
│   ├── raw/                      # articles/, bo_luat_dan_su_*.json, bo_luat_lao_dong_2019.json
│   ├── processed/                # articles_merged.json
│   ├── vector_db/                # chroma/ (571 chunks), chroma_1/ (220 chunks)
│   ├── bm25/                     # bm25_index.pkl (lưu sẵn index, không cần tokenize lại mỗi lần chạy)
│   └── graph/                    # legal_kg.pkl (NetworkX), hoặc sau này là dữ liệu cho Graph nâng cao
│
├── src/                          # LÕI DÙNG CHUNG (Python Package)
│   ├── __init__.py
│   ├── config.py                 # 1. Quản lý toàn bộ đường dẫn & siêu tham số (Settings)
│   │
│   ├── core/                     # 2. Các thành phần nền tảng dùng chung cho mọi RAG
│   │   ├── schema.py             # Định nghĩa cấu trúc dữ liệu chuẩn (Article, Chunk, RetrievedItem, AnswerResult)
│   │   ├── embeddings.py         # Wrapper load BAAI/bge-m3 (singleton, tránh load lại nhiều lần)
│   │   └── reranker.py           # Wrapper load BAAI/bge-reranker-v2-m3 & hàm chấm điểm
│   │
│   ├── ingestion/                # 3. Xử lý dữ liệu & Chunking
│   │   ├── loader.py             # Gộp JSON (thay sol.py) & load dữ liệu luật
│   │   ├── preprocessor.py       # article_to_text(), chuẩn hóa text, tách từ tiếng Việt (underthesea)
│   │   └── chunker.py            # BaseChunker -> FixedSizeChunker (Normal) & ArticleChunker (Hard/Graph)
│   │
│   ├── stores/                   # 4. Tầng lưu trữ & Index (Vector, Sparse, Graph)
│   │   ├── vector_store.py       # ChromaDBManager (tạo collection, nạp batch, query có filter)
│   │   ├── bm25_store.py         # Build, save/load & search BM25Okapi
│   │   └── graph_store.py        # BaseGraphStore -> NetworkXGraphStore (sau này thêm Neo4j/AdvancedGraphStore)
│   │
│   ├── retrievers/               # 5. Tầng truy xuất (Cắm rút linh hoạt - Plug & Play)
│   │   ├── base.py               # Interface BaseRetriever: retrieve(query, top_k, filters)
│   │   ├── dense.py              # DenseRetriever (dùng cho RAG_normal & làm thành phần cho Hybrid)
│   │   ├── sparse.py             # BM25Retriever
│   │   ├── hybrid.py             # HybridRetriever (BM25 + Dense + RRF Fusion + Optional Reranker)
│   │   └── graph.py              # GraphRetriever (Hybrid Seed + Graph Expansion + Graph-Aware Rerank)
│   │                             # (Sau này clone mô hình Graph nâng cao -> thêm file tại đây, vd: advanced_graph.py)
│   │
│   ├── generation/               # 6. Tầng sinh câu trả lời (LLM & Prompt)
│   │   ├── formatter.py          # ContextFormatter (dạng phẳng cho Normal/Hard; dạng cây Subgraph cho GraphRAG)
│   │   ├── prompts.py            # Quản lý System Prompt & IRAC User Prompt Template
│   │   └── llm_client.py         # OllamaClient wrapper (chat, temperature, num_ctx, retry)
│   │
│   ├── pipeline.py               # 7. Điều phối chung: LegalRAGPipeline(retriever, formatter, llm)
│   └── utils/                    # 8. Tiện ích phụ trợ
│       └── exporter.py           # Lưu kết quả .txt/.json vào outputs/ (dùng chung cho cả CLI & Notebook)
│
├── notebooks/                    # CHỈ DÙNG ĐỂ CHẠY THỬ NGHIỆM, TRỰC QUAN HÓA & SO SÁNH
│   ├── 01_rag_normal.ipynb       # Gọi LegalRAGPipeline(retriever=DenseRetriever(...))
│   ├── 02_rag_hard.ipynb         # Gọi LegalRAGPipeline(retriever=HybridRetriever(...))
│   ├── 03_graph_rag.ipynb        # Build graph + gọi LegalRAGPipeline(retriever=GraphRetriever(...))
│   └── 04_benchmark.ipynb        # Chạy cùng 1 bộ câu hỏi qua cả 3-4 pipeline để chấm điểm & so sánh
│
├── scripts/                      # Script chạy dòng lệnh (CLI) / Build index tự động
│   ├── build_indexes.py          # Chạy 1 lần để build ChromaDB + BM25 + Graph xuống ổ cứng
│   └── ask.py                    # Thay cho ask_ollama.py (cho phép chọn mode: --mode normal|hard|graph)
│
└── outputs/                      # Kết quả xuất ra