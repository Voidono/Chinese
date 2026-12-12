"""Small, independently authored *demonstration* lessons, not a published textbook.
They illustrate specialized tracks even when the LLM API has not been configured.
"""
import json

MODULES={
 'business':{
  'filename':'minh-hoa-tieng-trung-thuong-mai.txt',
  'title':'Học thử chuyên ngành: Tiếng Trung thương mại',
  'lesson':'Đọc và phản hồi một yêu cầu báo giá',
  'zh':'商务汉语 · 询盘与报价',
  'page':'TÀI LIỆU HỌC THỬ TỰ BIÊN SOẠN — KHÔNG PHẢI TRÍCH TỪ SÁCH.\n询盘: hỏi thông tin hàng hóa và điều kiện mua bán. 报价: báo giá. 报盘: chào hàng/đưa ra đề nghị thương mại tùy ngữ cảnh. 还盘: hoàn giá/chào giá lại.\nVí dụ: 请贵司提供这款产品的报价单和交货期。 (Kính đề nghị quý công ty cung cấp báo giá và thời gian giao hàng của sản phẩm này.)\n如果我们订购一百件，单价是多少？(Nếu đặt 100 sản phẩm thì đơn giá là bao nhiêu?)',
  'objectives':['Phân biệt 询盘 và 报价 trong tình huống kinh doanh','Nhận diện 单价, 交货期, 报价单','Tự hiểu một câu xin báo giá và điều kiện đặt hàng'],
  'pre':['Hiểu âm tiết và Pinyin cơ bản','Nhận biết câu hỏi trong tiếng Trung'],
  'concepts':[
   {'zh':'询盘','pinyin':'xúnpán','vi':'Hỏi hàng / hỏi điều kiện giao dịch','simple':'Trước khi mua, bạn hỏi bên bán: hàng có sẵn không, giá bao nhiêu, giao khi nào. Đó là 询盘.','academic':'Trong giao dịch thương mại, 询盘 là hành vi hỏi thông tin về sản phẩm hoặc các điều kiện giao dịch; không đồng nhất với một cam kết mua hàng.','examples':[{'zh':'请提供报价单。','vi':'Vui lòng cung cấp bảng báo giá.'}], 'comparison':'询盘 là yêu cầu thông tin từ phía hỏi; 报价 là cung cấp thông tin về giá.', 'mistakes':'Cho rằng 询盘 đồng nghĩa với việc đã ký hợp đồng mua bán.','exam_notes':'Nắm quan hệ hỏi hàng → báo giá; phân biệt với 还盘 (hoàn giá).','source_page':1,'source_quote':'询盘: hỏi thông tin hàng hóa và điều kiện mua bán.','origin':'source'},
   {'zh':'报价','pinyin':'bàojià','vi':'Báo giá','simple':'Người bán trả lời thông tin giá tiền cho người hỏi: đó là 报价.','academic':'Báo giá mô tả mức giá và có thể kèm điều kiện; cần xem hoàn cảnh và nội dung cụ thể trước khi đánh giá hiệu lực pháp lý của một lời chào.','examples':[{'zh':'请提供这款产品的报价单。','vi':'Vui lòng gửi báo giá cho sản phẩm này.'}],'comparison':'报价 nhấn mạnh việc đưa mức giá; 还盘 là đề xuất mức/điều kiện khác để thương lượng.','mistakes':'Đồng nhất mọi báo giá với một hợp đồng ràng buộc.','exam_notes':'Nhớ từ: 报价单 (bàojiàdān) = bảng báo giá.','source_page':1,'source_quote':'报价: báo giá.','origin':'source'}
  ],
  'examples':[{'question':'Giải thích 请贵司提供这款产品的报价单和交货期。','steps':['请: từ mở đầu một đề nghị lịch sự.','贵司: quý công ty (cách gọi trang trọng).','报价单: bảng báo giá; 交货期: thời gian/khung thời hạn giao hàng.','Cả câu là yêu cầu người bán cung cấp thông tin trước giao dịch.'],'answer':'Kính đề nghị quý công ty cung cấp báo giá và thời gian giao hàng của sản phẩm này.'}],
  'summary':{'key_points':['询盘 = hỏi hàng; 报价 = báo giá; 还盘 = hoàn giá.'],'memorize':['询盘 xúnpán','报价 bàojià','报价单 bàojiàdān','单价 dānjià','交货期 jiāohuòqī'],'understand':['Hỏi giá không đồng nghĩa đã xác lập hợp đồng.']},
  'questions':[
   ('mcq','询盘 thường có nghĩa là gì?',['Hỏi thông tin giao dịch','Giao hàng','Xác nhận nhận tiền','Ký vận đơn'],'Hỏi thông tin giao dịch','询盘 là hỏi thông tin và điều kiện, không mặc định có nghĩa vụ mua hàng.','询盘'),
   ('mcq','Trong câu 请提供报价单, từ 报价单 là gì?',['Bảng báo giá','Biên lai thu tiền','Hợp đồng thuê','Đơn xin nghỉ'],'Bảng báo giá','报价 là báo giá; 单 ở đây chỉ biểu mẫu/tờ danh sách.','报价单'),
   ('true_false','询盘 luôn đồng nghĩa với một hợp đồng mua bán đã ký.',['Đúng','Sai'],'Sai','Hỏi hàng thường là bước trao đổi thông tin trước giao dịch.','询盘')],
  'vocab':[('询盘','xúnpán','hỏi hàng','inquiry'),('报价','bàojià','báo giá','quote'),('还盘','huánpán','hoàn giá','counteroffer'),('报价单','bàojiàdān','bảng báo giá','quotation sheet'),('交货期','jiāohuòqī','thời hạn giao hàng','delivery period'),('单价','dānjià','đơn giá','unit price')]
 },
 'technical':{
  'filename':'minh-hoa-tieng-trung-ky-thuat.txt',
  'title':'Học thử chuyên ngành: Tiếng Trung kỹ thuật',
  'lesson':'Đọc thông báo bảo trì dây chuyền sản xuất',
  'zh':'技术汉语 · 设备与维护',
  'page':'TÀI LIỆU HỌC THỬ TỰ BIÊN SOẠN — KHÔNG PHẢI TRÍCH TỪ SÁCH.\n设备 (shèbèi): thiết bị. 生产线 (shēngchǎnxiàn): dây chuyền sản xuất. 维护 (wéihù): bảo trì, duy trì. 故障 (gùzhàng): sự cố/hỏng hóc.\nVí dụ: 设备发生故障时，请立即停止操作并通知维修人员。 Khi thiết bị gặp sự cố, hãy lập tức dừng thao tác và thông báo nhân viên sửa chữa.\n请在开始生产前检查设备状态。 Hãy kiểm tra trạng thái thiết bị trước khi bắt đầu sản xuất.',
  'objectives':['Nhận ra bốn thuật ngữ kỹ thuật cơ bản','Hiểu mẫu chỉ dẫn sự cố với 时 (khi)','Phân biệt bảo trì với sửa chữa'],
  'pre':['Biết cách đọc Pinyin cơ bản','Hiểu khái niệm thiết bị, dây chuyền và sự cố bằng tiếng Việt'],
  'concepts':[
   {'zh':'设备','pinyin':'shèbèi','vi':'Thiết bị','simple':'Những máy móc, dụng cụ cần để làm công việc gọi chung là 设备.','academic':'设备 chỉ trang thiết bị được dùng trong quá trình sản xuất hoặc vận hành. Từ này không đồng nhất với toàn bộ 生产线 (dây chuyền sản xuất).','examples':[{'zh':'检查设备状态。','vi':'Kiểm tra tình trạng thiết bị.'}],'comparison':'设备 là thiết bị riêng lẻ hoặc nhóm thiết bị; 生产线 là hệ thống các công đoạn/thiết bị tổ chức theo chuỗi.','mistakes':'Dịch 设备 thành nhà máy trong mọi ngữ cảnh.','exam_notes':'Nhớ cụm: 设备状态 = tình trạng thiết bị.','source_page':1,'source_quote':'设备 (shèbèi): thiết bị.','origin':'source'},
   {'zh':'维护','pinyin':'wéihù','vi':'Bảo trì, duy trì','simple':'Bảo trì là kiểm tra/chăm sóc để thiết bị hoạt động tốt và hạn chế hỏng hóc.','academic':'Trong kỹ thuật, 维护 là công tác duy trì tình trạng hoạt động; 维修 (wéixiū) nhấn mạnh bảo dưỡng/sửa chữa tùy ngữ cảnh.','examples':[{'zh':'定期维护设备。','vi':'Bảo trì thiết bị định kỳ.'}],'comparison':'维护 rộng về duy trì tình trạng; 故障 là sự cố/hỏng hóc cần được xử lý.','mistakes':'Nhầm 维护 (bảo trì) với 故障 (sự cố).','exam_notes':'Đọc đúng kết hợp 定期维护设备.','source_page':1,'source_quote':'维护 (wéihù): bảo trì, duy trì.','origin':'source'}
  ],
  'examples':[{'question':'Đọc 设备发生故障时，请立即停止操作并通知维修人员。','steps':['设备 = thiết bị; 发生故障 = xảy ra sự cố.','时 = khi; 请 = vui lòng/hãy; 立即 = ngay lập tức.','停止操作 = dừng thao tác; 通知维修人员 = thông báo nhân viên sửa chữa.'],'answer':'Khi thiết bị gặp sự cố, hãy lập tức dừng thao tác và thông báo nhân viên sửa chữa.'}],
  'summary':{'key_points':['设备 = thiết bị; 生产线 = dây chuyền; 维护 = bảo trì; 故障 = sự cố.'],'memorize':['设备 shèbèi','生产线 shēngchǎnxiàn','维护 wéihù','故障 gùzhàng'],'understand':['Tình huống sự cố yêu cầu ưu tiên hướng dẫn an toàn; câu mẫu chỉ có mục đích học ngôn ngữ.']},
  'questions':[
   ('mcq','生产线 gần nghĩa với cụm nào?',['Dây chuyền sản xuất','Bảng báo giá','Khoảng thời gian','Thiết bị bảo hộ'],'Dây chuyền sản xuất','生 = sản xuất; 线 ở đây liên hệ tới dây chuyền.','生产线'),
   ('mcq','故障 trong thông báo kỹ thuật có nghĩa gì?',['Sự cố/hỏng hóc','Đơn giá','Hóa đơn','Phụ âm đầu'],'Sự cố/hỏng hóc','故障 là trục trặc hoặc lỗi hoạt động cần xử lý.','故障'),
   ('true_false','维护 là từ dùng cho công tác bảo trì thiết bị.',['Đúng','Sai'],'Đúng','维护 có nghĩa duy trì, bảo trì trong ngữ cảnh này.','维护')],
  'vocab':[('设备','shèbèi','thiết bị','equipment'),('生产线','shēngchǎnxiàn','dây chuyền sản xuất','production line'),('维护','wéihù','bảo trì','maintenance'),('故障','gùzhàng','sự cố','fault'),('维修','wéixiū','sửa chữa, bảo dưỡng','repair / servicing'),('立即','lìjí','ngay lập tức','immediately')]
 }
}

def seed_specialized(db,uid,topic):
    data=MODULES[topic]
    existing=db.execute('SELECT id FROM documents WHERE user_id=? AND filename=? AND is_demo=1',(uid,data['filename'])).fetchone()
    if existing:return existing['id'],True
    txt=data['page']
    cur=db.execute("INSERT INTO documents(user_id,filename,title,ext,size,is_demo,status,page_count,extracted_chars,analysis_note) VALUES (?,?,?,?,?,1,'ready',1,?,?)",
                   (uid,data['filename'],data['title'],'.txt',len(txt.encode('utf8')),len(txt),'Bài chuyên ngành do nhóm tự biên soạn để minh họa. Không phải trích giáo trình hoặc bài học AI.'))
    did=cur.lastrowid
    db.execute("INSERT INTO document_pages(doc_id,page_number,content,extraction_method) VALUES (?,?,?,'demo')",(did,1,txt))
    content={'objectives':data['objectives'],'prerequisites':data['pre'],'concepts':data['concepts'],'guided_examples':data['examples'],'summary':data['summary']}
    cur=db.execute("INSERT INTO lessons(user_id,doc_id,position,title,zh_title,page_start,page_end,objectives_json,prerequisites_json,content_json,origin) VALUES (?,?,?,?,?,1,1,?,?,?,'demo')",
                   (uid,did,1,data['lesson'],data['zh'],json.dumps(data['objectives'],ensure_ascii=False),json.dumps(data['pre'],ensure_ascii=False),json.dumps(content,ensure_ascii=False)))
    lid=cur.lastrowid
    for kind,prompt,options,answer,explanation,concept in data['questions']:
        db.execute('INSERT INTO questions(user_id,doc_id,lesson_id,kind,prompt,options_json,answer,explanation,difficulty,source_page,concept) VALUES (?,?,?,?,?,?,?,?,?,1,?)',
                   (uid,did,lid,kind,prompt,json.dumps(options,ensure_ascii=False),answer,explanation,2,concept))
    for term,pinyin,vi,en in data['vocab']:
        db.execute('INSERT OR IGNORE INTO vocabulary(user_id,doc_id,lesson_id,term,pinyin,meaning_vi,meaning_en,context,source_page,example_zh,example_vi) VALUES (?,?,?,?,?,?,?,?,1,?,?)',
                   (uid,did,lid,term,pinyin,vi,en,'Từ trong tình huống học thử chuyên ngành',f'这是{term}。',f'Đây là thuật ngữ {vi}.'))
    db.commit()
    return did,False
