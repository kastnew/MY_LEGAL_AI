# KIẾN TRÚC TỔNG THỂ: LEGAL HYBRID KG2RAG

> **Dự án:** Hệ thống Hỏi - Đáp & Phân tích Tình huống Pháp lý Việt Nam (`my_legal_ai`)  
> **Dữ liệu hiện tại:** 909 Điều luật (`Bộ luật Lao động 2019` — 220 điều; `Bộ luật Dân sự 2015` — 689 điều)  
> **Stack kỹ thuật:** `BAAI/bge-m3` (Dense) + `BM25Okapi` (`underthesea`) + `ChromaDB` + `NetworkX` + `BAAI/bge-reranker-v2-m3` + `llama3.1:8b` (Ollama)  

---

## 1. Mục tiêu & Lý do lựa chọn phương án

Bài toán cốt lõi của hệ thống là **trích xuất đúng và đủ các điều luật liên quan nhất** (cả điều luật chính lẫn các điều luật được dẫn chiếu chéo) để mô hình ngôn ngữ cục bộ (`llama3.1:8b`) lập luận chính xác theo chuẩn **IRAC (Issue – Rule – Application – Conclusion)**.

Thay vì dùng các framework GraphRAG thuần LLM nặng nề (như Microsoft GraphRAG hay LightRAG vốn tốn nhiều giờ trích xuất thực thể và dễ làm mất nguyên văn điều luật), phương án **Legal Hybrid KG2RAG** kết hợp:
1. **Đồ thị cấu trúc pháp lý chuẩn xác** (không bị phụ thuộc vào chất lượng trích xuất của LLM 8B).
2. **Tư duy dẫn đường, lọc nhiễu và tổ chức ngữ cảnh mạch lạc của KG2RAG** (*Knowledge Graph-Guided Retrieval Augmented Generation*).

---

## 2. Sơ đồ Kiến trúc Tổng quan

```mermaid
flowchart TD
    subgraph Offline["1. OFFLINE INDEXING (Đã tích hợp trong scripts/build_indexes.py)"]
        RAW["data/raw/<br/>BLLĐ 2019 + BLDS 2015"] --> MERGE["articles_merged.json (909 điều)"]
        MERGE --> VEC["ChromaDB (chroma_1)<br/>BAAI/bge-m3"]
        MERGE --> BM25["BM25Store (bm25_index.pkl)<br/>Underthesea word_tokenize"]
        MERGE --> KG["NetworkXGraphStore (legal_kg.pkl)<br/>1,129 Nodes | 8,216 Edges"]
    end

    subgraph Online["2. ONLINE PIPELINE: LEGAL HYBRID KG2RAG"]
        Q["Câu hỏi người dùng (Query)"] --> L1["Lớp 1: Hybrid Seed Retrieval<br/>BM25 (Top 20) + Dense (Top 20) + RRF"]
        VEC -.-> L1
        BM25 -.-> L1

        L1 -->|"Top-5 Đỉnh mồi (Seeds)"| L2["Lớp 2: Multi-Edge Graph Expansion<br/>- REFERENCES (w=1.0)<br/>- NEXT_IN_CHAPTER (w=0.4)<br/>- HAS_CONCEPT có lọc hub (w=0.2)"]
        KG -.-> L2

        L2 -->|"~15-20 Ứng viên"| L3["Lớp 3: Graph & Actor-Aware Reranking<br/>Cross-Encoder bge-reranker-v2-m3<br/>+ GraphBoost + ActorMatchBonus<br/>+ Ngưỡng lọc nhiễu"]

        L3 -->|"Top-K tinh gọn"| L4["Lớp 4: KG-Guided Context Organization<br/>Gom cụm theo Chương & mạch đồ thị<br/>(Điều kiện → Hành vi → Chế tài)"]

        L4 --> LLM["Ollama llama3.1:8b<br/>Phân tích IRAC & Trích dẫn"]
    end
```

---

## 3. Chi tiết 4 Lớp xử lý trong Pipeline

### Lớp 1: Hybrid Seed Retrieval (Tìm điểm neo đa chiều)
- **Thành phần:** `BM25Retriever` + `DenseRetriever` $\rightarrow$ `reciprocal_rank_fusion(k=60)`.
- **Cấu hình:**
  - Lọc cứng metadata `filters={"status": "active"}` để loại bỏ văn bản hết hiệu lực.
  - Chuẩn hóa từ ghép tiếng Việt qua `word_tokenize(text, format="text")` (giữ các cụm `sa_thải`, `báo_trước`, `trợ_cấp`) để BM25 bắt chính xác thuật ngữ và số hiệu điều luật.
- **Đầu ra:** Top-5 **Đỉnh mồi (Seed Articles)** có `role = "primary"`.

---

### Lớp 2: Multi-Edge Graph Expansion có trọng số (Mở rộng dựa trên KG)
Tận dụng toàn bộ các loại đỉnh và cạnh đã xây dựng trong `legal_kg.pkl`, mở rộng có kiểm soát (giới hạn tối đa ~15–20 ứng viên trước khi rerank):

| Loại cạnh | Trọng số đề xuất | Mục đích mở rộng | Chiến lược chống nhiễu |
| :--- | :---: | :--- | :--- |
| **`REFERENCES`** | `1.0` | Kéo các điều được viện dẫn trực tiếp (VD: Điều 41 $\rightarrow$ Điều 36, Điều 39, Điều 46). | Luôn ưu tiên lấy hết (1-hop, có thể mở rộng 2-hop nếu điều nguồn quá ngắn). |
| **`NEXT_IN_CHAPTER`** | `0.4` | Kéo điều liền kề cùng Chương để giữ mạch quy định (VD: Điều 122 $\leftrightarrow$ Điều 125). | Chỉ lấy $\pm 1$ điều kề cạnh khi số lượng ứng viên còn ít. |
| **`HAS_CONCEPT`** | `0.2` | Bắt liên kết ngầm giữa các điều cùng chủ đề (kể cả giao thoa BLLĐ $\leftrightarrow$ BLDS). | **Lọc Hub Nodes:** Bỏ qua các `Concept` quá phổ biến (xuất hiện ở $>15\%$ tổng số điều, như `lao_dong`, `dan_su`). |

*(Tùy chọn nâng cao: Có thể thay bước duyệt hop rời rạc bằng **Personalized PageRank (PPR)** khởi tạo từ tập Seed Nodes trên đồ thị con có trọng số để lan truyền điểm mượt mà qua nhiều bước).*

---

### Lớp 3: Graph-Aware & Actor-Aware Reranking (Chấm điểm lại & Lọc nhiễu)
1. **Cross-Encoder Scoring:** Toàn bộ tập ứng viên (~15–20 điều) được chấm điểm trực tiếp theo cặp `(query, article_text)` bằng `BAAI/bge-reranker-v2-m3`.
2. **Tổng hợp điểm số:**
   $$\text{FinalScore}(d) = \text{RerankScore}(q, d) + \text{GraphBoost}(d) + \text{ActorBonus}(q, d)$$
   - **$\text{GraphBoost}(d)$:** Thưởng điểm cho các điều luật có nhiều đỉnh mồi cùng trỏ cạnh `REFERENCES` vào (tăng hạng các điều luật "xương sống").
   - **$\text{ActorBonus}(q, d)$:** Xác định chủ thể trong câu hỏi (*Người lao động* vs *Người sử dụng lao động*) để cộng điểm ưu tiên cho điều luật khớp `actor_focus`, khắc phục triệt để lỗi nhầm nghĩa vụ giữa các chủ thể (như nhầm Điều 40 sang Điều 41).
3. **Ngưỡng lọc nhiễu (Relevance Thresholding):** Loại bỏ các ứng viên mở rộng có `FinalScore` quá thấp trước khi đưa vào Prompt.

---

### Lớp 4: KG-Guided Context Organization (Tổ chức ngữ cảnh theo mạch đồ thị)
Đây là bước cốt lõi học từ **KG2RAG**: thay vì đưa cho LLM một danh sách phẳng rời rạc xếp từ cao xuống thấp, `ContextFormatter` tổ chức lại các điều luật theo cấu trúc:
1. **Phân cụm theo Chương / Chế định** (VD: tách rõ *Chương III – Hợp đồng lao động* và *Chương VIII – Kỷ luật lao động*).
2. **Sắp xếp theo thứ tự logic trên đồ thị:**
   - Điều kiện / Thủ tục (VD: *Điều 36* / *Điều 122*) $\rightarrow$ Hành vi vi phạm (*Điều 39* / *Điều 125*) $\rightarrow$ Hệ quả / Bồi thường (*Điều 41* / *Điều 46*).
3. **Gắn nhãn vai trò rõ ràng:** `[ĐIỀU LUẬT CHÍNH]`, `[ĐIỀU LUẬT ĐƯỢC DẪN CHIẾU TỪ ĐIỀU X]`, `[ĐIỀU LIỀN KỀ]` để `llama3.1:8b` đọc hiểu đúng quan hệ nhân – quả khi lập luận **IRAC**.

---

## 4. Điểm mạnh & Điểm cần lưu ý của Phương án

| Khía cạnh | Đánh giá |
| :--- | :--- |
| **Độ chính xác trích dẫn** | **Rất cao** — Luôn bảo toàn 100% nguyên văn điều luật, số khoản, thời hạn và mức bồi thường. |
| **Giải quyết Cross-Reference** | Tự động lôi về đầy đủ các điều phụ thuộc mà tìm kiếm từ khóa/vector đơn thuần thường làm rớt. |
| **Tốc độ & Chi phí** | Không tốn chi phí API LLM để build đồ thị; bước duyệt đồ thị NetworkX chỉ mất **< 10 ms** trên RAM. |
| **Tính mở rộng (`src/`)** | Khớp 100% với kiến trúc `src/` hiện có; dễ dàng cắm thêm mô hình khác vào `src/retrievers/` để benchmark trên `04_benchmark.ipynb`. |
| **Hạn chế cần chú ý** | Các điều luật rất dài (> 2,000 ký tự) có thể bị cắt bớt khi qua `CrossEncoder(max_length=512)`; về lâu dài có thể bổ sung thêm node `Clause` (Khoản) từ trường `clauses` trong JSON để chấm điểm chi tiết hơn. |

---

## 5. Lộ trình áp dụng trực tiếp vào cấu trúc `src/` hiện tại

1. **Bước 1 — Đồng bộ dữ liệu Vector DB cho đủ 909 điều:**
   - Chạy `python scripts/build_indexes.py --vector` (hiện `bm25_index.pkl` và `legal_kg.pkl` đã có đủ 909 điều).
2. **Bước 2 — Nâng cấp 3 file trong `src/` (không cần sửa `pipeline.py` hay `stores/vector_store.py`):**
   - `src/stores/graph_store.py`: Thêm hàm lọc Hub `Concept`, truy vấn cạnh `NEXT_IN_CHAPTER` / `HAS_CONCEPT` có trọng số (hoặc `personalized_pagerank`).
   - `src/retrievers/graph.py`: Bổ sung `ActorBonus`, đa cạnh mở rộng và ngưỡng lọc nhiễu sau Rerank.
   - `src/generation/formatter.py`: Nâng cấp `ContextFormatter.format()` gom nhóm theo Chương và sắp xếp theo mạch đồ thị.
3. **Bước 3 — Đánh giá đối sánh trên `notebooks/04_benchmark.ipynb`:**
   - So sánh trực tiếp 3 cấu hình: `DenseRetriever` (Normal) vs `HybridRetriever` (Hard) vs `Legal Hybrid KG2RAG` trên cùng bộ câu hỏi Lao động & Dân sự.
