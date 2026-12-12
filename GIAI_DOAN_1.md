# My Chinese Tutor · Giai đoạn 1

## Chạy trên Windows

Giải nén toàn bộ ZIP, mở thư mục my-chinese-tutor và chạy run_windows.bat với Python 3.10 trở lên. Lần đầu cần Internet để cài thư viện. Khi thấy Uvicorn running, mở http://127.0.0.1:8000 và giữ cửa sổ lệnh mở. Trên macOS/Linux chạy bash run_mac_linux.sh. Tính năng AI trực tuyến của Final v2 dùng cấu hình .env như trước.

Sau khi đăng ký và chọn lộ trình, mở **Khóa học tiếng Trung** ngay dưới **Tổng quan**. Mỗi cấp có danh sách riêng, từ /#hsk/1 đến /#hsk/4. Bản Giai đoạn 1 khởi đầu với bốn danh sách trống. Trang bài sau khi nhập có địa chỉ /#hsk/CẤP/SỐ_BÀI.

## Dùng lại dữ liệu Final v2

Dừng máy chủ cũ trước khi sao chép. Nếu muốn dùng tài khoản, tài liệu và lộ trình đang học, sao lưu cả thư mục data và .env của bản cũ. Chạy bản nâng cấp trên bản sao dữ liệu đó. Nếu .env có DATA_DIR tùy chỉnh, kiểm tra đường dẫn tới bản sao trước khi chạy. Ứng dụng bổ sung ba bảng hsk_lessons, hsk_images, hsk_results khi khởi động. Điểm HSK hiển thị trong khóa học và được lưu riêng cho từng tài khoản. Một bài được đánh dấu hoàn thành khi người học đã đạt điểm tối đa ở cả ba quiz. Làm lại để ôn tập vẫn giữ các quiz đã đạt.

## Chuẩn bị dữ liệu thật cho Giai đoạn 2

1. Từ ZIP giáo trình, phân loại theo cấp và tập sách. Đọc mục lục để xác định số bài, trang đầu và trang cuối. Với sách chia tập, dùng số bài xuyên suốt trong cùng một cấp.
2. Trích văn bản hoặc OCR từng trang scan. Đối chiếu trực tiếp chữ Hán, dấu thanh, thứ tự hội thoại, câu hỏi và hình với PDF. Giữ đầy đủ nội dung theo thứ tự. Bài chưa đủ nội dung đã rà soát được giữ ngoài gói nhập.
3. Lập manifest.json mã hóa UTF-8 theo schema của ứng dụng. Đóng gói manifest.json ở gốc ZIP cùng các ảnh tham chiếu. Lệnh import tiếp nhận gói đã biên tập. ZIP chỉ chứa PDF là nguồn cho bước trích xuất và rà soát.
4. Từ thư mục my-chinese-tutor, dùng Python của ứng dụng để kiểm tra trước, sau đó nhập. Trên Windows dùng các lệnh sau. Trên macOS/Linux thay .venv\Scripts\python bằng .venv/bin/python.

```bat
.venv\Scripts\python -m app.hsk_import --schema
.venv\Scripts\python -m app.hsk_import "duong-dan\hsk-da-ra-soat.zip" --check
.venv\Scripts\python -m app.hsk_import "duong-dan\hsk-da-ra-soat.zip"
```

Tệp manifest chứa version (số 1) và lessons (danh sách bài). Các trường của từng bài:

| Trường | Nội dung |
|---|---|
| level, number, title | Cấp 1–4, số bài nguyên dương, tên đúng theo sách |
| source | Tên PDF, tập sách và khoảng trang cụ thể |
| vocabulary | Danh sách mục từ theo thứ tự, gồm chữ Hán, pinyin và nghĩa nếu có |
| speaking | Danh sách đối tượng file và prompt. file là tên ảnh PNG/JPEG trong ZIP, prompt là yêu cầu luyện nói. Bỏ trống danh sách khi bài không có tranh |
| reading, grammar, exercises | Mỗi trường là danh sách đoạn văn bản theo thứ tự. Có thể giữ xuống dòng trong đoạn |
| quizzes | Đúng ba quiz. Mỗi quiz là một danh sách có ít nhất một câu |
| prompt, options, correct, explanation | Mỗi câu có đề, danh sách lựa chọn, chỉ số đáp án đúng (đếm từ 0) và lời giải |

Mỗi cặp cấp và số bài xác định một bài duy nhất. Lệnh --check kiểm tra cả nội dung, đáp án, ảnh và xung đột với dữ liệu đang có, sau đó hoàn tác. Nhập lại gói giống hệt sẽ bỏ qua bài đã có. Khi một bài bị lỗi hoặc khác bản đã nhập, toàn bộ lần nhập bị hoàn tác. Sau khi nhập thành công, mở lại danh sách cấp độ để kiểm tra số bài, tranh và nội dung. Tài khoản chưa làm quiz sẽ có tiến độ ban đầu bằng 0.
