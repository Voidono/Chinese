"""Original hand-authored sample content; NOT presented as extracted from an uploaded book."""
import json

SAMPLE_PAGES = [
 'TÀI LIỆU HỌC THỬ TỰ SOẠN — NGỮ ÂM TIẾNG TRUNG. Đây là nội dung minh họa do nhóm xây dựng, không phải trang trong giáo trình nào.\n第一节 语音概说 (Yǔyīn gàishuō). 语音 là âm thanh của ngôn ngữ. Một âm tiết tiếng Trung có thể được phân tích thành 声母, 韵母 và 声调. Ví dụ: mā.',
 '第二节 声母 (Shēngmǔ). 声母 là phụ âm đầu của âm tiết (nếu có). Ví dụ trong mā (妈), m là 声母, a là 韵母. Có những âm tiết không có 声母, như ài (爱).',
 '第三节 韵母 (Yùnmǔ). 韵母 là phần vần của âm tiết. Trong mā, phần a là 韵母. Trong hǎo, ao là 韵母. Đừng nhầm 韵母 với toàn bộ âm tiết.',
 '第四节 声调 (Shēngdiào). Thanh điệu là sự thay đổi cao độ có chức năng phân biệt nghĩa. mā (妈, mẹ), má (麻, cây gai), mǎ (马, ngựa), mà (骂, mắng). Thanh nhẹ tùy từ, ví dụ ma trong 妈妈 (māma).'
]

LESSON_DATA = [
 {
  'title':'Ngữ âm và cấu trúc âm tiết', 'zh_title':'第一节 · 语音概说',
  'obj':['Hiểu 语音 là gì','Nhận ra ba thành phần của âm tiết','Tách thử âm tiết mā'],
  'pre':['Phân biệt âm thanh và chữ viết'],
  'concepts':[{'zh':'语音','pinyin':'yǔyīn','vi':'Ngữ âm','simple':'Ngữ âm là âm thanh mà chúng ta phát ra khi nói. Chữ viết là cách ghi lại âm thanh, không phải chính âm thanh.','academic':'Ngữ âm học nghiên cứu đặc điểm tạo âm và hệ thống âm thanh của ngôn ngữ. Với người học mới, trước tiên chỉ cần hiểu âm tiếng Trung có phần đầu, phần vần và thanh điệu.','examples':[{'zh':'妈 — mā','vi':'Âm tiết mā có m + a + thanh 1'}],'comparison':'Chữ Hán 妈 là chữ viết; mā là cách ghi cách phát âm bằng Pinyin.','mistakes':'Nhầm chữ Hán, Pinyin và âm thanh là một.','exam_notes':'Biết phân tích sơ đồ: 声母 + 韵母 + 声调.','source_page':1,'source_quote':'Một âm tiết tiếng Trung có thể được phân tích thành 声母, 韵母 và 声调.','origin':'source'}],
  'examples':[{'question':'Phân tích âm tiết mā','steps':['Đọc thành tiếng mā.','Xác định phần phụ âm mở đầu: m.','Xác định phần vần theo sau: a.','Dấu ngang trên ā cho biết thanh 1.'],'answer':'m (声母) + a (韵母) + thanh 1 (声调).'}],
  'summary':{'key_points':['语音 là âm thanh của lời nói.','Âm tiết (khi có đủ các phần) gồm 声母 + 韵母 và một thanh điệu.'],'memorize':['声母 — shēngmǔ — phụ âm đầu','韵母 — yùnmǔ — phần vần','声调 — shēngdiào — thanh điệu'],'understand':['Chữ Hán khác với cách phát âm và Pinyin.']},
  'questions':[('mcq','Trong âm tiết mā, đâu là 声母?',['m','a','ā','mā'],'m','Phụ âm đầu phát ra trước phần vần a.','Âm tiết'),('true_false','Chữ Hán 妈 và Pinyin mā là hoàn toàn cùng một loại ký hiệu.',['Đúng','Sai'],'Sai','Chữ Hán biểu thị chữ viết, Pinyin ghi cách phát âm.','Chữ Hán/Pinyin'),('mcq','Thành phần nào cho biết cao độ trong mā?',['声母','声调','韵母','汉字'],'声调','Thanh 1 được ký hiệu bằng dấu ngang trên nguyên âm.','Thanh điệu')],
  'vocab':[('语音','yǔyīn','ngữ âm','speech sounds'),('音节','yīnjié','âm tiết','syllable'),('拼音','pīnyīn','phiên âm Pinyin','Pinyin')]
 },
 {
  'title':'Phụ âm đầu – cách nhận biết', 'zh_title':'第二节 · 声母',
  'obj':['Nhận biết 声母','Phân biệt âm tiết có và không có phụ âm đầu','Xác định 声母 của từ đơn giản'],
  'pre':['Biết âm tiết là gì','Biết ký hiệu Pinyin ghi âm đọc'],
  'concepts':[{'zh':'声母','pinyin':'shēngmǔ','vi':'Phụ âm đầu','simple':'Hãy tưởng tượng âm tiết là một chuyến tàu. 声母 là đầu tàu (nếu có), theo sau là phần vần 韵母. Trong mā, m là đầu tàu.','academic':'Trong mô hình âm tiết Pinyin, 声母 là vị trí âm đầu; không phải mọi âm tiết đều bắt buộc có một 声母.','examples':[{'zh':'mā (妈)','vi':'m là 声母; a là 韵母'},{'zh':'ài (爱)','vi':'Không có 声母'}],'comparison':'声母 là phụ âm đầu; 韵母 là phần vần. Hai thành phần có vị trí và vai trò khác nhau.','mistakes':'Cho rằng a trong ài là 声母 chỉ vì a đứng đầu âm tiết.','exam_notes':'Tách 声母 và 韵母; lưu ý âm tiết không có 声母.','source_page':2,'source_quote':'Có những âm tiết không có 声母, như ài (爱).','origin':'source'}],
  'examples':[{'question':'Tìm 声母 của mā và ài','steps':['Với mā, nghe âm m trước a.','Với ài, âm tiết bắt đầu bằng phần vần ai, không có phụ âm đầu.'],'answer':'mā: m; ài: không có 声母.'}],
  'summary':{'key_points':['声母 là phụ âm đầu (nếu có).','Không phải âm tiết nào cũng có 声母.'],'memorize':['声母 — shēngmǔ — phụ âm đầu'],'understand':['Không mặc định chữ cái đầu tiên trong Pinyin là 声母.']},
  'questions':[('mcq','Trong mā, 声母 là gì?',['a','m','ā','không có'],'m','Phần m phát âm trước vần a.','声母'),('mcq','Âm tiết ài có 声母 không?',['Có, a','Có, i','Không có','Có, ai'],'Không có','Âm tiết bắt đầu bằng vần ai; không có phụ âm đầu.','声母'),('true_false','Mọi âm tiết tiếng Trung đều có phụ âm đầu.',['Đúng','Sai'],'Sai','Có âm tiết không có 声母, ví dụ ài.','声母')],
  'vocab':[('声母','shēngmǔ','phụ âm đầu','initial consonant'),('爱','ài','yêu','love')]
 },
 {
  'title':'Vận mẫu – phần vần', 'zh_title':'第三节 · 韵母',
  'obj':['Hiểu 韵母 là gì','Tìm phần vần trong một âm tiết','So sánh 声母 và 韵母'],
  'pre':['Biết khái niệm 声母'],
  'concepts':[{'zh':'韵母','pinyin':'yùnmǔ','vi':'Phần vần','simple':'Nếu phần đầu của mā là m, thì phần còn lại a là phần vần 韵母.','academic':'韵母 là thành phần nằm sau vị trí 声母 trong cấu trúc âm tiết Pinyin; nó có thể gồm nguyên âm hoặc tổ hợp âm phù hợp.','examples':[{'zh':'mā','vi':'韵母 = a'},{'zh':'hǎo','vi':'韵母 = ao'}],'comparison':'声母 đứng trước; 韵母 đứng sau. Thanh điệu không đồng nhất với phần vần.','mistakes':'Viết nguyên cả âm tiết hǎo vào ô 韵母 thay vì ao.','exam_notes':'Tách đúng h + ao trong hǎo.','source_page':3,'source_quote':'Trong hǎo, ao là 韵母.','origin':'source'}],
  'examples':[{'question':'Tách hǎo','steps':['Phụ âm h đứng đầu nên là 声母.','Phần ao theo sau là 韵母.','Dấu ǎ là thanh 3, không phải phụ âm.'],'answer':'h + ao + thanh 3.'}],
  'summary':{'key_points':['韵母 là phần vần của âm tiết.','Vần có thể là một nguyên âm hoặc tổ hợp.'],'memorize':['韵母 — yùnmǔ — phần vần'],'understand':['Vần khác cả âm tiết.']},
  'questions':[('mcq','Trong hǎo, 韵母 là gì?',['h','ao','hǎo','ǎ'],'ao','h là phụ âm đầu; ao là phần vần.','韵母'),('true_false','韵母 luôn là toàn bộ âm tiết.',['Đúng','Sai'],'Sai','Trong hǎo, 韵母 chỉ là ao.','韵母'),('mcq','Trong mā, phần vần là?',['m','ma','a','thanh 1'],'a','Phần a đứng sau 声母 m.','韵母')],
  'vocab':[('韵母','yùnmǔ','phần vần','final'),('好','hǎo','tốt; khỏe','good')]
 },
 {
  'title':'Thanh điệu và phân biệt nghĩa', 'zh_title':'第四节 · 声调',
  'obj':['Nhận biết bốn thanh cơ bản','Hiểu vì sao thanh điệu quan trọng','So sánh mā, má, mǎ, mà'],
  'pre':['Biết phân tích âm tiết cơ bản'],
  'concepts':[{'zh':'声调','pinyin':'shēngdiào','vi':'Thanh điệu','simple':'Cùng âm m + a, nếu giọng bạn lên xuống khác nhau, nghĩa có thể đổi hẳn.','academic':'Thanh điệu là đặc điểm cao độ có chức năng phân biệt từ vựng trong tiếng Trung phổ thông.','examples':[{'zh':'妈 mā','vi':'mẹ (thanh 1)'},{'zh':'麻 má','vi':'cây gai (thanh 2)'},{'zh':'马 mǎ','vi':'ngựa (thanh 3)'},{'zh':'骂 mà','vi':'mắng (thanh 4)'}],'comparison':'Thanh 1 ngang cao; thanh 2 đi lên; thanh 3 trũng; thanh 4 đi xuống. Thanh nhẹ thường ngắn và phụ thuộc ngữ cảnh.','mistakes':'Bỏ dấu thanh vì cho rằng người nghe sẽ tự hiểu.','exam_notes':'Phân biệt dấu thanh và nghĩa trong cặp từ tối thiểu.','source_page':4,'source_quote':'mā (妈, mẹ), má (麻, cây gai), mǎ (马, ngựa), mà (骂, mắng).','origin':'source'}],
  'examples':[{'question':'Vì sao mā và mǎ không đồng nghĩa?','steps':['Cả hai cùng m + a.','mā mang thanh 1; mǎ mang thanh 3.','Vì thanh điệu phân biệt nghĩa nên nghĩa hai từ khác nhau.'],'answer':'mā = mẹ; mǎ = ngựa.'}],
  'summary':{'key_points':['Bốn thanh cơ bản có độ cao chuyển động khác nhau.','Đổi thanh có thể làm đổi nghĩa từ.'],'memorize':['mā – má – mǎ – mà','声调 — shēngdiào — thanh điệu'],'understand':['Thanh nhẹ không đơn giản là thanh thứ năm có đường nét cố định.']},
  'questions':[('mcq','Từ nào có nghĩa là ngựa?',['mā','má','mǎ','mà'],'mǎ','马 (mǎ) là ngựa, thanh 3.','声调'),('mcq','Từ nào mang thanh 4?',['mā','má','mǎ','mà'],'mà','Thanh 4 có dấu huyền trong Pinyin: mà.','声调'),('true_false','Đổi thanh có thể thay đổi nghĩa từ trong tiếng Trung.',['Đúng','Sai'],'Đúng','Như mā (mẹ) so với mǎ (ngựa).','声调')],
  'vocab':[('声调','shēngdiào','thanh điệu','tone'),('妈妈','māma','mẹ','mom'),('马','mǎ','ngựa','horse'),('骂','mà','mắng','scold')]
 }
]

def seed_sample(db,uid):
    c=db.execute("INSERT INTO documents(user_id,filename,title,ext,size,is_demo,status,page_count,extracted_chars,analysis_note) VALUES (?,?,?,?,?,1,'ready',?,?,?)",(uid,'tai-lieu-hoc-thu.txt','Học thử: Ngữ âm tiếng Trung (tự soạn)','.txt',sum(map(len,SAMPLE_PAGES)),len(SAMPLE_PAGES),sum(map(len,SAMPLE_PAGES)),'Nội dung tự soạn để dùng thử tính năng. Không phải trích xuất từ giáo trình thật.'))
    did=c.lastrowid
    for i,t in enumerate(SAMPLE_PAGES,1):
        db.execute("INSERT INTO document_pages(doc_id,page_number,content,extraction_method) VALUES (?,?,?,'demo')",(did,i,t))
    for i,dat in enumerate(LESSON_DATA,1):
        content={'objectives':dat['obj'],'prerequisites':dat['pre'],'concepts':dat['concepts'],'guided_examples':dat['examples'],'summary':dat['summary']}
        c=db.execute("INSERT INTO lessons(user_id,doc_id,position,title,zh_title,page_start,page_end,objectives_json,prerequisites_json,content_json,origin) VALUES (?,?,?,?,?,?,?,?,?,?,?)",(uid,did,i,dat['title'],dat['zh_title'],i,i,json.dumps(dat['obj'],ensure_ascii=False),json.dumps(dat['pre'],ensure_ascii=False),json.dumps(content,ensure_ascii=False),'demo'))
        lid=c.lastrowid
        for kind,prompt,opts,answer,expl,concept in dat['questions']:
            db.execute("INSERT INTO questions(user_id,doc_id,lesson_id,kind,prompt,options_json,answer,explanation,difficulty,source_page,concept) VALUES (?,?,?,?,?,?,?,?,?,?,?)",(uid,did,lid,kind,prompt,json.dumps(opts,ensure_ascii=False),answer,expl,1,i,concept))
        for term,pinyin,vi,en in dat['vocab']:
            db.execute("INSERT OR IGNORE INTO vocabulary(user_id,doc_id,lesson_id,term,pinyin,meaning_vi,meaning_en,context,source_page,example_zh,example_vi,collocations_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",(uid,did,lid,term,pinyin,vi,en,'Thuật ngữ cơ bản từ tài liệu học thử',i,f'这是{term}。',f'Đây là {vi}.','[]'))
    db.commit()
    return did
