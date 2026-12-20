/* Frontend cho Hệ thống Tư vấn Pháp lý Việt Nam (My Legal AI) */

const state = {
  methods: [],
  currentMode: "graph",
  lastResult: null,
  lastQueriedMode: null,
  roleFilter: "all",
  history: [],
  modalStack: [],
};

const els = {
  statusPill: document.getElementById("status-pill"),
  statusText: document.getElementById("status-text"),
  methodSwitcher: document.getElementById("method-switcher"),
  methodDescText: document.getElementById("method-desc-text"),
  activeModeBadge: document.getElementById("active-mode-badge"),
  topKSelect: document.getElementById("top-k-select"),
  activeOnlyCheckbox: document.getElementById("active-only-checkbox"),
  queryForm: document.getElementById("query-form"),
  queryInput: document.getElementById("query-input"),
  btnSubmit: document.getElementById("btn-submit"),
  rerunBanner: document.getElementById("rerun-banner"),
  rerunModeName: document.getElementById("rerun-mode-name"),
  btnRerun: document.getElementById("btn-rerun"),
  loadingBox: document.getElementById("loading-box"),
  errorBox: document.getElementById("error-box"),
  answerCard: document.getElementById("answer-card"),
  answerBody: document.getElementById("answer-body"),
  emptyQa: document.getElementById("empty-qa"),
  metaMode: document.getElementById("meta-mode"),
  metaModel: document.getElementById("meta-model"),
  metaRetrieval: document.getElementById("meta-retrieval"),
  metaGeneration: document.getElementById("meta-generation"),
  historySection: document.getElementById("history-section"),
  historyList: document.getElementById("history-list"),
  btnClearHistory: document.getElementById("btn-clear-history"),
  sourcesSummary: document.getElementById("sources-summary"),
  roleFilterTabs: document.getElementById("role-filter-tabs"),
  countAll: document.getElementById("count-all"),
  countPrimary: document.getElementById("count-primary"),
  countRelated: document.getElementById("count-related"),
  sourcesList: document.getElementById("sources-list"),
  articleModal: document.getElementById("article-modal"),
  btnModalBack: document.getElementById("btn-modal-back"),
  btnCloseArticleModal: document.getElementById("btn-close-article-modal"),
  modalBreadcrumb: document.getElementById("modal-breadcrumb"),
  modalArticleTitle: document.getElementById("modal-article-title"),
  modalArticleStatus: document.getElementById("modal-article-status"),
  modalArticleMeta: document.getElementById("modal-article-meta"),
  modalSnippetBox: document.getElementById("modal-snippet-box"),
  modalSnippetText: document.getElementById("modal-snippet-text"),
  modalArticleContent: document.getElementById("modal-article-content"),
  modalRelatedSection: document.getElementById("modal-related-section"),
  modalRelatedChips: document.getElementById("modal-related-chips"),
  modalTagsSection: document.getElementById("modal-tags-section"),
  modalTagsList: document.getElementById("modal-tags-list"),
  btnOpenBrowse: document.getElementById("btn-open-browse"),
  browseModal: document.getElementById("browse-modal"),
  btnCloseBrowseModal: document.getElementById("btn-close-browse-modal"),
  browseSearchInput: document.getElementById("browse-search-input"),
  browseLawSelect: document.getElementById("browse-law-select"),
  btnBrowseSearch: document.getElementById("btn-browse-search"),
  browseResults: document.getElementById("browse-results"),
};

function clearChildren(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
}

function appendFormattedInline(parent, text) {
  // Hỗ trợ **bold** an toàn bằng DOM nodes, không dùng innerHTML
  const parts = String(text).split(/(\*\*[^*]+\*\*)/g);
  for (const part of parts) {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      const strong = document.createElement("strong");
      strong.textContent = part.slice(2, -2);
      parent.appendChild(strong);
    } else if (part) {
      parent.appendChild(document.createTextNode(part));
    }
  }
}

function renderSafeMarkdown(container, markdownText) {
  clearChildren(container);
  const lines = String(markdownText || "").split(/\r?\n/);
  let currentList = null;

  const flushList = () => {
    if (currentList) {
      container.appendChild(currentList);
      currentList = null;
    }
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) {
      flushList();
      continue;
    }

    if (line.startsWith("### ")) {
      flushList();
      const h4 = document.createElement("h4");
      appendFormattedInline(h4, line.slice(4));
      container.appendChild(h4);
    } else if (line.startsWith("## ") || line.startsWith("# ")) {
      flushList();
      const h3 = document.createElement("h3");
      appendFormattedInline(h3, line.replace(/^#+\s+/, ""));
      container.appendChild(h3);
    } else if (/^[-*•]\s+/.test(line)) {
      if (!currentList || currentList.tagName !== "UL") {
        flushList();
        currentList = document.createElement("ul");
      }
      const li = document.createElement("li");
      appendFormattedInline(li, line.replace(/^[-*•]\s+/, ""));
      currentList.appendChild(li);
    } else if (/^\d+\.\s+/.test(line)) {
      if (!currentList || currentList.tagName !== "OL") {
        flushList();
        currentList = document.createElement("ol");
      }
      const li = document.createElement("li");
      appendFormattedInline(li, line.replace(/^\d+\.\s+/, ""));
      currentList.appendChild(li);
    } else {
      flushList();
      const p = document.createElement("p");
      appendFormattedInline(p, line);
      container.appendChild(p);
    }
  }
  flushList();
}

function getMethodMeta(modeId) {
  return state.methods.find((m) => m.id === modeId) || { id: modeId, short_name: modeId, name: modeId, description: "" };
}

function selectMethod(modeId) {
  state.currentMode = modeId;
  const meta = getMethodMeta(modeId);

  for (const btn of els.methodSwitcher.querySelectorAll(".method-btn")) {
    const active = btn.dataset.mode === modeId;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-checked", active ? "true" : "false");
  }

  els.methodDescText.textContent = `${meta.name}: ${meta.description}`;
  els.activeModeBadge.textContent = meta.short_name;

  if (state.lastResult && state.lastQueriedMode && state.lastQueriedMode !== modeId && els.queryInput.value.trim()) {
    els.rerunModeName.textContent = meta.short_name;
    els.rerunBanner.classList.remove("hidden");
  } else {
    els.rerunBanner.classList.add("hidden");
  }
}

function renderMethods() {
  clearChildren(els.methodSwitcher);
  for (const m of state.methods) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "method-btn";
    btn.dataset.mode = m.id;
    btn.setAttribute("role", "radio");
    btn.setAttribute("aria-checked", "false");
    btn.title = m.description;

    const label = document.createElement("span");
    label.textContent = m.short_name;
    btn.appendChild(label);

    if (m.badge) {
      const badge = document.createElement("span");
      badge.className = "method-mini-badge";
      badge.textContent = m.badge;
      btn.appendChild(badge);
    }

    btn.addEventListener("click", () => selectMethod(m.id));
    els.methodSwitcher.appendChild(btn);
  }
  selectMethod(state.currentMode);
}

function roleLabelInfo(role, relatedTo) {
  if (role === "primary") {
    return { text: "ĐIỀU CHÍNH", cls: "badge-primary" };
  }
  if (role === "referenced") {
    const refStr = relatedTo && relatedTo.length ? ` (từ ${relatedTo.join(", ")})` : "";
    return { text: `ĐƯỢC DẪN CHIẾU${refStr}`, cls: "badge-accent" };
  }
  return { text: "MỞ RỘNG ĐỒ THỊ", cls: "badge-purple" };
}

function renderSources() {
  const result = state.lastResult;
  if (!result || !result.sources || result.sources.length === 0) {
    els.roleFilterTabs.classList.add("hidden");
    els.sourcesSummary.textContent = "Không tìm thấy điều luật liên quan";
    clearChildren(els.sourcesList);
    const empty = document.createElement("div");
    empty.className = "empty-state";
    const p1 = document.createElement("p");
    p1.className = "empty-title";
    p1.textContent = "Không có điều luật phù hợp";
    empty.appendChild(p1);
    els.sourcesList.appendChild(empty);
    return;
  }

  const allSources = result.sources;
  const primaryCount = allSources.filter((s) => s.role === "primary").length;
  const relatedCount = allSources.length - primaryCount;

  els.countAll.textContent = String(allSources.length);
  els.countPrimary.textContent = String(primaryCount);
  els.countRelated.textContent = String(relatedCount);
  els.roleFilterTabs.classList.remove("hidden");
  els.sourcesSummary.textContent = `${allSources.length} điều luật (${primaryCount} chính, ${relatedCount} dẫn chiếu/mở rộng)`;

  const filtered = allSources.filter((s) => {
    if (state.roleFilter === "primary") return s.role === "primary";
    if (state.roleFilter === "related") return s.role !== "primary";
    return true;
  });

  clearChildren(els.sourcesList);

  for (const src of filtered) {
    const art = src.article || {};
    const card = document.createElement("article");
    card.className = "article-card";

    // Top row: role badge + score
    const top = document.createElement("div");
    top.className = "article-card-top";

    const roleInfo = roleLabelInfo(src.role, src.related_to);
    const roleBadge = document.createElement("span");
    roleBadge.className = `badge ${roleInfo.cls}`;
    roleBadge.textContent = roleInfo.text;
    top.appendChild(roleBadge);

    const statusBadge = document.createElement("span");
    const isActive = art.status === "active";
    statusBadge.className = `badge ${isActive ? "badge-success" : "badge-danger"}`;
    statusBadge.textContent = isActive ? "Còn hiệu lực" : "Hết hiệu lực";
    top.appendChild(statusBadge);

    card.appendChild(top);

    // Title
    const title = document.createElement("h3");
    title.className = "article-card-title";
    const clauseSuffix = src.clause_number ? ` (Khoản ${src.clause_number})` : "";
    title.textContent = `Điều ${art.article_number || "?"}${clauseSuffix}: ${art.article_title || "Không rõ tiêu đề"}`;
    card.appendChild(title);

    // Law & chapter
    const lawInfo = document.createElement("div");
    lawInfo.className = "article-card-law";
    const chapStr = [art.chapter, art.chapter_title].filter(Boolean).join(" — ");
    lawInfo.textContent = `${art.law_name || ""}${art.law_id ? ` (${art.law_id})` : ""}${chapStr ? ` • ${chapStr}` : ""}`;
    card.appendChild(lawInfo);

    // Preview
    const preview = document.createElement("p");
    preview.className = "article-card-preview";
    preview.textContent = art.content || src.retrieved_snippet || "";
    card.appendChild(preview);

    // Footer: score details + full view button
    const footer = document.createElement("div");
    footer.className = "article-card-footer";

    const scoresDiv = document.createElement("div");
    scoresDiv.className = "score-pills";

    const mainScore = document.createElement("span");
    mainScore.className = "score-pill";
    mainScore.textContent = `Score: ${src.score}`;
    scoresDiv.appendChild(mainScore);

    for (const [k, v] of Object.entries(src.scores_detail || {})) {
      const sp = document.createElement("span");
      sp.className = "score-pill";
      sp.textContent = `${k}: ${v}`;
      scoresDiv.appendChild(sp);
    }
    footer.appendChild(scoresDiv);

    const viewBtn = document.createElement("button");
    viewBtn.type = "button";
    viewBtn.className = "btn btn-small btn-primary";
    viewBtn.textContent = "Xem toàn văn";
    viewBtn.addEventListener("click", () => {
      state.modalStack = [];
      openArticleModal(art, src.retrieved_snippet);
    });
    footer.appendChild(viewBtn);

    card.appendChild(footer);
    els.sourcesList.appendChild(card);
  }
}

function openArticleModal(art, retrievedSnippet = "", pushHistory = false) {
  if (pushHistory && els.articleModal.dataset.currentArtJson) {
    state.modalStack.push(JSON.parse(els.articleModal.dataset.currentArtJson));
  }
  els.articleModal.dataset.currentArtJson = JSON.stringify({ art, retrievedSnippet });
  els.btnModalBack.classList.toggle("hidden", state.modalStack.length === 0);

  const crumbs = [
    art.law_name ? `${art.law_name} (${art.law_id || ""})` : art.law_id,
    [art.part, art.part_title].filter(Boolean).join(": "),
    [art.chapter, art.chapter_title].filter(Boolean).join(": "),
    [art.section, art.section_title].filter(Boolean).join(": "),
    `Điều ${art.article_number || "?"}`,
  ].filter(Boolean);
  els.modalBreadcrumb.textContent = crumbs.join(" › ");

  els.modalArticleTitle.textContent = `Điều ${art.article_number || "?"}. ${art.article_title || ""}`;

  const isActive = art.status === "active";
  els.modalArticleStatus.className = `badge ${isActive ? "badge-success" : "badge-danger"}`;
  els.modalArticleStatus.textContent = isActive ? "Còn hiệu lực" : "Hết hiệu lực";

  clearChildren(els.modalArticleMeta);
  const metaItems = [];
  if (art.law_name) metaItems.push(`Văn bản: ${art.law_name}`);
  if (art.effective_date) metaItems.push(`Hiệu lực từ: ${art.effective_date}`);
  if (art.expiry_date) metaItems.push(`Hết hiệu lực: ${art.expiry_date}`);
  for (const m of metaItems) {
    const sp = document.createElement("span");
    sp.textContent = m;
    els.modalArticleMeta.appendChild(sp);
  }
  if (art.source_url) {
    const a = document.createElement("a");
    a.href = art.source_url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.textContent = "Nguồn văn bản ↗";
    els.modalArticleMeta.appendChild(a);
  }

  if (retrievedSnippet && retrievedSnippet.trim() && retrievedSnippet.trim() !== (art.content || "").trim()) {
    els.modalSnippetText.textContent = retrievedSnippet;
    els.modalSnippetBox.classList.remove("hidden");
  } else {
    els.modalSnippetBox.classList.add("hidden");
  }

  clearChildren(els.modalArticleContent);
  if (Array.isArray(art.clauses) && art.clauses.length > 0) {
    for (const c of art.clauses) {
      const div = document.createElement("div");
      div.className = "clause-block";
      const num = document.createElement("span");
      num.className = "clause-num";
      num.textContent = `Khoản ${c.clause_number}. `;
      div.appendChild(num);
      div.appendChild(document.createTextNode(c.content || ""));
      els.modalArticleContent.appendChild(div);
    }
  } else {
    const p = document.createElement("p");
    p.style.whiteSpace = "pre-wrap";
    p.style.margin = "0";
    p.textContent = art.content || "Không có nội dung.";
    els.modalArticleContent.appendChild(p);
  }

  // Các điều luật liên quan / viện dẫn chéo
  const related = art.related_articles_info || [];
  clearChildren(els.modalRelatedChips);
  if (related.length > 0) {
    els.modalRelatedSection.classList.remove("hidden");
    for (const rel of related) {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "related-chip";
      chip.textContent = `Điều ${rel.article_number} (${rel.law_id}) — ${rel.article_title}`;
      chip.addEventListener("click", () => loadAndOpenArticleById(rel.id, true));
      els.modalRelatedChips.appendChild(chip);
    }
  } else {
    els.modalRelatedSection.classList.add("hidden");
  }

  // Tags & Keywords
  const tags = [...new Set([...(art.tags || []), ...(art.keywords || [])])];
  clearChildren(els.modalTagsList);
  if (tags.length > 0) {
    els.modalTagsSection.classList.remove("hidden");
    for (const t of tags) {
      const span = document.createElement("span");
      span.className = "tag-pill";
      span.textContent = t;
      els.modalTagsList.appendChild(span);
    }
  } else {
    els.modalTagsSection.classList.add("hidden");
  }

  if (!els.articleModal.open) {
    els.articleModal.showModal();
  }
}

async function loadAndOpenArticleById(articleId, pushHistory = false) {
  try {
    const res = await fetch(`/api/articles/${encodeURIComponent(articleId)}`);
    if (!res.ok) throw new Error("Không tải được nội dung điều luật.");
    const fullArt = await res.json();
    openArticleModal(fullArt, "", pushHistory);
  } catch (err) {
    alert(err.message);
  }
}

function renderResult(data) {
  state.lastResult = data;
  state.lastQueriedMode = data.mode;
  els.rerunBanner.classList.add("hidden");
  els.emptyQa.classList.add("hidden");
  els.errorBox.classList.add("hidden");
  els.answerCard.classList.remove("hidden");

  const meta = getMethodMeta(data.mode);
  const m = data.metadata || {};
  els.metaMode.textContent = `Phương pháp: ${meta.short_name}`;
  els.metaModel.textContent = `LLM: ${m.model || "-"}`;
  els.metaRetrieval.textContent = `Truy xuất: ${m.retrieval_ms ?? "-"} ms`;
  els.metaGeneration.textContent = `Sinh IRAC: ${m.generation_ms ?? "-"} ms`;

  renderSafeMarkdown(els.answerBody, data.answer);
  renderSources();
}

function renderHistory() {
  if (state.history.length === 0) {
    els.historySection.classList.add("hidden");
    return;
  }
  els.historySection.classList.remove("hidden");
  clearChildren(els.historyList);

  for (const item of state.history) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "history-item";

    const qSpan = document.createElement("span");
    qSpan.className = "history-item-query";
    qSpan.textContent = item.query;
    btn.appendChild(qSpan);

    const badge = document.createElement("span");
    badge.className = "badge badge-primary";
    badge.textContent = getMethodMeta(item.mode).short_name;
    btn.appendChild(badge);

    btn.addEventListener("click", () => {
      els.queryInput.value = item.query;
      selectMethod(item.mode);
      renderResult(item);
    });
    els.historyList.appendChild(btn);
  }
}

async function submitQuery(queryText) {
  const mode = state.currentMode;
  const topK = Number(els.topKSelect.value) || 5;
  const activeOnly = els.activeOnlyCheckbox.checked;

  els.btnSubmit.disabled = true;
  els.loadingBox.classList.remove("hidden");
  els.errorBox.classList.add("hidden");
  els.rerunBanner.classList.add("hidden");

  try {
    const res = await fetch("/api/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query: queryText,
        mode,
        top_k: topK,
        active_only: activeOnly,
      }),
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Có lỗi xảy ra khi truy vấn.");
    }

    renderResult(data);
    state.history.unshift(data);
    if (state.history.length > 15) state.history.pop();
    renderHistory();
  } catch (err) {
    els.errorBox.textContent = err.message || "Không thể kết nối tới máy chủ.";
    els.errorBox.classList.remove("hidden");
  } finally {
    els.loadingBox.classList.add("hidden");
    els.btnSubmit.disabled = false;
  }
}

async function performBrowseSearch() {
  const q = els.browseSearchInput.value.trim();
  const lawId = els.browseLawSelect.value;
  clearChildren(els.browseResults);
  els.browseResults.textContent = "Đang tìm kiếm...";

  try {
    const params = new URLSearchParams({ q, law_id: lawId, limit: "30" });
    const res = await fetch(`/api/articles?${params.toString()}`);
    const data = await res.json();

    if (els.browseLawSelect.options.length <= 1 && Array.isArray(data.laws)) {
      for (const law of data.laws) {
        const opt = document.createElement("option");
        opt.value = law.law_id;
        opt.textContent = `${law.law_name} (${law.law_id})`;
        els.browseLawSelect.appendChild(opt);
      }
    }

    clearChildren(els.browseResults);
    if (!data.articles || data.articles.length === 0) {
      els.browseResults.textContent = "Không tìm thấy điều luật nào phù hợp.";
      return;
    }

    for (const art of data.articles) {
      const card = document.createElement("div");
      card.className = "article-card";

      const title = document.createElement("h4");
      title.className = "article-card-title";
      title.textContent = `Điều ${art.article_number}: ${art.article_title}`;
      card.appendChild(title);

      const sub = document.createElement("div");
      sub.className = "article-card-law";
      sub.textContent = `${art.law_name} (${art.law_id}) • ${[art.chapter, art.chapter_title].filter(Boolean).join(" — ")}`;
      card.appendChild(sub);

      const prev = document.createElement("p");
      prev.className = "article-card-preview";
      prev.textContent = `${art.preview}...`;
      card.appendChild(prev);

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-small btn-primary";
      btn.textContent = "Xem toàn văn";
      btn.addEventListener("click", () => {
        state.modalStack = [];
        loadAndOpenArticleById(art.id, false);
      });
      card.appendChild(btn);

      els.browseResults.appendChild(card);
    }
  } catch (err) {
    els.browseResults.textContent = "Lỗi khi tải danh sách điều luật.";
  }
}

function setupModalLightDismiss(dialogEl) {
  dialogEl.addEventListener("click", (e) => {
    if (e.target === dialogEl) {
      dialogEl.close();
    }
  });
}

async function init() {
  // Event bindings
  els.queryForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const q = els.queryInput.value.trim();
    if (q) submitQuery(q);
  });

  els.queryInput.addEventListener("keydown", (e) => {
    if (e.ctrlKey && e.key === "Enter") {
      e.preventDefault();
      const q = els.queryInput.value.trim();
      if (q) submitQuery(q);
    }
  });

  els.btnRerun.addEventListener("click", () => {
    const q = els.queryInput.value.trim();
    if (q) submitQuery(q);
  });

  for (const chip of document.querySelectorAll(".sample-chip")) {
    chip.addEventListener("click", () => {
      els.queryInput.value = chip.dataset.query || "";
      els.queryInput.focus();
    });
  }

  els.btnClearHistory.addEventListener("click", () => {
    state.history = [];
    renderHistory();
  });

  for (const tab of els.roleFilterTabs.querySelectorAll(".role-tab")) {
    tab.addEventListener("click", () => {
      state.roleFilter = tab.dataset.role;
      for (const t of els.roleFilterTabs.querySelectorAll(".role-tab")) {
        t.classList.toggle("active", t === tab);
      }
      renderSources();
    });
  }

  els.btnCloseArticleModal.addEventListener("click", () => els.articleModal.close());
  els.btnModalBack.addEventListener("click", () => {
    const prev = state.modalStack.pop();
    if (prev) {
      openArticleModal(prev.art, prev.retrievedSnippet, false);
    }
  });
  setupModalLightDismiss(els.articleModal);

  els.btnOpenBrowse.addEventListener("click", () => {
    els.browseModal.showModal();
    performBrowseSearch();
  });
  els.btnCloseBrowseModal.addEventListener("click", () => els.browseModal.close());
  els.btnBrowseSearch.addEventListener("click", performBrowseSearch);
  els.browseSearchInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      performBrowseSearch();
    }
  });
  setupModalLightDismiss(els.browseModal);

  // Load methods & health
  try {
    const [mRes, hRes] = await Promise.all([fetch("/api/methods"), fetch("/api/health")]);
    const mData = await mRes.json();
    const hData = await hRes.json();

    state.methods = mData.methods || [];
    renderMethods();

    els.statusPill.classList.add("ok");
    els.statusText.textContent = `Sẵn sàng • ${hData.articles_count} điều luật • ${hData.model_name}`;
  } catch (err) {
    els.statusPill.classList.add("err");
    els.statusText.textContent = "Mất kết nối API";
  }
}

init();
