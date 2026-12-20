/* Context Contrast Studio — AI-independent SPA module.
   Workflow: HIỂU (Understand) → NHỚ (Recall) → DÙNG (Apply) → ÔN (Review).
   All grading, answers, error logs, and progress remain server-owned. */

const ccUi = {
  overview: null,
  group: null,
  slug: null,
  stage: 'understand',
  switchIndex: 0,
  recallIndex: 0,
  revealedCards: {},
  diagChoice: '',
  challengeIndex: 0,
  challengeDrafts: {},
  reviewDrafts: {},
  lastReviewBanner: null,
  busy: false,
};

const CC_STAGES = [
  ['understand', '01', 'HIỂU', 'Đối chiếu & Why B, Not A?'],
  ['recall', '02', 'NHỚ', 'Contextual Recall'],
  ['apply', '03', 'DÙNG', 'Context Challenge'],
  ['review', '04', 'ÔN', 'Error-based Review'],
];

const CC_STATUS_LABEL = {
  not_started: 'Chưa học',
  in_progress: 'Đang học',
  needs_review: 'Cần ôn lại',
  completed: 'Đã nắm vững',
};

function ccRoute() {
  return /^#context-contrast(?:\/([a-z0-9-]+)(?:\/(understand|recall|apply|review))?)?$/.exec(location.hash);
}

function ccSpeak(text) {
  if (!text) return;
  if (typeof speakChinese === 'function') {
    speakChinese(text);
    return;
  }
  if (typeof hskSpeak === 'function') {
    hskSpeak(text);
  }
}

function ccFormatPrompt(prompt) {
  return e(prompt || '').replace(/_{2,}/g, '<span class="cc-blank">______</span>');
}

function ccHighlightSentence(sentence, target) {
  const safeSentence = e(sentence || '');
  const safeTarget = e(target || '');
  if (!safeTarget || !safeSentence.includes(safeTarget)) return safeSentence;
  return safeSentence.replace(safeTarget, `<span class="cc-switch-target">${safeTarget}</span>`);
}

function ccDashboardSpotlight(overview) {
  const s = overview?.summary || {
    total_groups: 5,
    completed_groups: 0,
    total_attempts: 0,
    accuracy: 0,
    review_needed_count: 0,
  };
  const firstSlug = overview?.review_queue?.[0]?.slug || overview?.groups?.[0]?.slug || 'kanwang-canguan-fangwen';
  const ctaLabel = overview?.review_queue?.length
    ? 'Ôn nhóm từ hay nhầm →'
    : (s.total_attempts ? 'Tiếp tục luyện phân biệt →' : 'Bắt đầu phân biệt từ →');
  return `<section class="cc-dash-spotlight" aria-label="Context Contrast Studio">
    <div>
      <span class="cc-eyebrow-pill">✦ TRỌNG TÂM · LEXICAL PRECISION</span>
      <h2>Context Contrast Studio</h2>
      <div class="cc-slogan">Biết từ. Dùng đúng từ.</div>
      <p>Dành cho người Việt từ HSK 3+ đang ôn thi HSK: phân biệt nhanh các nhóm từ dễ nhầm theo ngữ cảnh, hiểu vì sao chọn từ này thay vì từ kia và ôn tập đúng lỗi sai thực tế — hoạt động 100% không cần AI API.</p>
      <div class="cc-dash-actions">
        <button type="button" class="btn cc-btn-white" data-cc="open-group" data-slug="${e(firstSlug)}">${e(ctaLabel)}</button>
        <button type="button" class="btn cc-btn-ghost" data-cc="open-home">Xem ${fmt(s.total_groups)} nhóm từ →</button>
      </div>
    </div>
    <div class="cc-dash-metrics">
      <div class="cc-dash-stat"><strong>${fmt(s.completed_groups)}/${fmt(s.total_groups)}</strong><span>Nhóm từ hoàn thành</span></div>
      <div class="cc-dash-stat"><strong>${fmt(s.accuracy)}%</strong><span>Độ chính xác (${fmt(s.total_attempts)} lượt)</span></div>
      <div class="cc-dash-stat"><strong>${fmt(s.review_needed_count)}</strong><span>Nhóm cần ôn theo lỗi</span></div>
      <div class="cc-dash-stat"><strong>Offline</strong><span>Không phụ thuộc API AI</span></div>
    </div>
    <div class="cc-flow-strip">
      <span>QUY TRÌNH CỐT LÕI:</span>
      <span class="cc-flow-chip">01 HIỂU · Đối chiếu</span>
      <span>→</span>
      <span class="cc-flow-chip">02 NHỚ · Flashcard tình huống</span>
      <span>→</span>
      <span class="cc-flow-chip">03 DÙNG · Ngữ cảnh mới</span>
      <span>→</span>
      <span class="cc-flow-chip">04 ÔN · Theo lỗi sai</span>
    </div>
  </section>`;
}

function ccRenderFeedback(fb) {
  if (!fb) return '';
  const outcome = fb.outcome || (fb.is_correct ? 'preferred' : 'incorrect');
  const title =
    outcome === 'preferred'
      ? '✓ Chính xác! Đáp án ưu tiên'
      : outcome === 'accepted'
        ? `≈ Chấp nhận được (ưu tiên: ${e(fb.preferred_answer)})`
        : `✗ Chưa phù hợp · Đáp án đúng: ${e(fb.preferred_answer)}`;
  const acceptedLine =
    (fb.accepted_answers || []).length
      ? `<span class="cc-chip">Cũng chấp nhận: ${e(fb.accepted_answers.join(', '))}</span>`
      : '';
  const recordedBadge =
    outcome === 'incorrect'
      ? `<span class="cc-tag warn">Đã ghi nhận lỗi vào Ôn tập</span>`
      : `<span class="cc-tag green">${outcome === 'preferred' ? 'Chuẩn ngữ cảnh' : 'Chấm mở theo sắc thái'}</span>`;
  const analysis = fb.distractor_analysis || {};
  const entries = Object.entries(analysis);
  const distractorHtml = entries.length
    ? `<div class="cc-distractor-grid">${entries
        .map(([opt, reason]) => {
          const isPref = opt === fb.preferred_answer;
          const isSelWrong = !fb.is_correct && opt === fb.selected_answer;
          const cls = isPref ? 'is-preferred' : isSelWrong ? 'is-selected-wrong' : '';
          const badge = isPref
            ? '✓ Phù hợp nhất'
            : (fb.accepted_answers || []).includes(opt)
              ? '≈ Chấp nhận có điều kiện'
              : isSelWrong
                ? '✗ Bạn đã chọn'
                : 'Không chọn';
          return `<div class="cc-distractor-item ${cls}"><strong>${e(opt)} <small style="font-weight:700;opacity:.72">· ${badge}</small></strong><span>${e(reason)}</span></div>`;
        })
        .join('')}</div>`
    : '';
  return `<div class="cc-feedback ${e(outcome)}">
    <div class="cc-feedback-head">
      <strong>${title}</strong>
      <div class="btn-row">${acceptedLine}${recordedBadge}</div>
    </div>
    <p class="cc-feedback-body"><b>Giải thích:</b> ${e(fb.why_correct || fb.explanation)}</p>
    ${distractorHtml}
  </div>`;
}

function ccRenderOverview(data) {
  const s = data.summary;
  const queueHtml = data.review_queue.length
    ? `<section class="cc-queue-box">
        <div class="cc-queue-head">
          <strong>⚠ Nhóm từ cần ôn dựa trên lỗi sai thực tế (${data.review_queue.length})</strong>
          <span class="small-note" style="color:#8C571E">Ưu tiên ôn lại để cải thiện độ chính xác</span>
        </div>
        <div class="cc-queue-list">
          ${data.review_queue
            .map(
              (item) => `<button type="button" class="cc-queue-chip" data-cc="open-group" data-slug="${e(item.slug)}" data-stage="review">
                <span class="cn">${e(item.title)}</span>
                <span class="cc-q-badge">${item.unresolved_error_count ? item.unresolved_error_count + ' lỗi chưa xử lý' : item.recall_needs_review + ' thẻ cần ôn'}</span>
                <span>Ôn ngay →</span>
              </button>`
            )
            .join('')}
        </div>
      </section>`
    : '';

  const groupsHtml = data.groups
    .map((g) => {
      const btnLabel =
        g.status === 'needs_review'
          ? 'Ôn lại nhóm này →'
          : g.status === 'completed'
            ? 'Xem lại nhóm từ →'
            : g.status === 'in_progress'
              ? 'Tiếp tục học →'
              : 'Bắt đầu học →';
      const targetStage = g.status === 'needs_review' ? 'review' : g.current_stage || 'understand';
      const cardCls = g.status === 'needs_review' ? 'needs-review' : g.status === 'completed' ? 'completed' : '';
      return `<article class="cc-group-card ${cardCls}">
        <div class="cc-group-top">
          <span class="cc-group-num">NHÓM ${String(g.position).padStart(2, '0')} · ${e(g.hsk_level)}</span>
          <span class="cc-status-pill ${e(g.status)}">${e(CC_STATUS_LABEL[g.status] || g.status)}</span>
        </div>
        <h2 class="cc-group-title">${e(g.title)}</h2>
        <p class="cc-group-pinyin">${e(g.pinyin_summary)}</p>
        <p class="cc-group-meaning">${e(g.meaning_summary)}</p>
        <div class="cc-group-meta">
          <span class="cc-chip">${e(g.focus_tag)}</span>
          <span class="cc-chip">${g.word_count} từ</span>
          <span class="cc-chip">${g.recall_count} flashcard</span>
          <span class="cc-chip">${g.challenge_count + g.review_count} câu luyện/ôn</span>
        </div>
        <div class="cc-mini-stages">
          <span class="cc-mini-stage ${g.understand_done ? 'done' : ''}">${g.understand_done ? '✓ ' : ''}HIỂU</span>
          <span class="cc-mini-stage ${g.recall_done ? 'done' : ''}">${g.recall_done ? '✓ ' : ''}NHỚ</span>
          <span class="cc-mini-stage ${g.apply_done ? 'done' : ''}">${g.apply_done ? '✓ ' : ''}DÙNG</span>
          <span class="cc-mini-stage ${g.review_done ? 'done' : ''}">${g.review_done ? '✓ ' : ''}ÔN</span>
        </div>
        <div class="cc-progress-track"><div class="cc-progress-fill" style="width:${pct(g.progress_pct)}%"></div></div>
        <div class="cc-group-stats-row">
          <span>Tiến độ: <strong>${g.stages_completed}/4 giai đoạn</strong> (${g.progress_pct}%)</span>
          <span>Độ chính xác: <strong>${g.attempts ? g.accuracy + '% (' + g.attempts + ' lượt)' : 'Chưa làm bài'}</strong></span>
        </div>
        <div class="cc-group-footer">
          <span class="small-note">${g.error_count ? `${g.error_count} lỗi đã ghi nhận` : 'Chưa có lỗi sai'}</span>
          <button type="button" class="btn cc-btn-primary btn-small" data-cc="open-group" data-slug="${e(g.slug)}" data-stage="${e(targetStage)}">${e(btnLabel)}</button>
        </div>
      </article>`;
    })
    .join('');

  const recentHtml = data.recent_reviews.length
    ? `<section class="cc-panel" style="margin-top:22px">
        <div class="cc-panel-head"><div><span class="cc-tag green">Lịch sử ôn gần đây</span><h2>Các phiên Error-based Review đã hoàn thành</h2></div></div>
        <div class="cc-table-wrap" style="border:0">
          <table class="cc-history-table">
            <thead><tr><th>Nhóm từ</th><th>Kết quả</th><th>Độ chính xác</th><th>Lỗi xử lý</th><th>Thời gian</th></tr></thead>
            <tbody>
              ${data.recent_reviews
                .map(
                  (x) => `<tr>
                    <td><strong class="cn">${e(x.group_title)}</strong></td>
                    <td>${x.correct_count}/${x.total_questions}</td>
                    <td><strong>${x.accuracy}%</strong></td>
                    <td>${x.resolved_errors}</td>
                    <td>${e(String(x.completed_at || '').slice(0, 16))}</td>
                  </tr>`
                )
                .join('')}
            </tbody>
          </table>
        </div>
      </section>`
    : '';

  return `<section class="cc-hero">
      <div>
        <span class="cc-eyebrow-pill">✦ MY CHINESE TUTOR · CORE STUDIO</span>
        <h1>Context Contrast Studio</h1>
        <p><strong>Biết từ. Dùng đúng từ.</strong> Học phân biệt từ dễ nhầm theo quy trình <b>Hiểu – Nhớ – Dùng – Ôn</b>. Mọi số liệu được tính trực tiếp từ bài làm thực tế của bạn và không yêu cầu AI API.</p>
      </div>
      <div class="cc-hero-badge-box">
        <strong>HSK 3–4 · Lexical Precision</strong>
        <span>${s.total_groups} nhóm từ mẫu · 11 từ · 15 flashcard</span>
        <span>Hoạt động 100% offline</span>
      </div>
    </section>
    <div class="cc-kpi-grid">
      <div class="cc-kpi-card"><div class="cc-kpi-icon">◎</div><div><strong>${s.completed_groups}/${s.total_groups}</strong><span>Nhóm từ hoàn thành</span></div></div>
      <div class="cc-kpi-card"><div class="cc-kpi-icon green">✓</div><div><strong>${s.accuracy}%</strong><span>Độ chính xác (${fmt(s.total_attempts)} lượt)</span></div></div>
      <div class="cc-kpi-card"><div class="cc-kpi-icon warn">↻</div><div><strong>${s.review_needed_count}</strong><span>Nhóm từ cần ôn lại</span></div></div>
      <div class="cc-kpi-card"><div class="cc-kpi-icon">!</div><div><strong>${fmt(s.total_errors)}</strong><span>Lỗi thực tế đã ghi nhận</span></div></div>
    </div>
    ${queueHtml}
    <div class="cc-panel-head" style="margin:6px 0 14px">
      <div><h2 style="margin:0">Danh sách nhóm từ dễ nhầm</h2><p class="small-note" style="margin:3px 0 0">Chọn một nhóm để bắt đầu quy trình HIỂU → NHỚ → DÙNG → ÔN.</p></div>
      <button type="button" class="btn btn-outline btn-small" data-cc="open-group" data-slug="kanwang-canguan-fangwen" data-stage="understand">▶ Demo nhanh: 看望 – 参观 – 访问</button>
    </div>
    <div class="cc-group-grid">${groupsHtml}</div>
    ${recentHtml}`;
}

function ccRenderStageUnderstand(g) {
  const diag = g.diagnostic;
  const diagAttempt = diag ? g.attempts_map?.[diag.id] : null;
  const selectedOpt = ccUi.diagChoice || diagAttempt?.selected_answer || '';

  const diagHtml = diag
    ? `<section class="cc-panel">
        <div class="cc-panel-head">
          <div>
            <span class="cc-tag">Feature 2 · Why B, Not A?</span>
            <h2>Chẩn đoán nhanh theo ngữ cảnh</h2>
            <p>Thử chọn một đáp án trước để xem phân tích vì sao từ này phù hợp còn các phương án khác lại không.</p>
          </div>
          ${diagAttempt ? `<span class="cc-status-pill ${diagAttempt.is_correct ? 'completed' : 'needs_review'}">${diagAttempt.is_correct ? 'Đã trả lời đúng' : 'Đã ghi nhận lỗi'}</span>` : ''}
        </div>
        <div class="cc-q-card">
          <div class="cc-q-prompt">${ccFormatPrompt(diag.prompt)}</div>
          <div class="cc-options-grid">
            ${(diag.options || [])
              .map(
                (opt, idx) => `<button type="button" class="cc-opt-btn ${selectedOpt === opt ? 'selected' : ''}" data-cc="diag-select" data-value="${e(opt)}">
                  <span class="cc-opt-letter">${'ABCD'[idx] || idx + 1}</span>
                  <span class="cc-opt-text">${e(opt)}</span>
                </button>`
              )
              .join('')}
          </div>
          <div class="btn-row">
            <button type="button" class="btn cc-btn-primary" data-cc="diag-submit" ${selectedOpt ? '' : 'disabled'}>${diagAttempt ? 'Thử chọn lại & kiểm tra' : 'Kiểm tra & xem giải thích →'}</button>
            <button type="button" class="btn btn-outline btn-small" data-cc="speak" data-text="${e(diag.prompt.replace(/_{2,}/g, ''))}">🔊 Nghe câu</button>
          </div>
          ${diagAttempt ? ccRenderFeedback(diagAttempt) : ''}
        </div>
      </section>`
    : '';

  const words = g.words || [];
  const tableRows = [
    ['Nghĩa', (w) => e(w.meaning_vi), ''],
    ['Từ loại', (w) => `<strong>${e(w.pos)}</strong>`, ''],
    ['Sắc thái', (w) => e(w.nuance), ''],
    ['Đối tượng & phạm vi', (w) => e(w.target_scope), ''],
    ['Cấu trúc & kết hợp từ', (w) => `<span class="cn">${e(w.structure_collocations)}</span>`, ''],
    [
      'Ví dụ minh họa',
      (w) => `<div class="cc-table-ex-zh">${e(w.example_zh)} <button type="button" class="cc-audio-btn light" data-cc="speak" data-text="${e(w.example_zh)}" title="Nghe ví dụ">🔊</button></div>
              <div class="cc-table-ex-py">${e(w.example_pinyin)}</div>
              <div class="cc-table-ex-vi">${e(w.example_vi)}</div>`,
      '',
    ],
    ['Trường hợp không phù hợp', (w) => e(w.inappropriate_cases), 'cc-row-avoid'],
  ];

  const tableHtml = `<section class="cc-panel">
    <div class="cc-panel-head">
      <div>
        <span class="cc-tag">Feature 1 · Context Contrast</span>
        <h2>Bảng đối chiếu trực quan</h2>
        <p>Đặt các từ cạnh nhau để nhìn rõ khác biệt về sắc thái, đối tượng, cấu trúc và trường hợp tránh dùng.</p>
      </div>
    </div>
    <div class="cc-table-wrap">
      <table class="cc-table">
        <thead>
          <tr>
            <th class="cc-col-label">Tiêu chí</th>
            ${words
              .map(
                (w) => `<th>
                  <div class="cc-table-word-head">
                    <div>
                      <div class="cc-table-hanzi">${e(w.hanzi)}</div>
                      <span class="cc-table-pinyin">${e(w.pinyin)}</span>
                    </div>
                    <button type="button" class="cc-audio-btn" data-cc="speak" data-text="${e(w.hanzi)}" title="Nghe phát âm ${e(w.hanzi)}">🔊</button>
                  </div>
                </th>`
              )
              .join('')}
          </tr>
        </thead>
        <tbody>
          ${tableRows
            .map(
              ([label, fn, cls]) => `<tr class="${cls}">
                <th>${e(label)}</th>
                ${words.map((w) => `<td>${fn(w)}</td>`).join('')}
              </tr>`
            )
            .join('')}
        </tbody>
      </table>
    </div>
  </section>`;

  const switches = g.context_switching || [];
  const swIdx = Math.min(Math.max(0, ccUi.switchIndex), Math.max(0, switches.length - 1));
  const sw = switches[swIdx];
  const switchHtml = switches.length
    ? `<section class="cc-panel">
        <div class="cc-panel-head">
          <div>
            <span class="cc-tag">Kỹ thuật · Context Switching</span>
            <h2>Đảo ngữ cảnh để hiểu điều kiện chọn từ</h2>
            <p>Bấm chuyển giữa các tình huống bên dưới để quan sát cách đối tượng/mục đích thay đổi kéo theo đáp án thay đổi.</p>
          </div>
        </div>
        <div class="cc-switch-tabs">
          ${switches
            .map(
              (item, idx) => `<button type="button" class="cc-switch-tab ${idx === swIdx ? 'active' : ''}" data-cc="switch-idx" data-idx="${idx}">${idx + 1}. ${e(item.label)} · <span class="cn">${e(item.target_word)}</span></button>`
            )
            .join('')}
        </div>
        <div class="cc-switch-card">
          <div class="cc-switch-change">↻ Điều gì đã đổi? ${e(sw.change_note)}</div>
          <div class="cc-switch-sentence">${ccHighlightSentence(sw.sentence_after, sw.target_word)} <button type="button" class="cc-audio-btn light" data-cc="speak" data-text="${e(sw.sentence_after)}" title="Nghe câu">🔊</button></div>
          <div class="cc-switch-vi">${e(sw.meaning_vi)} · <b>${e(sw.target_word)}</b> (${e(sw.pinyin)})</div>
          <div class="cc-switch-reason"><b>Vì sao lúc này chọn <span class="cn">${e(sw.target_word)}</span>?</b> ${e(sw.reason)}</div>
        </div>
      </section>`
    : '';

  return `${diagHtml}${tableHtml}${switchHtml}
    <div class="cc-stage-footer">
      <button type="button" class="btn btn-outline" data-cc="open-home">← Danh sách nhóm từ</button>
      <button type="button" class="btn cc-btn-primary" data-cc="stage-next" data-stage="recall" data-mark-understand="1">Đã hiểu bảng đối chiếu · Sang 02 NHỚ →</button>
    </div>`;
}

function ccRenderStageRecall(g) {
  const cards = g.recall_cards || [];
  if (!cards.length) return empty('🃏', 'Chưa có flashcard', 'Nhóm từ này chưa có thẻ ghi nhớ.');
  const idx = Math.min(Math.max(0, ccUi.recallIndex), cards.length - 1);
  const card = cards[idx];
  const revealed = ccUi.revealedCards[card.id] || null;
  const dots = cards
    .map(
      (c, i) => `<button type="button" class="cc-recall-dot ${i === idx ? 'active' : ''} ${c.status !== 'unseen' ? e(c.status) : ''}" data-cc="recall-idx" data-idx="${i}">Thẻ ${i + 1}${c.status === 'remembered' ? ' ✓' : c.status === 'needs_review' ? ' ↻' : ''}</button>`
    )
    .join('');

  const cardBody = revealed
    ? `<span class="cc-tag green">${e(card.category)} · Đáp án</span>
       <div class="cc-flash-answer">${e(revealed.answer)}</div>
       <div class="cc-flash-pinyin">${e(revealed.pinyin)} <button type="button" class="cc-audio-btn light" data-cc="speak" data-text="${e(revealed.answer)}" title="Nghe phát âm">🔊</button></div>
       <div class="cc-flash-explain"><b>Giải thích:</b> ${e(revealed.explanation)}<br><b>Ví dụ:</b> <span class="cn">${e(revealed.example)}</span></div>
       <div class="cc-flash-controls">
         <button type="button" class="btn btn-danger" data-cc="recall-rate" data-card="${e(card.id)}" data-status="needs_review">↻ Cần ôn thêm</button>
         <button type="button" class="btn btn-soft" data-cc="recall-rate" data-card="${e(card.id)}" data-status="remembered">✓ Đã nhớ vững</button>
       </div>`
    : `<span class="cc-tag">${e(card.category)}</span>
       <div class="cc-flash-q">${e(card.prompt)}</div>
       <p class="small-note" style="margin:0 0 18px">Hãy tự nghĩ ra từ phù hợp và điều kiện sử dụng trước khi lật thẻ.</p>
       <button type="button" class="btn cc-btn-primary" data-cc="recall-reveal" data-card="${e(card.id)}">Lật thẻ xem đáp án</button>`;

  return `<section class="cc-panel">
    <div class="cc-panel-head">
      <div>
        <span class="cc-tag">Feature 3 · Contextual Recall</span>
        <h2>Flashcard ghi nhớ theo điều kiện sử dụng</h2>
        <p>Chủ động truy xuất từ dựa trên tình huống (không chỉ học Hán tự → nghĩa dịch).</p>
      </div>
      <span class="cc-chip">Đã đánh giá: ${g.metrics.recall_rated}/${g.metrics.recall_total} · Nhớ vững: ${g.metrics.recall_remembered}</span>
    </div>
    <div class="cc-recall-stage">
      <div class="cc-recall-dots">${dots}</div>
      <div class="cc-flashcard">${cardBody}</div>
      <div class="cc-flash-controls">
        <button type="button" class="btn btn-outline btn-small" data-cc="recall-idx" data-idx="${Math.max(0, idx - 1)}" ${idx === 0 ? 'disabled' : ''}>← Thẻ trước</button>
        <span class="small-note">Thẻ ${idx + 1} / ${cards.length}</span>
        <button type="button" class="btn btn-outline btn-small" data-cc="recall-idx" data-idx="${Math.min(cards.length - 1, idx + 1)}" ${idx === cards.length - 1 ? 'disabled' : ''}>Thẻ tiếp →</button>
      </div>
    </div>
    <div class="cc-stage-footer">
      <button type="button" class="btn btn-outline" data-cc="stage" data-stage="understand">← Quay lại 01 HIỂU</button>
      <button type="button" class="btn cc-btn-primary" data-cc="stage" data-stage="apply">Sang 03 DÙNG (Context Challenge) →</button>
    </div>
  </section>`;
}

function ccRenderQuestionWidget(q, draftValue, attempt, stage) {
  const isFill = q.kind === 'fill';
  const currentVal = draftValue !== undefined ? draftValue : (attempt?.selected_answer || '');
  const opts = q.options || [];
  let inputHtml = '';
  if (isFill) {
    inputHtml = `<div class="cc-fill-box">
      <label class="small-note" for="cc-fill-${e(q.id)}"><b>Điền từ phù hợp</b> (gõ trực tiếp hoặc bấm chọn nhanh gợi ý bên dưới):</label>
      <input id="cc-fill-${e(q.id)}" class="cc-fill-input" type="text" data-cc-fill="${e(q.id)}" data-stage="${e(stage)}" value="${e(currentVal)}" placeholder="Nhập chữ Hán..." />
      <div class="cc-word-chips">
        <span class="small-note">Chọn nhanh:</span>
        ${opts
          .map(
            (opt) => `<button type="button" class="cc-word-chip ${currentVal === opt ? 'active' : ''}" data-cc="fill-chip" data-stage="${e(stage)}" data-qid="${e(q.id)}" data-value="${e(opt)}">${e(opt)}</button>`
          )
          .join('')}
      </div>
    </div>`;
  } else {
    inputHtml = `<div class="cc-options-grid">
      ${opts
        .map(
          (opt, idx) => `<button type="button" class="cc-opt-btn ${currentVal === opt ? 'selected' : ''}" data-cc="q-select" data-stage="${e(stage)}" data-qid="${e(q.id)}" data-value="${e(opt)}">
            <span class="cc-opt-letter">${'ABCD'[idx] || idx + 1}</span>
            <span class="cc-opt-text">${e(opt)}</span>
          </button>`
        )
        .join('')}
    </div>`;
  }

  return `<div class="cc-q-card" style="margin-bottom:16px">
    <div class="flex-between" style="flex-wrap:wrap;gap:8px">
      <span class="cc-tag">${e(q.kind_label || (isFill ? 'Điền từ' : 'Chọn từ'))}</span>
      ${attempt ? `<span class="cc-status-pill ${attempt.is_correct ? 'completed' : 'needs_review'}">${attempt.outcome === 'preferred' ? '✓ Chính xác' : attempt.outcome === 'accepted' ? '≈ Chấp nhận' : '✗ Chưa đúng'}</span>` : ''}
    </div>
    <div class="cc-q-prompt">${ccFormatPrompt(q.prompt)}</div>
    ${inputHtml}
    <div class="btn-row">
      <button type="button" class="btn cc-btn-primary btn-small" data-cc="q-submit" data-stage="${e(stage)}" data-qid="${e(q.id)}" ${String(currentVal).trim() ? '' : 'disabled'}>${attempt ? 'Nộp lại câu này' : 'Kiểm tra đáp án →'}</button>
      <button type="button" class="btn btn-outline btn-small" data-cc="speak" data-text="${e(q.prompt.replace(/_{2,}/g, ''))}">🔊 Nghe câu</button>
    </div>
    ${attempt ? ccRenderFeedback(attempt) : ''}
  </div>`;
}

function ccRenderStageApply(g) {
  const qs = g.challenge_questions || [];
  if (!qs.length) return empty('✍️', 'Chưa có bài luyện tập', 'Nhóm từ này chưa có câu hỏi Context Challenge.');
  const idx = Math.min(Math.max(0, ccUi.challengeIndex), qs.length - 1);
  const q = qs[idx];
  const attempt = g.attempts_map?.[q.id] || null;
  const draft = ccUi.challengeDrafts[q.id];

  const dots = qs
    .map((item, i) => {
      const a = g.attempts_map?.[item.id];
      const cls = a ? (a.is_correct ? 'remembered' : 'needs_review') : '';
      return `<button type="button" class="cc-recall-dot ${i === idx ? 'active' : ''} ${cls}" data-cc="challenge-idx" data-idx="${i}">Câu ${i + 1}${a ? (a.is_correct ? ' ✓' : ' ✗') : ''}</button>`;
    })
    .join('');

  return `<section class="cc-panel">
    <div class="cc-panel-head">
      <div>
        <span class="cc-tag">Feature 4 · Context Challenge</span>
        <h2>Vận dụng trong ngữ cảnh mới</h2>
        <p>Gồm chọn từ, điền từ và đảo ngữ cảnh. Các câu có nhiều sắc thái hợp lệ đều có giải thích rõ, không chấm máy móc.</p>
      </div>
      <span class="cc-chip">Đã làm: ${g.metrics.challenge_attempted}/${g.metrics.challenge_total}</span>
    </div>
    <div class="cc-recall-dots" style="justify-content:flex-start">${dots}</div>
    ${ccRenderQuestionWidget(q, draft, attempt, 'apply')}
    <div class="btn-row" style="justify-content:space-between">
      <button type="button" class="btn btn-outline btn-small" data-cc="challenge-idx" data-idx="${Math.max(0, idx - 1)}" ${idx === 0 ? 'disabled' : ''}>← Câu trước</button>
      <span class="small-note">Câu ${idx + 1} / ${qs.length}</span>
      <button type="button" class="btn btn-outline btn-small" data-cc="challenge-idx" data-idx="${Math.min(qs.length - 1, idx + 1)}" ${idx === qs.length - 1 ? 'disabled' : ''}>Câu tiếp →</button>
    </div>
    <div class="cc-stage-footer">
      <button type="button" class="btn btn-outline" data-cc="stage" data-stage="recall">← Quay lại 02 NHỚ</button>
      <button type="button" class="btn cc-btn-primary" data-cc="stage" data-stage="review">Sang 04 ÔN (Error-based Review) →</button>
    </div>
  </section>`;
}

function ccRenderStageReview(g) {
  const errors = g.errors || [];
  const rvQs = g.review_questions || [];
  const history = g.review_history || [];

  const errorLogHtml = errors.length
    ? `<div class="cc-error-list">
        ${errors
          .slice(0, 6)
          .map(
            (er) => `<div class="cc-error-item">
              <div class="cc-error-item-top">
                <span class="cc-tag warn">${e(er.error_type || 'Lỗi phân biệt')} · ${e(er.stage.toUpperCase())}</span>
                <span class="small-note">${e(String(er.created_at || '').slice(0, 16))}</span>
              </div>
              <div class="cc-error-prompt">${ccFormatPrompt(er.prompt)}</div>
              <div class="cc-error-diff">Bạn đã chọn: <span class="wrong">${e(er.selected_answer)}</span> · Đáp án phù hợp: <span class="right">${e(er.preferred_answer)}</span></div>
              <p class="small-note" style="margin:5px 0 0;color:#4B5F7A">${e(er.explanation)}</p>
            </div>`
          )
          .join('')}
      </div>`
    : `<div class="empty" style="padding:26px"><div class="empty-icon">✓</div><strong>Chưa có lỗi sai nào trong nhóm này</strong><p style="margin-bottom:0">Khi bạn trả lời sai ở HIỂU, DÙNG hoặc ÔN, lỗi sẽ tự động được lưu ở đây để tập trung khắc phục.</p></div>`;

  const banner = ccUi.lastReviewBanner
    ? `<div class="cc-feedback ${ccUi.lastReviewBanner.passed ? 'preferred' : 'incorrect'}" style="margin-bottom:16px">
        <div class="cc-feedback-head">
          <strong>${ccUi.lastReviewBanner.passed ? '✓ Hoàn thành phiên ôn tập!' : '↻ Chưa đạt ngưỡng 67% — hãy ôn lại các câu sai'}</strong>
          <span class="cc-chip">Kết quả: ${ccUi.lastReviewBanner.correct_count}/${ccUi.lastReviewBanner.total_questions} (${ccUi.lastReviewBanner.accuracy}%)</span>
        </div>
        <p class="cc-feedback-body" style="margin:0">${ccUi.lastReviewBanner.passed ? `Đã xử lý ${ccUi.lastReviewBanner.resolved_errors} câu từng sai và cập nhật tiến độ nhóm từ.` : 'Xem kỹ phần giải thích từng phương án và nộp lại các câu chưa đúng.'}</p>
      </div>`
    : '';

  const historyHtml = history.length
    ? `<section class="cc-panel">
        <div class="cc-panel-head"><div><span class="cc-tag green">Lịch sử ôn lại</span><h2>Các phiên ôn tập đã lưu</h2></div></div>
        <div class="cc-table-wrap" style="border:0">
          <table class="cc-history-table">
            <thead><tr><th>Phiên</th><th>Kết quả</th><th>Độ chính xác</th><th>Lỗi xử lý</th><th>Thời gian</th></tr></thead>
            <tbody>
              ${history
                .map(
                  (h, i) => `<tr>
                    <td>#${history.length - i}</td>
                    <td>${h.correct_count}/${h.total_questions}</td>
                    <td><strong>${h.accuracy}%</strong></td>
                    <td>${h.resolved_errors}</td>
                    <td>${e(String(h.completed_at || '').slice(0, 16))}</td>
                  </tr>`
                )
                .join('')}
            </tbody>
          </table>
        </div>
      </section>`
    : '';

  return `<section class="cc-panel">
      <div class="cc-panel-head">
        <div>
          <span class="cc-tag warn">Feature 5 · Error-based Review</span>
          <h2>Lỗi sai thực tế của bạn</h2>
          <p>Lưu tự động từng câu sai kèm loại lỗi và giải thích khắc phục cho riêng tài khoản này.</p>
        </div>
        <span class="cc-chip">${g.metrics.unresolved_error_count ? `${g.metrics.unresolved_error_count} lỗi chưa xử lý` : 'Không còn lỗi tồn đọng'}</span>
      </div>
      ${errorLogHtml}
    </section>
    <section class="cc-panel">
      <div class="cc-panel-head">
        <div>
          <span class="cc-tag">Bài ôn ngữ cảnh mới</span>
          <h2>Thực hành sửa lỗi & kiểm chứng chuyển giao</h2>
          <p>Hoàn thành các câu bên dưới (cần đạt tối thiểu 67% để đánh dấu hoàn thành phiên ôn). Một số câu có <b>Accepted Answers</b> được chấm mở.</p>
        </div>
        <span class="cc-chip">Đã làm: ${g.metrics.review_attempted}/${g.metrics.review_total}</span>
      </div>
      ${banner}
      ${rvQs
        .map((q) => ccRenderQuestionWidget(q, ccUi.reviewDrafts[q.id], g.attempts_map?.[q.id] || null, 'review'))
        .join('')}
      <div class="cc-stage-footer">
        <button type="button" class="btn btn-outline" data-cc="stage" data-stage="apply">← Quay lại 03 DÙNG</button>
        <div class="btn-row">
          <button type="button" class="btn cc-btn-primary" data-cc="review-complete" ${g.metrics.review_attempted ? '' : 'disabled'}>✓ Hoàn thành phiên ôn tập →</button>
          <button type="button" class="btn btn-outline" data-cc="open-home">Về tổng quan Studio</button>
        </div>
      </div>
    </section>
    ${historyHtml}`;
}

function ccRenderWorkspace(g) {
  const m = g.metrics;
  const stage = ccUi.stage || m.current_stage || 'understand';
  let body = '';
  if (stage === 'understand') body = ccRenderStageUnderstand(g);
  else if (stage === 'recall') body = ccRenderStageRecall(g);
  else if (stage === 'apply') body = ccRenderStageApply(g);
  else body = ccRenderStageReview(g);

  const stageDone = {
    understand: m.understand_done,
    recall: m.recall_done,
    apply: m.apply_done,
    review: m.review_done,
  };

  return `<div style="margin-bottom:14px">
      <button type="button" class="btn btn-outline btn-small" data-cc="open-home">← Tất cả nhóm từ</button>
    </div>
    <section class="cc-ws-hero">
      <div>
        <span class="cc-eyebrow-pill">NHÓM ${String(g.position).padStart(2, '0')} · ${e(g.hsk_level)} · ${e(g.focus_tag)}</span>
        <h1>${e(g.title)}</h1>
        <div class="cc-ws-pinyin">${e(g.pinyin_summary)} · ${e(g.meaning_summary)}</div>
        <p>${e(g.overview_note)}</p>
      </div>
      <div class="cc-ws-metrics">
        <span class="cc-ws-pill">Tiến độ: ${m.stages_completed}/4 (${m.progress_pct}%)</span>
        <span class="cc-ws-pill">Chính xác: ${m.attempts ? m.accuracy + '%' : '—'}</span>
        <span class="cc-ws-pill">${e(CC_STATUS_LABEL[m.status] || m.status)}</span>
      </div>
    </section>
    <div class="cc-provenance">${e(g.provenance)}</div>
    <nav class="cc-stepper" aria-label="Quy trình Hiểu Nhớ Dùng Ôn">
      ${CC_STAGES.map(
        ([key, num, label, sub]) => `<button type="button" class="cc-step ${stage === key ? 'active' : ''} ${stageDone[key] ? 'done' : ''}" data-cc="stage" data-stage="${key}">
          <span class="cc-step-num">${stageDone[key] ? '✓' : num}</span>
          <div><strong>${label}</strong><small>${e(sub)}</small></div>
        </button>`
      ).join('')}
    </nav>
    ${body}`;
}

async function renderContextContrast() {
  const m = ccRoute();
  const slug = m ? m[1] : null;
  const routeStage = m ? m[2] : null;

  if (!slug) {
    ccUi.slug = null;
    ccUi.group = null;
    ccUi.lastReviewBanner = null;
    const data = await api('/context-contrast/overview');
    if (state.view !== 'context-contrast') return;
    ccUi.overview = data;
    $('#main').innerHTML = ccRenderOverview(data);
    return;
  }

  const g = await api(`/context-contrast/groups/${encodeURIComponent(slug)}`);
  if (state.view !== 'context-contrast') return;
  if (ccUi.slug !== slug) {
    ccUi.slug = slug;
    ccUi.switchIndex = 0;
    ccUi.recallIndex = 0;
    ccUi.revealedCards = {};
    ccUi.diagChoice = '';
    ccUi.challengeIndex = 0;
    ccUi.challengeDrafts = {};
    ccUi.reviewDrafts = {};
    ccUi.lastReviewBanner = null;
  }
  ccUi.group = g;
  ccUi.stage = routeStage || g.metrics?.current_stage || 'understand';
  $('#main').innerHTML = ccRenderWorkspace(g);
}

function ccPaintWorkspace() {
  if (state.view === 'context-contrast' && ccUi.group) {
    $('#main').innerHTML = ccRenderWorkspace(ccUi.group);
  }
}

async function ccSwitchStage(newStage, markUnderstandDone = false) {
  if (!ccUi.group) return;
  ccUi.stage = newStage;
  history.replaceState(null, '', `#context-contrast/${ccUi.group.slug}/${newStage}`);
  ccPaintWorkspace();
  window.scrollTo({ top: 0, behavior: 'smooth' });
  try {
    const res = await post(`/context-contrast/groups/${encodeURIComponent(ccUi.group.slug)}/stage`, {
      stage: newStage,
      mark_understand_done: !!markUnderstandDone,
    });
    if (ccUi.group && res.metrics) {
      ccUi.group.metrics = res.metrics;
      ccPaintWorkspace();
    }
  } catch (err) {
    toast(err.message, true);
  }
}

document.addEventListener('click', async (ev) => {
  const el = ev.target.closest('[data-cc]');
  if (!el) return;
  const action = el.dataset.cc;

  if (action === 'open-home') {
    location.hash = 'context-contrast';
    if (state.view === 'context-contrast') await renderContextContrast();
    return;
  }
  if (action === 'open-group') {
    const slug = el.dataset.slug;
    const stage = el.dataset.stage || '';
    const nextHash = `context-contrast/${slug}${stage ? '/' + stage : ''}`;
    if (location.hash === '#' + nextHash && state.view === 'context-contrast') {
      await renderContextContrast();
    } else {
      location.hash = nextHash;
    }
    return;
  }
  if (action === 'speak') {
    ccSpeak(el.dataset.text || '');
    return;
  }
  if (!ccUi.group) return;

  if (action === 'stage') {
    await ccSwitchStage(el.dataset.stage, false);
    return;
  }
  if (action === 'stage-next') {
    await ccSwitchStage(el.dataset.stage, el.dataset.markUnderstand === '1');
    return;
  }
  if (action === 'switch-idx') {
    ccUi.switchIndex = Number(el.dataset.idx) || 0;
    ccPaintWorkspace();
    return;
  }
  if (action === 'diag-select') {
    ccUi.diagChoice = el.dataset.value || '';
    ccPaintWorkspace();
    return;
  }
  if (action === 'diag-submit') {
    const diag = ccUi.group.diagnostic;
    if (!diag) return;
    const chosen = ccUi.diagChoice || ccUi.group.attempts_map?.[diag.id]?.selected_answer || '';
    if (!chosen) return;
    el.disabled = true;
    try {
      const res = await post(`/context-contrast/groups/${encodeURIComponent(ccUi.group.slug)}/answer`, {
        stage: 'understand',
        question_id: diag.id,
        answer: chosen,
      });
      ccUi.group.attempts_map[diag.id] = res;
      ccUi.group.metrics = res.metrics;
      ccUi.group.errors = res.errors;
      ccPaintWorkspace();
      toast(
        res.is_correct
          ? 'Chính xác! Đã mở phân tích Why B, Not A?.'
          : 'Đã ghi nhận lỗi vào Error-based Review. Xem giải thích bên dưới!'
      );
    } catch (err) {
      toast(err.message, true);
      el.disabled = false;
    }
    return;
  }
  if (action === 'recall-idx') {
    ccUi.recallIndex = Number(el.dataset.idx) || 0;
    ccPaintWorkspace();
    return;
  }
  if (action === 'recall-reveal') {
    const cardId = el.dataset.card;
    el.disabled = true;
    try {
      const res = await post(
        `/context-contrast/groups/${encodeURIComponent(ccUi.group.slug)}/recall/${encodeURIComponent(cardId)}/reveal`,
        {}
      );
      ccUi.revealedCards[cardId] = res;
      ccPaintWorkspace();
    } catch (err) {
      toast(err.message, true);
      el.disabled = false;
    }
    return;
  }
  if (action === 'recall-rate') {
    const cardId = el.dataset.card;
    const status = el.dataset.status;
    el.disabled = true;
    try {
      const res = await post(
        `/context-contrast/groups/${encodeURIComponent(ccUi.group.slug)}/recall/${encodeURIComponent(cardId)}`,
        { status }
      );
      const cardObj = (ccUi.group.recall_cards || []).find((c) => c.id === cardId);
      if (cardObj) {
        cardObj.status = res.card.status;
        cardObj.attempts = res.card.attempts;
      }
      ccUi.group.metrics = res.metrics;
      if (ccUi.recallIndex < (ccUi.group.recall_cards || []).length - 1) {
        ccUi.recallIndex += 1;
      }
      ccPaintWorkspace();
      toast(status === 'remembered' ? 'Đã đánh dấu: Nhớ vững.' : 'Đã thêm thẻ vào danh sách cần ôn.');
    } catch (err) {
      toast(err.message, true);
      el.disabled = false;
    }
    return;
  }
  if (action === 'challenge-idx') {
    ccUi.challengeIndex = Number(el.dataset.idx) || 0;
    ccPaintWorkspace();
    return;
  }
  if (action === 'q-select' || action === 'fill-chip') {
    const st = el.dataset.stage;
    const qid = el.dataset.qid;
    const val = el.dataset.value || '';
    if (st === 'apply') ccUi.challengeDrafts[qid] = val;
    else ccUi.reviewDrafts[qid] = val;
    ccPaintWorkspace();
    return;
  }
  if (action === 'q-submit') {
    const st = el.dataset.stage;
    const qid = el.dataset.qid;
    const draft = st === 'apply' ? ccUi.challengeDrafts[qid] : ccUi.reviewDrafts[qid];
    const fallback = ccUi.group.attempts_map?.[qid]?.selected_answer || '';
    const answer = String(draft !== undefined ? draft : fallback).trim();
    if (!answer) {
      toast('Hãy chọn hoặc nhập đáp án trước khi nộp.', true);
      return;
    }
    el.disabled = true;
    try {
      const res = await post(`/context-contrast/groups/${encodeURIComponent(ccUi.group.slug)}/answer`, {
        stage: st,
        question_id: qid,
        answer,
      });
      ccUi.group.attempts_map[qid] = res;
      ccUi.group.metrics = res.metrics;
      ccUi.group.errors = res.errors;
      ccPaintWorkspace();
      toast(
        res.outcome === 'preferred'
          ? 'Chính xác! Đáp án ưu tiên.'
          : res.outcome === 'accepted'
            ? 'Chấp nhận được! Xem sắc thái phân biệt bên dưới.'
            : 'Chưa đúng — đã ghi nhận lỗi để ôn lại.'
      );
    } catch (err) {
      toast(err.message, true);
      el.disabled = false;
    }
    return;
  }
  if (action === 'review-complete') {
    el.disabled = true;
    try {
      const res = await post(`/context-contrast/groups/${encodeURIComponent(ccUi.group.slug)}/review/complete`, {});
      ccUi.lastReviewBanner = res.session;
      ccUi.group.metrics = res.metrics;
      ccUi.group.review_history = res.review_history;
      ccPaintWorkspace();
      toast(
        res.passed
          ? `Đã hoàn thành phiên ôn (${res.session.accuracy}%)!`
          : `Phiên ôn đạt ${res.session.accuracy}% — thử sửa các câu chưa đúng.`
      );
    } catch (err) {
      toast(err.message, true);
      el.disabled = false;
    }
  }
});

document.addEventListener('input', (ev) => {
  const input = ev.target;
  if (!input?.dataset?.ccFill) return;
  const qid = input.dataset.ccFill;
  const st = input.dataset.stage;
  if (st === 'apply') ccUi.challengeDrafts[qid] = input.value;
  else ccUi.reviewDrafts[qid] = input.value;
  const submitBtn = document.querySelector(`[data-cc="q-submit"][data-qid="${qid}"]`);
  if (submitBtn) submitBtn.disabled = !input.value.trim();
});
