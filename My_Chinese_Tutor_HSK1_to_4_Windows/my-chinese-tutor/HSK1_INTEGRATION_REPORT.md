# My Chinese Tutor — Tích hợp khóa HSK 1 (bản dựa trên nguồn)

## Phạm vi và tình trạng kiểm chứng

Đây là bản chỉnh sửa trực tiếp của `My_Chinese_Tutor_Final_v3_Giai_doan_1.zip`, **không thay thế ứng dụng cũ**. Giữ nguyên cấu trúc `app/`, `static/`, cơ chế đăng nhập, tải tài liệu cá nhân, AI Tutor, từ vựng, ngữ pháp, luyện tập, thẻ ghi nhớ, tiến độ và cài đặt.

- **HSK 1:** 15 bài đúng theo mục lục sách *新HSK教程 1* người dùng cung cấp.
- **Trang nguồn:** 121 trang in nội dung HSK 1 (tương ứng PDF trang 16–136), chuyển sang ảnh WebP. Các ảnh gốc có thể được xem theo đúng bài và số trang, dưới tài khoản đăng nhập. Nội dung hình ảnh bảo toàn cả bài khóa, từ vựng, ví dụ, bài tập và sơ đồ trong bản scan.
- **Từ vựng tương tác:** 96 thẻ chọn lọc có Hán tự, Pinyin, nghĩa Việt, nút phát âm và lưu từ riêng cho HSK. Riêng Bài 1 đã đối chiếu và biên soạn toàn bộ 12 từ được đánh số trong ba phần từ mới của bài; các bài khác có 6 từ chọn lọc mỗi bài, **chưa phải toàn bộ từ vựng gõ lại**.
- **Bài khóa:** Bài 1 có đủ 3 lượt bài khóa với 10 câu đối thoại được gõ lại, kèm Pinyin, bản dịch Việt và nút nghe/dừng. Bài 2–15 giữ toàn văn qua ảnh scan; phần chuyển thành từng câu có Pinyin/Việt chưa được hoàn thành/kiểm duyệt.
- **Ngữ pháp:** danh mục điểm ngữ pháp lấy từ mục lục thật; lời giải thích, ví dụ gốc đầy đủ có thể xem trong ảnh giáo trình. Bản gõ ngữ pháp chi tiết chưa được hoàn thiện.
- **Bài tập:** bài tập gốc giữ nguyên qua ảnh nguồn. Chưa tạo đáp án gợi ý có kiểm duyệt cho toàn bộ câu.
- **Quiz:** 3 bộ quiz từ vựng / bài; tổng cộng 288 câu tự xây dựng dựa trên từ chọn lọc; chấm trên backend, lưu kết quả qua SQLite và lịch sử từng lần làm. Đáp án và giải thích chỉ xuất hiện sau khi nộp.
- **Lưu tiến độ:** lần mở tab cuối, từ đã lưu, kết quả 3 quiz, lịch sử làm lại; hoàn thành bài khi đạt cả 3 quiz. HSK không tạo hay ghi đè tài liệu cá nhân.
- **HSK 2, 3, 4:** vẫn tồn tại với trạng thái chưa nhập giáo trình, không bịa bài mẫu.

### Điểm hạn chế cần biết

PDF HSK 1 là bản scan không có lớp văn bản. Kết quả OCR thử nghiệm có lỗi tiếng Trung/Pinyin nên **không đưa OCR chưa rà soát** thành nguyên văn trong bài học. Thay vào đó ảnh trang gốc được giữ nguyên, kể cả những phần chưa thể gõ lại; các ví dụ tự bổ sung đều có nhãn. Đây là **bản tích hợp có nguồn và chức năng tương tác thực**, chưa được coi là toàn bộ nội dung đã số hóa hoàn toàn thành flashcard/bài khóa/bài tập.

### Các file được sửa/thêm

- Sửa `app/db.py`: gọi seed HSK 1 kiểu `INSERT` mới, không ghi đè bài đã có.
- Sửa `app/hsk_schema.sql`: thêm bảng `hsk_lesson_state`, `hsk_saved_vocabulary`, `hsk_quiz_history`, không sửa bảng Library.
- Sửa `app/hsk.py`: thêm API ảnh trang sách, tab cuối, lưu từ, lịch sử quiz; phản hồi chấm quiz có đáp án sau nộp; giữ API cũ.
- Thêm `app/hsk1_seed.py` và `app/hsk1_seed_data.json`: dữ liệu lộ trình 15 bài.
- Thêm `resources/hsk1_pages/*.webp`: toàn bộ 121 ảnh trang của nội dung bài học.
- Sửa `static/hsk.js`: lộ trình 15 bài, tab, từ vựng, bản sách gốc, quiz riêng, Pinyin, đọc tiếng Trung.
- Sửa `static/styles.css`: các class HSK bổ sung, không sửa style các màn hình cũ.
- Sửa `static/app.js`: Dashboard hiển thị 4 thẻ HSK có tiến độ, giữ các thành phần Dashboard cũ.
- Sửa `tests/test_hsk.py`: cập nhật kỳ vọng catalog HSK 1 đã có 15 bài.
- Thêm `tests/test_hsk1_integration.py`: kiểm thử bài nguồn, ảnh, từ đã lưu, điểm 3 quiz và phân tách tài khoản.

## Hướng dẫn chạy trên Windows

1. **Sao lưu** thư mục `my-chinese-tutor` cũ, đặc biệt thư mục `data/` (nếu đang có tài khoản và tài liệu cá nhân).
2. Giải nén ZIP mới, đặt thư mục `my-chinese-tutor` mới ở nơi có quyền ghi, ví dụ `Documents`.
3. Nếu muốn giữ tài khoản, sách cá nhân và lịch sử cũ, **chép toàn bộ thư mục `data/` từ bản cũ vào thư mục mới** sau khi đã sao lưu. Không ghi đè `data/` cũ mà không có bản backup.
4. Chạy `run_windows.bat` trong thư mục mới (Windows cần Python 3.10+ và Internet để cài thư viện lần đầu).
5. Đợi dòng `Uvicorn running on http://127.0.0.1:8000`, rồi mở `http://127.0.0.1:8000` trong Chrome/Edge, đăng nhập.
6. Tại sidebar chọn **Khóa học tiếng Trung → HSK 1 → Bài 1**. Chọn các tab Từ vựng, Bài khóa, Ngữ pháp, Bài tập, Quiz 1/2/3, Trang sách gốc. Trang nguồn tải về từ bộ ảnh bên trong ứng dụng.
7. Thử thêm một tài liệu tại **Thư viện của tôi** sau khi chuyển sang lộ trình cá nhân hóa trong Cài đặt. Tính năng AI vẫn yêu cầu `OPENAI_API_KEY` ở máy chủ; không cần API key để học HSK 1 và làm quiz.

**Không chạy `run_windows.bat` ngay bên trong WinRAR.** Phải giải nén tất cả trước khi chạy.

## Kiểm thử

Chạy từ thư mục `my-chinese-tutor`:

```sh
python -m pytest -q
```

Đã chạy kiểm thử tự động backend và xác minh cú pháp JavaScript; kiểm thử browser theo tuyến localhost chưa thực hiện được do môi trường browser của phiên bị chính sách chặn địa chỉ `127.0.0.1` (`ERR_BLOCKED_BY_ADMINISTRATOR`). Điều này **không** phải lỗi ứng dụng; cần tự mở trên Chrome/Edge Windows để kiểm tra trực quan phần giao diện, tiếng nói và độ rộng mobile.
