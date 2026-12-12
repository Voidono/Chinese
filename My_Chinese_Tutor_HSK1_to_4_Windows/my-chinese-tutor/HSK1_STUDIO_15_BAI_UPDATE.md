# My Chinese Tutor — HSK 1 Study Studio nâng cấp giao diện 15 bài

## Đã thực hiện trong codebase hiện có

Cập nhật trực tiếp từ `My_Chinese_Tutor_Final_v3_HSK1_Integrated(1).zip`, **không xây dựng website mới**. Vẫn dùng FastAPI, SQLite, HTML/CSS/JS gốc và 9 khu vực cũ. `Thư viện của tôi` vẫn cho tải và trích xuất tài liệu, tạo lộ trình riêng khi có API AI. Dữ liệu khóa HSK và tài liệu cá nhân tiếp tục có bảng/định danh riêng.

- **15 bài HSK 1**, đúng tên và thứ tự theo *新HSK教程 1* đã cung cấp. Toàn bộ **121 trang nội dung gốc** vẫn ở `resources/hsk1_pages/`, được phục vụ bằng API có xác thực; truy cập bằng tab **Bản gốc** và từ phần bài khóa/ngữ pháp/bài tập.
- **Từ vựng:** 96 thẻ đã số hóa (12 ở bài 1, 6 ở mỗi bài 2–15), nay được biên tập thành card 3 cột trên desktop, có Hán tự, Pinyin, nghĩa Việt, âm Hán Việt khi xác định được, **cụm từ, ví dụ, Pinyin ví dụ, dịch Việt và nút phát âm**. Có tìm kiếm, lưu từ và nguồn trang. **Đây là từ vựng chọn lọc, chưa phải toàn bộ từ mới của 15 bài**. Toàn bộ bảng từ gốc còn trong scan. Ví dụ và cụm từ bổ sung đều được gắn nhãn **Bổ sung**.
- **Luyện nói theo tranh:** 12 hoạt động cho các bài có trang Warm-Up từ bài 4 đến 15. Giữ nguyên ảnh trang gốc (không thay tranh), câu hỏi/đáp án gợi ý tiếng Trung–Pinyin–Việt là nội dung biên tập **bổ sung**, có nút xem/ẩn và nghe. Bài 1–3 không tự thêm tab luyện nói.
- **Bài khóa:** Bài 1 có đủ ba bài khóa đã đối chiếu và số hóa gồm 10 lượt thoại, Pinyin, dịch Việt và nghe từng câu/cả đoạn. Bài 2–15 có toàn bộ **nguyên văn bài khóa dưới dạng ảnh sách**, kèm các câu luyện đọc *bổ sung*, KHÔNG được coi là bản gõ nguyên văn sách. **Chưa chuyển hoàn chỉnh từng lượt thoại của 14 bài còn lại thành Pinyin/dịch Việt**.
- **Ngữ pháp:** 42 card giải thích theo chủ điểm (40 đề mục từ mục lục sách và 2 chủ điểm giao tiếp bổ sung của Bài 1). Có công thức, giải thích tiếng Việt và ví dụ có Pinyin/dịch; vẫn có trang sách để đối chiếu. Các công thức và ví dụ được đánh dấu là **lời giảng bổ sung** chứ không giả nhận là bản dịch nguyên văn từng ví dụ gốc.
- **Bài tập:** 42 bài luyện bổ sung, câu hỏi và đáp án mẫu có thể ẩn/hiện, kèm giải thích. Bài tập nguyên bản giữ trong ảnh trang sách cho từng bài; **chưa chuyển tất cả bài tập in thành bản gõ và chưa tạo đáp án gốc cho mọi câu**.
- **3 Quiz riêng cho mỗi bài:** 288 câu trên 45 bộ quiz, chấm và lưu trên server SQLite, đáp án chỉ hiện sau khi nộp, có làm lại và giữ lịch sử, không lẫn với tài liệu cá nhân. Mỗi câu gồm 4 đáp án không trùng, đúng một phương án trong dữ liệu hiện tại.
- **Điều hướng:** 1 trang HSK 1 có các tab rõ ràng 词汇 → 看图说话 (nếu có) → 课文 → 语法 → 练习 → Quiz → Bản gốc; nút bài trước/sau; nút nghe/dừng và giao diện responsive.
- **Bảo toàn tiến độ:** `app/hsk1_seed_base.json` lưu bộ seed trước nâng cấp để chương trình chỉ tự cập nhật những bản ghi HSK trước đó **còn nguyên trạng**. Nội dung bài đã bị chỉnh sửa thủ công sẽ không bị ghi đè. Những bảng tiến độ, quiz và tài liệu cá nhân không bị xóa.

## Các file đã sửa/thêm

- Sửa: `static/hsk.js` (giao diện bài học, hành vi tab, tìm kiếm, câu ví dụ, học theo tranh, ngữ pháp, bài tập, quiz);
- Sửa: `static/styles.css` (CSS riêng HSK Study Studio, giữ theme gốc);
- Sửa: `app/hsk.py` (cho phép lưu tab Quiz tổng hợp ngoài các tab Quiz cũ);
- Sửa: `app/hsk1_seed.py` (nâng cấp dữ liệu seed không phá dữ liệu cũ);
- Sửa: `app/hsk1_seed_data.json` (15 bài và lớp giải thích/bài tập mới);
- Thêm: `app/hsk1_seed_base.json` (bản seed trước nâng cấp để so sánh); `app/hsk1_pedagogy.py` và `build_hsk1_enhanced.py` (dấu vết biên tập bổ sung); `tests/test_hsk1_enhanced.py` (hồi quy).

## Kết quả kiểm tra

- Đã chạy `python -m pytest -q`: **14/14 bài kiểm thử backend đạt**.
- Đã chạy `node --check static/hsk.js`: **đạt**.
- Kiểm tra toàn bộ dữ liệu 288 câu: **không có câu sai phạm vi đáp án/ít hơn 4 lựa chọn/lặp lựa chọn**.
- Đã kiểm thử mô phỏng giao diện bằng Chromium headless trên dữ liệu bài học: thẻ từ vựng, tab ngữ pháp, mở đáp án bài tập, lựa chọn Quiz 2, tab tranh Bài 10, giao diện mobile 390px; **không có lỗi JavaScript, không bị tràn ngang trên giao diện thử**.
- **Chưa kiểm thử được luồng end-to-end từ trình duyệt đến localhost thật** do Chromium trong môi trường thực thi chặn `127.0.0.1` với `ERR_BLOCKED_BY_ADMINISTRATOR`; các API thực đã có kiểm thử tích hợp qua FastAPI TestClient. Chưa kiểm tra giọng phát âm trên Windows của bạn. Chưa kiểm thử cuộc gọi AI thật với API key.

## Cách chạy trên Windows

1. Sao lưu toàn bộ thư mục phiên bản đang dùng, nhất là `data/` (không gửi `.env` chứa API key lên mạng).
2. Giải nén ZIP mới vào thư mục mới, ví dụ `Documents/MyChineseTutor`. **Không chạy file BAT trong WinRAR.**
3. Nếu muốn giữ tài khoản, tài liệu cá nhân, quiz và lịch sử, chép **thư mục `data/` từ dự án cũ sang thư mục dự án mới** trước khi khởi chạy. Bản mới không chứa thư mục `data/` từ máy thử nghiệm.
4. Mở `my-chinese-tutor/run_windows.bat` (cần Python 3.10+ và mạng để cài requirements lần đầu).
5. Khi cửa sổ CMD hiện `Uvicorn running on http://127.0.0.1:8000`, mở `http://127.0.0.1:8000` trong Chrome/Edge. Giữ cửa sổ CMD mở.
6. Đăng nhập → **Khóa học tiếng Trung → HSK 1** → chọn bài 1–15. Ở mỗi bài chọn Từ vựng / Luyện nói (nếu có) / Bài khóa / Ngữ pháp / Bài tập / Quiz / Bản gốc.
7. Đối với các bài 2–15, nên đối chiếu **Bản gốc** trong lúc học vì bản gõ nguyên văn còn chưa được số hóa hết.

**Phần này là bản nâng cấp trình bày và lớp học tương tác của 15 bài**, không phải khẳng định toàn bộ nội dung scan đã được chuyển thành văn bản số hóa hoàn chỉnh. Để đạt chuẩn toàn bộ như bản demo HSK 6 (đủ tất cả các từ, hội thoại, ngữ pháp, bài tập nguyên văn, Pinyin từng câu), cần tiếp tục biên tập/đối chiếu từng trang gốc.
