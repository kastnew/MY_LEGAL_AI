"""Runner chạy đánh giá Retrieval (không gọi Ollama) và xuất 3 file báo cáo tổng hợp."""

import csv
import json
import time
from collections import defaultdict
from pathlib import Path

from src.config import settings
from src.evaluation.metrics import (
    aggregate_metrics,
    compute_case_metrics,
    extract_unique_article_ids,
)
from src.retrievers.base import BaseRetriever

DEFAULT_DATASET_PATH = settings.data_dir / "tinh_huong_thuc_te_tong_hop_fixed (1).json"
DEFAULT_OUTPUT_DIR = settings.base_dir.parent / "outputs"


def load_cases(dataset_path: str | Path | None = None) -> list[dict]:
    """Đọc bộ tình huống thực tế từ file JSON."""
    path = Path(dataset_path) if dataset_path else DEFAULT_DATASET_PATH
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _load_existing_jsonl(path: Path) -> dict[str, dict]:
    records: dict[str, dict] = {}
    if not path.exists():
        return records
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            records[row["id"]] = row
    return records


def run_retrieval_eval(
    retriever: BaseRetriever,
    method_name: str,
    cases: list[dict] | None = None,
    dataset_path: str | Path | None = None,
    top_k: int = 10,
    k_values: tuple[int, ...] = (3, 5, 10),
    filters: dict | None = None,
    output_dir: str | Path | None = None,
    resume: bool = True,
    limit: int | None = None,
) -> dict:
    """Chạy truy xuất cho 1 phương án trên toàn bộ tình huống (KHÔNG gọi Ollama) và lưu .jsonl."""
    if cases is None:
        cases = load_cases(dataset_path)
    if limit is not None:
        cases = cases[:limit]

    out_dir = Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"eval_retrieval_{method_name}.jsonl"

    active_filters = filters if filters is not None else {"status": "active"}
    max_k = max(top_k, max(k_values))

    existing = _load_existing_jsonl(out_file) if resume else {}
    rows: list[dict] = []

    if not resume and out_file.exists():
        out_file.unlink()

    mode = "a" if resume and out_file.exists() else "w"
    with out_file.open(mode, encoding="utf-8") as f_out:
        total = len(cases)
        for idx, case in enumerate(cases, start=1):
            case_id = case["id"]
            if case_id in existing:
                rows.append(existing[case_id])
                continue

            query = case["tinh_huong"]
            t0 = time.perf_counter()
            items = retriever.retrieve(query, top_k=max_k, filters=active_filters)
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

            retrieved_ids = extract_unique_article_ids(items, top_k=max_k)
            metrics_by_k = {
                str(k): compute_case_metrics(retrieved_ids, case, k)
                for k in k_values
            }

            row = {
                "method": method_name,
                "id": case_id,
                "linh_vuc": case.get("linh_vuc", ""),
                "chu_de": case.get("chu_de", ""),
                "tinh_huong": query,
                "gold_article_ids": case.get("gold_article_ids", []),
                "relevance_grades": case.get("relevance_grades", {}),
                "retrieved_article_ids": retrieved_ids,
                "retrieved_items": [
                    {
                        "article_id": (it.metadata or {}).get("article_id") or it.id.split("_chunk_")[0],
                        "article_number": (it.metadata or {}).get("article_number", ""),
                        "law_name": (it.metadata or {}).get("law_name", ""),
                        "role": it.role,
                        "score": round(float(it.score), 6),
                        "text": it.text,
                    }
                    for it in items
                ],
                "latency_ms": latency_ms,
                "metrics": metrics_by_k,
            }
            f_out.write(json.dumps(row, ensure_ascii=False) + "\n")
            f_out.flush()
            rows.append(row)

            if idx % 25 == 0 or idx == total:
                print(f"[{method_name}] {idx}/{total} tình huống ({latency_ms:.1f} ms)")

    pretty_file = out_dir / f"eval_retrieval_{method_name}.json"
    with pretty_file.open("w", encoding="utf-8") as f_pretty:
        json.dump(rows, f_pretty, ensure_ascii=False, indent=2)

    summary = aggregate_metrics(rows, k_values=k_values)
    print(f"[{method_name}] Hoàn tất {len(rows)} tình huống -> {out_file} (bản đẹp: {pretty_file})")
    return {
        "method": method_name,
        "output_file": out_file,
        "pretty_file": pretty_file,
        "summary": summary,
        "rows": rows,
    }


def _discover_method_files(out_dir: Path) -> dict[str, Path]:
    files: dict[str, Path] = {}
    for p in sorted(out_dir.glob("eval_retrieval_*.jsonl")):
        method = p.stem.replace("eval_retrieval_", "", 1)
        files[method] = p
    return files


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def export_comparison_reports(
    method_files: dict[str, str | Path] | None = None,
    output_dir: str | Path | None = None,
    k_values: tuple[int, ...] = (3, 5, 10),
    error_k: int = 5,
) -> dict[str, Path]:
    """Đọc các file .jsonl của từng phương án và xuất ra 3 file riêng biệt:
    1. eval_overall_comparison.csv (Bảng tổng thể)
    2. eval_by_linh_vuc.csv (Bảng chia theo linh_vuc)
    3. eval_recall_zero_cases.json (Danh sách các ca Recall@K = 0)
    """
    out_dir = Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    if method_files is None:
        resolved_files = _discover_method_files(out_dir)
    else:
        resolved_files = {m: Path(p) for m, p in method_files.items()}

    if not resolved_files:
        raise FileNotFoundError(f"Không tìm thấy file eval_retrieval_*.jsonl nào trong {out_dir}")

    overall_rows: list[dict] = []
    domain_rows: list[dict] = []
    recall_zero_cases: list[dict] = []
    error_k_key = str(error_k)

    for method, fpath in resolved_files.items():
        case_rows = list(_load_existing_jsonl(fpath).values())
        if not case_rows:
            continue

        overall_summary = aggregate_metrics(case_rows, k_values=k_values)
        overall_rows.append({"method": method, **overall_summary})

        by_domain: dict[str, list[dict]] = defaultdict(list)
        for r in case_rows:
            by_domain[r.get("linh_vuc") or "Khác"].append(r)

            if r["metrics"].get(error_k_key, {}).get("recall", 0.0) == 0.0:
                recall_zero_cases.append(
                    {
                        "method": method,
                        "id": r["id"],
                        "linh_vuc": r.get("linh_vuc", ""),
                        "chu_de": r.get("chu_de", ""),
                        "tinh_huong": r.get("tinh_huong", ""),
                        "gold_article_ids": r.get("gold_article_ids", []),
                        "retrieved_article_ids": r.get("retrieved_article_ids", [])[:error_k],
                    }
                )

        for domain, d_rows in sorted(by_domain.items()):
            d_summary = aggregate_metrics(d_rows, k_values=k_values)
            domain_rows.append({"method": method, "linh_vuc": domain, **d_summary})

    overall_path = out_dir / "eval_overall_comparison.csv"
    domain_path = out_dir / "eval_by_linh_vuc.csv"
    error_path = out_dir / "eval_recall_zero_cases.json"

    if overall_rows:
        _write_csv(overall_path, list(overall_rows[0].keys()), overall_rows)
    if domain_rows:
        _write_csv(domain_path, list(domain_rows[0].keys()), domain_rows)

    with error_path.open("w", encoding="utf-8") as f:
        json.dump(recall_zero_cases, f, ensure_ascii=False, indent=2)

    print(f"1. Bảng tổng thể      -> {overall_path}")
    print(f"2. Bảng theo lĩnh vực -> {domain_path}")
    print(f"3. Ca Recall@{error_k}=0     -> {error_path} ({len(recall_zero_cases)} ca)")

    return {
        "overall": overall_path,
        "by_linh_vuc": domain_path,
        "recall_zero": error_path,
    }


_METRIC_DESCRIPTIONS_VI: dict[str, tuple[str, bool]] = {
    "recall": ("Tỷ lệ % điều luật vàng lấy được (cao = ít bỏ sót điều luật)", True),
    "precision": ("Tỷ lệ % điều luật đúng trong Top-K (cao = ít nhiễu)", True),
    "f1": ("Trung bình điều hòa giữa Precision@K và Recall@K (cân bằng đủ và ít nhiễu)", True),
    "mrr": ("Thứ hạng điều luật đúng đầu tiên (1.0 = đúng ngay Top 1, 0.5 = Top 2)", True),
    "ndcg": ("Chất lượng xếp hạng có trọng số (điều chính ưu tiên đứng trên điều dẫn chiếu)", True),
    "hit_rate": ("Tỷ lệ % tình huống tìm trúng ít nhất 1 điều luật đúng trong Top-K", True),
    "full_set": ("Tỷ lệ % tình huống lấy ĐỦ 100% các điều luật vàng trong Top-K", True),
    "matched": ("Số điều luật đúng trung bình lấy được trong Top-K", False),
}


def print_eval_summary(summary: dict, k_values: tuple[int, ...] = (3, 5, 10)) -> None:
    """In kết quả đánh giá kèm 1 dòng giải thích tiếng Việt bên dưới mỗi độ đo."""
    print(f"=== KẾT QUẢ ĐÁNH GIÁ RETRIEVAL ({summary.get('num_cases', 0)} tình huống) ===")
    print(f"avg_latency_ms: {summary.get('avg_latency_ms', 0.0):.2f} ms")
    print("  -> Thời gian truy xuất trung bình cho 1 tình huống (càng nhỏ càng nhanh).")

    for k in k_values:
        print(f"\n--- Ngưỡng Top-{k} ---")
        for metric_key, (desc, is_ratio) in _METRIC_DESCRIPTIONS_VI.items():
            full_key = f"{metric_key}@{k}"
            if full_key not in summary:
                continue
            val = summary[full_key]
            if is_ratio:
                print(f"{full_key}: {val * 100:.2f}% ({val:.4f})")
            else:
                print(f"{full_key}: {val:.4f} điều")
            print(f"  -> {desc}")

