# Prompt tạo Slide thuyết trình `MY_LEGAL_AI` bằng Canva AI (17 Slide: 2 Bìa + 15 Nội dung)

Tài liệu này được thiết kế dựa trên việc quan sát trực tiếp cấu trúc, hệ màu, bố cục và mật độ thông tin của bộ slide mẫu `SLIDE_Bao_cao_tong_hop.pdf` (14 trang, phong cách học thuật HUST Navy & Crimson), đồng thời chuyển hóa toàn bộ nội dung sang dự án **`MY_LEGAL_AI`** với số liệu khớp 100% từ báo cáo và `verified_metrics.json`.

---

## Phần 1: Tóm tắt Hệ nhận diện & Quy chuẩn Trình bày (học từ Slide mẫu)

| Yếu tố thiết kế | Quy chuẩn rút ra từ `SLIDE_Bao_cao_tong_hop.pdf` |
| :--- | :--- |
| **Tỷ lệ & số slide** | **16:9 Widescreen** · Tổng **17 slide**: Slide 1 (Bìa mở đầu) + Slide 2–16 (15 slide nội dung) + Slide 17 (Bìa kết thúc). |
| **Màu Navy chủ đạo `#06305A`** | Thanh header trên cùng, tiêu đề chính, số KPI lớn, header bảng biểu, hộp nhấn tối màu, họa tiết chấm halftone trang bìa, cột trái trang kết thúc. |
| **Màu Đỏ Crimson `#C01824`** | Nhãn viên thuốc (pill badge) góc trên trái, đường kẻ mảnh dưới header, micro-label (kicker) chữ in hoa, gạch đầu cột nhấn 3 trụ cột, thanh kẻ chân trang, khẩu hiệu bìa, chữ `THANK YOU!`. |
| **Màu Xanh băng `#EBF1F6`** | Khung callout bo góc (tóm tắt bài toán, điểm mấu chốt, lý do chọn, phát hiện chính, khuyến nghị). |
| **Màu Xám lạnh `#F3F5F8`** | Thẻ KPI, lưới thẻ 2×2, thẻ Hạn chế / Hướng phát triển, khung mô phỏng các pha hệ thống. |
| **Nền & chữ** | Nền trắng tinh `#FFFFFF` (nhiều khoảng trắng thở) · Chữ nội dung xám đậm `#1E293B` · Chú thích nguồn xám nhạt `#64748B`. |
| **Phông chữ gợi ý** | Không chân (Sans-serif) hỗ trợ tốt tiếng Việt: `Be Vietnam Pro` (khuyến nghị) hoặc `Open Sans` / `Montserrat`. |
| **Khung cố định (Slide 2–16)** | • **Header:** Thanh ngang full-width `#06305A`, trái là pill đỏ `#C01824` ghi tên chương/mục in hoa, phải là số trang `X / 17` chữ trắng; ngay dưới là đường kẻ ngang đỏ mỏng `#C01824`.<br>• **Tiêu đề:** 1 dòng đậm `#06305A`, viết dạng **thông điệp chính (action headline)**.<br>• **Footer:** 1 dòng nguồn nhỏ màu `#64748B` (`Nguồn: ...`) ngay phía trên góc trái logo trường/đơn vị + thanh kẻ ngang `#C01824` kéo dài sang mép phải. |
| **Kỷ luật bố cục** | Không viết đoạn văn dài. Mỗi gạch đầu dòng tối đa 1–2 dòng ngắn, làm nổi bật con số. Luân phiên bố cục (thẻ KPI, 2 cột, bảng gọn, lưới 2×2, lưu đồ ngang, biểu đồ cột/đường/scatter) để 15 slide nội dung không bị lặp đơn điệu. |

---

## Phần 2: Master Prompt Đầy đủ cho Canva AI (Copy–Paste trực tiếp)

> Sao chép toàn bộ nội dung bên trong khối dưới đây và dán vào **Canva AI** (hoặc dùng Phần 3 trước nếu ô nhập bị giới hạn ký tự, sau đó dán từng slide từ Phần 2 để AI tinh chỉnh chi tiết).

````text
Hãy thiết kế một bài thuyết trình học thuật bằng tiếng Việt gồm CHÍNH XÁC 17 slide (tỷ lệ 16:9 Widescreen): Slide 1 là bìa mở đầu, Slide 2 đến Slide 16 là 15 slide nội dung, Slide 17 là bìa kết thúc. Chủ đề: Dự án MY_LEGAL_AI — Hệ thống Hỏi – Đáp và Phân tích Tình huống Pháp lý Việt Nam dựa trên Đồ thị Tri thức (Legal Hybrid GraphRAG × KG2RAG + Lập luận IRAC cục bộ).

=== HỆ NHẬN DIỆN THỊ GIÁC & QUY TẮC BẮT BUỘC ===
1. Bảng màu cố định:
   - Xanh Navy chủ đạo: #06305A (thanh header trên cùng, tiêu đề chính, số KPI lớn, header bảng, hộp nhấn tối màu, họa tiết chấm halftone bìa đầu, cột trái bìa cuối).
   - Đỏ Crimson nhấn: #C01824 (nhãn pill chương góc trên trái, đường kẻ ngang mảnh dưới header, micro-label in hoa, vạch nhấn đầu cột, thanh kẻ chân trang, khẩu hiệu bìa, chữ "THANK YOU!").
   - Xanh băng nhạt: #EBF1F6 (hộp callout bo góc nhấn mạnh bối cảnh/điểm mấu chốt/phát hiện chính).
   - Xám lạnh rất nhạt: #F3F5F8 (thẻ KPI, thẻ lưới 2×2, khung Hạn chế/Hướng phát triển, khung 3 pha).
   - Nền slide: Trắng tinh #FFFFFF (giữ nhiều khoảng trắng thoáng).
   - Chữ nội dung: #1E293B; Chú thích nguồn chân trang: #64748B.
2. Phông chữ: Sans-serif hiện đại, hỗ trợ đầy đủ dấu tiếng Việt (ưu tiên Be Vietnam Pro, Open Sans hoặc Montserrat). Cỡ chữ rõ ràng khi chiếu hội trường: tiêu đề 24–26pt đậm, kicker 10–11pt in hoa đậm đỏ, nội dung 13–15pt, số KPI 26–32pt đậm Navy, nguồn 9–10pt xám.
3. Khung cố định (Chrome) trên TẤT CẢ 15 slide nội dung (Slide 2–16):
   - Header trên cùng: Thanh ngang full-width màu #06305A. Bên trái đặt nhãn bo tròn kiểu viên thuốc (pill badge) nền #C01824 chữ trắng in hoa ghi tên chương/mục. Bên phải ghi số trang dạng "X / 17" màu trắng. Ngay sát dưới thanh Navy là một đường kẻ ngang mỏng màu #C01824 chạy hết chiều rộng.
   - Tiêu đề slide: 1 dòng in đậm màu #06305A viết dưới dạng thông điệp hành động (action headline).
   - Footer: Góc dưới trái đặt 1 dòng nguồn nhỏ màu #64748B ("Nguồn: ..."), ngay dưới là vị trí logo đơn vị/trường ([LOGO HUST / ĐƠN VỊ]) nối tiếp bởi một thanh kẻ ngang màu #C01824 kéo dài sang mép phải.
4. Quy tắc trình bày:
   - Tuyệt đối không viết đoạn văn dài; ưu tiên gạch đầu dòng ngắn (tối đa 1–2 dòng), bảng tối giản, sơ đồ luồng, thẻ KPI và biểu đồ sắc nét.
   - Giữ nguyên 100% các con số khoa học dưới đây, KHÔNG tự bịa thêm số liệu.
   - Dùng dấu phẩy cho phần thập phân tiếng Việt (ví dụ: 86,13%; 0,85) khi hợp ngữ cảnh.

=== NỘI DUNG CHI TIẾT 17 SLIDE ===

---
SLIDE 1 / 17 (BÌA MỞ ĐẦU)
Bố cục: Nền trắng #FFFFFF. Góc phải và nửa phải có họa tiết vòng tròn chấm halftone lớn bằng màu xanh Navy #06305A (giống bìa slide học thuật HUST). Không có thanh header/footer nội dung.
- Góc trên trái: [LOGO TRƯỜNG ĐẠI HỌC / ĐƠN VỊ — VD: HUST · SoICT]
- Dòng đơn vị nhỏ phía dưới logo: DỰ ÁN NGHIÊN CỨU VÀ TRIỂN KHAI HỆ THỐNG TRỢ LÝ PHÁP LÝ VIỆT NAM
- Tiêu đề lớn đậm màu #06305A: HỆ THỐNG HỎI – ĐÁP VÀ PHÂN TÍCH TÌNH HUỐNG PHÁP LÝ VIỆT NAM (MY_LEGAL_AI)
- Phụ đề đậm vừa màu #06305A: (Legal Hybrid GraphRAG × KG2RAG + Lập luận IRAC cục bộ)
- Dòng phạm vi xám đậm: Bộ luật Dân sự 2015 (91/2015/QH13) & Bộ luật Lao động 2019 (45/2019/QH14)
- Khối thông tin tác giả (căn trái gọn):
  • Sinh viên thực hiện: [Họ và tên] — MSSV: [Mã số]
  • Giảng viên hướng dẫn: [Tên GVHD]
  • Mã nguồn / Demo: [URL GitHub / Demo nếu có]
  • Hà Nội, tháng 12/2026
- Góc dưới trái (chữ đỏ #C01824 in hoa đậm): ONE LOVE. ONE FUTURE. (hoặc [KHẨU HIỆU ĐƠN VỊ])

---
SLIDE 2 / 17
Pill badge: BỨC TRANH TỔNG QUAN
Tiêu đề: Tổng quan MY_LEGAL_AI: Trợ lý Pháp lý Việt Nam dựa trên Đồ thị Tri thức & IRAC
Bố cục: (1) Hộp callout bo góc nền #EBF1F6 toàn chiều rộng phía trên; (2) Dải 5 thẻ KPI nền #F3F5F8 nằm ngang ở giữa; (3) 3 cột tóm tắt phía dưới, trên đầu mỗi cột có một đường kẻ ngang đỏ #C01824.
Nội dung:
- Hộp #EBF1F6 (kicker đỏ: BÀI TOÁN VÀ GIẢI PHÁP):
  • LLM thuần hay bị ảo giác trích dẫn, nhầm văn bản hết hiệu lực và đứt gãy viện dẫn chéo trong vụ việc nhiều điều luật.
  • MY_LEGAL_AI kết hợp truy xuất lai + Đồ thị Tri thức + llama3.1:8b sinh lập luận IRAC, vận hành 100% cục bộ trên BLDS 2015 & BLLĐ 2019.
- 5 thẻ KPI (#F3F5F8):
  1. "909 Điều" — 2.365 Khoản, 100% active
  2. "4 Thế hệ" — 7 cấu hình đối sánh
  3. "3.489 Đỉnh" — 10.576 cạnh KG cấu trúc
  4. "700 Ca" — 400 chuẩn + 300 khó
  5. "IRAC Cục bộ" — llama3.1:8b + BGE-M3 FP16
- 3 cột dưới (mỗi cột có vạch đỏ #C01824 phía trên):
  • Kho luật sạch KCS 100%: Chuẩn hóa Unicode NFC, ẩn danh PII, Schema 24 trường, kiểm tra SHA-256 0 lỗi.
  • GraphRAG & KG2RAG: Weighted PPR lan truyền cấp Khoản chống cắt cụt 512 tok; PA1/PA2 + Margin Pruning.
  • Lập luận IRAC minh bạch: Gắn nhãn vai trò đồ thị, phân cấp Chương/Khoản, phân biệt rõ chủ thể pháp lý.
Nguồn: Báo cáo MY_LEGAL_AI, Tóm tắt & Mục 1.1, 4.1

---
SLIDE 3 / 17
Pill badge: CHƯƠNG 1 · MỤC TIÊU VÀ BÀI TOÁN
Tiêu đề: Chương 1: 4 Câu hỏi Nghiên cứu (RQ1–RQ4) và Phát biểu Bài toán 2 Pha
Bố cục: Chia 2 cột. Cột trái (52%) gồm danh sách RQ1–RQ4 phía trên và dải 3 thẻ thước đo nền #F3F5F8 phía dưới. Cột phải (48%) là 1 hộp lớn bo góc nền #EBF1F6.
Nội dung:
- Cột trái trên (kicker đỏ: 4 CÂU HỎI NGHIÊN CỨU XUYÊN SUỐT):
  • RQ1 · Naive → Hybrid: Bảo toàn Điều luật + BM25 + BGE-M3 + RRF + Cross-Encoder cải thiện truy xuất ra sao?
  • RQ2 · Weighted PPR: Đồ thị cấu trúc + bung cấp Khoản giải quyết viện dẫn chéo & cắt cụt 512 tok thế nào?
  • RQ3 · KG2RAG cải tiến: Hybrid Seed, PA1/PA2 & Margin Pruning khắc phục siêu cụm và orig_break ra sao?
  • RQ4 · Đánh đổi cục bộ: Cân bằng Chính xác – Độ trễ giữa nhánh phẳng và đồ thị khi chạy cục bộ?
- Cột trái dưới (kicker đỏ: 3 NHÓM THƯỚC ĐO TRỌNG TÂM — 3 thẻ #F3F5F8):
  1. "FullSet@K" — Tỷ lệ đủ 100% điều vàng
  2. "Recall & MRR" — Độ phủ & hạng đầu
  3. "NDCG & ms" — Xếp hạng bậc & độ trễ
- Cột phải (hộp #EBF1F6, kicker đỏ: PHÁT BIỂU BÀI TOÁN HÌNH THỨC 2 PHA):
  • Đầu vào: Kho luật đang có hiệu lực D (N = 909 điều, status="active") và câu hỏi tự nhiên q.
  • Pha 1 — Truy xuất (Legal Retrieval): Tìm danh sách có thứ tự R_K(q) ⊂ D (K ∈ {3, 5, 10}) tối đa hóa độ bao phủ tập điều vàng G(q) gồm cả điều chính & điều dẫn chiếu.
  • Pha 2 — Sinh lập luận (IRAC Generation): Sinh phản hồi từ (q, R_K(q)) theo 4 bước Issue – Rule – Application – Conclusion, phân biệt rạch ròi NLĐ vs NSDLĐ.
  • Ràng buộc triển khai: Vận hành 100% cục bộ, độ trễ truy vấn hợp lý.
Nguồn: Báo cáo, Mục 1.2–1.3 và 4.3

---
SLIDE 4 / 17
Pill badge: CHƯƠNG 2 · CƠ SỞ LÝ THUYẾT
Tiêu đề: 3 Điểm nghẽn Pháp lý Việt Nam và Đối sánh các Kiến trúc Graph-based RAG
Bố cục: Hộp xanh băng #EBF1F6 ngang phía trên; phía dưới chia 2 cột: Trái (42%) liệt kê 3 điểm nghẽn; Phải (58%) là bảng so sánh 5 dòng (header #06305A) và 1 hộp tối màu bo góc #06305A chữ trắng ở dưới bảng.
Nội dung:
- Hộp #EBF1F6 (kicker đỏ: GIỚI HẠN CỦA RAG PHẲNG):
  RAG phẳng xếp hạng độc lập từng đoạn rời rạc, dễ đứt gãy liên kết viện dẫn chéo, nhầm chủ thể và làm cắt cụt điều luật dài.
- Cột trái (kicker đỏ: 3 ĐIỂM NGHẼN CỐT LÕI):
  • 1. Đứt gãy tham chiếu chéo: Bắt được Điều 41 nhưng dễ sót điều dẫn chiếu/liền kề (Điều 36, 34, 46 BLLĐ 2019).
  • 2. Nhầm chủ thể đối xứng: Điều 40 (người lao động) vs Điều 41 (người sử dụng lao động) câu chữ gần giống dễ bị llama3.1:8b gán sai chế tài.
  • 3. Cắt cụt 512 token: Cross-Encoder (bge-reranker-v2-m3) cắt cụt các điều dài 5–10 khoản (>1.500–1.800 ký tự).
- Cột phải (bảng gọn, header #06305A, 4 cột: Phương pháp | Chi phí đồ thị | Bảo toàn nguyên văn | Viện dẫn chéo):
  • Flat RAG (Dense/Hybrid) | Không có | Cao (nếu chia theo Điều) | Kém
  • Microsoft GraphRAG | Rất cao (LLM toàn kho) | Thấp (bản tóm tắt) | Trung bình
  • LightRAG | TB – Cao (LLM) | Trung bình | Trung bình
  • KG2RAG gốc | Thấp – TB | Cao | Khá (dễ siêu cụm)
  • Đề xuất (PPR + KG2 cải tiến) | Rất thấp (Regex/Meta) | Tuyệt đối 100% | Rất cao
- Hộp nhấn tối màu #06305A chữ trắng dưới bảng:
  Đề xuất kết hợp Đồ thị cấu trúc xác định (0 chi phí LLM) + KG2RAG cải tiến (IDF/Louvain/Margin), tối ưu cho LLM 8B cục bộ.
Nguồn: Báo cáo, Mục 2.1–2.3, Bảng 2.1

---
SLIDE 5 / 17
Pill badge: CHƯƠNG 3 · KIẾN TRÚC HỆ THỐNG
Tiêu đề: Chương 3: Kiến trúc Module hóa LegalRAGPipeline và Lộ trình 4 Thế hệ
Bố cục: Hộp xanh băng #EBF1F6 phía trên; giữa là lưới 2×2 thẻ bo góc #F3F5F8; dưới cùng là dải 4 thẻ tối màu #06305A chữ trắng (mô phỏng bố cục 4 mốc tiến hóa).
Nội dung:
- Hộp #EBF1F6 (kicker đỏ: ĐIỂM MẤU CHỐT KIẾN TRÚC):
  Thiết kế hướng giao diện xoay quanh 3 lớp trừu tượng BaseChunker, BaseGraphStore, BaseRetriever → hoán đổi công bằng 4 thế hệ truy xuất trên cùng một pipeline.
- Lưới 2×2 thẻ #F3F5F8:
  • Pha 1 · Offline Multi-Indexing: Dựng chroma (1.745 mảnh), chroma_1 (909 điều), BM25Store, legal_kg.pkl (3.489 đỉnh) và triplets.json.
  • Pha 2 · Online Retrieval: Luôn lọc cứng status="active"; nạp mô hình BGE-M3 & Reranker qua Singleton FP16 trên GPU.
  • Pha 3 · ContextFormatter: Tự động gắn nhãn [ĐIỀU LUẬT CHÍNH], [DẪN CHIẾU], [MỞ RỘNG PPR] kèm phân cấp Chương/Khoản.
  • Pha 4 · Ollama IRAC: llama3.1:8b cục bộ (T = 0,2; num_ctx = 8192) sinh lập luận 4 phần bám sát ngữ cảnh.
- Kicker đỏ nhỏ phía trên dải dưới: Lộ trình tiến hóa 4 thế hệ truy xuất (BaseRetriever):
- 4 thẻ Navy #06305A chữ trắng:
  1. "Thế hệ 1" — Naive Dense (500 ký tự, Cosine)
  2. "Thế hệ 2" — Hybrid RAG (Article + BM25 + RRF + CE)
  3. "Thế hệ 3" — Weighted PPR (KG cấu trúc + Clause)
  4. "Thế hệ 4" — KG2RAG Cải tiến (Bộ ba + PA1/PA2 + Margin)
Nguồn: Báo cáo, Mục 3.1, Hình 3.1

---
SLIDE 6 / 17
Pill badge: CHƯƠNG 3 · THẾ HỆ 1 & 2
Tiêu đề: Từ Naive Dense (500 ký tự) đến Hybrid RAG Bảo toàn Cấu trúc Điều luật
Bố cục: Chia 2 cột cân đối. Trái (55%): Bảng đối sánh 4 dòng + hộp xanh băng ví dụ RRF. Phải (45%): Sơ đồ luồng 4 bước dọc của Hybrid RAG + thẻ lưu ý viền/chữ đỏ nhạt phía dưới.
Nội dung:
- Cột trái trên (bảng gọn, header #06305A: Tiêu chí | Naive Dense | Hybrid RAG):
  • Phân đoạn | Cố định 500 ký tự (overlap 50) → 1.745 mảnh | Bảo toàn 1 Điều = 1 đoạn → 909 đoạn
  • Truy xuất | Dense Cosine (BAAI/bge-m3) | BM25 (underthesea, Top-20) + Dense (Top-20)
  • Hợp nhất | Không có | RRF (k_rrf = 60, không phụ thuộc thang đo)
  • Tái xếp hạng | Không có | Cross-Encoder (bge-reranker-v2-m3, Top-10)
- Cột trái dưới (hộp #EBF1F6, kicker đỏ: VÍ DỤ HỢP NHẤT RRF):
  Điều 41 đứng hạng 1 BM25 + hạng 3 Dense → 1/(60+1) + 1/(60+3) = 0,0323.
  Vượt xa điều nhiễu chỉ đứng hạng 1 một kênh đơn lẻ (0,0164).
- Cột phải trên (sơ đồ luồng 4 khối nối mũi tên từ trên xuống, nền #F3F5F8):
  [1. Tách từ ghép & BM25 Top-20] + [Dense bge-m3 Top-20]
  → [2. Hợp nhất RRF (k = 60)]
  → [3. Lấy Top-10 ứng viên]
  → [4. Cross-Encoder (512 tok) → Top-K]
- Cột phải dưới (hộp #EBF1F6 có vạch trái đỏ #C01824):
  2 GIỚI HẠN CÒN LẠI (MỞ SANG THẾ HỆ 3):
  • Vẫn xét từng điều độc lập → dễ sót điều dẫn chiếu chéo.
  • Điều dài nhiều khoản vẫn bị cắt cụt ở giới hạn 512 token.
Nguồn: Báo cáo, Mục 3.2, Thuật toán 1

---
SLIDE 7 / 17
Pill badge: CHƯƠNG 3 · ĐỒ THỊ TRI THỨC
Tiêu đề: Đồ thị Tri thức Cấu trúc Pháp lý: 3.489 Đỉnh và 10.576 Cạnh Xác định
Bố cục: Chia 2 cột (giống kiểu Trang 6 mẫu). Trái (48%): Bảng tổng hợp 5 đỉnh & 6 cạnh + hộp xanh băng lý do thiết kế. Phải (52%): Sơ đồ lược đồ quan hệ 5 loại đỉnh ở trên + biểu đồ cột ngang Top-5 điều được viện dẫn nhiều nhất ở dưới (hoặc chừa khung chèn ảnh fig_kg_structure.png).
Nội dung:
- Cột trái trên (bảng gọn, header #06305A):
  • 5 Loại đỉnh (Tổng: 3.489): Clause (2.360) · Article (909) · Concept (174) · Chapter (44) · Law (2)
  • 6 Loại cạnh (Tổng: 10.576): HAS_CONCEPT (6.180) · HAS_CLAUSE (2.360) · PART_OF_CHAPTER (907) · NEXT_IN_CHAPTER (863) · REFERENCES (220) · PART_OF_LAW (46)
- Cột trái dưới (hộp #EBF1F6, kicker đỏ: TẠI SAO KHÔNG DÙNG LLM DỰNG ĐỒ THỊ?):
  • Tận dụng trực tiếp cây phân cấp sẵn có + Regex trích xuất viện dẫn.
  • Chi phí cực thấp, 0 ảo giác thực thể, bảo toàn tuyệt đối 100% nguyên văn điều khoản.
  • Đồ thị cơ sở 1-hop chỉ có 1.129 đỉnh; mở rộng thêm 2.360 đỉnh Clause để chống cắt cụt 512 token.
- Cột phải trên (sơ đồ lược đồ gọn): Law ← Chapter ← Article ↔ Article (NEXT_IN_CHAPTER, REFERENCES); Article → Concept; Article → Clause.
- Cột phải dưới (biểu đồ cột ngang Navy #06305A, tiêu đề: Top-5 Điều có in-degree REFERENCES cao nhất):
  • Điều 236 BLDS 2015: 7
  • Điều 3 BLDS 2015: 6
  • Điều 188 BLLĐ 2019: 6
  • Điều 36 BLLĐ 2019: 5
  • Điều 169 BLLĐ 2019: 4
Nguồn: Báo cáo, Mục 3.3.1, Bảng 3.1–3.3 & Hình 4.4

---
SLIDE 8 / 17
Pill badge: CHƯƠNG 3 · THẾ HỆ 3 (WEIGHTED PPR)
Tiêu đề: Weighted PPR Clause-Level GraphRAG: Lan truyền Đồ thị & Tái xếp hạng cấp Khoản
Bố cục: Trên-dưới. Nửa trên là sơ đồ lưu đồ 6 bước nằm ngang (nền #F3F5F8, bước 1 và 6 tô #EBF1F6). Nửa dưới chia 2 cột: Trái là 3 điểm công thức trọng tâm; Phải là hộp xanh băng #EBF1F6 giải thích Bung cấp Khoản & Tự động nâng cấp Điều.
Nội dung:
- Sơ đồ lưu đồ 6 bước ngang:
  (1) Hybrid Seed (5 điều, no-rerank) → (2) Weighted PPR (α = 0,85, +8 điều) → (3) Bung cấp Khoản (Điều ≥ 2 khoản) → (4) Cross-Encoder + Min-Max Fusion → (5) Gom & Nâng cấp Điều (θ = 0,55) → (6) Format phân cấp & IRAC
- Dưới trái (kicker đỏ: CƠ CHẾ TRỌNG SỐ & HỢP NHẤT):
  • Trọng số cạnh PPR (chỉ chạy trên Article + Concept): REFERENCES 1,0 (ngược 0,6) · NEXT_IN_CHAPTER 0,4 · HAS_CONCEPT theo Log-IDF ∈ [0,2; 1,0] (kìm nhãn phổ biến như dan_su, tai_san).
  • Giải PPR: p = α·Pᵀ·p + (1 − α)·v_seed với α = 0,85.
  • Chuẩn hóa Min-Max & Trộn: S_final = 0,85·S̃_rerank + 0,15·S̃_PPR (thay cộng thô tránh triệt tiêu tín hiệu đồ thị).
- Dưới phải (hộp #EBF1F6, kicker đỏ: BUNG KHOẢN & NÂNG CẤP TỰ ĐỘNG):
  • Khắc phục độ thưa của 220 cạnh REFERENCES (<0,25 cạnh/điều) bằng cách khai thác đồng thời 863 NEXT + 6.180 CONCEPT.
  • Tách ứng viên xuống cấp Clause giúp Cross-Encoder đọc trọn vẹn từng khoản (tránh cắt cụt 512 tok).
  • Quy tắc Promotion: Nếu ≥ 2 khoản cùng Điều đạt S̃_rerank ≥ 0,55 → tự động gộp nguyên văn cả Điều; ngược lại giữ 1 khoản cao điểm nhất để tối ưu slot top_k.
Nguồn: Báo cáo, Mục 3.3.2–3.3.3, Thuật toán 2

---
SLIDE 9 / 17
Pill badge: CHƯƠNG 3 · THẾ HỆ 4 (KG2RAG CẢI TIẾN)
Tiêu đề: Cải tiến KG2RAG trên Đồ thị Bộ ba Pháp lý (1.893 Bộ ba / 868 Điều)
Bố cục: Hộp callout #EBF1F6 toàn chiều rộng phía trên; phía dưới là lưới 2×2 gồm 4 thẻ bo góc nền #F3F5F8 có đánh số đậm Navy #06305A và nhãn đỏ #C01824.
Nội dung:
- Hộp #EBF1F6 (kicker đỏ: 2 ĐIỂM NGHẼN CỦA KG2RAG NGUYÊN BẢN TRÊN LUẬT VIỆT):
  1) Thực thể phổ biến ("người lao động", "tài sản") đóng vai trò đỉnh Hub kéo hàng chục điều khác chủ đề thành 1 siêu cụm WCC tràn 512 token.
  2) Cơ chế dừng cứng orig_break làm ngắt vòng lặp và bỏ mất chính cụm hạng 1 nếu số điều > K.
- Lưới 2×2 (4 cải tiến):
  • 01 · HYBRID SEED: Thay Dense thuần bằng BM25 + Dense RRF (K_seed = 12), ngăn điều luật vàng rớt ngay từ đầu vào trước khi mở rộng 1-hop.
  • 02 · PA1 (hub_louvain_mst): Tách tạm đỉnh Hub theo số điều luật khác nhau (doc_deg ≥ max(6, |V|/5)), chia siêu cụm bằng Louvain (γ = 1,2) + MST; giới hạn đại diện Tầng 1 (max_repr_docs = 6).
  • 03 · PA2 (tag_rel_graph): Đổi tên Hub theo ngữ cảnh nhãn IDF ("hub::best_tag"), trọng số cạnh bám truy vấn (α = 1,0; β_rel = 0,35; γ_tag = 0,35), cấm cạnh cầu nối "query" đi qua Hub.
  • 04 · MARGIN PRUNING (margin_rerank): Chấm lô 1 lần lấy điểm lai 0,75·S_CE + 0,25·S_cluster; lọc theo ngưỡng biên động θ(C) = max(τ_min, r·s_max) loại điều "ăn ké" (r=0,55/0,65; τ=0,10/0,15).
Nguồn: Báo cáo, Mục 3.4, Thuật toán 3

---
SLIDE 10 / 17
Pill badge: CHƯƠNG 4 · DỮ LIỆU & TIỀN XỬ LÝ
Tiêu đề: Chương 4: Chuẩn hóa 909 Điều luật Hiện hành, Ẩn danh PII và Kiểm định KCS 100%
Bố cục: Chia 2 cột (kiểu Trang 6 mẫu). Trái (50%): Bảng thống kê kho luật (header #06305A) + hộp xanh băng #EBF1F6 về 7 bước tiền xử lý & KCS. Phải (50%): Sơ đồ luồng pipeline 4 nguồn dữ liệu → lọc 3.938 mẫu → bộ dữ liệu sạch (hoặc chừa khung chèn so_do_tien_xu_ly.png / fig_corpus_distribution.png).
Nội dung:
- Cột trái trên (kicker đỏ: KHO LUẬT ĐANG CÓ HIỆU LỰC — 100% SHA-256 TOÀN VẸN):
  Bảng 4 cột (Bộ luật | Điều | Khoản | Số từ):
  • BLDS 2015 (91/2015/QH13) | 689 | 1.683 | 74.086 (2,20 MB)
  • BLLĐ 2019 (45/2019/QH14) | 220 | 682 | 38.359 (1,02 MB)
  • Tổng cộng (44 Chương) | 909 | 2.365 | 112.445 (3,22 MB)
- Cột trái dưới (hộp #EBF1F6, kicker đỏ: 7 BƯỚC TIỀN XỬ LÝ & KCS):
  • Loại bỏ BLDS 1995 hết hiệu lực (VBPL 9683 → 95942).
  • 7 bước: Unicode NFC → khử HTML → phân cấp Phần–Điểm → ẩn danh PII (SĐT/Email/CCCD) → gán nhãn → trích chiếu chéo → Schema 24 trường + SHA-256.
  • Kiểm định validate_dataset.py (6 bài test): PASS 100%, 0 lỗi.
- Cột phải (sơ đồ luồng dọc 4 nguồn → dữ liệu chuẩn):
  • Nguồn chính thống: (1) VBPL Item 95942 · (2) Công báo & Wikisource · (3) Thư Viện Pháp Luật (Parquet 2021–2026) · (4) Bản án TAND Tối cao (2020–2025).
  • Sàng lọc & hợp nhất: Pool 3.938 mẫu thực tế → 800 chuẩn hóa (400 hỏi–đáp + 200 đa tình tiết + 200 bản án) + 300 cân bằng (150 DS + 150 LĐ) → 1.243 tình huống sạch.
Nguồn: Báo cáo, Mục 4.1, Bảng 4.1–4.2 & Hình 4.1–4.3

---
SLIDE 11 / 17
Pill badge: CHƯƠNG 4 · THIẾT LẬP THỰC NGHIỆM
Tiêu đề: Hai Bộ Benchmark (400 Chuẩn / 300 Khó) và 7 Cấu hình Truy xuất Đối sánh
Bố cục: Chia 2 cột. Trái (45%): 2 thẻ KPI đối chiếu đặt cạnh nhau phía trên (#F3F5F8) + 1 hộp xanh băng #EBF1F6 mô tả ngăn xếp cục bộ phía dưới. Phải (55%): Bảng 7 phương pháp đối sánh (header #06305A).
Nội dung:
- Cột trái trên (2 thẻ #F3F5F8 đặt song song):
  • Thẻ 1 — "400 Ca Chuẩn": tinh_huong_400_de.json · 1–3 điều (TB 1,46 điều/ca) · 257 LĐ, 142 DS, 1 liên ngành.
  • Thẻ 2 — "300 Ca Khó": tinh_huong_300_kho.json · 3–22 điều (TB 5,08 điều/ca) · 1.525 nhãn (1.259 chính + 266 dẫn chiếu), 25 ca liên luật.
- Cột trái dưới (hộp #EBF1F6, kicker đỏ: MÔI TRƯỜNG & ĐỘ ĐO CỤC BỘ):
  • Embedding: BAAI/bge-m3 (FP16, batch 16, Cosine).
  • Reranker: bge-reranker-v2-m3 (FP16, max_length = 512).
  • Lưu trữ: ChromaDB + BM25Okapi (underthesea) + NetworkX.
  • LLM: Ollama llama3.1:8b (T = 0,2; num_ctx = 8192).
  • Độ đo tại K ∈ {3, 5, 10}: Full@K, Recall@K, Prec/F1, MRR@K, NDCG@K, Latency (ms).
- Cột phải (bảng 7 cấu hình, header #06305A: # | Phương pháp | Cơ chế chính):
  1. Naive Dense | chroma (1.745 chunks 500/50), Cosine
  2. Hybrid RAG | chroma_1 (909 điều) + BM25 + RRF + CE
  3. Weighted PPR GraphRAG | Seed 5, PPR α=0,85, +8 điều, bung Khoản
  4. KG2 Baseline (orig_break) | Seed Dense 12, WCC+MST, dừng cứng
  5. KG2 Control (Flat) | Seed Hybrid 12, 1-hop, CE phẳng
  6. KG2 PA1 (Louvain) | Hybrid 12, tách Hub Louvain + Margin
  7. KG2 PA2 (TagRel) | Hybrid 12, Hub::tag + IDF + Margin
Nguồn: Báo cáo, Mục 4.1.4 & 4.2–4.3, Bảng 4.3–4.4

---
SLIDE 12 / 17
Pill badge: CHƯƠNG 5 · KẾT QUẢ 400 TÌNH HUỐNG CHUẨN
Tiêu đề: Kết quả trên 400 Tình huống Chuẩn: Hybrid & KG2 Cải tiến Bứt phá (RQ1, RQ3)
Bố cục: Chia 2 cột (kiểu Trang 9 mẫu). Trái (42%): Điểm nhấn RQ1 ở trên + hộp xanh băng #EBF1F6 nhấn mạnh đỉnh KG2 Control và cú nhảy của PA1/PA2. Phải (58%): Biểu đồ cột nhóm so sánh 7 phương pháp tại K = 5 (hoặc khung chèn ảnh fig_eval_400_comparison.png).
Nội dung:
- Cột trái trên (kicker đỏ: BƯỚC NHẢY RQ1: NAIVE → HYBRID RAG):
  • Recall@3: 76,63% → 82,00% (+5,37 điểm %)
  • MRR@5: 80,70% → 86,52% (+5,82 điểm %)
  • NDCG@5: 77,50% → 82,06% (+4,56 điểm %)
  • Loại bỏ trùng mảnh & nhiễu chéo bộ luật.
- Cột trái dưới (hộp #EBF1F6, kicker đỏ: ĐỈNH TOÀN BẢNG & CỨU NGUY KG2RAG):
  • KG2 Control dẫn đầu mọi mốc: Recall@5 86,13% · Recall@10 90,46% · Full@10 86,00% · MRR@10 87,01% · NDCG@10 83,97%.
  • KG2 Baseline thấp nhất (71,46% Rec@5; 62,00% Full@5) do siêu cụm & dừng cứng.
  • PA1 bứt phá +13,37% Rec@5 (84,83%) và +16,25% Full@5 (78,25%).
  • PA2 đạt MRR@5 85,57% (+13,65%), gọn cụm hơn PA1 (9,32 vs 13,60 cụm ở K=5).
- Cột phải (biểu đồ cột nhóm tại K = 5 — Full@5 / Recall@5 / MRR@5 / NDCG@5):
  • Naive Dense: 77,0% / 84,3% / 80,7% / 77,5%
  • Hybrid RAG: 78,5% / 86,0% / 86,5% / 82,1%
  • Weighted PPR: 78,0% / 85,6% / 83,9% / 79,9%
  • KG2 Baseline: 62,0% / 71,5% / 71,9% / 66,9%
  • KG2 Control: 79,0% / 86,1% / 86,7% / 82,3%
  • KG2 PA1: 78,3% / 84,8% / 85,1% / 80,9%
  • KG2 PA2: 75,8% / 83,8% / 85,6% / 80,5%
Nguồn: Báo cáo, Mục 5.1, Bảng 5.1 (verified_metrics.json)

---
SLIDE 13 / 17
Pill badge: CHƯƠNG 5 · KẾT QUẢ 300 TÌNH HUỐNG KHÓ
Tiêu đề: Kết quả trên 300 Tình huống Khó: Đồ thị Tri thức Dẫn đầu Bao phủ Trọn bộ (RQ2)
Bố cục: Chia 2 cột (kiểu Trang 10 mẫu). Trái (52%): Bảng Top-10 của 7 phương pháp (header #06305A) + hộp xanh băng #EBF1F6 phân tích đa điều luật. Phải (48%): Biểu đồ đường Recall@K (K = 3, 5, 10) trên bộ 300 khó (hoặc khung chèn ảnh fig_eval_300_kho_comparison.png).
Nội dung:
- Cột trái trên (bảng Top-10, 6 cột: Phương pháp | Full@10 | Rec@10 | MRR@10 | NDCG@10 | Lat. ms):
  • Naive Dense | 6,67% | 45,13% | 73,64% | 46,18% | 139
  • Hybrid RAG | 10,00% | 50,65% | 81,35% (cao nhất) | 51,67% | 462
  • Weighted PPR | 14,00% (cao nhất) | 52,44% | 76,71% | 50,59% | 1.177
  • KG2 Baseline | 7,33% | 44,11% | 66,98% | 42,82% | 809
  • KG2 Control | 12,67% | 53,23% (cao nhất) | 80,01% | 52,80% (cao nhất) | 679
  • KG2 PA1 | 10,67% | 50,75% | 79,89% | 51,05% | 1.388
  • KG2 PA2 | 11,33% | 50,70% | 80,01% | 50,90% | 1.268
- Cột trái dưới (hộp #EBF1F6, kicker đỏ: PHÁT HIỆN ĐA ĐIỀU LUẬT — TB 5,08 ĐIỀU/CA):
  • Naive Dense sụt mạnh, chỉ đạt 6,67% Full@10 (trúng TB 2,16 điều vàng).
  • Weighted PPR đạt đỉnh Full@10 = 14,00% (gấp >2× Naive, vượt Hybrid 10,00%, trúng TB 2,50 điều vàng).
  • KG2 PA2 tăng +8,77% Rec@5, +12,84% MRR@5, +8,08% NDCG@10 so với Baseline; gọn cụm hơn PA1 (10,04 vs 13,90 ở K=5).
- Cột phải (biểu đồ đường Recall@K với K = 3, 5, 10):
  Vẽ 3 đường nổi bật (KG2 Control: 33,1% → 41,9% → 53,2%; Weighted PPR: 31,4% → 39,9% → 52,4%; Hybrid RAG: 32,6% → 41,6% → 50,7%) và 2 đường nền đứt nét (Naive Dense: 29,0% → 37,4% → 45,1%; KG2 Baseline: 22,7% → 31,8% → 44,1%).
Nguồn: Báo cáo, Mục 5.2, Bảng 5.2 (verified_metrics.json)

---
SLIDE 14 / 17
Pill badge: CHƯƠNG 5 · TỐI ƯU & ĐÁNH ĐỔI (RQ4)
Tiêu đề: Tinh chỉnh Margin Pruning và Đường biên Pareto Chính xác – Độ trễ Cục bộ
Bố cục: Chia 2 cột (kiểu Trang 11 mẫu). Trái (44%): Hộp xanh băng #EBF1F6 kết quả Grid-Search 9 cấu hình + 2 khối phân tầng độ trễ. Phải (56%): Biểu đồ Scatter Pareto Độ trễ (ms) vs NDCG@5 (%) (hoặc khung chèn ảnh fig_latency_vs_accuracy.png).
Nội dung:
- Cột trái trên (hộp #EBF1F6, kicker đỏ: GRID-SEARCH MARGIN PRUNING — 80 CA ĐẦU):
  • Cố định λ_ce = 0,75, max_repr_docs = 6; quét 9 cặp (r, τ).
  • Ổn định đỉnh ở r ∈ {0,55; 0,65}: Recall@5 = 86,88% | NDCG@5 = 84,31%.
  • Siết r = 0,75 (τ = 0,10/0,15) tụt xuống 86,25% / 83,82% do cắt nhầm điều đúng.
  • Cấu hình chọn: (0,55; 0,10) cho 400 chuẩn · (0,65; 0,15) cho 300 khó.
- Cột trái dưới (2 khối #F3F5F8 có vạch nhấn):
  • Nhánh phẳng / tốc độ cao (122–687 ms): Naive (122–139 ms), Hybrid (406–462 ms), KG2 Control (647–687 ms) → phù hợp tra cứu nhanh đơn điều luật.
  • Nhánh đồ thị chuyên sâu (1.006–1.388 ms): Weighted PPR (1.019–1.177 ms), KG2 PA2 (1.006–1.268 ms, 9,32–10,04 cụm), KG2 PA1 (1.102–1.388 ms) → tối ưu bao phủ trọn bộ & cấu trúc cụm cho IRAC.
- Cột phải (biểu đồ Scatter Pareto: trục X = Độ trễ K=5 (ms), trục Y = NDCG@5 (%)):
  • Cụm 400 chuẩn (tròn Navy): Naive (122, 77,5%) · Hybrid (406, 82,1%) · KG2 Control (647, 82,3%) · Baseline (835, 66,9%) · PA2 (1.006, 80,5%) · Weighted PPR (1.019, 79,9%) · PA1 (1.102, 80,9%).
  • Cụm 300 khó (thoi đỏ): Naive (139, 43,3%) · Hybrid (462, 48,3%) · KG2 Control (685, 48,0%) · Baseline (861, 37,5%) · PA2 (1.088, 46,6%) · Weighted PPR (1.177, 45,8%) · PA1 (1.289, 46,8%).
Nguồn: Báo cáo, Mục 5.3–5.4, Bảng 5.3 (verified_metrics.json)

---
SLIDE 15 / 17
Pill badge: CHƯƠNG 5 · MINH HỌA LẬP LUẬN IRAC
Tiêu đề: Minh họa Thực tế: Truy xuất & Sinh Lập luận IRAC cho Tình huống Sa thải Trái luật
Bố cục: Kiểu Trang 12 mẫu. Trên cùng là 1 dòng câu hỏi in nghiêng đậm. Phần giữa chia 2 cột: Trái (52%) bảng đối chiếu Top-5 truy xuất; Phải (48%) hộp xanh băng #EBF1F6 trace 6 bước Weighted PPR. Phần dưới cùng là 2 thẻ đặt ngang so sánh đầu ra IRAC của llama3.1:8b.
Nội dung:
- Câu hỏi thử nghiệm: "Tôi làm việc 2 năm, bị công ty sa thải không báo trước 30 ngày. Tôi có được bồi thường không?"
- Giữa trái (bảng đối chiếu Top-5, header #06305A):
  • Naive Dense (chroma 500 ký tự): Điều 41 (0,6093) bị cắt đoạn · Điều 129 (lặp 2 mảnh: 0,6004 & 0,5880) · dính nhiễu chéo luật Điều 423 BLDS 2015 (0,5888) · Điều 40 (0,5846).
  • Weighted PPR GraphRAG: Top-1 Điều 41 Khoản 1 (final = 0,9840) · Top-2 Điều 36 Khoản 2 — thời hạn báo trước NSDLĐ (0,3386) · Top-3 Điều 35 K.1 · Top-4 Điều 219 K.1 · Top-5 Điều 125 K.4. Sạch nhiễu chéo luật.
- Giữa phải (hộp #EBF1F6, kicker đỏ: TRACE 6 BƯỚC WEIGHTED PPR):
  • Bước 1 (5 Seeds): Đ.125, Đ.35, Đ.36, Đ.41, Đ.219.
  • Bước 2 (+8 điều PPR): Đ.34, Đ.124, Đ.188, Đ.169, Đ.16, Đ.46, Đ.126, Đ.138.
  • Bước 3 (Clause Expansion): Bung 13 điều → 55 ứng viên Khoản.
  • Bước 4–5 (Rerank + Aggregation): Đưa chính xác Khoản 1 Đ.41 & Khoản 2 Đ.36 lên Top-2.
- Dưới (2 thẻ #F3F5F8 so sánh IRAC llama3.1:8b):
  • Trái (vạch đỏ #C01824): Naive Dense — Thiếu khoản bồi thường tối thiểu "ít nhất bằng 02 tháng tiền lương" và tiền lương ngày không làm việc do mảnh 500 ký tự cắt rời Điều 41.
  • Phải (vạch Navy #06305A): Weighted PPR — Đủ 4 phần Issue–Rule–Application–Conclusion, đúng chủ thể NSDLĐ, trích nguyên văn Khoản 1 Điều 41 BLLĐ 2019 (trả lương, đóng BHXH/BHYT/BHTN + ≥ 02 tháng lương).
Nguồn: Báo cáo, Mục 3.3.4 & Phụ lục Mục 4 (01_rag_normal & 03_graph_rag.ipynb)

---
SLIDE 16 / 17
Pill badge: CHƯƠNG 6 · TRIỂN KHAI & KẾT LUẬN
Tiêu đề: Triển khai Hệ thống, Tổng kết RQ1–RQ4, Hạn chế và Hướng Phát triển
Bố cục: Chia 2 cột (giống Trang 13 mẫu). Trái (58%): Trên là 4 dòng tổng kết RQ1–RQ4; dưới là 2 thẻ #F3F5F8 đặt song song (Hạn chế vs Hướng phát triển). Phải (42%): Khung #F3F5F8 giả lập pipeline "MY_LEGAL_AI · Local Pipeline" gồm 3 thẻ trắng có nhãn pill màu đỏ/Navy (PHA 1, PHA 2, PHA 3).
Nội dung:
- Trái trên (kicker đỏ: TỔNG KẾT ĐỐI CHIẾU RQ1–RQ4):
  • RQ1: Hybrid RAG vượt Naive Dense (+5,82% MRR@5 trên 400 chuẩn; +5,52% Rec@10 trên 300 khó).
  • RQ2: Weighted PPR đạt đỉnh Full@10 = 14,00% trên 300 khó (gấp >2× Naive), đủ căn cứ IRAC.
  • RQ3: PA1/PA2 giải quyết siêu cụm & dừng cứng (PA1 +13,37% Rec@5 & +16,25% Full@5 vs Baseline).
  • RQ4: Biên Pareto cục bộ rõ ràng (122–687 ms nhanh · 1.006–1.388 ms chuyên sâu đồ thị).
- Trái dưới (2 thẻ #F3F5F8 cạnh nhau):
  • 5 HẠN CHẾ KHÁCH QUAN:
    - Mới phủ 2 bộ luật gốc (chưa có Nghị định/Thông tư)
    - Độ trễ đồ thị 1,0–1,4s (gấp 2–3× Hybrid)
    - Triplets 868/909 điều; chưa chạy LLM-as-a-Judge 700 ca
    - Điều chỉ có 1 khoản dài >512 tok chưa bung
    - Regex REFERENCES mới nối nội bộ 1 luật
  • 4 HƯỚNG PHÁT TRIỂN:
    - Di trú Đồ thị đa tầng sang Neo4j (Luật–Nghị định–Thông tư–Án lệ)
    - Adaptive Query Routing theo độ phức tạp truy vấn
    - Tối ưu ONNX/INT8 hạ độ trễ đồ thị < 600 ms
    - Fine-tune LoRA tiếng Việt & đo Citation Faithfulness
- Phải (khung #F3F5F8, tiêu đề: MY_LEGAL_AI · Local Pipeline):
  • [Pill đỏ: PHA 1] Offline Indexing — build_indexes.py --all: dựng 909 điều, ChromaDB, BM25, NetworkX KG.
  • [Pill Navy: PHA 2] Benchmark Suite — 01..05.ipynb + runner.py: đánh giá tái lập 7 phương pháp (400/300 ca).
  • [Pill Navy: PHA 3] CLI Hỏi – Đáp IRAC — ask.py --mode normal|hard|graph|kg2rag: nạp FP16 1 lần, sinh IRAC cục bộ.
Nguồn: Báo cáo, Mục 4.4 và 6.1–6.3

---
SLIDE 17 / 17 (BÌA KẾT THÚC)
Bố cục: Chia dọc bất đối xứng 35% / 65% (giống Trang 14 mẫu). Không có header/footer nội dung.
- Cột trái 35% (nền xanh Navy #06305A): Họa tiết vòng chấm halftone đỏ #C01824 phủ mềm quanh tâm; chính giữa chữ trắng đậm lớn "MY_LEGAL_AI" (hoặc "HUST"); sát đáy cột ghi biểu tượng web/email nhỏ màu trắng: [hust.edu.vn / github.com/...].
- Phần phải 65% (nền trắng tinh #FFFFFF, căn giữa dọc & ngang):
  • Tiêu đề lớn in hoa đậm màu đỏ #C01824: THANK YOU!
  • Dòng phụ đậm màu Navy #06305A: Kính mời Quý Thầy/Cô đặt câu hỏi (Q&A)
  • Thông tin ngắn màu #64748B: Kho tri thức: BLDS 2015 & BLLĐ 2019 · Local Ollama llama3.1:8b
  • Placeholder: GitHub: [URL GitHub dự án]
  • Dòng cuối đậm màu #1E293B: Sinh viên: [Họ và tên] ([MSSV]) | GVHD: [Tên GVHD] — [Đơn vị]
````

---

## Phần 3: Prompt Rút gọn (< 2.500 ký tự) cho Ô nhập nhanh của Canva AI

> Dùng phiên bản này nếu ô **Magic Design / Canva AI** giới hạn độ dài prompt. Sau khi Canva AI tạo xong bộ khung 17 slide đúng hệ màu và bố cục, bạn copy từng đoạn slide chi tiết từ **Phần 2** để dán/cập nhật từng trang.

````text
Tạo bài thuyết trình học thuật tiếng Việt 16:9 gồm ĐÚNG 17 slide (1 bìa đầu + 15 nội dung + 1 bìa cuối) về MY_LEGAL_AI: Hệ thống Hỏi–Đáp Pháp lý Việt Nam (Hybrid GraphRAG × KG2RAG + IRAC cục bộ).

PHONG CÁCH HUST NAVY–CRIMSON:
- Màu: Navy #06305A (header, tiêu đề, số KPI, header bảng, cột trái bìa cuối), Đỏ #C01824 (pill chương, kẻ mảnh dưới header, kicker, thanh kẻ footer, THANK YOU!), Xanh băng #EBF1F6 (callout), Xám nhạt #F3F5F8 (thẻ KPI/lưới), Nền trắng #FFFFFF.
- Font: Be Vietnam Pro / Open Sans.
- Khung Slide 2–16: Thanh trên Navy #06305A (trái pill đỏ tên chương, phải X / 17) + kẻ đỏ; tiêu đề 1 dòng hành động; footer "Nguồn: ..." + [LOGO] + thanh đỏ.
- Trình bày cô đọng bằng thẻ KPI, bảng, sơ đồ, biểu đồ; không viết đoạn văn dài.

17 SLIDE:
1. Bìa mở đầu (trắng, halftone Navy phải): MY_LEGAL_AI — BLDS 2015 & BLLĐ 2019, SV/GVHD.
2. Tổng quan (callout + 5 KPI + 3 cột): 909 Điều, 4 Thế hệ, 3.489 Đỉnh, 700 Ca, IRAC cục bộ.
3. Chương 1: RQ1–RQ4, thước đo & bài toán 2 pha (Retrieval → IRAC).
4. Chương 2: 3 điểm nghẽn luật Việt & so sánh Flat, MS GraphRAG, LightRAG, KG2 gốc vs Đề xuất.
5. Chương 3: Kiến trúc LegalRAGPipeline & lộ trình 4 thế hệ.
6. Thế hệ 1–2: Naive (1.745 chunks) vs Hybrid (909 điều, BM25+Dense RRF k=60 + CE).
7. Đồ thị Cấu trúc: 3.489 đỉnh, 10.576 cạnh, Top-5 in-degree REFERENCES.
8. Thế hệ 3 Weighted PPR: 6 bước, Log-IDF, Fusion 0,85/0,15, bung Khoản & Promotion.
9. Thế hệ 4 KG2RAG (1.893 bộ ba): Hybrid Seed, PA1 Louvain, PA2 TagRel IDF, Margin Pruning.
10. Chương 4 Dữ liệu: 909 điều (BLDS 689, BLLĐ 220), 7 bước, PII, KCS SHA-256 100%, 1.243 ca.
11. Thực nghiệm: 400 chuẩn (TB 1,46 điều) vs 300 khó (TB 5,08 điều) & 7 cấu hình.
12. KQ 400 chuẩn: KG2 Control đỉnh (Rec@10 90,46%, Full@10 86,00%); PA1 +13,37% Rec@5 vs gốc.
13. KQ 300 khó: Weighted PPR đỉnh Full@10 14,00%; KG2 Control Rec@10 53,23%.
14. Tối ưu & Đánh đổi: Grid-Search (Rec@5 86,88%, NDCG@5 84,31%) & Pareto 122–1.388 ms.
15. Minh họa IRAC: Sa thải không báo trước (Đ.41 K.1 & Đ.36 K.2) — PPR vs Naive.
16. Kết luận: RQ1–RQ4, 5 hạn chế, 4 hướng mở rộng, 3 pha (build_indexes, notebooks, ask.py).
17. Bìa cuối (35% Navy + halftone đỏ; 65% trắng): THANK YOU! & Q&A.
````

---

## Phần 4: Hướng dẫn Thao tác trên Canva AI & Bản đồ Chèn Biểu đồ Thật

Sau khi Canva AI sinh xong bản nháp 17 slide, bạn nên **thay thế các biểu đồ AI vẽ lại bằng ảnh gốc độ phân giải cao** đã xuất sẵn từ dự án (trong thư mục `C:\Users\mrore\MY_LEGAL_AI\report\figures\`) để bảo đảm chính xác tuyệt đối từng con số:

| Slide | Thành phần thay thế | Tệp ảnh gốc có sẵn |
| :--- | :--- | :--- |
| **Slide 7** | Sơ đồ cấu trúc KG & Top điều viện dẫn | [`fig_kg_structure.png`](file:///C:/Users/mrore/MY_LEGAL_AI/report/figures/fig_kg_structure.png) |
| **Slide 10** | Chu trình 7 bước tiền xử lý / phân bố dữ liệu | [`so_do_tien_xu_ly.png`](file:///C:/Users/mrore/MY_LEGAL_AI/report/figures/so_do_tien_xu_ly.png) hoặc [`fig_corpus_distribution.png`](file:///C:/Users/mrore/MY_LEGAL_AI/report/figures/fig_corpus_distribution.png) |
| **Slide 12** | Biểu đồ đối sánh 7 phương pháp (400 chuẩn) | [`fig_eval_400_comparison.png`](file:///C:/Users/mrore/MY_LEGAL_AI/report/figures/fig_eval_400_comparison.png) |
| **Slide 13** | Biểu đồ đối sánh 7 phương pháp (300 khó) | [`fig_eval_300_kho_comparison.png`](file:///C:/Users/mrore/MY_LEGAL_AI/report/figures/fig_eval_300_kho_comparison.png) |
| **Slide 14** | Pareto Độ trễ vs NDCG@5 + Heatmap Grid-Search | [`fig_latency_vs_accuracy.png`](file:///C:/Users/mrore/MY_LEGAL_AI/report/figures/fig_latency_vs_accuracy.png) |

**Mẹo hoàn thiện nhanh trong Canva:**
1. **Logo trường/đơn vị:** Nếu dùng mẫu HUST, tải logo HUST nền trong suốt gắn vào Slide 1 (góc trên trái) và bản thu nhỏ vào footer Slide 2–16, đặt đúng vị trí trước thanh kẻ đỏ `#C01824`.
2. **Kiểm tra dấu tiếng Việt:** Nếu Canva AI chọn phông mặc định bị lỗi dấu (như `ể`, `ữ`, `ậ`), chọn tất cả chữ (`Change All`) sang **`Be Vietnam Pro`** hoặc **`Open Sans`**.
3. **Điền placeholder trước khi thuyết trình:** Thay toàn bộ các trường `[Họ và tên]`, `[MSSV]`, `[Tên GVHD]`, `[URL GitHub]` ở Slide 1 và Slide 17.
4. **Rà soát số trang:** Bảo đảm dải số trên góc phải thanh Navy chạy liên tục từ `2 / 17` đến `16 / 17` (ẩn thanh header trên Slide 1 và Slide 17).
