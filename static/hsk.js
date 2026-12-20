/* HSK courses live inside the original Study Studio SPA; no new standalone site.
   Historical personal Library data/routes are untouched. */
const hskUi={lesson:null,tab:'vocabulary',page:1,quizAnswered:{},quizResults:{},quizActive:1,reveals:{},search:'',sourceOpen:false};
const HSK_SUBTITLES=['Sơ cấp 1','Sơ cấp 2','Trung cấp 1','Trung cấp 2'];
function hskRoute(){return /^#hsk(?:\/([1-4])(?:\/([1-9]\d*))?)?$/.exec(location.hash)}
window.addEventListener('hashchange',()=>{
  if(!state.user || !state.learningPath?.onboarding_completed)return;
  if(hskRoute())navigate('hsk');
  else if(typeof ccRoute==='function' && ccRoute())navigate('context-contrast');
  else navigate('dashboard');
});
function hskLink(hash,label){return `<a class="btn btn-outline" href="#hsk${hash}">${e(label)}</a>`}
function hskPct(total,completed){return total?Math.round(100*completed/total):0}
function hskFormatLines(txt){return e(txt||'').replace(/\n/g,'<br>')}
function hskHasCjk(txt){return /[\u4e00-\u9fff]/.test(txt||'')}
function hskCatalog(courses){
  return header('Khóa học tiếng Trung','Lộ trình HSK của bạn','Học theo bài trong giáo trình. Thư viện tài liệu cá nhân vẫn hoạt động độc lập.')+
    `<div class="grid two hsk-catalog">${courses.map(c=>`<section class="card"><div class="eyebrow">HSK ${c.level} · ${HSK_SUBTITLES[c.level-1]||''}</div><h2>HSK ${c.level}</h2><p>${c.total} bài trong giáo trình · ${c.completed} bài hoàn thành</p>${progressBar(hskPct(c.total,c.completed))}<div style="margin-top:18px">${hskLink('/'+c.level,c.total?'Xem lộ trình →':'Xem khóa học →')}</div>${c.total?'':'<p class="small-note">Chưa nhập giáo trình ở cấp này.</p>'}</section>`).join('')}</div>`;
}
function hskList(level,lessons){
  const lv=Number(level);
  const sub=HSK_SUBTITLES[lv-1]||'';
  return header('Khóa học tiếng Trung / HSK '+lv,'HSK '+lv+(sub?' · '+sub:''),`Lộ trình ${lessons.length} bài theo đúng thứ tự giáo trình`,hskLink('','← Các cấp độ'))+
    (lessons.length?`<div class="hsk-lesson-grid">${lessons.map(l=>`<section class="card hsk-lesson-item"><div class="eyebrow">BÀI ${String(l.number).padStart(2,'0')}</div><h2 class="hsk-chinese">${e(l.title)}</h2><p class="small-note">${l.passed===3?'✓ Đã đạt cả 3 quiz':l.attempted?'Đang học · '+l.passed+'/3 quiz đạt':'Chưa làm quiz'}</p><div>${hskLink('/'+lv+'/'+l.number,l.attempted?'Tiếp tục học →':'Học bài →')}</div></section>`).join('')}</div>`:
    empty('📖','Chưa nhập bài học','Danh sách sẽ hiển thị khi giáo trình HSK '+lv+' được nhập và xác minh.'));
}
function hskTextbookPager(b, heading='Trang sách giáo trình nguyên bản', expanded=false){
  const pages=b.source_pages||[];
  if(!pages.length)return '';
  if(!pages.includes(hskUi.page))hskUi.page=pages[0];
  const page=hskUi.page;
  expanded=expanded||hskUi.sourceOpen;
  return `<section class="hsk-reference card" aria-label="${e(heading)}">
    <div class="hsk-reference-head"><div><div class="hsk-tag source">NGUỒN GIÁO TRÌNH GỐC</div><h3>${e(heading)}</h3>
      <p class="small-note">Trang in ${page} / ${pages[pages.length-1]} · PDF trang ${page+15}. Hình ảnh nguyên bản từ sách người dùng cung cấp.</p></div>
      <button class="btn btn-outline btn-small" type="button" data-hsk="source-toggle">${expanded?'Thu gọn ảnh sách':'Mở / thu gọn ảnh sách'}</button></div>
    <div class="hsk-reference-inner" ${expanded?'':'hidden'}>
      <div class="hsk-source-controls">
        <button type="button" class="btn btn-outline btn-small" data-hsk="page-prev" ${page===pages[0]?'disabled':''}>← Trang trước</button>
        <label for="hsk-page-select">Trang <select id="hsk-page-select">${pages.map(p=>`<option value="${p}" ${p===page?'selected':''}>${p}</option>`).join('')}</select> / ${pages.length} trang</label>
        <button type="button" class="btn btn-outline btn-small" data-hsk="page-next" ${page===pages[pages.length-1]?'disabled':''}>Trang sau →</button>
      </div>
      <a href="/api/hsk/${b.level}/${b.number}/source/${page}" target="_blank" rel="noopener" aria-label="Mở trang gốc kích thước lớn">
        <img loading="lazy" class="hsk-source-image" src="/api/hsk/${b.level}/${b.number}/source/${page}" alt="Trang ${page}, sách HSK ${b.level}, Bài ${b.number}" />
      </a>
      <p class="small-note">Nhấn vào ảnh để phóng lớn. Để xem toàn bộ bài gốc hãy lần lượt chuyển các trang ở đây hoặc chọn tab Bản gốc.</p>
    </div>
  </section>`;
}
function hskDecoratedLine(l, withAudio=true){
  const speakTxt=l.tts_text||l.hanzi||'';
  return `<div class="hsk-example-line"><div class="hsk-example-zh">${e(l.hanzi||'')} ${withAudio&&hskHasCjk(speakTxt)?`<button type="button" class="hsk-audio-small" data-hsk="speak" data-text="${e(speakTxt)}" title="Nghe câu">🔊</button>`:''}</div>
  ${l.pinyin?`<div class="hsk-pinyin">${e(l.pinyin)}</div>`:''}${l.meaning_vi?`<div class="hsk-translation">${hskFormatLines(l.meaning_vi)}</div>`:''}</div>`;
}
function hskProvBadge(prov, fallback='Bổ sung'){
  const label=prov||fallback;
  const isSrc=/nguồn docx|đối chiếu/i.test(label) && !/bổ sung|biên soạn mới/i.test(label);
  return `<span class="hsk-tag ${isSrc?'source':'add'}">${e(label)}</span>`;
}
function hskVocabulary(b){
  const cards=b.vocab_cards||[];
  const isDocx=b.seed_origin==='hsk234_docx';
  const countLabel=isDocx?`${cards.length} TỪ VỰNG`:`${cards.length} THẺ ĐÃ BIÊN TẬP`;
  const introNote=isDocx
    ?`<div class="hsk-note blue">Danh sách gồm toàn bộ <strong>${cards.length} mục từ vựng</strong> trích xuất theo đúng thứ tự trong <strong>${e(b.source_file||'tài liệu nguồn')}</strong> (Chữ Hán, Pinyin, Âm Hán Việt, từ loại, nghĩa, cách dùng và ví dụ).</div>${(b.vocab_notes||[]).map(n=>`<div class="hsk-note">${hskFormatLines(n)}</div>`).join('')}`
    :`<div class="hsk-note blue">Danh sách bên dưới là <strong>các từ đã số hóa có chọn lọc</strong>, không phải toàn bộ từ mới trong sách. Các mục được biên soạn bổ sung có nhãn riêng. Xem đầy đủ trang từ mới gốc ở phần nguồn cuối tab.</div>`;
  return `<div class="hsk-section-heading"><div><div class="hsk-tag">PHẦN 1 / 词汇</div><h2>Từ vựng · Vocabulary</h2><p>Học chữ Hán, Pinyin, âm Hán Việt, cách dùng và ví dụ. Nhấn loa để luyện nghe.</p></div><span class="hsk-count">${countLabel}</span></div>
  ${introNote}
  <div class="hsk-vocab-tools"><label><span class="sr-only">Tìm từ vựng</span><input type="search" id="hsk-vocab-filter" placeholder="🔎 Tìm chữ Hán, Pinyin, nghĩa, Hán Việt…" value="${e(hskUi.search||'')}"/></label><button type="button" class="btn btn-outline btn-small" data-hsk="search-clear">Xóa tìm kiếm</button></div>
  <div class="hsk-vocab-grid">${cards.map((w,i)=>{
    const searchBlob=[w.hanzi,w.pinyin,w.meaning_vi,w.hanviet,w.usage,w.pos].filter(Boolean).join(' ').toLocaleLowerCase();
    const speakWord=w.tts_text||w.hanzi||'';
    const exList=(w.examples&&w.examples.length)?w.examples:[w.example].filter(Boolean);
    return `<article class="card hsk-vocab-card" ${hskUi.search&&!searchBlob.includes(hskUi.search.toLocaleLowerCase().trim())?'hidden':''} data-search="${e(searchBlob)}">
    <div class="hsk-word-top"><div class="hsk-word-no">${String(i+1).padStart(2,'0')} / ${cards.length}</div><button class="hsk-speaker" type="button" data-hsk="speak" data-text="${e(speakWord)}" aria-label="Nghe từ ${e(w.hanzi)}">🔊</button></div>
    ${w.group?`<div class="hsk-vocab-group">${e(w.group)}</div>`:''}
    <div class="hsk-hanzi">${e(w.hanzi)}</div>
    <div class="hsk-word-meta"><span class="hsk-pinyin hsk-word-pinyin">${e(w.pinyin||'')}</span>${w.pos?`<span class="hsk-pos-badge">${e(w.pos)}</span>`:''}</div>
    ${w.hanviet?`<p class="hsk-hanviet">Âm Hán Việt: <strong>${e(w.hanviet)}</strong></p>`:''}
    <p class="hsk-word-meaning">${e(w.meaning_vi||'Chưa có nghĩa xác minh')}</p>
    ${w.usage?`<div class="hsk-usage"><div class="hsk-block-label">CÁCH DÙNG</div><p>${hskFormatLines(w.usage)}</p></div>`:''}
    ${(w.collocations||[]).map(c=>`<div class="hsk-collocation"><div class="hsk-block-label">CỤM TỪ THƯỜNG GẶP ${hskProvBadge(c.provenance)}</div>${hskDecoratedLine(c,false)}</div>`).join('')}
    ${exList.map(c=>`<div class="hsk-example"><div class="hsk-block-label">CÂU VÍ DỤ ${hskProvBadge(c.provenance)}</div>${hskDecoratedLine(c)}</div>`).join('')}
    <div class="hsk-word-footer"><span>${w.source_page?`Trang sách ${e(w.source_page)}`:e(b.source_file||'Nguồn DOCX')}</span><button class="btn btn-outline btn-small" type="button" data-hsk="save-word" data-index="${i}" ${b.saved_words?.includes(i)?'disabled':''}>${b.saved_words?.includes(i)?'✓ Đã lưu':'☆ Lưu từ'}</button></div>
    </article>`;
  }).join('')}</div>
  <div class="hsk-audio-controls"><button class="btn btn-outline btn-small" type="button" data-hsk="stop-audio">⏹ Dừng phát âm</button></div>
  ${hskTextbookPager(b,'Danh mục từ mới đầy đủ trong trang sách gốc')}`;
}
function hskSpeaking(b){
  const sections=b.speaking_items||[];
  return `<div class="hsk-section-heading"><div><div class="hsk-tag">PHẦN 2 / 看图说话</div><h2>Luyện nói theo tranh</h2><p>Quan sát tranh gốc, nghe câu hỏi, thử trả lời rồi mở đáp án gợi ý.</p></div></div>
  <div class="hsk-speaking-grid">${sections.map((s,i)=>`<article class="card hsk-speaking-card">
  <div class="hsk-tag source">TRANH WARM-UP TRONG SÁCH</div><img class="hsk-speaking-image" loading="lazy" src="/api/hsk/${b.level}/${b.number}/source/${s.image_page}" alt="Tranh từ trang ${s.image_page} bài ${b.number}"/>
  <div class="hsk-block-label">CÂU HỎI GỢI Ý <span class="hsk-tag add">Bổ sung</span></div>${hskDecoratedLine(s.prompt)}
  <button class="btn btn-outline" type="button" data-hsk="toggle-answer" data-key="speak-${i}">${hskUi.reveals['speak-'+i]?'Ẩn câu trả lời':'Xem câu trả lời gợi ý'}</button>
  ${hskUi.reveals['speak-'+i]?`<div class="hsk-answer-box">${hskDecoratedLine(s.answer)}</div>`:''}
  </article>`).join('')}</div><button class="btn btn-outline btn-small" type="button" data-hsk="stop-audio">⏹ Dừng phát âm</button>`;
}
function hskReading(b){
  const texts=b.reading_items||[];
  const isDocx=b.seed_origin==='hsk234_docx';
  if(!isDocx){
    const transcribed=texts.map(t=>`<article class="card hsk-reading-card"><div class="hsk-reading-title"><h3>${e(t.title)}</h3><span class="hsk-tag source">ĐỐI CHIẾU TRANG ${t.page}</span></div>
    ${t.lines.map(l=>`<div class="hsk-speech"><div class="hsk-speaker-line"><span class="hsk-speaker-name">${e(l.speaker)}</span><button class="btn btn-outline btn-small" type="button" data-hsk="speak" data-text="${e(l.hanzi)}">🔊 Nghe lượt thoại</button></div>
    <div class="hsk-speech-zh">${e(l.hanzi)}</div><div class="hsk-pinyin">${e(l.pinyin)}</div><div class="hsk-translation">${e(l.meaning_vi)}</div></div>`).join('')}
    <button class="btn btn-outline btn-small" type="button" data-hsk="speak" data-text="${e(t.lines.map(l=>l.hanzi).join(' '))}">🔊 Nghe cả hội thoại</button></article>`).join('');
    const supplement=(b.grammar_points||[]).slice(0,3).map(g=>`<div class="hsk-reading-mini">${hskDecoratedLine(g.examples[0])}</div>`).join('');
    return `<div class="hsk-section-heading"><div><div class="hsk-tag">PHẦN ${b.speaking_items?.length?3:2} / 课文</div><h2>Bài khóa · Đọc và nghe</h2><p>Đọc theo lượt thoại, nghe phát âm và đối chiếu nội dung gốc.</p></div></div>
    ${texts.length?`<div class="hsk-note blue">${texts.length} hội thoại đã được đối chiếu và số hóa. Phiên âm, bản dịch tiếng Việt là phần phục vụ tự học.</div><div class="hsk-reading-grid">${transcribed}</div>`:
    `<div class="hsk-note">Bài ${b.number} có bài khóa trong trang sách nguyên bản bên dưới, <b>chưa có bản gõ hội thoại đã đối chiếu từng câu</b>. Để không biến OCR chưa kiểm duyệt thành nội dung sách, hãy đọc nguyên văn theo ảnh gốc. Các câu mẫu bổ sung dưới đây chỉ để khởi động trước khi đọc.</div>
    <section class="card hsk-reading-practice"><div class="hsk-block-label">LUYỆN ĐỌC NGẮN <span class="hsk-tag add">Bổ sung — không phải bài khóa gốc</span></div><h3>${e(b.theme_vi||b.title)}</h3>${supplement}</section>`}
    <div class="hsk-audio-controls"><button type="button" class="btn btn-outline btn-small" data-hsk="stop-audio">⏹ Dừng đọc</button></div>
    ${hskTextbookPager(b,'Toàn văn bài khóa nguyên bản trong sách',true)}`;
  }

  const isGap=b.reading_kind && b.reading_kind!=='full';
  const banner=isGap
    ?`<div class="hsk-note warn"><strong>⚠ ${e(b.reading_gap_note)}</strong></div>`
    :`<div class="hsk-note blue">Toàn bộ <strong>${texts.length} bài khóa</strong> nguyên văn từ <strong>${e(b.source_file||'DOCX')}</strong>, kèm Pinyin, bản dịch tiếng Việt và nút phát âm.</div>`;

  const cardsHtml=texts.map(t=>{
    const renderSpeech=(l,idx)=>{
      const label=l.speaker?e(l.speaker):`Đoạn ${idx+1}`;
      return `<div class="hsk-speech"><div class="hsk-speaker-line"><span class="hsk-speaker-name">${label}</span>${hskHasCjk(l.hanzi)?`<button class="btn btn-outline btn-small" type="button" data-hsk="speak" data-text="${e(l.hanzi)}">🔊 Nghe</button>`:''}</div>
      <div class="hsk-speech-zh">${e(l.hanzi)}</div>${l.pinyin?`<div class="hsk-pinyin">${e(l.pinyin)}</div>`:''}${l.meaning_vi?`<div class="hsk-translation">${e(l.meaning_vi)}</div>`:''}</div>`;
    };
    const allLines=t.lines?.length?t.lines:(t.practice_lines?.length?t.practice_lines:t.key_sentences||[]);
    const fullText=allLines.map(l=>l.hanzi).filter(Boolean).join(' ');
    return `<article class="card hsk-reading-card">
      <div class="hsk-reading-title"><h3>${e(t.title)}</h3><span class="hsk-tag ${isGap?'add':'source'}">${isGap?'TÓM TẮT / CONTENT GAP':'NGUYÊN VĂN TRONG NGUỒN'}</span></div>
      ${t.context?`<p class="hsk-reading-context">${e(t.context)}</p>`:''}
      ${t.summary?`<div class="hsk-reading-summary"><div class="hsk-block-label">TÓM TẮT NỘI DUNG <span class="hsk-tag source">Nguồn DOCX</span></div><p>${hskFormatLines(t.summary)}</p></div>`:''}
      ${(t.key_patterns||[]).length?`<div class="hsk-reading-patterns"><div class="hsk-block-label">MẪU CÂU TRỌNG TÂM</div><ul>${t.key_patterns.map(p=>`<li>${e(p)}</li>`).join('')}</ul></div>`:''}
      ${(t.comprehension_qa||[]).length?`<div class="hsk-reading-patterns"><div class="hsk-block-label">CÂU HỎI SAU BÀI</div><ul>${t.comprehension_qa.map(q=>`<li>${e(q)}</li>`).join('')}</ul></div>`:''}
      ${(t.lines||[]).map((l,idx)=>renderSpeech(l,idx)).join('')}
      ${(t.key_sentences||[]).length?`<div class="hsk-block-label" style="margin-top:14px">CỤM / CÂU TRỌNG ĐIỂM <span class="hsk-tag source">Trích từ nguồn DOCX — không phải toàn văn</span></div>${t.key_sentences.map((l,idx)=>renderSpeech(l,idx)).join('')}`:''}
      ${(t.practice_lines||[]).length?`<div class="hsk-block-label" style="margin-top:14px">LUYỆN ĐỌC / HỘI THOẠI LUYỆN TẬP <span class="hsk-tag add">Biên soạn mới trong DOCX — không phải nguyên văn giáo trình</span></div>${t.practice_lines.map((l,idx)=>renderSpeech(l,idx)).join('')}`:''}
      ${(t.tips||[]).map(tip=>`<div class="hsk-reading-tip">${hskFormatLines(tip)}</div>`).join('')}
      ${fullText?`<button class="btn btn-outline btn-small" style="margin-top:8px" type="button" data-hsk="speak" data-text="${e(fullText)}">🔊 Nghe toàn đoạn</button>`:''}
    </article>`;
  }).join('');

  return `<div class="hsk-section-heading"><div><div class="hsk-tag">PHẦN 2 / 课文</div><h2>Bài khóa · Đọc và nghe</h2><p>Đọc theo lượt thoại hoặc đoạn văn, nghe phát âm và đối chiếu bản dịch tiếng Việt.</p></div><span class="hsk-count">${texts.length} BÀI KHÓA</span></div>
  ${banner}
  <div class="hsk-reading-grid">${cardsHtml}</div>
  <div class="hsk-audio-controls"><button type="button" class="btn btn-outline btn-small" data-hsk="stop-audio">⏹ Dừng đọc</button></div>`;
}
function hskGrammar(b){
  const items=b.grammar_points||[];
  const isDocx=b.seed_origin==='hsk234_docx';
  const note=isDocx
    ?`<div class="hsk-note blue">Mỗi chủ điểm ngữ pháp được tách thành từng card riêng từ <strong>${e(b.source_file||'DOCX')}</strong>, gồm cấu trúc, ý nghĩa, cách dùng, lưu ý và câu ví dụ có phát âm.</div>`
    :`<div class="hsk-note blue">Tên cấu trúc HSK 1 được đối chiếu với mục lục (trừ các chủ điểm bổ sung ở Bài 1). <strong>Công thức, giải thích tiếng Việt và ví dụ ở đây do biên tập bổ sung.</strong> Nội dung giảng giải đầy đủ nguyên bản nằm ở trang gốc phía dưới.</div>`;
  return `<div class="hsk-section-heading"><div><div class="hsk-tag">PHẦN NGỮ PHÁP / 语法</div><h2>Ngữ pháp · Cấu trúc và cách dùng</h2><p>Mỗi cấu trúc là một card riêng, có công thức, giải thích và ví dụ để thực hành ngay.</p></div><span class="hsk-count">${items.length} CHỦ ĐIỂM</span></div>
  ${note}
  <div class="hsk-grammar-grid">${items.map((g,i)=>{
    const notes=Array.isArray(g.notes_vi)?g.notes_vi:(g.notes_vi?[g.notes_vi]:[]);
    return `<article class="card hsk-grammar-card"><div class="hsk-grammar-index">${String(i+1).padStart(2,'0')} / ${items.length}</div><h3>${e(g.title)}</h3>
    ${g.meaning_vi?`<p class="hsk-grammar-name">${hskFormatLines(g.meaning_vi)}</p>`:''}
    <div class="hsk-formula"><strong>Cấu trúc:</strong><span>${hskFormatLines(g.formula)}</span></div>
    ${g.explanation_vi?`<details open><summary>Ý nghĩa và cách sử dụng</summary><p class="hsk-grammar-explain">${hskFormatLines(g.explanation_vi)}</p></details>`:''}
    ${notes.length?`<div class="hsk-grammar-notes"><strong>Lưu ý / Mở rộng:</strong><ul>${notes.map(n=>`<li>${hskFormatLines(n)}</li>`).join('')}</ul></div>`:''}
    ${(g.examples||[]).length?`<div class="hsk-block-label">VÍ DỤ MINH HỌA ${isDocx?'<span class="hsk-tag source">Nguồn DOCX</span>':'<span class="hsk-tag add">Bổ sung</span>'}</div>${g.examples.map(x=>hskDecoratedLine(x)).join('')}`:''}
    <p class="small-note">${e(g.source_reference||'')}</p></article>`;
  }).join('')}</div>
  ${hskTextbookPager(b,'Xem nguyên văn mục 小语讲堂 / Ngữ pháp trong sách')}`;
}
function hskExercises(b){
  const items=b.practice_items||[];
  const isDocx=b.seed_origin==='hsk234_docx';
  if(!isDocx){
    return `<div class="hsk-section-heading"><div><div class="hsk-tag">PHẦN BÀI TẬP / 练习</div><h2>Bài tập ngữ pháp · Luyện thực hành</h2><p>Tự nói hoặc viết câu rồi mở đáp án gợi ý; không cần nhập câu trả lời.</p></div><span class="hsk-count">${items.length} BÀI BỔ SUNG</span></div>
    <div class="hsk-note blue">Các bài luyện dưới đây là <strong>bài tập bổ sung cho người tự học</strong>, không phải bản gõ của bài tập sách. Toàn bộ bài tập nguyên bản, số thứ tự và gợi ý trong giáo trình vẫn được giữ nguyên ở mục trang sách bên dưới.</div>
    <div class="hsk-exercises-grid">${items.map((x,i)=>`<article class="card hsk-exercise-card"><span class="hsk-exercise-number">${String(i+1).padStart(2,'0')}</span><div class="hsk-block-label">${e(x.title)}</div><p class="hsk-exercise-prompt">${e(x.prompt)}</p>
    <button type="button" class="btn btn-outline" data-hsk="toggle-answer" data-key="exercise-${i}">${hskUi.reveals['exercise-'+i]?'Ẩn đáp án gợi ý':'Xem đáp án gợi ý'}</button>
    ${hskUi.reveals['exercise-'+i]?`<div class="hsk-answer-box"><div class="hsk-block-label">ĐÁP ÁN THAM KHẢO <span class="hsk-tag add">Bổ sung</span></div>${hskDecoratedLine(x.answer)}<div class="hsk-why">${e(x.explanation_vi)}</div></div>`:''}</article>`).join('')}</div>
    ${hskTextbookPager(b,'Bài tập giáo trình đầy đủ (nguyên bản scan)',true)}`;
  }

  // Group DOCX exercises preserving original section order
  const groups=[];
  const map=new Map();
  items.forEach((x,i)=>{
    const g=x.group||'Bài tập thực hành';
    if(!map.has(g)){const obj={name:g,note:x.group_note||'',items:[]};map.set(g,obj);groups.push(obj);}
    const entry=map.get(g);
    if(!entry.note && x.group_note)entry.note=x.group_note;
    entry.items.push({item:x,index:i});
  });
  const allShown=items.length>0 && items.every((_,i)=>hskUi.reveals['exercise-'+i]);

  return `<div class="hsk-section-heading"><div><div class="hsk-tag">PHẦN BÀI TẬP / 练习</div><h2>Bài tập & Đáp án tham khảo</h2><p>Đề bài và đáp án theo đúng thứ tự trong ${e(b.source_file||'DOCX')}. Bấm vào từng câu để xem hoặc ẩn đáp án.</p></div><span class="hsk-count">${items.length} CÂU / MỤC</span></div>
  ${(b.exercise_notes||[]).map(n=>`<div class="hsk-note blue">${hskFormatLines(n)}</div>`).join('')}
  <div class="hsk-exercise-toolbar"><button type="button" class="btn btn-outline btn-small" data-hsk="toggle-all-answers">${allShown?'Ẩn tất cả đáp án':'Hiện tất cả đáp án'}</button></div>
  ${groups.map(grp=>`<section class="hsk-exercise-group"><h3 class="hsk-exercise-group-title">${e(grp.name)}</h3>${grp.note?`<div class="hsk-note">${hskFormatLines(grp.note)}</div>`:''}
  <div class="hsk-exercises-grid">${grp.items.map(({item:x,index:i})=>{
    const ansObj=x.answer||{};
    const ansText=ansObj.text||ansObj.hanzi||'';
    const speakText=ansObj.hanzi||'';
    const tagCls=x.answer_kind==='reference'?'source':'add';
    const btnLabel=x.answer_kind==='reference'?'đáp án':'đáp án tham khảo';
    return `<article class="card hsk-exercise-card"><span class="hsk-exercise-number">${String(i+1).padStart(2,'0')}</span>
    <p class="hsk-exercise-prompt">${hskFormatLines(x.prompt)}</p>
    <button type="button" class="btn btn-outline btn-small" data-hsk="toggle-answer" data-key="exercise-${i}">${hskUi.reveals['exercise-'+i]?`Ẩn ${btnLabel}`:`Xem ${btnLabel}`}</button>
    ${hskUi.reveals['exercise-'+i]?`<div class="hsk-answer-box"><div class="hsk-block-label">ĐÁP ÁN <span class="hsk-tag ${tagCls}">${e(x.provenance||'Nguồn DOCX')}</span></div>
    <div class="hsk-exercise-ans">${hskFormatLines(ansText)} ${hskHasCjk(speakText)?`<button type="button" class="hsk-audio-small" data-hsk="speak" data-text="${e(speakText)}" title="Nghe đáp án">🔊</button>`:''}</div>
    ${x.explanation_vi?`<div class="hsk-why">${hskFormatLines(x.explanation_vi)}</div>`:''}</div>`:''}</article>`;
  }).join('')}</div></section>`).join('')}
  <div class="hsk-audio-controls"><button type="button" class="btn btn-outline btn-small" data-hsk="stop-audio">⏹ Dừng phát âm</button></div>`;
}
function hskQuiz(b,index){
  const questions=(b.quizzes||[])[index-1]||[];
  const r=hskUi.quizResults[index]||null;
  const saved=b.results?.[index];
  return `<section class="card hsk-quiz-panel"><h3>Quiz ${index} · ${['Nhìn Hán tự → Chọn nghĩa Việt','Chọn Pinyin đúng','Nghĩa Việt → Chọn Hán tự'][index-1]}</h3><p class="small-note">Câu hỏi trắc nghiệm bổ sung dựa trên từ vựng của bài. Chấm điểm và lưu lịch sử theo tài khoản.</p>
  ${!r && saved?`<div class="hsk-note blue">Điểm đã lưu gần nhất: <strong>${saved.score}/${questions.length}</strong>${saved.passed?' · ✓ Đã đạt':''}. Bạn có thể làm lại để cập nhật kết quả.</div>`:''}
  ${questions.map((q,i)=>`<fieldset class="hsk-question"><legend>${i+1}. ${e(q.prompt)}</legend><div class="hsk-quiz-options">${q.options.map((opt,j)=>`<label class="hsk-option ${r?(r.feedback[i].correct===j?'hsk-correct':r.feedback[i].selected===j?'hsk-wrong':''):''}"><input type="radio" name="q${index}_${i}" value="${j}" ${r?'disabled':''} ${r&&r.feedback[i].selected===j?'checked':''}/><span class="hsk-choice-letter">${'ABCD'[j]||'•'}</span>${e(opt)}</label>`).join('')}</div>
  ${r?`<div class="hsk-answer"><strong class="${r.feedback[i].ok?'hsk-ok':'hsk-incorrect'}">${r.feedback[i].ok?'✓ Chính xác':'✗ Chưa đúng · Đáp án đúng: '+e(q.options[r.feedback[i].correct])}</strong><p>${e(r.feedback[i].explanation)}</p></div>`:''}</fieldset>`).join('')}
  ${r?`<div class="hsk-score">Kết quả: <strong>${r.score}/${r.total}</strong> · ${r.score===r.total?'Hoàn thành xuất sắc!':'Bạn có thể ôn lại và làm lại.'}</div><button class="btn btn-outline" data-hsk="retry" data-quiz="${index}">↻ Làm lại Quiz ${index}</button>`:
  `<button type="button" class="btn btn-blue" data-hsk="grade" data-quiz="${index}">Chấm điểm Quiz ${index}</button>`}</section>`;
}
function hskQuizzes(b){
  const selected=hskUi.quizActive||1;
  return `<div class="hsk-section-heading"><div><div class="hsk-tag">PHẦN KIỂM TRA / QUIZ</div><h2>3 bộ Quiz tương tác</h2><p>Chọn từng bộ, làm bài và chấm điểm độc lập. Không hiện đáp án trước khi nộp.</p></div></div>
  <div class="hsk-quiz-switch">${[1,2,3].map(i=>`<button type="button" class="btn ${selected===i?'btn-blue':'btn-outline'}" data-hsk="quiz-select" data-quiz="${i}">Quiz ${i} ${b.results?.[i]?`· ${b.results[i].score}/${(b.quizzes[i-1]||[]).length}`:''}</button>`).join('')}</div>
  ${hskQuiz(b,selected)}`;
}
function hskLesson(b){
  const total=b.total_lessons||(b.level===1?15:b.number);
  const labels={vocabulary:'词汇 · Từ vựng',speaking:'看图说话 · Luyện nói',reading:'课文 · Bài khóa',grammar:'语法 · Ngữ pháp',exercises:'练习 · Bài tập',quiz:'Quiz · Kiểm tra',source:'📖 Bản gốc'};
  const tabs=['vocabulary',...(b.speaking_items?.length?['speaking']:[]),'reading','grammar','exercises','quiz',...(b.source_pages?.length?['source']:[])];
  if(hskUi.tab?.startsWith('quiz'))hskUi.tab='quiz';
  if(!tabs.includes(hskUi.tab))hskUi.tab='vocabulary';
  let html='';
  if(hskUi.tab==='vocabulary') html=hskVocabulary(b);
  else if(hskUi.tab==='speaking')html=hskSpeaking(b);
  else if(hskUi.tab==='reading')html=hskReading(b);
  else if(hskUi.tab==='grammar')html=hskGrammar(b);
  else if(hskUi.tab==='exercises')html=hskExercises(b);
  else if(hskUi.tab==='quiz')html=hskQuizzes(b);
  else html=`<div class="hsk-section-heading"><div><div class="hsk-tag source">NGUỒN GỐC</div><h2>Toàn bộ trang sách Bài ${b.number}</h2><p>Chuyển giữa tất cả ${b.source_pages?.length||0} trang theo thứ tự gốc để đối chiếu.</p></div></div>`+hskTextbookPager(b,'Bản gốc toàn văn',true);
  const isDocx=b.seed_origin==='hsk234_docx';
  const isGap=isDocx && b.reading_kind && b.reading_kind!=='full';
  const heroStats=b.source_pages?.length
    ?`<span>📘 ${b.source_pages.length} trang nguồn</span><span>▤ ${b.vocab_cards?.length||0} từ đã số hóa</span><span>◈ ${b.grammar_points?.length||0} chủ điểm</span><span>✓ 3 quiz</span>`
    :`<span>📖 ${b.reading_items?.length||0} bài khóa</span><span>▤ ${b.vocab_cards?.length||0} từ vựng</span><span>◈ ${b.grammar_points?.length||0} ngữ pháp</span><span>✎ ${b.practice_items?.length||0} bài tập</span><span>✓ 3 quiz</span>`;
  const stripText=isDocx
    ?(b.editorial_notice||'')
    :'<strong>Lưu ý nguồn:</strong> Giáo trình gốc được giữ ở mục Bản gốc và trong các tab học. Các ví dụ/giải thích/bài tập bổ sung được gắn nhãn riêng. Chưa số hóa toàn bộ nguyên văn các bài 2–15.';
  return header(`Khóa học tiếng Trung / HSK ${b.level} / Bài ${b.number}`, b.title,b.translation||b.theme_vi,hskLink('/'+b.level,'← Danh sách bài'))+
  `<div class="hsk-lesson-hero"><div><div class="hsk-hero-eyebrow">新HSK教程 ${b.level} · BÀI ${String(b.number).padStart(2,'0')} / ${total}</div><h2>${e(b.title)}</h2>${b.title_pinyin?`<p class="hsk-hero-pinyin">${e(b.title_pinyin)}</p>`:''}<p>${e(b.theme_vi||b.translation||'')}</p></div><div class="hsk-hero-stats">${heroStats}</div></div>
  <div class="hsk-provenance-strip ${isGap?'warn':''}">${isDocx?e(stripText):stripText}</div>
  <div class="hsk-tabs" role="tablist" aria-label="Các phần trong bài">${tabs.map(t=>`<button type="button" role="tab" aria-selected="${hskUi.tab===t}" class="btn ${hskUi.tab===t?'btn-blue':'btn-outline'}" data-hsk="tab" data-section="${t}">${labels[t]}</button>`).join('')}</div>
  <section class="hsk-content" role="tabpanel">${html}</section>
  <div class="hsk-lesson-footer">${b.number>1?hskLink('/'+b.level+'/'+(b.number-1),'← Bài trước'):hskLink('/'+b.level,'← Danh sách bài')}${b.number<total?hskLink('/'+b.level+'/'+(b.number+1),'Bài tiếp →'):hskLink('/'+b.level,'Về danh sách bài')}</div>`;
}

async function renderHsk(){
  const hash=location.hash;const [,level,number]=hskRoute()||[];
  const path=level?'/'+level+(number?'/'+number:''):'';
  const d=await api('/hsk'+path);
  if(state.view!=='hsk'||hash!==location.hash)return;
  if(number){
    const id=level+'/'+number;
    if(hskUi.lesson!==id){hskUi.lesson=id;hskUi.quizResults={};hskUi.quizActive=1;hskUi.reveals={};hskUi.search='';hskUi.tab=d.last_section||'vocabulary';hskUi.page=d.source_pages?.[0]||1;}
    hskUi.data=d;$('#main').innerHTML=hskLesson(d);
  }else{$('#main').innerHTML=level?hskList(level,d):hskCatalog(d)}
}
async function hskRefresh(){if(state.view==='hsk'&&hskUi.data)$('#main').innerHTML=hskLesson(hskUi.data)}
function hskSpeak(text){
  if(!('speechSynthesis' in window)){toast('Trình duyệt không hỗ trợ chức năng nghe.',true);return}
  const speech=window.speechSynthesis;speech.cancel();
  const voices=speech.getVoices(), voice=voices.find(v=>/^zh[-_]CN/i.test(v.lang))||voices.find(v=>/^zh/i.test(v.lang));
  if(!voice){toast('Thiết bị chưa cài giọng đọc tiếng Trung (zh-CN). Hãy bật Mandarin trong cài đặt giọng nói Windows/Chrome.',true);return}
  const utter=new SpeechSynthesisUtterance(text);utter.lang='zh-CN';utter.voice=voice;utter.rate=.84;utter.onerror=()=>toast('Không phát âm được. Kiểm tra giọng đọc của hệ điều hành.',true);speech.speak(utter);
}
document.addEventListener('click',async event=>{
  const btn=event.target.closest('[data-hsk]');if(!btn)return;
  const action=btn.dataset.hsk;const b=hskUi.data;if(!b)return;
  if(action==='tab'){
    hskUi.tab=btn.dataset.section;
    if(hskUi.tab==='source'||hskUi.tab==='reading'||hskUi.tab==='grammar'||hskUi.tab==='exercises')hskUi.page=b.source_pages?.[0]||1;hskUi.sourceOpen=['source','reading','exercises'].includes(hskUi.tab);
    hskRefresh();
    try{await post(`/hsk/${b.level}/${b.number}/section`,{section:hskUi.tab})}catch(ex){toast(ex.message,true)}
    return;
  }
  if(action==='page-prev'||action==='page-next'){
    const pages=b.source_pages||[];let i=pages.indexOf(hskUi.page);i+=action==='page-prev'?-1:1;
    if(i>=0&&i<pages.length){hskUi.page=pages[i];hskRefresh()}return;
  }
  if(action==='speak'){hskSpeak(btn.dataset.text);return}
  if(action==='stop-audio'){if('speechSynthesis' in window)window.speechSynthesis.cancel();return}
  if(action==='save-word'){
    try{await post(`/hsk/${b.level}/${b.number}/save-word`,{word_index:Number(btn.dataset.index)});b.saved_words=[...(b.saved_words||[]),Number(btn.dataset.index)];hskRefresh();toast('Đã lưu từ vào sổ từ HSK.')}catch(ex){toast(ex.message,true)}return;
  }
  if(action==='source-toggle'){
    const inner=btn.closest('.hsk-reference').querySelector('.hsk-reference-inner');
    inner.hidden=!inner.hidden;hskUi.sourceOpen=!inner.hidden;return;
  }
  if(action==='toggle-answer'){
    hskUi.reveals[btn.dataset.key]=!hskUi.reveals[btn.dataset.key];hskRefresh();return;
  }
  if(action==='toggle-all-answers'){
    const items=b.practice_items||[];
    const allShown=items.length>0 && items.every((_,i)=>hskUi.reveals['exercise-'+i]);
    items.forEach((_,i)=>{hskUi.reveals['exercise-'+i]=!allShown;});
    hskRefresh();return;
  }
  if(action==='quiz-select'){
    hskUi.quizActive=Number(btn.dataset.quiz);hskRefresh();return;
  }
  if(action==='search-clear'){
    hskUi.search='';hskRefresh();return;
  }
  if(action==='retry'){delete hskUi.quizResults[Number(btn.dataset.quiz)];hskUi.quizActive=Number(btn.dataset.quiz);hskRefresh();return}
  if(action==='grade'){
    const i=Number(btn.dataset.quiz);const section=btn.closest('.hsk-quiz-panel');const questions=b.quizzes[i-1];const answers=[];
    for(let k=0;k<questions.length;k++){
      const radio=section.querySelector(`input[name="q${i}_${k}"]:checked`);if(!radio){toast('Hãy trả lời hết các câu trước khi chấm.',true);return}answers.push(Number(radio.value));
    }
    btn.disabled=true;
    try{hskUi.quizResults[i]=await post(`/hsk/${b.level}/${b.number}/quiz/${i}`,{answers});hskUi.quizActive=i;b.results=b.results||{};b.results[i]={score:hskUi.quizResults[i].score,passed:Number(hskUi.quizResults[i].score===hskUi.quizResults[i].total)};hskRefresh();toast('Đã lưu kết quả quiz '+i)}catch(ex){toast(ex.message,true);btn.disabled=false}
  }
});
document.addEventListener('change',ev=>{
  if(ev.target.id==='hsk-page-select' && hskUi.data){const p=Number(ev.target.value);if(hskUi.data.source_pages?.includes(p)){hskUi.page=p;hskRefresh()}}
});

document.addEventListener('input',event=>{
 if(event.target?.id==='hsk-vocab-filter'){
   hskUi.search=event.target.value;
   const q=hskUi.search.toLocaleLowerCase().trim();
   document.querySelectorAll('.hsk-vocab-card').forEach(c=>{c.hidden=!c.dataset.search.includes(q)});
 }
});
