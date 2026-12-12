# MY CHINESE TUTOR — FINAL DEMO CHECKLIST

## Giá trị khác biệt cần nhấn mạnh
- Không chỉ HSK flashcards: **lộ trình dẫn dắt cho người mới + học từ giáo trình tiếng Trung thương mại/kỹ thuật**.
- AI không tự nhận là sách gốc: tách trang nguồn và giải thích bổ sung; không dùng API giả.
- Trải nghiệm sư phạm hoàn chỉnh của **Bài 1**: mục tiêu → kiến thức nền → khái niệm → ví dụ → ghi nhớ → tự kiểm tra → luyện tập.

## Đã có trong bản mã nguồn
- [x] FastAPI server, SQLite, tài khoản, đăng nhập, cookie và CSRF.
- [x] Onboarding, 3 câu kiểm tra nền tảng, phân luồng có thể thay đổi bằng xác nhận.
- [x] 4 bài ngữ âm + 2 bài thử chuyên ngành (thương mại/kỹ thuật) tự soạn; Bài 1 chia 7 bước, sơ đồ Pinyin và nút đọc âm (phụ thuộc TTS trình duyệt).
- [x] Bộ câu hỏi ẩn đáp án tới khi nộp, có lời giải; ghi nhận câu khác nhau khi đánh giá đạt.
- [x] Flashcards và ôn theo lịch; tiến độ trên SQLite; tài khoản khác không xem được dữ liệu.
- [x] Upload và trích xuất PDF/DOCX/PPTX/TXT/ảnh; OCR nếu cài Tesseract.
- [x] Tích hợp AI server-side có điều kiện `OPENAI_API_KEY` (chưa gọi API thật trong môi trường demo).
- [x] 8/8 bài test tự động API, phân luồng, quyền truy cập và điều kiện hoàn thành bài.

## Chưa có/đang cần kiểm chứng
- [ ] Deploy https lên domain công khai, multi-user production, backup và giới hạn chi phí.
- [ ] Kết nối, đo tốc độ/độ chính xác AI live với API key thật và giáo trình thực tế.
- [ ] Kiểm nghiệm khả năng phát âm trên nhiều thiết bị và đánh giá giọng nói học viên.
- [ ] Cố vấn khoa Trung thẩm định bài học mẫu và thuật ngữ.
- [ ] Khảo sát người dùng thực, xác thực WTP/nhu cầu học chuyên ngành, phân tích đối thủ có dữ liệu.
- [ ] Mở rộng lộ trình cố định đến chữ Hán, ngữ pháp và giao tiếp/HSK 1 hoàn chỉnh.

## Cách chạy / cách nộp
- Giải nén toàn bộ ZIP, chạy `run_windows.bat` ngoài WinRAR, duy trì cửa sổ terminal.
- Truy cập `http://127.0.0.1:8000`, tạo tài khoản mới để thấy onboarding.
- Chuẩn bị Wi-Fi cho pip lần đầu; nên quay video dự phòng thao tác nếu bảo vệ offline.
- Nộp kèm báo cáo `Bao_cao_Final_My_Chinese_Tutor.docx` hoặc PDF nếu giảng viên cho phép.
- Không đưa API key lên slides, mã nguồn hoặc bản nộp.
