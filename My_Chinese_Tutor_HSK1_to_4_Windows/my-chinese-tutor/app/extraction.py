"""Grounded extraction; page numbers always reflect original pages/slides, starting at 1."""
import io
import os
import shutil
from pathlib import Path
import fitz
import pytesseract
from docx import Document
from fastapi import HTTPException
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


def _image_to_png_bytes(img) -> bytes:
    rgb = ImageOps.exif_transpose(img).convert('RGB')
    if rgb.width * rgb.height > 12_000_000:
        rgb.thumbnail((3200, 3200))
    buf = io.BytesIO()
    rgb.save(buf, format='PNG')
    return buf.getvalue()


def _ocr_pdf_page(page, existing_text: str) -> tuple[str, str]:
    pix = page.get_pixmap(matrix=fitz.Matrix(1.8, 1.8), alpha=False)
    if existing_text:
        try:
            ocr_text = _ocr(Image.open(io.BytesIO(pix.tobytes('png'))))
            if ocr_text:
                return ocr_text, 'ocr'
        except ValueError:
            pass
        return existing_text, 'text'
    return _ocr(Image.open(io.BytesIO(pix.tobytes('png')))), 'ocr'


def extract(path, ext, use_multimodal: bool = False):
    path = Path(path)
    result = []

    multimodal = False
    if use_multimodal:
        from . import ai
        multimodal = ai.gemini_multimodal_enabled()

    if ext == '.pdf':
        with fitz.open(path) as pdf:
            if pdf.is_encrypted:
                raise ValueError('Tệp PDF có mật khẩu; hãy mở khóa trước khi tải lên.')
            if len(pdf) > MAX_PAGES:
                raise ValueError(f'Tối đa {MAX_PAGES} trang cho mỗi tài liệu.')

            raw_texts = [page.get_text('text').strip() for page in pdf]
            scanned_indices = [i for i, t in enumerate(raw_texts) if len(t) < 35]
            vision_texts: dict[int, str] = {}
            vision_error: str | None = None

            if multimodal and scanned_indices:
                from . import ai
                try:
                    max_vision = max(0, int(os.getenv('GEMINI_MAX_VISION_PAGES', '12')))
                except ValueError:
                    max_vision = 12
                target_indices = scanned_indices[:max_vision]
                chunk_size = 4
                for start in range(0, len(target_indices), chunk_size):
                    chunk_idxs = target_indices[start:start + chunk_size]
                    chunk_pdf = fitz.open()
                    try:
                        for p_idx in chunk_idxs:
                            chunk_pdf.insert_pdf(pdf, from_page=p_idx, to_page=p_idx)
                        pdf_bytes = chunk_pdf.tobytes()
                    finally:
                        chunk_pdf.close()

                    try:
                        page_numbers = [p_idx + 1 for p_idx in chunk_idxs]
                        extracted_map = ai.extract_pdf_chunk_with_gemini(pdf_bytes, page_numbers)
                        for p_idx in chunk_idxs:
                            txt = extracted_map.get(p_idx + 1, '').strip()
                            if txt:
                                vision_texts[p_idx] = txt
                    except HTTPException as exc:
                        vision_error = str(exc.detail)
                        if exc.status_code in (403, 429, 503):
                            # Stop sending further chunks immediately when project Free Tier/quota is blocked.
                            break
                    except Exception as exc:
                        vision_error = ai._sanitize_error(exc)[:160]

            for i, page in enumerate(pdf):
                text = raw_texts[i]
                method = 'text'
                if i in vision_texts:
                    text = vision_texts[i]
                    method = 'gemini_vision'
                elif len(text) < 35:
                    try:
                        text, method = _ocr_pdf_page(page, text)
                    except ValueError as exc:
                        if vision_error:
                            raise ValueError(f'{exc} (Gemini Vision cũng chưa khả dụng: {vision_error})') from exc
                        raise
                result.append({'page': i + 1, 'text': text, 'method': method})
    elif ext == '.docx':
        doc = Document(path)
        chunks = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                chunks.append(paragraph.text)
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
        result = [{'page': i + 1, 'text': alltext[i:i + 4500], 'method': 'text+ocr' if has_ocr else 'text'} for i in range(0, len(alltext), 4500)]
    elif ext == '.pptx':
        pres = Presentation(path)
        if len(pres.slides) > MAX_PAGES:
            raise ValueError(f'Tối đa {MAX_PAGES} slide.')
        for i, slide in enumerate(pres.slides):
            pieces = []
            for shape in slide.shapes:
                if shape.has_text_frame:
                    pieces.append(shape.text)
                if shape.has_table:
                    for row in shape.table.rows:
                        pieces.append(' | '.join(c.text for c in row.cells))
                if shape.shape_type == 13:
                    try:
                        pieces.append(_ocr(Image.open(io.BytesIO(shape.image.blob))))
                    except Exception:
                        pass
            result.append({'page': i + 1, 'text': '\n'.join(pieces), 'method': 'text+ocr'})
    elif ext == '.txt':
        data = path.read_bytes()
        try:
            alltext = data.decode('utf-8-sig')
        except UnicodeDecodeError:
            raise ValueError('TXT phải được lưu bằng UTF-8.')
        result = [{'page': i + 1, 'text': alltext[i:i + 4500], 'method': 'text'} for i in range(0, len(alltext), 4500)]
    elif ext in ('.png', '.jpg', '.jpeg'):
        with Image.open(path) as im:
            vision_error = None
            if multimodal:
                from . import ai
                try:
                    png_bytes = _image_to_png_bytes(im)
                    text = ai.extract_image_with_gemini(png_bytes, 'image/png')
                    result = [{'page': 1, 'text': text, 'method': 'gemini_vision'}]
                except HTTPException as exc:
                    vision_error = str(exc.detail)
                except Exception as exc:
                    vision_error = ai._sanitize_error(exc)[:160]
            if not result:
                try:
                    result = [{'page': 1, 'text': _ocr(im), 'method': 'ocr'}]
                except ValueError as exc:
                    if vision_error:
                        raise ValueError(f'{exc} (Gemini Vision cũng chưa khả dụng: {vision_error})') from exc
                    raise
    else:
        raise ValueError('Định dạng tệp không được hỗ trợ.')
    if not result or not any(p['text'].strip() for p in result):
        raise ValueError('Không trích xuất được nội dung. Hãy kiểm tra độ rõ của tài liệu.')
    return result
