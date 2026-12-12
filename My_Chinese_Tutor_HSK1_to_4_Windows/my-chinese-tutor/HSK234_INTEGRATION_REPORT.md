# Báo Cáo Tích Hợp HSK 2 – HSK 3 – HSK 4 vào My Chinese Tutor

## 1. Tổng quan tích hợp và bảo toàn hệ thống

Bản nâng cấp này tích hợp trực tiếp **HSK 2 (15 bài)**, **HSK 3 (18 bài)** và **HSK 4 (10 bài)** từ ba tệp giáo trình DOCX do người dùng cung cấp vào ứng dụng **My Chinese Tutor** hiện có (FastAPI + SQLite + Study Studio SPA), **không xây dựng lại website mới** và **không thay thế giao diện hay tính năng cũ**.

- **Bảo toàn nguyên vẹn 9 tính năng gốc**: Tổng quan (`dashboard`), Khóa học tiếng Trung (`hsk`), Thư viện cá nhân (`library` + upload PDF/DOCX/PPTX/TXT/JPG/PNG + tạo lộ trình AI), Gia sư AI (`tutor`), Từ vựng (`vocabulary`), Ngữ pháp (`grammar`), Luyện tập & Kiểm tra (`practice`), Thẻ ghi nhớ (`flashcards`), Tiến độ học tập (`progress`), và Cài đặt (`settings`).
- **Bảo toàn 100% HSK 1 và dữ liệu người dùng hiện hữu**:
  - Database [data/tutor.sqlite3](file:///d:/My_Chinese_Tutor_Final_v3_HSK1_15_Bai_Polished%20(2)/my-chinese-tutor/data/tutor.sqlite3) không bị xóa hay reset.
  - Toàn bộ **3 tài khoản (`users`)**, **3 tài liệu cá nhân (`documents`)**, **15 bài HSK 1 (`level=1`)** (gồm 121 ảnh scan gốc tại `resources/hsk1_pages/`, 96 thẻ từ vựng, 12 hoạt động nói theo tranh) và **2 kết quả quiz hiện hữu (`hsk_results`)** được giữ nguyên vẹn từng byte.
  - Trước khi triển khai, bản sao lưu toàn bộ DB và các tệp nguồn đã được lưu tại thư mục scratch backups.
- **Chuẩn hóa thư mục nguồn**: Đã tạo thư mục chuẩn `resources/hsk_source/` và sao chép 3 tệp `HSK2.docx`, `HSK3.docx`, `HSK4.docx` từ `resourceshsk_source/` (đã đối chiếu khớp mã băm SHA256; thư mục `resourceshsk_source/` gốc vẫn được giữ nguyên tại chỗ để tránh mất dữ liệu).

---

## 2. Các tệp đã thêm mới và chỉnh sửa

| Trạng thái | Đường dẫn | Mục đích |
|---|---|---|
| Thêm mới | `resources/hsk_source/HSK2.docx`, `HSK3.docx`, `HSK4.docx` | Bản sao chuẩn hóa các tài liệu nguồn (khớp SHA256 với `resourceshsk_source/`) |
| Thêm mới | `build_hsk234_seed.py` | Script trích xuất toàn bộ 43 bài học từ 3 tệp DOCX, phân loại Content Gap, tạo 3 bộ Quiz 4 lựa chọn độc lập/bài |
| Thêm mới | `app/hsk234_seed_data.json` | Dữ liệu chuẩn hóa của 43 bài HSK 2–4 (kèm `seed_hash`) |
| Thêm mới | `app/hsk234_seed.py` | Cơ chế nạp/cập nhật không phá hủy (`seed_hsk234`), không chạm vào `level=1` hay bài chỉnh sửa thủ công |
| Thêm mới | `tests/test_hsk234_integration.py` | Kiểm thử tích hợp 43 bài, quiz, tiến độ theo từng user, di trú DB cũ và hồi quy Thư viện cá nhân |
| Thêm mới | `HSK234_INTEGRATION_REPORT.md` | Báo cáo tích hợp, kiểm kê chi tiết và các khoảng trống nội dung |
| Chỉnh sửa | `app/db.py` | Gọi `seed_hsk234(db)` trong `init_db()` để tự động nạp HSK 2–4 trên cả DB mới lẫn DB hiện có |
| Chỉnh sửa | `app/hsk.py` | Bổ sung `total_lessons` theo cấp vào phản hồi `GET /api/hsk/{level}/{number}` |
| Chỉnh sửa | `static/hsk.js` | Nâng cấp HSK Study Studio hiển thị đầy đủ từ vựng (từ loại, cách dùng, Hán Việt, ví dụ, TTS), bài khóa, cảnh báo Content Gap, card ngữ pháp, bài tập (xem/ẩn đáp án + phân loại nguồn đáp án) và 3 bộ quiz cho HSK 2–4; ẩn tab Bản gốc/Tranh giả khi nguồn không có |
| Chỉnh sửa | `static/styles.css` | Bổ sung các class tên miền HSK 2–4 và sửa triệt để lỗi tràn ngang trên màn hình mobile (`390px`) |
| Chỉnh sửa | `tests/test_hsk.py`, `tests/test_hsk1_integration.py` | Cập nhật tổng số bài mong đợi từ `[15, 0, 0, 0]` sang `[15, 15, 18, 10]` và chuyển fixture import sang mã bài chưa dùng (`4/98`) |

---

## 3. Thống kê tổng hợp dữ liệu đã tích hợp

| Cấp độ | Nguồn | Số bài | Từ vựng | Bài khóa | Ngữ pháp | Bài tập | Quiz (4 lựa chọn) | Tranh / Ảnh nhúng |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **HSK 1** *(giữ nguyên)* | `hsk1_seed_data.json` + 121 ảnh WebP | 15 | 96 | 3 *(10 lượt thoại)* + 121 trang scan | 42 | 42 | 288 *(45 bộ)* | 12 hoạt động nói + 121 trang |
| **HSK 2** | `resources/hsk_source/HSK2.docx` | 15 | 276 | 59 *(14 bài đầy đủ, 1 Content Gap)* | 50 | 521 | 450 *(45 bộ)* | 0 *(không có ảnh trong DOCX)* |
| **HSK 3** | `resources/hsk_source/HSK3.docx` | 18 | 505 | 72 *(12 bài đầy đủ, 6 Content Gap)* | 66 | 828 | 540 *(54 bộ)* | 0 *(không có ảnh trong DOCX)* |
| **HSK 4** | `resources/hsk_source/HSK4.docx` | 10 | 407 | 40 *(9 bài đầy đủ, 1 Content Gap)* | 41 | 510 | 300 *(30 bộ)* | 0 *(không có ảnh trong DOCX)* |
| **Tổng HSK 2–4 mới** | **3 tệp DOCX** | **43** | **1.188** | **171** | **157** | **1.859** | **1.290 *(129 bộ)*** | **0** |
| **Tổng toàn khóa HSK 1–4** | **HSK 1–4** | **58** | **1.284** | **174** | **199** | **1.901** | **1.578 *(174 bộ)*** | **12 hoạt động (chỉ HSK 1)** |

---

## 4. Kiểm kê chi tiết từng bài học (43 bài HSK 2–4)

| Cấp | Bài | Tiêu đề trong nguồn (giữ nguyên) | Từ vựng | Bài khóa | Ngữ pháp | Bài tập | Quiz | Trạng thái bài khóa |
|---|---:|---|---:|---:|---:|---:|---:|---|
| HSK 2 | 01 | 她请 我们 吃 了 北 京 烤鹄 | 15 | 4 | 3 | 36 | 30 | Đầy đủ |
| HSK 2 | 02 | 还是打车去北大吧 | 17 | 4 | 3 | 38 | 30 | Đầy đủ |
| HSK 2 | 03 | 我想去西安旅游 | 20 | 4 | 3 | 35 | 30 | Đầy đủ |
| HSK 2 | 04 | 你穿红色的很好看 | 20 | 4 | 3 | 34 | 30 | Đầy đủ |
| HSK 2 | 05 | 第一次去中国朋友家 | 21 | 3 | 3 | 33 | 30 | Đầy đủ |
| HSK 2 | 06 | 小雪，生日快乐！ | 14 | 4 | 3 | 37 | 30 | Đầy đủ |
| HSK 2 | 07 | 他篮球打得很好 | 15 | 4 | 3 | 37 | 30 | Đầy đủ |
| HSK 2 | 08 | 虽然你忘了，但是我记得 | 16 | 4 | 3 | 36 | 30 | Đầy đủ |
| HSK 2 | 09 | 我去买杯奶茶 | 22 | 4 | 4 | 31 | 30 | Đầy đủ |
| HSK 2 | 10 | 就要考试了 | 24 | 4 | 4 | 37 | 30 | Đầy đủ |
| HSK 2 | 11 | 我最喜欢吃中国菜 | 22 | 4 | 3 | 34 | 30 | Đầy đủ |
| HSK 2 | 12 | 这里比北京冷多了 | 17 | 4 | 4 | 34 | 30 | Đầy đủ |
| HSK 2 | 13 | 我们爱上中文课 | 21 | 4 | 4 | 37 | 30 | Đầy đủ |
| HSK 2 | 14 | 一个人过年多没意思啊 | 21 | 4 | 4 | 33 | 30 | Đầy đủ |
| HSK 2 | 15 | 我想再去一次中国 | 11 | 4 | 3 | 29 | 30 | **Content Gap** |
| HSK 3 | 01 | 我们去机场接你们 | 19 | 4 | 3 | 42 | 30 | **Content Gap** |
| HSK 3 | 02 | 你们想吃什么就点什么 | 24 | 4 | 3 | 41 | 30 | **Content Gap** |
| HSK 3 | 03 | 这个小区挺好的 | 20 | 4 | 3 | 42 | 30 | **Content Gap** |
| HSK 3 | 04 | 这家宾馆跟别的都不一样 | 21 | 4 | 3 | 41 | 30 | **Content Gap** |
| HSK 3 | 05 | 这样的照片才好看 | 21 | 4 | 4 | 42 | 30 | **Content Gap** |
| HSK 3 | 06 | 高铁上还可以点外卖 | 21 | 4 | 3 | 42 | 30 | **Content Gap** |
| HSK 3 | 07 | 那条裙子比短裤更好看 | 26 | 4 | 4 | 48 | 30 | Đầy đủ |
| HSK 3 | 08 | 今天我出院了 | 31 | 4 | 4 | 49 | 30 | Đầy đủ |
| HSK 3 | 09 | 打不好没关系 | 35 | 4 | 3 | 46 | 30 | Đầy đủ |
| HSK 3 | 10 | 你明天再把书还给我 | 28 | 4 | 3 | 48 | 30 | Đầy đủ |
| HSK 3 | 11 | 看来我没办法解决这个问题 | 28 | 4 | 4 | 54 | 30 | Đầy đủ |
| HSK 3 | 12 | 这个季节天气变化很快 | 27 | 4 | 4 | 54 | 30 | Đầy đủ |
| HSK 3 | 13 | 我的新邻居来自英国 | 36 | 4 | 4 | 45 | 30 | Đầy đủ |
| HSK 3 | 14 | 这本书被别人借走了 | 35 | 4 | 3 | 44 | 30 | Đầy đủ |
| HSK 3 | 15 | 我是半个南京人 | 35 | 4 | 4 | 48 | 30 | Đầy đủ |
| HSK 3 | 16 | 我听说有的熊猫出国了 | 33 | 4 | 5 | 48 | 30 | Đầy đủ |
| HSK 3 | 17 | 我要多向认真的人学习 | 33 | 4 | 4 | 47 | 30 | Đầy đủ |
| HSK 3 | 18 | 我学会了包饺子 | 32 | 4 | 5 | 47 | 30 | Đầy đủ |
| HSK 4 | 01 | 我们来中国学习了 | 40 | 4 | 4 | 56 | 30 | Đầy đủ |
| HSK 4 | 02 | 租到了合适的房子 | 37 | 4 | 4 | 56 | 30 | Đầy đủ |
| HSK 4 | 03 | 手机扫一下 | 42 | 4 | 4 | 53 | 30 | Đầy đủ |
| HSK 4 | 04 | 很高兴能帮到你 | 39 | 4 | 4 | 48 | 30 | Đầy đủ |
| HSK 4 | 05 | “不怕辣”和“怕不辣” | 44 | 4 | 4 | 49 | 30 | Đầy đủ |
| HSK 4 | 06 | 我陪你去看病 | 39 | 4 | 4 | 49 | 30 | Đầy đủ |
| HSK 4 | 07 | 在工作中学习 | 39 | 4 | 4 | 50 | 30 | Đầy đủ |
| HSK 4 | 08 | 该放松时就放松 | 46 | 4 | 5 | 61 | 30 | Đầy đủ |
| HSK 4 | 09 | 遇见你，刚刚好 | 40 | 4 | 4 | 60 | 30 | **Content Gap** |
| HSK 4 | 10 | 南方不懂北方的冷 | 41 | 4 | 4 | 28 | 30 | Đầy đủ |

---

## 5. Đối chiếu nguồn, Content Gap và lỗi nghi ngờ trong tài liệu gốc

Theo đúng nguyên tắc trung thực nguồn dữ liệu, hệ thống **không tự bịa nguyên văn giáo trình** và **không âm thầm sửa lỗi chữ trong tài liệu gốc**:

1. **8 bài thiếu nguyên văn bài khóa (Content Gap)**:
   - **HSK 2 – Bài 15** (`我想再去一次中国`): Chỉ có tóm tắt, mẫu câu trọng tâm, câu hỏi sau bài và 3 hội thoại luyện tập *"biên soạn mới"* (Bài khóa 4 ghi rõ bản quét chỉ còn bối cảnh, không có đoạn văn và khung từ mới; chữ `鸟` trong bảng từ vựng được nguồn suy đoán từ phần khởi động/bài tập).
   - **HSK 3 – Bài 1 đến Bài 6**: Chỉ có phần tóm tắt, mẫu câu trọng tâm và các đoạn luyện đọc *"biên soạn mới"* trong DOCX, không có nguyên văn bài khóa gốc.
   - **HSK 4 – Bài 9** (`遇见你，刚刚好`): Nguồn DOCX ghi rõ *"Phần này tóm tắt ý chính và trích vài cụm câu ngắn, không chép lại nguyên văn"*.
   - **Cách hiển thị trên UI**: Cả 8 bài này được gắn thẻ cảnh báo màu vàng cam `Khoảng trống nội dung (Content Gap)` và phân tách rõ **Tóm tắt**, **Mẫu câu trọng tâm / Câu hỏi**, và **Luyện đọc biên soạn mới (không phải nguyên văn giáo trình)**.

2. **Lỗi nghi ngờ trong tài liệu gốc được giữ nguyên và ghi nhận đối chiếu**:
   - **HSK 2 – Bài 1 tiêu đề**: Tài liệu `HSK2.docx` viết `她请 我们 吃 了 北 京 烤鹄` (*烤鹄* thay vì *烤鸭* — vịt quay Bắc Kinh; phần dịch tiếng Anh đi kèm ghi `"She treated us to Peking Duck"`). Hệ thống giữ nguyên chữ `烤鹄` như trong nguồn DOCX và ghi nhận lỗi đánh máy/OCR này tại đây để người biên tập quyết định chỉnh sửa nếu muốn.
   - **Thiếu hình ảnh và âm thanh nhúng trong 3 tệp DOCX**: Cả `HSK2.docx`, `HSK3.docx`, `HSK4.docx` đều có `0` ảnh nhúng (`word/media/` rỗng) và không kèm tệp âm thanh gốc. Do đó không tạo tab *Luyện nói theo tranh* giả cho HSK 2–4; các bài tập *"nối từ với hình"* / *"miêu tả tranh"* không có ảnh đều giữ nguyên ghi chú của tài liệu nguồn, và phần phát âm dùng Web Speech API (`zh-CN`).
   - **Một số câu bài tập có ghi chú bản quét / đáp án tham khảo**: Một số bài tập ở HSK 2 Bài 15, HSK 3 Bài 2/6/14/15/18, HSK 4 Bài 1–3/9/10 có chữ hoặc ô trống bị mờ trong bản scan gốc hoặc sách không kèm đáp án; UI gắn nhãn phân biệt rõ `Đáp án đối chiếu từ nguồn DOCX`, `Đáp án tham khảo / gợi ý (nguồn DOCX)` và `Đáp án đối chiếu / khôi phục bản quét (nguồn DOCX)`.
   - **3 bộ Quiz tương tác/bài**: Đều được tạo tự động từ chính bảng từ vựng xác thực của bài học đó (mỗi câu có 4 lựa chọn phân biệt hoàn toàn) và gắn chú thích *"Câu hỏi trắc nghiệm bổ sung dựa trên từ vựng của bài"*.

---

## 6. Kết quả kiểm thử

### 6.1. Kiểm thử tự động (`pytest` và cú pháp JavaScript)
- `node --check static/hsk.js` và `node --check static/app.js`: **Đạt** (0 lỗi cú pháp).
- `.\.venv\Scripts\python.exe -m pytest -v`: **16 passed, 1 failed, 0 skipped** (tổng 17 bài test):
  - **Lỗi duy nhất do môi trường Windows (không phải lỗi ứng dụng)**: `tests/test_core.py::test_pdf_docx_pptx_ocr_extraction` đi qua được bước trích xuất `.docx`, `.pptx` và `.pdf` có lớp chữ, và dừng ở bước OCR ảnh `.png` (`ValueError: OCR chưa sẵn sàng: máy chưa cài đặt Tesseract OCR hoặc chưa cấu hình PATH / TESSERACT_CMD trong .env.`) vì máy Windows hiện tại chưa cài phần mềm nhị phân `tesseract.exe`. Không sửa hay bỏ qua test để báo cáo giả đạt.
  - [app/extraction.py](file:///d:/My_Chinese_Tutor_Final_v3_HSK1_15_Bai_Polished%20(2)/my-chinese-tutor/app/extraction.py) đã được bổ sung tự động dò `tesseract.exe` trên Windows (qua `TESSERACT_CMD` trong `.env`, `PATH`, và các thư mục cài đặt phổ biến), đồng thời giữ lại lớp chữ PDF hợp lệ nếu trang ngắn không gọi được Tesseract.
  - `tests/test_hsk.py` (**3 passed**): catalog `[15, 15, 18, 10]`, atomic bundle import, tiến độ độc lập.
  - `tests/test_hsk1_enhanced.py` (**2 passed**): 15 bài HSK 1, 96 từ vựng, 121 trang nguồn, bảo toàn tiến độ khi nâng cấp seed.
  - `tests/test_hsk1_integration.py` (**1 passed**): toàn bộ luồng HSK 1, ảnh scan gốc, lưu từ, 3 quiz và cách ly user.
  - `tests/test_hsk234_integration.py` (**3 passed**): đủ 43 bài HSK 2–4, tách biệt cấp độ, 8 bài Content Gap, 3 quiz/bài, tách biệt tài khoản, di trú bản sao DB thật, hồi quy upload & tạo lộ trình Thư viện cá nhân.
  - `tests/test_core.py` (**7 passed, 1 failed môi trường OCR**).

### 6.2. Kiểm thử trực tiếp trên trình duyệt (Desktop & Mobile)
Chạy máy chủ FastAPI thực tại `http://127.0.0.1:8011` (dùng `DATA_DIR` tạm thời để không ảnh hưởng DB thật) và kiểm tra qua trình duyệt WebView:
- Đăng ký tài khoản và hoàn tất onboarding: **Đạt**.
- Trang `#hsk` hiển thị đủ 4 cấp độ với đúng số bài `15 / 15 / 18 / 10`: **Đạt**.
- Mở `#hsk/2/1`: hiển thị đúng 5 tab (không có tab tranh giả hay Bản gốc); lọc từ vựng & xóa tìm kiếm hoạt động; tab Bài khóa, Ngữ pháp, Bài tập (ẩn/hiện đáp án) hoạt động; nộp cả 3 bộ Quiz (10/10, 4/10, 4/10) và tải lại trang xác nhận điểm vẫn lưu: **Đạt**.
- Mở `#hsk/3/1` và `#hsk/4/9`: hiển thị rõ banner cảnh báo Content Gap và tách biệt Tóm tắt với Luyện đọc/Câu trọng điểm: **Đạt**.
- Mở `#hsk/1/1` (kiểm tra tab `📖 Bản gốc` tải ảnh WebP `HTTP 200`) và mở `Thư viện của tôi`: **Đạt**.
- Kiểm tra responsive sau khi tối ưu CSS:
  - Desktop (`1280x800`): 0 tràn ngang, 0 lỗi JS console.
  - Mobile (`390x844`) trên `#hsk`, toàn bộ 5 tab của `#hsk/2/1`, và `#hsk/3/1`: độ rộng trang `382px <= 390px`, thẻ từ vựng và lựa chọn quiz xếp 1 cột gọn gàng, 0 tràn ngang (`wideCount = 0`), 0 lỗi JS console.

### 6.3. Kiểm thử giải nén ZIP sạch theo quy trình người dùng cuối Windows
- Giải nén `My_Chinese_Tutor_HSK1_to_4_Windows.zip` vào thư mục sạch, xác nhận không có `.env` hay `data/` sẵn, sao chép `.env.example` → `.env` như `run_windows.bat`, khởi chạy `uvicorn app.main:app` trên cổng `8012`:
  - Khởi tạo SQLite mới tự động có sẵn: **HSK 1: 15, HSK 2: 15, HSK 3: 18, HSK 4: 10**.
  - Kiểm tra tải lên file `.docx` thật và `.pdf` thật trong `Thư viện của tôi`: trích xuất văn bản thành công; `POST /api/documents/{did}/analyze` báo HTTP 503 rõ ràng khi chưa có `OPENAI_API_KEY`; `POST /api/documents/sample` tạo thành công lộ trình học 4 bài; `GET /api/documents` không lẫn khóa HSK.

---

## 7. Đóng gói phân phối Windows và hướng dẫn chạy

- **Đường dẫn tệp ZIP cuối cùng trên Windows**:
  `D:\My_Chinese_Tutor_Final_v3_HSK1_15_Bai_Polished (2)\my-chinese-tutor\My_Chinese_Tutor_HSK1_to_4_Windows.zip`
  (Thư mục gốc bên trong ZIP: `my-chinese-tutor/`).
- **Thành phần loại trừ**: Không chứa `.venv/`, không chứa `.env` thật, không chứa `data/tutor.sqlite3` cá nhân, không chứa `__pycache__/`, `.pytest_cache/`, `.git/`, hay `resourceshsk_source/`.
- **Các bước chạy cho người dùng cuối Windows**:
  1. Giải nén toàn bộ `My_Chinese_Tutor_HSK1_to_4_Windows.zip` ra một thư mục có quyền ghi (ví dụ `D:\MyChineseTutor`). **Không chạy trực tiếp từ WinRAR/ZIP preview**.
  2. *(Tùy chọn)* Nếu muốn giữ tài khoản, tài liệu cá nhân và tiến độ cũ, sao lưu rồi chép thư mục `data/` cũ vào `my-chinese-tutor\data\`.
  3. Nhấn đúp `run_windows.bat` (cần Python 3.10+ và kết nối mạng lần đầu để tự tạo `.venv` và cài `requirements.txt`).
  4. Khi thấy `Uvicorn running on http://127.0.0.1:8000`, mở trình duyệt vào `http://127.0.0.1:8000`.
  5. *(Tùy chọn cho AI & OCR)* Mở `.env` điền `OPENAI_API_KEY` để bật phân tích lộ trình AI / Gia sư AI, và cài Tesseract OCR (`winget install UB-Mannheim.TesseractOCR`, chọn gói `chi_sim` & `vie`, hoặc đặt `TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe` trong `.env`) nếu cần OCR ảnh/PDF scan.
