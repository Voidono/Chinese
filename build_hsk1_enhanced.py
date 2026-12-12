"""Build a richer HSK1 teaching layer from already imported reviewed metadata.

This script is NOT an OCR/transcription. The 121 textbook scans remain the source
of record; everything generated here is explicitly labeled supplementary.
"""
from pathlib import Path
import json, shutil
from app.hsk1_pedagogy import VOCAB, GRAMMAR, THEMES, SPEAKING

ROOT=Path(__file__).parent
source=ROOT/'app'/'hsk1_seed_data.json'
baseline=ROOT/'app'/'hsk1_seed_base.json'
if baseline.exists():
    lessons=json.loads(baseline.read_text(encoding='utf-8'))
else:
    shutil.copyfile(source,baseline)
    lessons=json.loads(source.read_text(encoding='utf-8'))

for lesson in lessons:
    n=lesson['number']
    lesson['theme_vi']=THEMES[n]
    lesson['content_version']=2
    lesson['editorial_notice']='Phần giải thích/ví dụ/luyện tập có nhãn bổ sung không phải nguyên văn giáo trình. Đọc các trang sách gốc để nắm trọn nội dung.'
    lesson['source_page_count']=len(lesson['source_pages'])
    for v in lesson['vocab_cards']:
        enriched=VOCAB.get(v['hanzi'])
        if not enriched:
            # An existing corpus may include an unexpected word; do not invent.
            v['content_check']='Thiếu bản giải nghĩa biên tập: kiểm tra trang gốc.'
            continue
        coll,cpin,cvi,ex,epin,evi,hv=enriched
        v['hanviet']=hv
        v['collocations']=[{'hanzi':coll,'pinyin':cpin,'meaning_vi':cvi,'provenance':'Bổ sung để tự học'}]
        v['examples']=[{'hanzi':ex,'pinyin':epin,'meaning_vi':evi,'provenance':'Bổ sung để tự học'}]
        # Retain the previous example, if any. Never remove learning content.
        old=v.get('example')
        if old and old.get('hanzi')!=ex:
            v['examples'].append(old)
    source_grammar=list(lesson.get('grammar',[]))
    prepared=GRAMMAR[n]
    if n!=1 and len(source_grammar)!=len(prepared):
        raise ValueError(f'Grammar count mismatch in lesson {n}')
    points=[]
    for index,(label,formula,usage,zh,pin,vi) in enumerate(prepared):
        title=source_grammar[index] if n!=1 else label
        points.append({'title':title,'meaning_vi':label if n!=1 else 'Thực hành giao tiếp',
          'formula':formula,'explanation_vi':usage,'examples':[{'hanzi':zh,'pinyin':pin,'meaning_vi':vi,'provenance':'Bổ sung để tự học'}],
          'source_reference':f"Bài {n}, mục 小语讲堂 (trang gốc xem ở dưới)" if n!=1 else f"Bài {n}, chủ điểm giao tiếp",
          'provenance':'Giải thích và ví dụ bổ sung; tiêu đề cấu trúc lấy từ mục lục sách' if n!=1 else 'Chuyên đề tự học bổ sung; không phải đề mục ngữ pháp của sách'})
    lesson['grammar_points']=points
    lesson['practice_items']=[{
        'number':i+1,'title':f'Thực hành: {p["title"]}',
        'prompt':f'Đặt một câu tiếng Trung phù hợp với cấu trúc “{p["formula"]}”. Sau đó đối chiếu với câu mẫu.',
        'answer':p['examples'][0],
        'explanation_vi':p['explanation_vi'],
        'provenance':'Bài tập bổ sung để luyện sử dụng cấu trúc; không thay thế bài tập nguyên văn giáo trình'
    } for i,p in enumerate(points)]
    if n in SPEAKING:
        zh,py,vi,az,ap,avi=SPEAKING[n]
        lesson['speaking_items']=[{'image_page':lesson['source_pages'][0],
            'prompt':{'hanzi':zh,'pinyin':py,'meaning_vi':vi},
            'answer':{'hanzi':az,'pinyin':ap,'meaning_vi':avi},
            'provenance':'Câu hỏi & đáp án bổ sung dựa trên chủ đề Warm-Up; ảnh gốc từ giáo trình'}]
    else:
        lesson['speaking_items']=[]
    # Only Lesson 1 includes manually source-confirmed dialogue transcripts.
    # For the remainder, the full authoritative book scan is linked in the
    # Reading tab, rather than inventing or passing OCR guesses as book text.

source.write_text(json.dumps(lessons,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Enriched lessons:',len(lessons),'vocabulary',sum(len(x['vocab_cards']) for x in lessons),
      'grammar',sum(len(x['grammar_points']) for x in lessons),
      'supplemental exercises',sum(len(x['practice_items']) for x in lessons),
      'speaking tasks',sum(len(x['speaking_items']) for x in lessons))
