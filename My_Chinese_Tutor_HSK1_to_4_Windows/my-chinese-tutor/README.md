# My Chinese Tutor — ứng dụng gia sư tiếng Trung có AI

**Trạng thái:** Final v3 · HSK 1 Studio nâng cấp cho 15 bài (prototype tương tác có backend chạy thật) (Python FastAPI + SQLite + HTML/CSS/JavaScript). Luồng đăng nhập, dữ liệu học thử, tải/đọc tài liệu, làm bài, lưu điểm và ôn tập hoạt động mà **không cần API key**. Các chức năng sử dụng LLM chỉ có hiệu lực khi bạn cung cấp API key trên **máy chủ**.

## 1) Chạy nhanh trên Windows

Cần có: **Python 3.10+**, kết nối mạng để cài gói Python lần đầu; nên cài thêm **Tesseract OCR** để đọc ảnh/scan.

1. Giải nén ZIP này.
2. Nhấp đúp **`run_windows.bat`**; script sẽ tạo môi trường Python, cài thư viện và mở máy chủ. Hoặc chạy lệnh thủ công dưới đây.
3. Truy cập **http://127.0.0.1:8000** bằng trình duyệt.
4. Đăng ký tài khoản → chọn **Tôi bắt đầu từ con số 0** (hoặc làm kiểm tra đầu vào) → bài học thử sẽ được thêm tự động.
5. Chọn **Bài 1 – Ngữ âm và cấu trúc âm tiết** → học theo 7 bước (nhấn phần 03 để nghe âm và xem sơ đồ m + a + thanh 1) → luyện tập → ôn flashcards → xem tiến độ.

**Lệnh thủ công (PowerShell):**

```powershell
cd my-chinese-tutor
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Nếu PowerShell chặn việc kích hoạt môi trường ảo, dùng trực tiếp ` .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 `.

**macOS / Linux:**

```bash
cd my-chinese-tutor
bash run_mac_linux.sh
```

## 2) Cơ chế hai lộ trình theo nhận xét cố vấn (v2)

**Lộ trình A — Foundation Path:** Sau khi đăng ký, người học mới có thể chọn theo gợi ý **4 bài ngữ âm tự soạn** làm nền tảng tùy chọn (tách thành 7 phần + thí nghiệm phát âm Web Speech API zh-CN + sơ đồ âm tiết). **Tính năng tự tải giáo trình cá nhân trong "Thư viện của tôi" được mở ngay sau khi đăng nhập**, không bắt buộc phải hoàn thành 4 bài này trước.

**Lộ trình B — Personalized Path:** Người học có kinh nghiệm làm 3 câu xác định trình độ do máy chủ chấm; đạt 2/3 được mở tải tài liệu cá nhân. Bản v2 có thêm 2 bài mẫu chuyên ngành do nhóm tự biên soạn (thương mại: 询盘与报价; kỹ thuật: 设备与维护), có thể học và làm bài **khi chưa có API key**. Người học cũng có thể tự mở đường học này trong Cài đặt sau một hộp thoại xác nhận. **Đánh giá đầu vào này chỉ là bộ lọc UX sơ bộ, không phải phép đo năng lực HSK chuẩn hóa.**

**Tiến độ:** Bài học được đánh dấu hoàn thành khi người dùng đã trả lời **từng câu hỏi khác nhau** trong bài, với kết quả ít nhất 70% dựa trên lần làm mới nhất của mỗi câu. Làm lại duy nhất một câu nhiều lần **không** thể được tính là hoàn thành bài. Bỏ qua bài được ghi riêng, không coi là đã nắm vững.

**Giới hạn trung thực:** “Lộ trình cố định” hiện mới có bốn bài về ngữ âm, **chưa phải khóa HSK 1 hoàn chỉnh** và chưa có hệ thống nhận xét giọng nói của người học. Phần thương mại/kỹ thuật hiện có mỗi hướng một bài mẫu tự soạn, ngoài ra có cơ chế nạp tài liệu và AI sinh bài khi có API key; **chưa có khóa học chuyên ngành đầy đủ**. Nội dung ngữ âm mẫu cần được giảng viên thẩm định trước khi quảng bá rộng rãi.

## 3) Bật AI thực tế (Gemini Free Tier & OpenAI dự phòng)

Mở file `.env` (nếu chưa có, sao chép từ `.env.example`):

### Cấu hình mặc định với Gemini API (Google AI Studio Free Tier)

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-3.5-flash
GEMINI_FALLBACK_MODEL=gemini-3.5-flash-lite
GEMINI_MULTIMODAL_OCR=true
GEMINI_MAX_VISION_PAGES=12
GEMINI_ALLOW_PAID_MODELS=false

SESSION_SECRET=generate-a-long-random-secret
DATA_DIR=./data
OCR_LANG=chi_sim+eng+vie
```

* Khi `AI_PROVIDER=gemini`, hệ thống sử dụng SDK `google-genai` và `GEMINI_API_KEY`, **không yêu cầu `OPENAI_API_KEY`**.
* **Kiểm soát chi phí Free Tier:** Hệ thống chỉ cho phép các mô hình Flash / Flash-Lite đủ điều kiện Free Tier khi `GEMINI_ALLOW_PAID_MODELS=false`, không tự bật thanh toán, không retry liên tục, và **không tự động chuyển sang mô hình trả phí hay sang OpenAI** khi Gemini hết hạn mức (`429`) hoặc bị từ chối quyền (`403`).

### Hướng dẫn kiểm tra Gemini Free Tier

1. Tạo `GEMINI_API_KEY` tại **Google AI Studio** (`https://aistudio.google.com`) trên một project có bật Free Tier và dán vào `.env`.
2. Tạo `SESSION_SECRET` bằng `python -c "import secrets;print(secrets.token_urlsafe(48))"` và **giữ cố định** qua các lần khởi động.
3. **Khởi động lại máy chủ** để `.env` mới có hiệu lực. Lưu ý: có API key trong `.env` chỉ cho biết hệ thống **đã cấu hình key (`configured_unverified`)**, chưa chứng minh lời gọi AI đã thành công.
4. Đăng nhập vào web → mở mục **Cài đặt** → nhìn 2 dòng trạng thái tách biệt (**Cấu hình API key** và **Kiểm tra kết nối thực tế**) → bấm nút **✦ Kiểm tra kết nối AI** (`POST /api/ai/test`) để gửi một yêu cầu kiểm tra tối thiểu.
5. Nếu thành công, trạng thái chuyển sang **Kết nối thành công**; ngược lại hệ thống hiển thị rõ mã trạng thái (`Hết hạn mức Free Tier` hoặc `Project chưa có Free Tier`).

### Giải thích lỗi `403 PERMISSION_DENIED` (Project chưa có Free Tier)

* Nếu khi kiểm tra kết nối hoặc chạy AI gặp thông báo:
  `403 PERMISSION_DENIED: The Gemini API free tier is not available for this project`
  điều đó có nghĩa là **API key vẫn xác thực được với Google (`models.list()` chạy được)**, nhưng **Google Cloud / AI Studio project gắn với key đó chưa được cấp hạn mức Free Tier cho `generateContent`**.
* **Cách xử lý:**
  1. Truy cập Google AI Studio (`https://aistudio.google.com`), tạo một project/API key mới trên tài khoản/khu vực có hỗ trợ Free Tier (hoặc kiểm tra lại quyền Free Tier của project hiện tại).
  2. Thay `GEMINI_API_KEY` mới vào `.env` (không bao giờ chia sẻ key hoặc đưa vào frontend/Git).
  3. Khởi động lại máy chủ và bấm lại **✦ Kiểm tra kết nối AI** trong **Cài đặt**.
* Nếu gặp **`429 RESOURCE_EXHAUSTED` (hết hạn mức Free Tier):** Hệ thống thử tối đa 1 lần sang `GEMINI_FALLBACK_MODEL` nếu hợp lệ Free Tier, sau đó dừng và báo lỗi `429` rõ ràng để tránh tiêu hao hoặc phát sinh chi phí.

### Chuyển sang OpenAI làm provider dự phòng (tùy chọn)

Nếu muốn dùng OpenAI thay vì Gemini, bạn **chủ động** sửa `.env`:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-own-key
OPENAI_MODEL=gpt-4.1-mini
```

### Sử dụng các tính năng AI trong ứng dụng

* Chọn **Thư viện → tải file → mở tài liệu → Tạo lộ trình bằng AI → chọn bài → Soạn bài học từ tài liệu**.
* Sau khi tạo bài học, mục **Gia sư AI** hỗ trợ 7 chế độ hỏi đáp, đối chiếu với trang nguồn và phân biệt phần giải thích bổ sung.
* API key chưa được đặt: máy chủ trả HTTP 503 rõ ràng cho các thao tác cần LLM; hệ thống không đưa ra câu trả lời “AI giả”.

**Lưu ý nguồn & bản phân phối sạch:** Lộ trình có thể phân tích theo các *trích đoạn đại diện* nếu tài liệu rất dài; hệ thống ghi phạm vi phân tích. Khi sinh bài, hệ thống lấy nội dung trang/phần liên quan và xác minh các trích dẫn nguyên văn trong khối nội dung đó. Bản ZIP phân phối sạch không chứa database người dùng hay file `.env` cá nhân: ở lần khởi động đầu tiên, ứng dụng tự tạo mới `./data/tutor.sqlite3` và nạp sẵn đầy đủ **58 bài học HSK 1–4** từ các tệp seed.

## 4) OCR cho ảnh, tài liệu scan

Ứng dụng nhận **PDF, DOCX, PPTX, TXT, JPG/JPEG và PNG** (giới hạn mặc định 15 MB/file). PDF có lớp chữ sẽ dùng PyMuPDF; trang PDF ít chữ, ảnh, ảnh nhúng Word/PowerPoint được xử lý OCR khi có Tesseract. TXT cần UTF-8.

- **Windows:**
  1. Cài bằng `winget install UB-Mannheim.TesseractOCR` hoặc tải trình cài đặt UB-Mannheim Tesseract OCR cho Windows.
  2. Trong trình cài đặt, chọn thêm gói ngôn ngữ **Chinese (Simplified) (`chi_sim`)** và **Vietnamese (`vie`)** (mặc định đã có `eng`).
  3. Thêm thư mục `C:\Program Files\Tesseract-OCR` vào biến môi trường `PATH` **hoặc** điền đường dẫn vào file `.env`:
     ```env
     TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
     ```
     (Ứng dụng cũng tự động dò các đường dẫn cài đặt phổ biến trên Windows nếu chưa cấu hình `PATH`.)
- **Ubuntu/Debian:** `sudo apt install tesseract-ocr tesseract-ocr-chi-sim tesseract-ocr-eng tesseract-ocr-vie`.
- **macOS:** `brew install tesseract tesseract-lang`.
- Có thể thay `OCR_LANG=chi_sim+eng` nếu chưa có dữ liệu OCR tiếng Việt.
- Độ chính xác phụ thuộc độ rõ của ảnh và font chữ. Kiểm tra mục **“Đọc nguồn gốc đã trích xuất”** trước khi yêu cầu AI dạy. Hiện tại **chưa** triển khai sửa nội dung OCR ngay trong trình duyệt.
- Trang PDF/slide giữ số trang hoặc số slide tương ứng. **DOCX/TXT được chia thành các phần ~4500 ký tự và không có số trang in chính xác**.

## 5) Các khu vực của ứng dụng

| Khu vực | Có thể làm gì |
| --- | --- |
| **Tổng quan** | Thống kê tài liệu, bài hoàn thành, từ đã lưu, thẻ đến hạn, gợi ý học tiếp. |
| **Thư viện** | Tải file, OCR/trích xuất, xem trang nguồn, tạo lộ trình qua AI. |
| **Gia sư AI** | Chọn bài, học 7 phần, giải thích thuật ngữ với Pinyin, ví dụ và so sánh; 7 chế độ chat khi bật AI. |
| **Từ vựng** | Tra từ, lọc, lưu, đánh dấu khó, xem ví dụ và nguồn. |
| **Ngữ pháp** | Xem mẫu cấu trúc và lỗi sai được trích từ bài AI; bộ học thử ngữ âm không tự gán ngữ pháp giả. |
| **Luyện tập & Kiểm tra** | Chấm trắc nghiệm/đúng-sai, phản hồi từng câu, chấm câu tự luận bằng AI hoặc so khớp văn bản khi offline. |
| **Thẻ ghi nhớ** | Lật thẻ, đánh giá Quên / Khó / Nhớ được / Dễ, lên lịch theo thuật toán lấy cảm hứng từ SM-2. |
| **Tiến độ học tập** | Thống kê kết quả từ SQLite, biểu đồ hoạt động, chủ đề sai nhiều, gợi ý củng cố. |
| **Cài đặt** | Trình độ HSK, tiếng Anh, mục tiêu, số phút học, nhịp học, chế độ dành cho người mới. |

## 6) Kiến trúc

```text
my-chinese-tutor/
├── app/
│   ├── main.py          # FastAPI routes: auth, docs, AI, quiz, SRS, progress
│   ├── auth.py          # Argon2 password hashes, signed cookie sessions + CSRF
│   ├── db.py            # SQLite schema, account ownership
│   ├── extraction.py    # PDF/DOCX/PPTX/TXT/Image + Gemini Vision multimodal & Tesseract OCR fallback
│   ├── ai.py            # Gemini (google-genai) & OpenAI optional fallback, Free Tier guard, prompts
│   └── demo.py          # Bộ bài học minh họa *tự soạn*, không từ giáo trình
├── static/
│   ├── index.html       # SPA entry point
│   ├── app.js           # 9 mục điều hướng và tương tác
│   └── styles.css       # responsive EdTech UI
├── tests/test_core.py   # Integration tests với SQLite tạm
├── requirements.txt
├── .env.example
├── run_windows.bat
└── run_mac_linux.sh
```

- Mật khẩu được băm Argon2, session cookie ký số `HttpOnly`/`SameSite=Lax`, các yêu cầu ghi dữ liệu dùng CSRF token; mọi tài liệu và trạng thái được kiểm tra quyền theo `user_id`.
- SQLite mặc định tại `./data/tutor.sqlite3`, tài liệu tải lên ở `./data/uploads/`. Dữ liệu **lưu trên máy cài app**, không đồng bộ cloud.
- Từ/cấu trúc học được tạo từ nội dung bài AI, gắn tài liệu và bài học. Quiz answers **không** xuất trong API câu hỏi trước khi nộp bài.
- AI request chỉ dùng API key môi trường máy chủ, không bao giờ gửi API key cho frontend.
- Câu trả lời tự luận được AI chấm theo ý khi có key; khi thiếu key chỉ so khớp chuỗi và ghi rõ hạn chế (không phải chấm hiểu nghĩa).

## 7) Kiểm thử

Chạy:

```bash
python -m pip install pytest httpx
python -m pytest -q tests/test_core.py
```

Trong bản v2, **8 bài kiểm thử backend** bao gồm: tài khoản, quyền truy cập riêng tư giữa 2 tài khoản, CSRF, bộ học thử, giấu đáp án trước khi nộp, chấm bài/tiến độ, thẻ nhớ, trích xuất PDF/Word/PowerPoint/TXT/ảnh, và phản hồi rõ khi chưa có API key. Giao diện đã được thử theo luồng đăng ký → thư viện → gia sư → quiz → flashcard bằng trình duyệt headless với các HTTP request thực được chuyển tới FastAPI.

## 8) Hạn chế hiện tại và việc cần làm trước khi triển khai công khai

Đây là bản **MVP local**, chưa phải dịch vụ multi-tenant production. Trước khi sử dụng cho nhiều người hoặc tài liệu riêng tư, nên thêm: PostgreSQL, cloud object storage, kiểm quét tệp độc hại và giới hạn OCR theo hàng đợi, rate limiting và giới hạn chi phí API, xử lý nền, giám sát, sao lưu, bảo mật HTTPS, chính sách lưu/xóa dữ liệu, xác minh email/đặt lại mật khẩu, kiểm thử đầy đủ LLM với key thật, và đánh giá độ chính xác trên tập giáo trình thật.

Tính năng chưa có trong MVP: SSO/OAuth, upload DOC định dạng cũ, annotation trực tiếp trên hình trang scan, chỉnh sửa OCR, xuất Word/PDF, voice speaking assessment, tương tác ghép đôi kéo-thả, tạo đề thi dài theo ma trận bằng giao diện riêng. Các loại câu hỏi tự luận như dịch, sắp xếp, sửa lỗi, viết và vận dụng hiện dùng **ô trả lời văn bản**, và cần AI để chấm theo ngữ nghĩa tốt.

**Quyền riêng tư:** Khi bật AI, nội dung trích từ sách và câu hỏi gửi đến nhà cung cấp API để xử lý. Chỉ tải lên tài liệu mà bạn có quyền sử dụng và cân nhắc việc gửi dữ liệu nhạy cảm qua API.


## 9) Demo cuối kỳ cho người đánh giá

1. Chạy `run_windows.bat`; mở `http://127.0.0.1:8000`.
2. Tạo tài khoản mới; chọn **Tôi bắt đầu từ con số 0**. Dashboard hiện 4 cột mốc bắt buộc.
3. Nhấp mốc **Ngữ âm và cấu trúc âm tiết**, chọn **Phần 03**; bấm ▶ với **妈 mā / 麻 má / 马 mǎ / 骂 mà** (báo rõ phụ thuộc giọng máy).
4. Chuyển sang **Phần 05** để xem nội dung cần hiểu/cần thuộc, rồi **Phần 06** để bắt đầu kiểm tra.
5. Chọn một đáp án sai; hệ thống giải thích nguyên nhân và hiển thị đáp án **sau khi nộp**.
6. Mở **Tiến độ** và **Flashcards** để thấy trạng thái thật lưu trong SQLite.
7. Sang **Thư viện của tôi**: khu vực **"Tải giáo trình của bạn"** (`+ Thêm tài liệu`) đã mở sẵn ngay sau khi đăng nhập cho mọi định dạng PDF, DOCX, PPTX, TXT, JPG/PNG. Bộ **"Học thử: Ngữ âm tiếng Trung"** và hai bài mẫu chuyên ngành vẫn sẵn sàng như học liệu tùy chọn.
8. Tải PDF/DOCX/PPTX/TXT/ảnh mẫu → xem trích xuất → bấm **Tạo lộ trình bằng AI** (Gemini) → **Soạn bài học từ tài liệu** và hỏi **Gia sư AI**. Nếu chưa có API key, nút phân tích AI bị tắt và báo nguyên nhân minh bạch.

**Thông tin kỹ thuật/khẳng định cần giữ trong buổi bảo vệ:** Những gì đã kiểm thử là hành vi API và các bộ kiểm thử tự động. Bản phát triển trong môi trường này chưa kiểm thử thực tế các giọng TTS hoặc lời gọi AI có tính phí. Đây là một bản prototype tương tác chạy máy cá nhân, không phải website công khai có hạ tầng production.

## Phân hệ HSK 1 đã tích hợp và nâng cấp trình bày cho 15 bài

Bản HSK 1 tích hợp trực tiếp vào sidebar và Dashboard hiện tại. 15 bài lấy từ mục lục *新HSK教程 1*, xem nguyên bản 121 trang nguồn theo từng bài, từ vựng chọn lọc, quiz 3 dạng và lưu tiến độ trong tài khoản. 9 mục hiện tại vẫn giữ nguyên. Chi tiết về phạm vi, mức độ hoàn thiện, các file sửa, nguồn và hướng dẫn chạy: xem `HSK1_INTEGRATION_REPORT.md`.


**HSK 1 Studio bản mới:** 96 flashcard chọn lọc có cụm từ/ví dụ; 42 card giải thích ngữ pháp; 42 bài luyện có đáp án gợi ý; 12 hoạt động theo tranh ở bài phù hợp; 45 quiz có lưu điểm. Bài 1 đã gõ toàn bộ 3 hội thoại; các bài 2–15 vẫn giữ toàn văn trong ảnh scan, chưa gõ từng hội thoại và bài tập gốc có Pinyin. Chi tiết và kết quả kiểm thử: `HSK1_STUDIO_15_BAI_UPDATE.md`.
