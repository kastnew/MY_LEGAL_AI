"""Generate 5 publication-grade Vietnamese academic charts (300 DPI) from verified_metrics.json."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import seaborn as sns

ARTIFACTS_DIR = Path(__file__).resolve().parent
METRICS_PATH = ARTIFACTS_DIR / "verified_metrics.json"
FIGURES_DIR = ARTIFACTS_DIR.parent / "figures"

# Colorblind-safe Okabe-Ito inspired palette for 7 retrieval methods
METHOD_ORDER = [
    "Naive Dense",
    "Hybrid RAG",
    "Weighted PPR GraphRAG",
    "KG2 Baseline",
    "KG2 Control",
    "KG2 PA1",
    "KG2 PA2",
]

METHOD_SHORT = {
    "Naive Dense": "Naive Dense",
    "Hybrid RAG": "Hybrid RAG",
    "Weighted PPR GraphRAG": "Weighted PPR",
    "KG2 Baseline": "KG2 Baseline",
    "KG2 Control": "KG2 Control",
    "KG2 PA1": "KG2 PA1",
    "KG2 PA2": "KG2 PA2",
}

METHOD_COLORS = {
    "Naive Dense": "#7F8C8D",
    "Hybrid RAG": "#1F77B4",
    "Weighted PPR GraphRAG": "#17BECF",
    "KG2 Baseline": "#D62728",
    "KG2 Control": "#2CA02C",
    "KG2 PA1": "#9467BD",
    "KG2 PA2": "#FF7F0E",
}

METHOD_MARKERS = {
    "Naive Dense": "o",
    "Hybrid RAG": "s",
    "Weighted PPR GraphRAG": "^",
    "KG2 Baseline": "X",
    "KG2 Control": "D",
    "KG2 PA1": "P",
    "KG2 PA2": "*",
}


def setup_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "axes.edgecolor": "#CCCCCC",
        "axes.linewidth": 0.8,
        "grid.color": "#E5E5E5",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.15,
    })


def load_metrics() -> dict:
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def fmt_int(val: int | float) -> str:
    return f"{int(round(val)):,}".replace(",", ".")


# ---------------------------------------------------------------------------
# Figure 1: Corpus & Dataset Distribution
# ---------------------------------------------------------------------------
def plot_corpus_distribution(data: dict) -> None:
    corpus = data["corpus_ml"]
    ds800 = data["datasets_ml"]["bo_800_chuan_hoa"]
    ds400 = data["eval_datasets_ollama"]["tinh_huong_400_de"]
    ds300 = data["eval_datasets_ollama"]["tinh_huong_300_kho"]

    fig = plt.figure(figsize=(14.5, 6.2))
    outer = gridspec.GridSpec(1, 2, width_ratios=[1.05, 1.15], wspace=0.25)

    # Left column split into (a1) Corpus & (a2) 800/3938 Selection
    left = gridspec.GridSpecFromSubplotSpec(2, 1, subplot_spec=outer[0], hspace=0.45)

    ax_a1 = fig.add_subplot(left[0])
    laws = ["BLLĐ 2019\n(17 chương)", "BLDS 2015\n(6 phần, 27 chương)"]
    articles = [corpus["bo_luat_lao_dong_2019"]["articles"], corpus["bo_luat_dan_su_2015"]["articles"]]
    clauses = [corpus["bo_luat_lao_dong_2019"]["clauses"], corpus["bo_luat_dan_su_2015"]["clauses"]]
    words = [corpus["bo_luat_lao_dong_2019"]["words"], corpus["bo_luat_dan_su_2015"]["words"]]

    y = np.arange(len(laws))
    h = 0.34
    b1 = ax_a1.barh(y + h / 2, articles, height=h, color="#1F77B4", label="Số Điều luật (Tổng: 909)")
    b2 = ax_a1.barh(y - h / 2, clauses, height=h, color="#FF7F0E", label="Số Khoản (Tổng: 2.365)")
    ax_a1.set_yticks(y)
    ax_a1.set_yticklabels(laws, fontsize=9.5, fontweight="bold")
    ax_a1.set_xlim(0, 2150)
    ax_a1.grid(axis="x", alpha=0.7)
    ax_a1.spines["top"].set_visible(False)
    ax_a1.spines["right"].set_visible(False)
    ax_a1.set_title("(a1) Quy mô Corpus Luật gốc (Tổng 112.445 từ)", fontsize=11, fontweight="bold", pad=8)
    for bar, w_cnt in zip(b1, words):
        val = bar.get_width()
        ax_a1.text(val + 30, bar.get_y() + bar.get_height() / 2, f"{fmt_int(val)} điều ({fmt_int(w_cnt)} từ)", va="center", fontsize=8.5)
    for bar in b2:
        val = bar.get_width()
        ax_a1.text(val + 30, bar.get_y() + bar.get_height() / 2, f"{fmt_int(val)} khoản", va="center", fontsize=8.5)
    ax_a1.legend(loc="lower right", fontsize=8.2, frameon=True, facecolor="white", framealpha=0.9)

    ax_a2 = fig.add_subplot(left[1])
    groups = [
        "Hỏi-Đáp RAG\n(2023–2026)",
        "Hỏi-Đáp\nĐa tình tiết",
        "Bản án TAND\n(2020–2025)",
    ]
    pools = [
        ds800["1_hoi_dap_luat_hien_hanh_rag"]["pool"],
        ds800["2_hoi_dap_da_tinh_tiet"]["pool"],
        ds800["3_ban_an_toa_an_thuc_te"]["pool"],
    ]
    selected = [
        ds800["1_hoi_dap_luat_hien_hanh_rag"]["tuyen_chon"],
        ds800["2_hoi_dap_da_tinh_tiet"]["tuyen_chon"],
        ds800["3_ban_an_toa_an_thuc_te"]["tuyen_chon"],
    ]
    x = np.arange(len(groups))
    w = 0.34
    p1 = ax_a2.bar(x - w / 2 - 0.02, pools, width=w, color="#AEC7E8", edgecolor="#1F77B4", linewidth=0.8, label=f"Pool đã lọc ({fmt_int(ds800['tong_pool_da_loc'])})")
    p2 = ax_a2.bar(x + w / 2 + 0.02, selected, width=w, color="#2CA02C", label=f"Tuyển chọn chuẩn ({fmt_int(ds800['tong_tuyen_chon'])})")
    ax_a2.set_xticks(x)
    ax_a2.set_xticklabels(groups, fontsize=9)
    ax_a2.set_ylim(0, 2150)
    ax_a2.set_ylabel("Số tình huống", fontsize=9.5)
    ax_a2.grid(axis="y", alpha=0.7)
    ax_a2.spines["top"].set_visible(False)
    ax_a2.spines["right"].set_visible(False)
    ax_a2.set_title("(a2) Tuyển chọn 800 tình huống từ Pool 3.938 mẫu", fontsize=11, fontweight="bold", pad=8)
    for bar in p1:
        ax_a2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 35, fmt_int(bar.get_height()), ha="center", va="bottom", fontsize=8.4, color="#1F4E78")
    for idx, bar in enumerate(p2):
        extra = ""
        if idx == 0:
            extra = "\n(100%\nkhớp)"
        elif idx == 2:
            extra = "\n(154\nkhớp)"
        ax_a2.text(bar.get_x() + bar.get_width() / 2 + 0.01, bar.get_height() + 35, f"{int(bar.get_height())}{extra}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#1B5E20")
    ax_a2.legend(loc="upper right", fontsize=8.2, frameon=True)

    # Panel (b): gold_article_ids distribution (400 chuẩn vs 300 khó)
    ax_b = fig.add_subplot(outer[1])
    dist_400 = ds400["gold_article_ids_stats"]["distribution"]
    dist_300 = ds300["gold_article_ids_stats"]["distribution"]

    bins_labels = ["1", "2", "3", "4", "5", "6", "7", "8", "≥9\n(9–22)"]
    vals_400 = [dist_400.get(str(k), 0) / 400 * 100 for k in range(1, 9)] + [0.0]
    ge9_cnt = sum(v for k, v in dist_300.items() if int(k) >= 9)
    vals_300 = [dist_300.get(str(k), 0) / 300 * 100 for k in range(1, 9)] + [ge9_cnt / 300 * 100]
    raw_400 = [dist_400.get(str(k), 0) for k in range(1, 9)] + [0]
    raw_300 = [dist_300.get(str(k), 0) for k in range(1, 9)] + [ge9_cnt]

    xb = np.arange(len(bins_labels))
    wb = 0.38
    bars_400 = ax_b.bar(xb - wb / 2, vals_400, width=wb, color="#1F77B4", label=f"Bộ 400 chuẩn (TB = {ds400['gold_article_ids_stats']['avg']:.2f}, max = {ds400['gold_article_ids_stats']['max']})")
    bars_300 = ax_b.bar(xb + wb / 2, vals_300, width=wb, color="#D62728", label=f"Bộ 300 khó (TB = {ds300['gold_article_ids_stats']['avg']:.2f}, max = {ds300['gold_article_ids_stats']['max']})")

    ax_b.set_xticks(xb)
    ax_b.set_xticklabels(bins_labels, fontsize=9)
    ax_b.set_xlabel("Số điều luật chuẩn (gold_article_ids) trên mỗi tình huống", fontsize=9.8)
    ax_b.set_ylabel("Tỷ lệ tình huống (%)", fontsize=9.8)
    ax_b.set_ylim(0, 68)
    ax_b.grid(axis="y", alpha=0.7)
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.set_title("(b) Phân phối độ phức tạp đa điều luật: 400 chuẩn vs. 300 khó", fontsize=11, fontweight="bold", pad=10)

    for idx_b, (bar, cnt) in enumerate(zip(bars_400, raw_400)):
        if cnt > 0:
            x_shift = -0.08 if idx_b == 2 else 0.0
            ax_b.text(bar.get_x() + bar.get_width() / 2 + x_shift, bar.get_height() + 0.9, f"{bar.get_height():.1f}%\n({cnt})", ha="center", va="bottom", fontsize=7.6, color="#1F4E78")
    for idx_b, (bar, cnt) in enumerate(zip(bars_300, raw_300)):
        if cnt > 0:
            x_shift = 0.08 if idx_b == 2 else 0.0
            ax_b.text(bar.get_x() + bar.get_width() / 2 + x_shift, bar.get_height() + 0.9, f"{bar.get_height():.1f}%\n({cnt})", ha="center", va="bottom", fontsize=7.6, color="#8B0000")

    ax_b.annotate(
        "Bộ 300 khó:\n• 1.259 điều chính (TB 4,20/ca)\n• 266 điều dẫn chiếu (TB 0,89/ca)\n• 25 ca giao thoa BLDS + BLLĐ",
        xy=(4.8, 35), xytext=(5.1, 47),
        fontsize=8.4,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#FFF8E1", edgecolor="#FFA000", linewidth=0.9),
        arrowprops=dict(arrowstyle="->", color="#FFA000", lw=1.0),
    )
    ax_b.legend(loc="upper right", fontsize=8.5, frameon=True)

    fig.savefig(FIGURES_DIR / "fig_corpus_distribution.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 2: Knowledge Graph Structure & Top Referenced Articles
# ---------------------------------------------------------------------------
def plot_kg_structure(data: dict) -> None:
    kg = data["ollama_indexes_and_kg"]["knowledge_graph"]
    tr = data["ollama_indexes_and_kg"]["kg_triplets"]

    fig = plt.figure(figsize=(14.8, 6.2))
    outer = gridspec.GridSpec(1, 2, width_ratios=[1.0, 1.15], wspace=0.35)

    left = gridspec.GridSpecFromSubplotSpec(2, 1, subplot_spec=outer[0], height_ratios=[1.0, 1.15], hspace=0.45)

    # (a1) Node types
    ax_n = fig.add_subplot(left[0])
    node_items = sorted(kg["node_types"].items(), key=lambda x: x[1])
    n_labels = [k for k, _ in node_items]
    n_vals = [v for _, v in node_items]
    bars_n = ax_n.barh(n_labels, n_vals, color=["#95A5A6", "#7F8C8D", "#17BECF", "#1F77B4", "#2CA02C"], height=0.62)
    ax_n.set_xlim(0, 2950)
    ax_n.grid(axis="x", alpha=0.7)
    ax_n.spines["top"].set_visible(False)
    ax_n.spines["right"].set_visible(False)
    ax_n.set_title(f"(a1) Phân bố {fmt_int(kg['total_nodes'])} Đỉnh theo loại", fontsize=11, fontweight="bold", pad=6)
    for bar in bars_n:
        v = bar.get_width()
        pct = v / kg["total_nodes"] * 100
        ax_n.text(v + 35, bar.get_y() + bar.get_height() / 2, f"{fmt_int(v)} ({pct:.1f}%)", va="center", fontsize=8.5)

    # (a2) Edge types
    ax_e = fig.add_subplot(left[1])
    edge_items = sorted(kg["edge_types"].items(), key=lambda x: x[1])
    e_labels = [k for k, _ in edge_items]
    e_vals = [v for _, v in edge_items]
    e_colors = ["#95A5A6", "#D62728", "#FF7F0E", "#1F77B4", "#2CA02C", "#9467BD"]
    bars_e = ax_e.barh(e_labels, e_vals, color=e_colors, height=0.62)
    ax_e.set_xlim(0, 7650)
    ax_e.grid(axis="x", alpha=0.7)
    ax_e.spines["top"].set_visible(False)
    ax_e.spines["right"].set_visible(False)
    ax_e.set_title(f"(a2) Phân bố {fmt_int(kg['total_edges'])} Cạnh & {fmt_int(tr['total_triplets'])} Bộ ba (h,r,t)", fontsize=11, fontweight="bold", pad=6)
    for bar in bars_e:
        v = bar.get_width()
        pct = v / kg["total_edges"] * 100
        ax_e.text(v + 75, bar.get_y() + bar.get_height() / 2, f"{fmt_int(v)} ({pct:.1f}%)", va="center", fontsize=8.5)

    # Panel (b): Top 10 referenced articles
    ax_b = fig.add_subplot(outer[1])
    top10 = kg["top_referenced_articles_in_degree"][:10][::-1]
    labels_b = []
    vals_b = []
    colors_b = []
    for item in top10:
        law_short = "BLDS 2015" if "91/2015" in item["law_id"] else "BLLĐ 2019"
        title = item["article_title"]
        if len(title) > 38:
            title = title[:35] + "..."
        labels_b.append(f"Điều {item['article_number']} ({law_short})\n{title}")
        vals_b.append(item["in_degree"])
        colors_b.append("#1F77B4" if law_short == "BLDS 2015" else "#FF7F0E")

    bars_top = ax_b.barh(np.arange(len(top10)), vals_b, color=colors_b, height=0.68)
    ax_b.set_yticks(np.arange(len(top10)))
    ax_b.set_yticklabels(labels_b, fontsize=8.2)
    ax_b.set_xlim(0, 8.6)
    ax_b.set_xlabel("Số lượt được viện dẫn vào (REFERENCES in-degree)", fontsize=9.5)
    ax_b.grid(axis="x", alpha=0.7)
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.set_title("(b) Top 10 Điều luật trung tâm có bậc viện dẫn cao nhất", fontsize=11, fontweight="bold", pad=10)
    for bar in bars_top:
        v = bar.get_width()
        ax_b.text(v + 0.14, bar.get_y() + bar.get_height() / 2, f"{int(v)} lần", va="center", fontsize=8.5, fontweight="bold")

    from matplotlib.patches import Patch
    legend_elems = [
        Patch(facecolor="#1F77B4", label="Bộ luật Dân sự 2015 (689 điều)"),
        Patch(facecolor="#FF7F0E", label="Bộ luật Lao động 2019 (220 điều)"),
    ]
    ax_b.legend(handles=legend_elems, loc="lower right", fontsize=8.5, frameon=True)

    fig.savefig(FIGURES_DIR / "fig_kg_structure.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 3: Evaluation on 400 Standard Cases (7 Methods)
# ---------------------------------------------------------------------------
def plot_eval_400(data: dict) -> None:
    rows = {r["method"]: r for r in data["comparison_7_methods"]["eval_400_de"]}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.8), gridspec_kw={"width_ratios": [1.45, 1.0], "wspace": 0.22})

    metrics_keys = ["hit_rate", "full_set", "recall", "mrr", "ndcg"]
    metrics_labels = ["Hit@5", "Full@5", "Recall@5", "MRR@5", "NDCG@5"]
    x = np.arange(len(metrics_keys))
    n_m = len(METHOD_ORDER)
    width = 0.115

    for idx, mname in enumerate(METHOD_ORDER):
        offset = (idx - (n_m - 1) / 2) * width
        vals = [rows[mname]["by_k"]["5"][mk] * 100 for mk in metrics_keys]
        bars = ax1.bar(
            x + offset, vals, width=width * 0.92,
            color=METHOD_COLORS[mname], label=METHOD_SHORT[mname], edgecolor="white", linewidth=0.4
        )
        for bar in bars:
            h = bar.get_height()
            ax1.text(
                bar.get_x() + bar.get_width() / 2, h + 0.8, f"{h:.1f}",
                ha="center", va="bottom", fontsize=6.6, rotation=90
            )

    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics_labels, fontsize=10, fontweight="bold")
    ax1.set_ylim(0, 108)
    ax1.set_ylabel("Điểm đánh giá (%)", fontsize=10)
    ax1.grid(axis="y", alpha=0.7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("(a) So sánh 7 phương pháp tại K = 5 (400 tình huống chuẩn)", fontsize=11, fontweight="bold", pad=10)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=4, fontsize=8.4, frameon=True)

    # Panel (b): Recall@K across K in {3, 5, 10}
    ks = [3, 5, 10]
    for mname in METHOD_ORDER:
        rec_vals = [rows[mname]["by_k"][str(k)]["recall"] * 100 for k in ks]
        lw = 2.4 if mname in ("KG2 Control", "Hybrid RAG", "KG2 PA1", "KG2 PA2") else 1.8
        ls = "--" if mname == "KG2 Baseline" else "-"
        ax2.plot(
            ks, rec_vals, marker=METHOD_MARKERS[mname], markersize=7,
            linewidth=lw, linestyle=ls, color=METHOD_COLORS[mname], label=METHOD_SHORT[mname]
        )

    # Direct endpoint annotations at K=10 with careful anti-overlap offsets
    end_offsets = {
        "KG2 Control": 0.9,
        "Hybrid RAG": 0.0,
        "Weighted PPR GraphRAG": -0.9,
        "KG2 PA2": -1.8,
        "KG2 PA1": -2.7,
        "Naive Dense": -3.6,
        "KG2 Baseline": 0.0,
    }
    # Place clear numeric labels at K=10 on the right margin
    sorted_k10 = sorted(METHOD_ORDER, key=lambda m: rows[m]["by_k"]["10"]["recall"], reverse=True)
    y_positions = np.linspace(92.0, 79.0, len(sorted_k10))
    for mname, ypos in zip(sorted_k10, y_positions):
        val = rows[mname]["by_k"]["10"]["recall"] * 100
        ax2.annotate(
            f"{METHOD_SHORT[mname]}: {val:.2f}%",
            xy=(10.0, val), xytext=(10.85, ypos),
            fontsize=8.0, fontweight="bold" if mname == "KG2 Control" else "normal",
            color=METHOD_COLORS[mname],
            va="center",
            arrowprops=dict(arrowstyle="-", color=METHOD_COLORS[mname], lw=0.7, alpha=0.7),
        )

    ax2.set_xticks(ks)
    ax2.set_xticklabels(["K = 3", "K = 5", "K = 10"], fontsize=10, fontweight="bold")
    ax2.set_xlim(2.6, 14.8)
    ax2.set_ylim(64, 94)
    ax2.set_ylabel("Recall@K (%)", fontsize=10)
    ax2.grid(True, alpha=0.7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_title("(b) Xu hướng Recall@K (K = 3, 5, 10)", fontsize=11, fontweight="bold", pad=10)

    fig.savefig(FIGURES_DIR / "fig_eval_400_comparison.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 4: Evaluation on 300 Hard Multi-Article Cases (7 Methods)
# ---------------------------------------------------------------------------
def plot_eval_300_kho(data: dict) -> None:
    rows = {r["method"]: r for r in data["comparison_7_methods"]["eval_300_kho"]}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.8, 6.0), gridspec_kw={"width_ratios": [1.5, 1.0], "wspace": 0.22})

    metric_specs = [
        ("hit_rate", "5", "Hit@5"),
        ("precision", "3", "Prec@3"),
        ("precision", "5", "Prec@5"),
        ("f1", "5", "F1@5"),
        ("mrr", "5", "MRR@5"),
        ("ndcg", "10", "NDCG@10"),
    ]
    x = np.arange(len(metric_specs))
    n_m = len(METHOD_ORDER)
    width = 0.115

    for idx, mname in enumerate(METHOD_ORDER):
        offset = (idx - (n_m - 1) / 2) * width
        vals = [rows[mname]["by_k"][k][mk] * 100 for mk, k, _ in metric_specs]
        bars = ax1.bar(
            x + offset, vals, width=width * 0.92,
            color=METHOD_COLORS[mname], label=METHOD_SHORT[mname], edgecolor="white", linewidth=0.4
        )
        for bar in bars:
            h = bar.get_height()
            ax1.text(
                bar.get_x() + bar.get_width() / 2, h + 0.9, f"{h:.1f}",
                ha="center", va="bottom", fontsize=6.4, rotation=90
            )

    ax1.set_xticks(x)
    ax1.set_xticklabels([lbl for _, _, lbl in metric_specs], fontsize=9.8, fontweight="bold")
    ax1.set_ylim(0, 106)
    ax1.set_ylabel("Điểm đánh giá (%)", fontsize=10)
    ax1.grid(axis="y", alpha=0.7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("(a) Hiệu năng trên 300 tình huống khó đa điều luật", fontsize=11, fontweight="bold", pad=10)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=4, fontsize=8.4, frameon=True)

    # Panel (b): Recall@3, Recall@5, Recall@10
    ks = [3, 5, 10]
    for mname in METHOD_ORDER:
        rec_vals = [rows[mname]["by_k"][str(k)]["recall"] * 100 for k in ks]
        lw = 2.4 if mname in ("KG2 Control", "Weighted PPR GraphRAG", "Hybrid RAG", "KG2 PA1", "KG2 PA2") else 1.8
        ls = "--" if mname == "KG2 Baseline" else "-"
        ax2.plot(
            ks, rec_vals, marker=METHOD_MARKERS[mname], markersize=7,
            linewidth=lw, linestyle=ls, color=METHOD_COLORS[mname], label=METHOD_SHORT[mname]
        )

    sorted_k10 = sorted(METHOD_ORDER, key=lambda m: rows[m]["by_k"]["10"]["recall"], reverse=True)
    y_positions = np.linspace(57.0, 41.0, len(sorted_k10))
    for mname, ypos in zip(sorted_k10, y_positions):
        val = rows[mname]["by_k"]["10"]["recall"] * 100
        ax2.annotate(
            f"{METHOD_SHORT[mname]}: {val:.2f}%",
            xy=(10.0, val), xytext=(10.85, ypos),
            fontsize=8.0, fontweight="bold" if mname == "KG2 Control" else "normal",
            color=METHOD_COLORS[mname],
            va="center",
            arrowprops=dict(arrowstyle="-", color=METHOD_COLORS[mname], lw=0.7, alpha=0.7),
        )

    ax2.set_xticks(ks)
    ax2.set_xticklabels(["K = 3", "K = 5", "K = 10"], fontsize=10, fontweight="bold")
    ax2.set_xlim(2.6, 14.8)
    ax2.set_ylim(20, 60)
    ax2.set_ylabel("Recall@K (%)", fontsize=10)
    ax2.grid(True, alpha=0.7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_title("(b) Xu hướng Recall@K (K = 3, 5, 10) trên bộ 300 khó", fontsize=11, fontweight="bold", pad=10)

    fig.savefig(FIGURES_DIR / "fig_eval_300_kho_comparison.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 5: Latency vs Accuracy Pareto + Margin Pruning & avg_clusters
# ---------------------------------------------------------------------------
def plot_latency_vs_accuracy(data: dict) -> None:
    rows_400 = {r["method"]: r for r in data["comparison_7_methods"]["eval_400_de"]}
    rows_300 = {r["method"]: r for r in data["comparison_7_methods"]["eval_300_kho"]}
    grid = data["notebook_evaluations"]["05_kg2rag"]["margin_pruning_grid_search_80_cases"]["results"]

    fig = plt.figure(figsize=(15.2, 6.2))
    outer = gridspec.GridSpec(1, 2, width_ratios=[1.22, 1.0], wspace=0.25)

    # Panel (a): Pareto Latency vs NDCG@5 on 400 chuẩn & 300 khó
    ax1 = fig.add_subplot(outer[0])

    pts_400 = []
    pts_300 = []
    for mname in METHOD_ORDER:
        lat4 = rows_400[mname]["by_k"]["5"]["avg_ms"]
        nd4 = rows_400[mname]["by_k"]["5"]["ndcg"] * 100
        pts_400.append((lat4, nd4, mname))

        lat3 = rows_300[mname]["by_k"]["5"]["avg_ms"]
        nd3 = rows_300[mname]["by_k"]["5"]["ndcg"] * 100
        pts_300.append((lat3, nd3, mname))

    def pareto_frontier(pts: list[tuple[float, float, str]]) -> list[tuple[float, float, str]]:
        # Minimize latency (x), maximize NDCG@5 (y)
        ordered = sorted(pts, key=lambda t: t[0])
        front = []
        best_y = -1.0
        for p in ordered:
            if p[1] >= best_y:
                front.append(p)
                best_y = p[1]
        return front

    f400 = pareto_frontier(pts_400)
    f300 = pareto_frontier(pts_300)
    ax1.plot([p[0] for p in f400], [p[1] for p in f400], "--", color="#1F77B4", linewidth=1.4, alpha=0.75, label="Đường biên Pareto (400 chuẩn)")
    ax1.plot([p[0] for p in f300], [p[1] for p in f300], ":", color="#D62728", linewidth=1.5, alpha=0.75, label="Đường biên Pareto (300 khó)")

    offsets_400 = {
        "Naive Dense": (10, -24),
        "Hybrid RAG": (-25, 14),
        "KG2 Control": (-12, 16),
        "KG2 Baseline": (12, -4),
        "Weighted PPR GraphRAG": (-40, -26),
        "KG2 PA2": (-20, 22),
        "KG2 PA1": (12, 10),
    }
    offsets_300 = {
        "Naive Dense": (8, -26),
        "Hybrid RAG": (-18, 15),
        "KG2 Control": (10, 14),
        "KG2 Baseline": (12, -4),
        "Weighted PPR GraphRAG": (-35, -28),
        "KG2 PA2": (-35, 18),
        "KG2 PA1": (10, 12),
    }

    for lat, nd, mname in pts_400:
        ax1.scatter(lat, nd, s=110, color=METHOD_COLORS[mname], marker="o", edgecolor="black", linewidth=0.7, zorder=4)
        dx, dy = offsets_400[mname]
        ax1.annotate(
            f"{METHOD_SHORT[mname]}\n({lat:.0f}ms, {nd:.1f}%)",
            xy=(lat, nd), xytext=(dx, dy), textcoords="offset points",
            fontsize=7.4, color="#1A1A1A",
            arrowprops=dict(arrowstyle="-", color="#999999", lw=0.6, shrinkA=0, shrinkB=4),
        )

    for lat, nd, mname in pts_300:
        ax1.scatter(lat, nd, s=110, color=METHOD_COLORS[mname], marker="D", edgecolor="black", linewidth=0.7, zorder=4)
        dx, dy = offsets_300[mname]
        ax1.annotate(
            f"{METHOD_SHORT[mname]}\n({lat:.0f}ms, {nd:.1f}%)",
            xy=(lat, nd), xytext=(dx, dy), textcoords="offset points",
            fontsize=7.4, color="#333333",
            arrowprops=dict(arrowstyle="-", color="#AAAAAA", lw=0.6, shrinkA=0, shrinkB=4),
        )

    # Legend items for markers (400 vs 300)
    from matplotlib.lines import Line2D
    extra_handles = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#666666", markeredgecolor="black", markersize=8, label="Bộ 400 chuẩn (tròn)"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="#666666", markeredgecolor="black", markersize=8, label="Bộ 300 khó (thoi)"),
    ]
    h1, l1 = ax1.get_legend_handles_labels()
    ax1.legend(handles=h1 + extra_handles, loc="center right", fontsize=8.0, frameon=True)
    ax1.set_xlim(30, 1520)
    ax1.set_ylim(33, 91)
    ax1.set_xlabel("Thời gian truy xuất trung bình tại K = 5 (ms)", fontsize=10)
    ax1.set_ylabel("NDCG@5 (%)", fontsize=10)
    ax1.grid(True, alpha=0.7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("(a) Đánh đổi Pareto giữa Độ trễ (ms) và NDCG@5 (%)", fontsize=11, fontweight="bold", pad=10)

    # Right column: (b1) Margin Pruning Heatmap + (b2) avg_clusters bar chart
    right = gridspec.GridSpecFromSubplotSpec(2, 1, subplot_spec=outer[1], height_ratios=[1.25, 0.95], hspace=0.42)

    ax_hm = fig.add_subplot(right[0])
    r_vals = sorted({g["margin_ratio"] for g in grid})
    t_vals = sorted({g["min_score"] for g in grid})
    ndcg_mat = np.zeros((len(r_vals), len(t_vals)))
    annot_mat = np.empty((len(r_vals), len(t_vals)), dtype=object)
    for g in grid:
        ri = r_vals.index(g["margin_ratio"])
        ti = t_vals.index(g["min_score"])
        ndcg_mat[ri, ti] = g["ndcg_at_5"] * 100
        annot_mat[ri, ti] = f"NDCG@5: {g['ndcg_at_5']*100:.2f}%\nRec@5: {g['recall_at_5']*100:.2f}%"

    sns.heatmap(
        ndcg_mat, ax=ax_hm, annot=annot_mat, fmt="", cmap="YlGnBu",
        xticklabels=[f"τ = {t:.2f}" for t in t_vals],
        yticklabels=[f"r = {r:.2f}" for r in r_vals],
        cbar_kws={"label": "NDCG@5 (%)"}, linewidths=0.8, linecolor="white",
        annot_kws={"fontsize": 8.2},
    )
    ax_hm.set_xlabel("Ngưỡng điểm tối thiểu (min_score τ)", fontsize=9.2)
    ax_hm.set_ylabel("Tỷ lệ biên (margin_ratio r)", fontsize=9.2)
    ax_hm.set_title("(b1) Grid-Search Margin Pruning (80 câu): chọn r=0.55, τ=0.10", fontsize=10.5, fontweight="bold", pad=8)

    ax_cl = fig.add_subplot(right[1])
    cl_methods = ["KG2 Baseline", "KG2 PA2", "KG2 PA1"]
    cl_400 = [rows_400[m]["by_k"]["5"]["avg_clusters"] for m in cl_methods]
    cl_300 = [rows_300[m]["by_k"]["5"]["avg_clusters"] for m in cl_methods]
    xc = np.arange(len(cl_methods))
    wc = 0.34
    bc1 = ax_cl.bar(xc - wc / 2, cl_400, width=wc, color="#1F77B4", label="400 chuẩn (@K=5)")
    bc2 = ax_cl.bar(xc + wc / 2, cl_300, width=wc, color="#FF7F0E", label="300 khó (@K=5)")
    ax_cl.set_xticks(xc)
    ax_cl.set_xticklabels(cl_methods, fontsize=9, fontweight="bold")
    ax_cl.set_ylim(0, 17.5)
    ax_cl.set_ylabel("Số cụm TB (avg_clusters)", fontsize=9)
    ax_cl.grid(axis="y", alpha=0.7)
    ax_cl.spines["top"].set_visible(False)
    ax_cl.spines["right"].set_visible(False)
    ax_cl.set_title("(b2) Số cụm ngữ cảnh trung bình tại K = 5 (KG2 Control = 0)", fontsize=10.5, fontweight="bold", pad=8)
    for bar in bc1:
        ax_cl.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3, f"{bar.get_height():.2f}", ha="center", va="bottom", fontsize=8.2)
    for bar in bc2:
        ax_cl.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3, f"{bar.get_height():.2f}", ha="center", va="bottom", fontsize=8.2)
    ax_cl.legend(loc="upper left", fontsize=8.2, frameon=True)

    fig.savefig(FIGURES_DIR / "fig_latency_vs_accuracy.png")
    plt.close(fig)


def main() -> None:
    setup_style()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    data = load_metrics()
    plot_corpus_distribution(data)
    plot_kg_structure(data)
    plot_eval_400(data)
    plot_eval_300_kho(data)
    plot_latency_vs_accuracy(data)
    print("Generated all 5 academic charts in", FIGURES_DIR)


if __name__ == "__main__":
    main()
