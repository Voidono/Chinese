"""Grounded extraction; page numbers always reflect original pages/slides, starting at 1."""
import io
import os
import shutil
from pathlib import Path
import fitz
import pytesseract
from docx import Document
from pptx import Presentation
from PIL import Image, ImageOps, UnidentifiedImageError

ALLOWED = {'.pdf', '.docx', '.pptx', '.txt', '.jpg', '.jpeg', '.png'}
MAX_PAGES = 220
OCR_LANG = os.getenv('OCR_LANG', 'chi_sim+eng+vie')


def _configure_tesseract():
    """Auto-detect Tesseract binary on Windows/POSIX or honor TESSERACT_CMD."""
    explicit = os.getenv('TESSERACT_CMD', '').strip()
    if explicit and Path(explicit).is_file():
        pytesseract.pytesseract.tesseract_cmd = explicit
        return explicit
    found = shutil.which('tesseract')
    if found:
        pytesseract.pytesseract.tesseract_cmd = found
        return found
    for candidate in (
        Path(r'C:\Program Files\Tesseract-OCR\tesseract.exe'),
        Path(r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe'),
        Path(os.getenv('LOCALAPPDATA', '')) / 'Programs' / 'Tesseract-OCR' / 'tesseract.exe',
        Path(os.getenv('LOCALAPPDATA', '')) / 'Tesseract-OCR' / 'tesseract.exe',
    ):
        if str(candidate) and candidate.is_file():
            pytesseract.pytesseract.tesseract_cmd = str(candidate)
            return str(candidate)
    return None


_configure_tesseract()


def _ocr(img):
    _configure_tesseract()
    try:
        rgb = ImageOps.exif_transpose(img).convert('RGB')
        if rgb.width * rgb.height > 12_000_000:
            rgb.thumbnail((3200, 3200))
        return pytesseract.image_to_string(rgb, lang=OCR_LANG, config='--psm 3').strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise ValueError(
            'OCR chưa sẵn sàng: máy chưa cài đặt Tesseract OCR hoặc chưa cấu hình PATH / TESSERACT_CMD trong .env.'
        ) from exc
    except pytesseract.TesseractError as exc:
        raise ValueError(f'OCR chưa sẵn sàng: {str(exc)[:140]}') from exc

def extract(path, ext):
    path = Path(path)
    result = []
    if ext == '.pdf':
        with fitz.open(path) as pdf:
            if pdf.is_encrypted:
                raise ValueError('Tệp PDF có mật khẩu; hãy mở khóa trước khi tải lên.')
            if len(pdf) > MAX_PAGES:
                raise ValueError(f'Tối đa {MAX_PAGES} trang cho mỗi tài liệu.')
            for i, page in enumerate(pdf):
                text = page.get_text('text').strip()
                method = 'text'
                if len(text) < 35:
                    pix = page.get_pixmap(matrix=fitz.Matrix(1.8,1.8), alpha=False)
                    if text:
                        # Text-layer PDF with short cover/line: keep extracted text if OCR is unavailable.
                        try:
                            ocr_text = _ocr(Image.open(io.BytesIO(pix.tobytes('png'))))
                            if ocr_text:
                                text = ocr_text
                                method = 'ocr'
                        except ValueError:
                            pass
                    else:
                        text = _ocr(Image.open(io.BytesIO(pix.tobytes('png'))))
                        method = 'ocr'
                result.append({'page':i+1,'text':text,'method':method})
    elif ext == '.docx':
        doc = Document(path)
        chunks = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip(): chunks.append(paragraph.text)
        for table in doc.tables:
            for row in table.rows:
                chunks.append(' | '.join(cell.text for cell in row.cells))
        # OCR images embedded in Word, including image-only scanned documents.
        has_ocr = False
        image_count = 0
        for rel in doc.part.rels.values():
            try:
                target = rel.target_part
                if not str(target.content_type).startswith('image/'):
                    continue
                image_count += 1
                if image_count > 45:
                    break
                scanned = _ocr(Image.open(io.BytesIO(target.blob)))
                if scanned:
                    chunks.append(f'[Ảnh quét {image_count}]\n{scanned}')
                    has_ocr = True
            except (ValueError, UnidentifiedImageError, OSError, AttributeError):
                continue
        alltext = '\n'.join(chunks)
        # Word pagination is not reliably accessible without rendering; label as content parts.
        result = [{'page':i+1,'text':alltext[i:i+4500],'method':'text+ocr' if has_ocr else 'text'} for i in range(0,len(alltext),4500)]
    elif ext == '.pptx':
        pres = Presentation(path)
        if len(pres.slides) > MAX_PAGES:
            raise ValueError(f'Tối đa {MAX_PAGES} slide.')
        for i, slide in enumerate(pres.slides):
            pieces = []
            for shape in slide.shapes:
                if shape.has_text_frame: pieces.append(shape.text)
                if shape.has_table:
                    for row in shape.table.rows: pieces.append(' | '.join(c.text for c in row.cells))
                if shape.shape_type == 13:
                    try: pieces.append(_ocr(Image.open(io.BytesIO(shape.image.blob))))
                    except Exception: pass
            result.append({'page':i+1,'text':'\n'.join(pieces),'method':'text+ocr'})
    elif ext == '.txt':
        data = path.read_bytes()
        try: alltext = data.decode('utf-8-sig')
        except UnicodeDecodeError: raise ValueError('TXT phải được lưu bằng UTF-8.')
        result = [{'page':i+1,'text':alltext[i:i+4500],'method':'text'} for i in range(0,len(alltext),4500)]
    elif ext in ('.png', '.jpg', '.jpeg'):
        with Image.open(path) as im:
            result = [{'page':1,'text':_ocr(im),'method':'ocr'}]
    else:
        raise ValueError('Định dạng tệp không được hỗ trợ.')
    if not result or not any(p['text'].strip() for p in result):
        raise ValueError('Không trích xuất được nội dung. Hãy kiểm tra độ rõ của tài liệu.')
    return result
