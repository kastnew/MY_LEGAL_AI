# PROPOSAL: NÂNG CẤP HỆ THỐNG TƯ VẤN PHÁP LÝ VIỆT NAM TỪ HYBRID RAG LÊN LEGAL GRAPHRAG

> **Dự án:** Hệ thống Hỏi - Đáp và Phân tích Tình huống Pháp lý Việt Nam theo cấu trúc IRAC (`my_legal_ai`)  
> **Mô hình ngôn ngữ & Embedding:** `llama3.1:8b` (Ollama), `BAAI/bge-m3` (Dense Embedding), `BAAI/bge-reranker-v2-m3` (Cross-Encoder Reranker)  
> **Dữ liệu mục tiêu:** Bộ luật Lao động 2019 (`45/2019/QH14`), Bộ luật Dân sự 2015, Bộ luật Dân sự 1995  

---

## 1. Tổng quan Lộ trình Phát triển (Executive Summary)

Dự án hướng tới xây dựng một trợ lý pháp lý AI có khả năng phân tích tình huống thực tế của người lao động/công dân và lập luận chặt chẽ theo chuẩn **IRAC (Issue – Rule – Application – Conclusion)**. Quá trình phát triển được chia làm 4 giai đoạn tiến hóa rõ rệt:

| Giai đoạn | File triển khai | Phương pháp cốt lõi | Đặc điểm chính |
| :--- | :--- | :--- | :--- |
| **Giai đoạn 0** | `ask_ollama.py` | **Zero-shot LLM** | Gọi trực tiếp `llama3.1:8b` không có ngữ cảnh; dễ gặp hiện tượng ảo giác (hallucination) số điều luật. |
| **Giai đoạn 1** | `RAG_normal.ipynb` | **Naive Vector RAG** | Chia nhỏ văn bản theo ký tự (`chunk_size=500`, 571 chunks), tìm kiếm tương đồng ngữ nghĩa bằng `bge-m3` + ChromaDB. |
| **Giai đoạn 2** | `RAG_HARD.ipynb` | **Advanced Hybrid RAG** | Chia chunk theo trọn vẹn từng Điều luật (220 chunks); kết hợp **BM25 (`underthesea`) + Dense Vector + RRF Fusion + Cross-Encoder Reranker**. |
| **Giai đoạn 3 *(Đề xuất)*** | `GraphRAG.ipynb` & `src/` | **Legal Hybrid GraphRAG** | Kết hợp **Hybrid Retrieval** với **Đồ thị Tri thức Pháp lý (Legal Knowledge Graph)** để bắt trọn các liên kết viện dẫn chéo, phân cấp Chương/Mục và chủ thể pháp lý. |

---

## 2. Đặt vấn đề: Phân tích Thực nghiệm từ `RAG_normal` và `RAG_HARD`

Qua quá trình chạy thực nghiệm trên 220 điều của **Bộ luật Lao động 2019** với tình huống kiểm thử:
> *"Tôi làm việc 2 năm, bị công ty sa thải không báo trước 30 ngày. Tôi có được bồi thường không?"*

Dù `RAG_HARD.ipynb` đã cải thiện đáng kể độ chính xác nhờ gom mỗi Điều luật thành 1 chunk hoàn chỉnh và dùng bộ đôi **RRF + Cross-Encoder Rerank**, hệ thống vẫn bộc lộ **3 hạn chế mang tính bản chất của RAG phẳng (Flat RAG)**:

### 2.1. Đứt gãy tham chiếu chéo giữa các Điều luật (Missing Cross-References)
Văn bản quy phạm pháp luật Việt Nam không tồn tại độc lập mà liên kết chặt chẽ dưới dạng đồ thị viện dẫn:
- Trong nội dung **Điều 41** (*Nghĩa vụ của người sử dụng lao động khi đơn phương chấm dứt HĐLĐ trái pháp luật*) có dẫn chiếu trực tiếp đến:
  - **Khoản 2 Điều 36** (Quy định về thời hạn báo trước: 30 ngày hay 45 ngày).
  - **Điều 39** (Định nghĩa thế nào là đơn phương chấm dứt HĐLĐ trái pháp luật).
  - **Điều 46** (Cách tính trợ cấp thôi việc).
- Tương tự, **Điều 125** (*Áp dụng hình thức xử lý kỷ luật sa thải*) gắn liền với **Điều 122** (*Nguyên tắc, trình tự, thủ tục xử lý kỷ luật lao động*).
- **Hậu quả trong Flat RAG:** Do các điều được viện dẫn (như Điều 36, Điều 46, Điều 122) không chứa nhiều từ khóa trùng khớp trực tiếp với câu hỏi ngắn của người dùng nên bị rớt khỏi Top-5. LLM nhận được Điều 41 nhưng không biết *"khoản 2 Điều 36"* hay *"Điều 46"* quy định cụ thể con số bao nhiêu.

### 2.2. Nhầm lẫn Chủ thể và Quan hệ Pháp lý (Subject & Relation Confusion)
Trong kết quả thực nghiệm của `RAG_HARD.ipynb`:
- **Điều 40** (*Nghĩa vụ của **người lao động** khi đơn phương chấm dứt trái pháp luật*) đạt điểm Rerank cao nhất (`0.7770`), xếp trên cả **Điều 41** (*Nghĩa vụ của **người sử dụng lao động***, `0.7204`).
- Khi đưa cả hai điều vào Prompt phẳng, model `llama3.1:8b` đã **lấy nhầm chế tài của Điều 40** (*"phải bồi thường nửa tháng tiền lương"*) để gán cho trách nhiệm của công ty tại Điều 41 (trong khi Điều 41 quy định công ty phải bồi thường *ít nhất 02 tháng tiền lương*).

### 2.3. Thiếu ngữ cảnh Phân cấp Chương/Mục và Hiệu lực Thời gian (Hierarchy & Temporal Blindness)
- Trong luật lao động, người dân thường dùng từ *"sa thải"* để chỉ cả 2 chế định pháp lý khác nhau:
  1. **Đơn phương chấm dứt hợp đồng lao động** (Thuộc *Chương III – Hợp đồng lao động*: Điều 36, 39, 41).
  2. **Xử lý kỷ luật sa thải** (Thuộc *Chương VIII – Kỷ luật lao động, trách nhiệm vật chất*: Điều 122, 125, 128).
- Ngoài ra, khi mở rộng sang dữ liệu nhiều bộ luật trong thư mục `data/` (`bo_luat_dan_su_1995.json` và `bo_luat_dan_su_2015.json`), hệ thống cần nắm được quan hệ thay thế/hết hiệu lực (`replaces`) giữa các văn bản luật.

---

## 3. Kiến trúc Đề xuất: Legal Hybrid GraphRAG

### 3.1. Sơ đồ Tổng thể Pipeline

```mermaid
flowchart TD
    subgraph Offline["1. OFFLINE INDEXING (Xây dựng Chỉ mục & Đồ thị)"]
        A["articles_merged.json<br/>(BLLĐ 2019, BLDS 2015...)"] --> B["Chunking theo Điều luật<br/>(220 Articles)"]
        B --> C["Dense Index<br/>(BAAI/bge-m3 + ChromaDB)"]
        B --> D["Sparse Index<br/>(Underthesea + BM25Okapi)"]
        A --> E["Legal Graph Builder<br/>(Regex Citation + Metadata)"]
        E --> F[("Legal Knowledge Graph<br/>(NetworkX DiGraph)")]
    end

    subgraph Online["2. ONLINE RETRIEVAL & GENERATION (Truy vấn GraphRAG)"]
        Q["Câu hỏi người dùng (Query)"] --> H1["BM25 Search (Top 20)"]
        Q --> H2["Dense Search (Top 20)"]
        H1 & H2 --> RRF["RRF Fusion (Top 5-10 Seed Nodes)"]
        
        RRF --> GE["Graph Traversal (1-2 Hops)<br/>- Mở rộng cạnh REFERENCES (Điều viện dẫn)<br/>- Lấy ngữ cảnh CHAPTER / SECTION<br/>- Kiểm tra chủ thể (NLĐ vs NSDLĐ)"]
        F -.-> GE
        
        GE --> RR["Graph-Aware Reranker<br/>(Cross-Encoder bge-reranker-v2-m3 + Citation Boost)"]
        RR --> CTX["Subgraph Context Formatter<br/>(Đóng gói theo cụm: Điều gốc + Điều dẫn chiếu)"]
        CTX --> LLM["Ollama LLM (llama3.1:8b)<br/>Phân tích theo cấu trúc IRAC"]
    end
```

### 3.2. Thiết kế Đồ thị Tri thức Pháp lý (Legal Knowledge Graph Schema)

Tận dụng tối đa cấu trúc JSON giàu metadata đã có trong `articles_merged.json` kết hợp với bộ trích xuất biểu thức chính quy (Regex tiếng Việt), đồ thị có hướng (`nx.DiGraph`) gồm:

#### A. Các loại Đỉnh (Node Types)
1. **`Law` (Văn bản luật):** Lưu `law_id`, `law_name`, `effective_date`, `status` (VD: `45/2019/QH14`).
2. **`Chapter` (Chương/Mục):** Lưu `chapter`, `chapter_title`, `section`, `section_title` (VD: `Chương III: Hợp đồng lao động`).
3. **`Article` (Điều luật - Đỉnh trung tâm):** Lưu `id` (`45-2019-QH14-dieu-41`), `article_number`, `article_title`, `content`, `clauses`, `actor_focus` (Chủ thể chính: Người lao động / Người sử dụng lao động / Chung).
4. **`Concept` (Khái niệm / Chủ đề pháp lý):** Khởi tạo từ các trường `tags` và `keywords` có sẵn (VD: `tranh_chap_lao_dong`, `an_toan_lao_dong`, `sa_thai`, `tro_cap_thoi_viec`).

#### B. Các loại Cạnh (Edge Types)
| Tên cạnh (Edge) | Chiều liên kết | Cách trích xuất | Ý nghĩa trong truy xuất Pháp lý |
| :--- | :--- | :--- | :--- |
| **`PART_OF_CHAPTER`** | `Article` $\rightarrow$ `Chapter` | Từ trường `chapter`, `chapter_title` | Giúp LLM phân biệt rõ điều luật thuộc chế định *Hợp đồng* hay *Kỷ luật lao động*. |
| **`PART_OF_LAW`** | `Chapter` $\rightarrow$ `Law` | Từ trường `law_id` | Quản lý phạm vi văn bản luật. |
| **`REFERENCES`** | `Article A` $\rightarrow$ `Article B` | Regex quét nội dung (`khoản X Điều Y`, `Điều Z`) + trường `related_articles` | **Quan trọng nhất:** Khi tìm thấy Điều 41, tự động kéo theo Điều 36, Điều 39, Điều 46 mà Điều 41 dẫn chiếu tới. |
| **`NEXT_IN_CHAPTER`** | `Article i` $\leftrightarrow$ `Article i+1` | Các điều liên tiếp trong cùng Chương/Mục | Các điều luật liền kề thường bổ sung quy định cho nhau (VD: Điều 39 - Đơn phương trái luật $\leftrightarrow$ Điều 41 - Nghĩa vụ của NSDLĐ). |
| **`HAS_CONCEPT`** | `Article` $\rightarrow$ `Concept` | Từ trường `tags` và `keywords` | Liên kết các điều luật cùng giải quyết một chủ đề. |
| **`REPLACES`** | `Law A` $\rightarrow$ `Law B` | Từ trường `replaces` | Xử lý hiệu lực văn bản (VD: Bộ luật mới thay thế Bộ luật cũ). |

---

## 4. Chi tiết Luồng Truy xuất 4 Bước của Legal GraphRAG

1. **Bước 1 — Tìm Đỉnh Mồi (Hybrid Seed Retrieval):**
   - Sử dụng lại toàn bộ thế mạnh của `RAG_HARD`: kết hợp `BM25Okapi` (đã chuẩn hóa word token tiếng Việt có dấu gạch nối `_`) và `ChromaDB` (`bge-m3`), hợp nhất bằng `Reciprocal Rank Fusion (RRF)` để chọn ra **Top-5 Seed Articles** (Đỉnh mồi).
2. **Bước 2 — Lan truyền Đồ thị (1-Hop Graph Expansion):**
   - Với mỗi đỉnh mồi $u \in \text{Seeds}$:
     - Truy vấn các đỉnh kề theo cạnh đi ra `u --[REFERENCES]--> v` (các điều luật được $u$ viện dẫn trực tiếp để làm rõ điều kiện/mức bồi thường).
     - Truy vấn các đỉnh kề đi vào `w --[REFERENCES]--> u` (nếu $w$ là điều quy định chế tài áp dụng cho $u$).
     - Gắn nhãn vai trò cho từng điều luật: `[ĐIỀU LUẬT CHÍNH]` vs `[ĐIỀU LUẬT ĐƯỢC DẪN CHIẾU TỪ ĐIỀU X]`.
3. **Bước 3 — Tái xếp hạng có Trọng số Đồ thị (Graph-Aware Reranking):**
   - Đưa tập đỉnh gốc + đỉnh mở rộng qua Cross-Encoder `BAAI/bge-reranker-v2-m3`.
   - Tính điểm tổng hợp:
     $$\text{FinalScore}(d) = \alpha \cdot \text{RerankScore}(q, d) + (1 - \alpha) \cdot \text{GraphBoost}(d)$$
     Trong đó $\text{GraphBoost}(d)$ thưởng điểm cho các điều luật được nhiều đỉnh mồi cùng viện dẫn tới (In-degree citation trong tập con) và khớp với chủ thể câu hỏi.
4. **Bước 4 — Đóng gói Ngữ cảnh theo Cụm Đồ thị (Subgraph Context Formatting):**
   - Thay vì nối chuỗi phẳng 5 điều luật rời rạc, ngữ cảnh đưa vào LLM được trình bày theo cấu trúc cây:
     - **Nêu rõ Chương/Mục và Chủ thể áp dụng** ở đầu mỗi điều để ngăn LLM nhầm Điều 40 (NLĐ bồi thường) với Điều 41 (Công ty bồi thường).
     - **Đính kèm nội dung các điều được viện dẫn** ngay bên dưới điều luật chính để LLM có đủ căn cứ tính số ngày báo trước (Điều 36) và số tháng lương bồi thường (Điều 41, Điều 46).

---

## 5. Tổ chức Thư mục và Phân chia File Code

Để giữ nguyên các file hiện tại (`RAG_normal.ipynb`, `RAG_HARD.ipynb`, `ask_ollama.py`) phục vụ đối chiếu và báo cáo, phần GraphRAG được đề xuất tổ chức như sau:

```text
ollama_data/
├── .env                               # Biến môi trường (OLLAMA_HOST, MODEL_NAME)
├── PROPOSAL_GRAPHRAG.md               # Tài liệu Proposal thiết kế hệ thống (file này)
│
├── data/
│   ├── articles_merged.json           # Dữ liệu điều luật đã gộp
│   ├── chroma/                        # Vector DB của RAG_normal (571 chunks)
│   ├── chroma_1/                      # Vector DB của RAG_HARD & GraphRAG (220 chunks)
│   └── graph/                         # [MỚI] Lưu trữ dữ liệu Đồ thị Pháp lý
│       ├── legal_kg.pkl               # Đồ thị NetworkX đã đóng gói
│       └── citations_report.json      # Danh sách các cạnh tham chiếu chéo trích xuất được
│
├── src/                               # [MỚI] Các module Python sạch cho GraphRAG
│   ├── __init__.py
│   ├── config.py                      # Cấu hình đường dẫn & tham số siêu hình (hyperparameters)
│   ├── graph_builder.py               # Xây dựng Knowledge Graph (Nodes, Edges, Regex Citations)
│   ├── hybrid_retriever.py            # Đóng gói BM25 + ChromaDB + RRF + CrossEncoder
│   ├── graph_retriever.py             # Thuật toán Graph Expansion (1-2 hops) + Graph-Aware Rerank
│   └── legal_generator.py             # Subgraph Context Formatter + IRAC Prompting với Ollama
│
├── RAG_normal.ipynb                   # Thực nghiệm 1: Naive Vector RAG
├── RAG_HARD.ipynb                     # Thực nghiệm 2: Hybrid Search + Reranker
└── GraphRAG.ipynb                     # Thực nghiệm 3: Legal GraphRAG + So sánh 3 phương pháp
```

### Bảng phân nhiệm các Cell trong `GraphRAG.ipynb` (nếu viết trực tiếp trong Notebook)

| Nhóm Cell | Tên Cell | Nội dung thực hiện |
| :--- | :--- | :--- |
| **Phần 1: Xây dựng Đồ thị** | `Cell G1 - G2` | Import thư viện (`networkx`, `chromadb`, `rank_bm25`, `sentence_transformers`) & Load `articles_merged.json`. |
| | `Cell G3` | Viết hàm Regex trích xuất tham chiếu chéo (`Điều X`, `khoản Y Điều X`) & phân loại chủ thể (`NLĐ` / `NSDLĐ`). |
| | `Cell G4` | Khởi tạo `nx.DiGraph`: Tạo Nodes (`Law`, `Chapter`, `Article`, `Concept`) và Edges (`REFERENCES`, `PART_OF_CHAPTER`, `NEXT_IN_CHAPTER`). |
| | `Cell G5` | Thống kê & Kiểm thử Đồ thị (Số đỉnh, số cạnh, Top 10 điều luật trung tâm có bậc vào cao nhất, trực quan hóa đồ thị con quanh Điều 41 & Điều 125). |
| **Phần 2: Hybrid + Graph Retrieval** | `Cell G6` | Kết nối lại `chroma_1` (tái sử dụng embeddings từ `RAG_HARD`), khởi tạo BM25 (sửa chuẩn hóa từ ghép tiếng Việt) và `CrossEncoder`. |
| | `Cell G7` | Xây dựng hàm `expand_with_graph(seed_results, graph, max_hops=1)`: Mở rộng các điều luật được viện dẫn. |
| | `Cell G8` | Xây dựng hàm `graph_rag_retrieve(query)`: Kết hợp `Hybrid RRF` $\rightarrow$ `Graph Expansion` $\rightarrow$ `Graph-Aware Rerank`. |
| **Phần 3: Generation & Đánh giá** | `Cell G9` | Hàm `format_subgraph_context()`: Định dạng ngữ cảnh phân cấp (Chương $\rightarrow$ Điều chính $\rightarrow$ Điều dẫn chiếu). |
| | `Cell G10` | Chạy thử nghiệm End-to-End với `llama3.1:8b` và bảng so sánh trực diện: **BM25 vs Dense vs Hybrid (`RAG_HARD`) vs `GraphRAG`**. |

---

## 6. Kế hoạch Đánh giá & Kỳ vọng Kết quả (Evaluation Metrics)

Khi hoàn thiện `GraphRAG.ipynb`, hệ thống sẽ được đánh giá đối sánh trực tiếp với `RAG_normal.ipynb` và `RAG_HARD.ipynb` trên 4 tiêu chí:

1. **Cross-Reference Recall (Độ phủ điều luật viện dẫn):** Tỷ lệ lấy kèm thành công các điều luật phụ thuộc (VD: hỏi về sa thải trái luật phải lấy được cả cặp *Điều 36 + Điều 41 + Điều 46* hoặc *Điều 122 + Điều 125*).
2. **Actor Attribution Accuracy (Độ chính xác chủ thể pháp lý):** Không còn hiện tượng lấy nghĩa vụ của *Người lao động* (Điều 40) áp dụng nhầm cho *Người sử dụng lao động* (Điều 41).
3. **IRAC Completeness (Độ hoàn chỉnh lập luận IRAC):**
   - **Issue:** Xác định đúng quan hệ pháp luật (Đơn phương chấm dứt HĐLĐ trái luật vs Kỷ luật sa thải trái luật).
   - **Rule:** Trích dẫn đầy đủ điều gốc và điều được dẫn chiếu.
   - **Application & Conclusion:** Tính toán đúng quyền lợi/mức bồi thường dựa trên số liệu thực tế của điều luật dẫn chiếu.
4. **Latency (Thời gian phản hồi):** Do đồ thị xây dựng bằng `NetworkX` chạy hoàn toàn trên RAM (với vài trăm đến vài nghìn điều luật), bước Graph Expansion chỉ tốn **< 5 ms**, không làm tăng thời gian chờ so với `RAG_HARD`.
