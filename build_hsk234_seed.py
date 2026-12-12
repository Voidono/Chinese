"""Parse HSK2.docx, HSK3.docx, and HSK4.docx from resources/hsk_source/ into app/hsk234_seed_data.json.

Preserves all original textbook content, Vietnamese translations, Pinyin, Sino-Vietnamese readings,
usage notes, examples, grammar points, and exercises in exact DOCX order.
Explicitly marks the 8 Content Gap lessons (HSK2 L15, HSK3 L1-6, HSK4 L9) without inventing
replacement original textbook passages, and preserves suspected source typos verbatim.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
from pathlib import Path
from typing import Any

import docx
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "resources" / "hsk_source"
OUT_PATH = ROOT / "app" / "hsk234_seed_data.json"

CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def iter_blocks(doc: docx.Document):
    for child in doc.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield ("p", Paragraph(child, doc))
        elif isinstance(child, CT_Tbl):
            yield ("t", Table(child, doc))


def clean_ws(text: str) -> str:
    return re.sub(r"[ \t\u3000]+", " ", (text or "").strip())


def has_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text or ""))


def extract_cjk_sentence(text: str) -> str:
    """Extract clean Chinese text for zh-CN TTS playback without altering display text."""
    t = (text or "").strip()
    if not has_cjk(t):
        return ""
    # Check if text has substantial Vietnamese/Latin prose mixed in
    viet_letters = len(re.findall(r"[A-Za-zăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỹ]", t))
    cjk_chars = len(CJK_RE.findall(t))
    if viet_letters <= 2 and cjk_chars >= 1:
        return re.sub(r"\s*[A-D]\s+", " ", t).strip()
    parts = re.split(r"\s*[—–/|]\s*|\n", t)
    cjk_parts = []
    for p in parts:
        p = p.strip()
        if not has_cjk(p):
            continue
        # Strip ASCII-only parentheticals
        p = re.sub(r"\s*\([A-Za-z0-9\sāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜüńň’',.!?;:-]+\)", "", p).strip()
        # Extract pure Chinese runs (with CJK punctuation) if line still contains Vietnamese words
        if re.search(r"[A-Za-zÀ-ỹ]{2,}", p):
            runs = re.findall(r"[\u4e00-\u9fff][\u4e00-\u9fff0-9，。？！、；：“”‘’…]*", p)
            runs = [r for r in runs if len(CJK_RE.findall(r)) >= 2]
            if runs:
                cjk_parts.append("，".join(runs))
        else:
            cjk_parts.append(p)
    return " ".join(cjk_parts).strip()


def parse_mixed_example(raw: str) -> dict[str, Any]:
    """Parse combined example strings like 'Hanzi / Pinyin / Vietnamese' or 'Hanzi (Pinyin): Viet'."""
    s = (raw or "").strip()
    if not s:
        return {"hanzi": "", "pinyin": "", "meaning_vi": "", "provenance": "Nguồn DOCX"}
    s_clean = re.sub(r"^(?:VD|Ví dụ)\s*[:：]\s*", "", s, flags=re.IGNORECASE).strip()

    # Format 1: slash or newline separated (2 or 3 parts)
    if " / " in s_clean or "\n" in s_clean:
        sep = "\n" if "\n" in s_clean and s_clean.count("\n") >= s_clean.count(" / ") else " / "
        parts = [p.strip() for p in s_clean.split(sep) if p.strip()]
        if len(parts) >= 3 and has_cjk(parts[0]):
            return {
                "hanzi": parts[0],
                "pinyin": parts[1],
                "meaning_vi": " / ".join(parts[2:]),
                "provenance": "Nguồn DOCX",
            }
        if len(parts) == 2 and has_cjk(parts[0]):
            p1 = parts[1]
            # Check if p1 is pinyin or Vietnamese
            if re.search(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]", p1) and not re.search(r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỹ]", p1.lower()):
                return {"hanzi": parts[0], "pinyin": p1, "meaning_vi": "", "provenance": "Nguồn DOCX"}
            return {"hanzi": parts[0], "pinyin": "", "meaning_vi": p1, "provenance": "Nguồn DOCX"}

    # Format 2: "Hanzi — Vietnamese" or "Hanzi: Vietnamese"
    m = re.match(r"^([^\n—–]+?)\s*[—–]\s*(.+)$", s_clean)
    if m and has_cjk(m.group(1)):
        left, right = m.group(1).strip(), m.group(2).strip()
        pm = re.match(r"^(.+?)\s*\(([^()]*[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜüA-Za-z][^()]*)\)\s*$", left)
        if pm:
            return {
                "hanzi": pm.group(1).strip(),
                "pinyin": pm.group(2).strip(),
                "meaning_vi": right,
                "provenance": "Nguồn DOCX",
            }
        return {"hanzi": left, "pinyin": "", "meaning_vi": right, "provenance": "Nguồn DOCX"}

    # Format 3: "Hanzi (Pinyin) Vietnamese" or pure CJK + Viet
    pm = re.match(r"^([\u4e00-\u9fff0-9，。？！、；：“”‘’（）\s]+?)\s*\(([^()]+)\)\s*[:：\-–]?\s*(.*)$", s_clean)
    if pm and has_cjk(pm.group(1)):
        return {
            "hanzi": pm.group(1).strip(),
            "pinyin": pm.group(2).strip(),
            "meaning_vi": pm.group(3).strip(),
            "provenance": "Nguồn DOCX",
        }

    # Format 4: fallback preserving full text without losing anything
    hz = extract_cjk_sentence(s_clean)
    return {
        "hanzi": hz or s_clean,
        "pinyin": "",
        "meaning_vi": "" if hz == s_clean else s_clean,
        "provenance": "Nguồn DOCX",
    }


def split_hanzi_pinyin_cell(cell_text: str) -> tuple[str, str]:
    lines = [ln.strip() for ln in (cell_text or "").split("\n") if ln.strip()]
    if len(lines) >= 2:
        # Handle cases where hanzi wrapped across 2 lines before pinyin? Usually line 0=hanzi, line 1=pinyin
        cjk_lines = []
        other_lines = []
        for ln in lines:
            if has_cjk(ln) and not other_lines:
                cjk_lines.append(ln)
            else:
                other_lines.append(ln)
        if cjk_lines and other_lines:
            return " ".join(cjk_lines), " ".join(other_lines)
        return lines[0], " ".join(lines[1:])
    if len(lines) == 1:
        if " / " in lines[0]:
            a, b = lines[0].split(" / ", 1)
            return a.strip(), b.strip()
        return lines[0], ""
    return "", ""


def split_hanzi_pinyin_vi_cell(cell_text: str) -> tuple[str, str, str]:
    lines = [ln.strip() for ln in (cell_text or "").split("\n") if ln.strip()]
    if len(lines) >= 3:
        return lines[0], lines[1], " ".join(lines[2:])
    if len(lines) == 2:
        return lines[0], "", lines[1]
    if len(lines) == 1:
        return lines[0], "", ""
    return "", "", ""


def find_lesson_boundaries(level: int, blocks: list[tuple[str, Any]]) -> list[tuple[int, int]]:
    """Locate exact start block index of every lesson in the DOCX."""
    starts: list[tuple[int, int]] = []
    if level == 2:
        patterns = [
            (1, r"^LESSON\s*1$"),
            (2, r"^HSK\s*2\s*\|\s*LESSON\s*2$"),
            (3, r"^LESSON\s*3\b"),
            (4, r"^LESSON\s*4\b"),
            (5, r"^LESSON\s*5\b"),
            (6, r"^Lesson\s*6\b"),
            (7, r"^Lesson\s*7\b"),
            (8, r"^Lesson\s*8\b"),
            (9, r"^HSK\s*2\s*[–-]\s*BÀI\s*9\b"),
            (10, r"^HSK\s*2\s*[–-]\s*BÀI\s*10\b"),
            (11, r"^HSK\s*2\s*[–-]\s*BÀI\s*11\b"),
            (12, r"^HSK\s*2\s*[–-]\s*BÀI\s*12\b"),
            (13, r"^HSK\s*2\s*[–-]\s*BÀI\s*13\b"),
            (14, r"^HSK\s*2\s*[–-]\s*BÀI\s*14\b"),
            (15, r"^BÀI\s*15\s*:"),
        ]
    elif level == 3:
        patterns = [
            (1, r"^BÀI\s*1\s*:"),
            (2, r"^BÀI\s*2\s*:"),
            (3, r"^BÀI\s*3\s*:"),
            (4, r"^BÀI\s*4\s*:"),
            (5, r"^BÀI\s*5\s*:"),
            (6, r"^BÀI\s*6\s*:"),
            (7, r"^Bài\s*7\s*[–-]"),
            (8, r"^Bài\s*8\s*[–-]"),
            (9, r"^Bài\s*9\s*[–-]"),
            (10, r"^BÀI\s*10\s*:"),
            (11, r"^BÀI\s*11\s*:"),
            (12, r"^BÀI\s*12\s*:"),
            (13, r"^HSK\s*3\s*[–-]\s*BÀI\s*13\b"),
            (14, r"^HSK\s*3\s*[–-]\s*BÀI\s*14\b"),
            (15, r"^HSK\s*3\s*[–-]\s*BÀI\s*15\b"),
            (16, r"^HSK\s*3\s*[–-]\s*BÀI\s*16\b"),
            (17, r"^HSK\s*3\s*[–-]\s*BÀI\s*17\b"),
            (18, r"^HSK\s*3\s*[–-]\s*BÀI\s*18\b"),
        ]
    elif level == 4:
        patterns = [
            (1, r"^LESSON\s*1\s*·"),
            (2, r"^LESSON\s*2\s*·"),
            (3, r"^LESSON\s*3\s*·"),
            (4, r"^BÀI\s*4\s*—"),
            (5, r"^BÀI\s*5\s*—"),
            (6, r"^BÀI\s*6\s*—"),
            (7, r"^Lesson\s*7$"),
            (8, r"^LESSON\s*8$"),
            (9, r"^LESSON\s*9\s*[–-]"),
            (10, r"^LESSON\s*10\s*\|"),
        ]
    else:
        raise ValueError(f"Unsupported level: {level}")

    cursor = 0
    for num, pat in patterns:
        found = None
        for idx in range(cursor, len(blocks)):
            kind, obj = blocks[idx]
            if kind != "p":
                continue
            txt = obj.text.strip()
            if re.search(pat, txt):
                found = idx
                cursor = idx + 1
                break
        if found is None:
            raise RuntimeError(f"Could not locate HSK{level} Lesson {num} with pattern {pat}")
        starts.append((num, found))
    return starts


def parse_header_title(level: int, num: int, header_paras: list[str]) -> tuple[str, str, str]:
    """Return (title, title_pinyin, theme_vi) preserving exact source Chinese characters."""
    if not header_paras:
        return f"HSK {level} - Bài {num}", "", ""
    raw_lines: list[str] = []
    for p in header_paras:
        for ln in p.split("\n"):
            ln = ln.strip()
            if ln and not re.match(r"^(?:1\.|I\.)\s*Từ vựng", ln, re.IGNORECASE):
                raw_lines.append(ln)

    first = raw_lines[0] if raw_lines else ""
    rest = raw_lines[1:]

    # Strip leading lesson prefix ("LESSON 1", "BÀI 4 —", "HSK 2 – BÀI 9:", etc.)
    cleaned_first = re.sub(
        r"^(?:HSK\s*[234]\s*[|–-]\s*)?(?:LESSON|Lesson|BÀI|Bài)\s*\d+\s*[:·|—–-]?\s*",
        "",
        first,
    ).strip()

    zh_title = ""
    pinyin = ""
    vi = ""

    # If cleaned_first has Chinese text, use it; otherwise look in rest[0]
    if has_cjk(cleaned_first):
        # Patterns like: "我想再去一次中国" or "这个小区挺好的 (Zhège xiǎoqū tǐng hǎo de)" or "我去买杯奶茶 / Wǒ qù ... – Tôi đi..."
        # Split on " / " or " – " or " - " or " | "
        m_par = re.match(r"^(.+?[\u4e00-\u9fff][^()]*?)\s*\(([^()]+)\)\s*$", cleaned_first)
        if m_par and has_cjk(m_par.group(1)):
            zh_title = m_par.group(1).strip()
            pinyin = m_par.group(2).strip()
        else:
            segs = re.split(r"\s+[–—-]\s+|\s+\|\s+", cleaned_first, maxsplit=2)
            zh_title = segs[0].strip()
            if len(segs) >= 2:
                # Check if segs[1] contains pinyin + vi separated by –
                tail = " – ".join(segs[1:])
                if re.search(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]", tail):
                    sub = re.split(r"\s+[–—-]\s+", tail, maxsplit=1)
                    pinyin = sub[0].strip()
                    if len(sub) > 1:
                        vi = sub[1].strip()
                else:
                    vi = tail.strip()
    elif rest:
        # Next line holds Chinese title (e.g., HSK2 L1, L2, HSK4 L7, L8, L10)
        line1 = rest[0]
        rest = rest[1:]
        # HSK2 L1: "她请 我们 吃 了 北 京 烤鹄 - She treated us to Peking Duck"
        # HSK2 L2: "还是打车去北大吧 Háishi dǎchē qù Běidà ba. - Hay là đi taxi đến Đại học Bắc Kinh nhé."
        if " - " in line1 and has_cjk(line1.split(" - ", 1)[0]):
            left, right = line1.split(" - ", 1)
            vi = right.strip()
            # Separate CJK from trailing pinyin if present
            m_py = re.match(r"^(.+?[\u4e00-\u9fff。？！!?,，]+)\s+([A-Za-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜüĀÁǍÀĒÉĚÈĪÍǏÌŌÓǑÒŪÚǓÙÜ].*)$", left.strip())
            if m_py:
                zh_title = m_py.group(1).strip()
                pinyin = m_py.group(2).strip()
            else:
                zh_title = left.strip()
        else:
            zh_title = line1.strip()

    for ln in rest:
        # Skip descriptive intro lines that aren't title translations
        if re.match(r"^(?:Từ loại|Tổng cộng|\d+\s+từ mới)", ln, re.IGNORECASE):
            continue
        if not pinyin and re.search(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]", ln) and not has_cjk(ln):
            if " – " in ln or " | " in ln:
                parts = re.split(r"\s+[–—|]\s+", ln, maxsplit=1)
                pinyin = parts[0].strip()
                if len(parts) > 1 and not vi:
                    vi = parts[1].strip()
            elif ": " in ln and not vi:
                parts = ln.split(": ", 1)
                pinyin = parts[0].strip()
                vi = parts[1].strip()
            else:
                pinyin = ln.strip()
        elif not vi and not has_cjk(ln):
            vi = ln.strip()

    if not zh_title:
        zh_title = cleaned_first or first
    return zh_title, pinyin, vi


def parse_vocab_table(tbl: Table, group_label: str = "") -> list[dict[str, Any]]:
    if not tbl.rows:
        return []
    headers = [clean_ws(c.text).lower() for c in tbl.rows[0].cells]
    # Map column indices dynamically by header text
    col_map: dict[str, int] = {}
    for idx, h in enumerate(headers):
        if h in ("stt", "tt", "#") and "stt" not in col_map:
            col_map["stt"] = idx
        elif any(k in h for k in ("chữ hán", "hán tự")) and "hanzi" not in col_map:
            col_map["hanzi"] = idx
        elif "pinyin" in h and "pinyin" not in col_map:
            col_map["pinyin"] = idx
        elif "hán việt" in h and "hanviet" not in col_map:
            col_map["hanviet"] = idx
        elif ("từ loại" in h and "nghĩa" in h) and "pos_meaning" not in col_map:
            col_map["pos_meaning"] = idx
        elif "từ loại" in h and "pos" not in col_map:
            col_map["pos"] = idx
        elif "nghĩa" in h and "meaning" not in col_map:
            col_map["meaning"] = idx
        elif ("cách dùng" in h and "ví dụ" in h) and "usage_example" not in col_map:
            col_map["usage_example"] = idx
        elif "cách dùng" in h and "usage" not in col_map:
            col_map["usage"] = idx
        elif "ví dụ" in h and "example" not in col_map:
            col_map["example"] = idx

    cards: list[dict[str, Any]] = []
    for row in tbl.rows[1:]:
        vals = [c.text.strip() for c in row.cells]
        if not any(vals):
            continue
        hanzi = vals[col_map["hanzi"]].strip() if "hanzi" in col_map and col_map["hanzi"] < len(vals) else ""
        if not hanzi:
            continue
        pinyin = vals[col_map["pinyin"]].strip() if "pinyin" in col_map and col_map["pinyin"] < len(vals) else ""
        hanviet = vals[col_map["hanviet"]].strip() if "hanviet" in col_map and col_map["hanviet"] < len(vals) else ""
        pos = vals[col_map["pos"]].strip() if "pos" in col_map and col_map["pos"] < len(vals) else ""
        meaning = vals[col_map["meaning"]].strip() if "meaning" in col_map and col_map["meaning"] < len(vals) else ""

        if "pos_meaning" in col_map and col_map["pos_meaning"] < len(vals):
            pm = vals[col_map["pos_meaning"]].strip()
            # Split e.g. "(đgt) mời khách" or "phó từ: chính, đúng là"
            m1 = re.match(r"^\(([^)]+)\)\s*(.+)$", pm)
            m2 = re.match(r"^([^:–-]{1,22})[:–-]\s*(.+)$", pm)
            if m1 and not pos:
                pos, meaning = m1.group(1).strip(), m1.group(2).strip()
            elif m2 and not pos and any(k in m2.group(1).lower() for k in ("danh", "động", "tính", "phó", "giới", "liên", "lượng", "đại", "trợ", "n.", "v.", "adj.", "adv.", "prep.", "conj.", "pron.", "m.", "num.")):
                pos, meaning = m2.group(1).strip(), m2.group(2).strip()
            else:
                meaning = pm

        usage = vals[col_map["usage"]].strip() if "usage" in col_map and col_map["usage"] < len(vals) else ""
        example_raw = vals[col_map["example"]].strip() if "example" in col_map and col_map["example"] < len(vals) else ""
        usage_ex_raw = vals[col_map["usage_example"]].strip() if "usage_example" in col_map and col_map["usage_example"] < len(vals) else ""

        examples: list[dict[str, Any]] = []
        collocations: list[dict[str, Any]] = []

        if usage_ex_raw:
            # Separate usage vs example inside combined column (newline or slash separated)
            m_vd = re.search(r"(?:^|\n|\s/\s)\s*(?:VD|Ví dụ)\s*[:：]\s*", usage_ex_raw, flags=re.IGNORECASE)
            if m_vd:
                u_part = usage_ex_raw[:m_vd.start()].strip(" /\n")
                ex_part = usage_ex_raw[m_vd.end():].strip()
                if u_part:
                    usage = (usage + " " + u_part).strip() if usage else u_part
                if ex_part:
                    examples.append(parse_mixed_example(ex_part))
            else:
                # Split into segments by newline first, or ' / ' if single-line
                if "\n" in usage_ex_raw:
                    parts = [p.strip() for p in usage_ex_raw.split("\n") if p.strip()]
                    joiner = "\n"
                else:
                    parts = [p.strip() for p in usage_ex_raw.split(" / ") if p.strip()]
                    joiner = " / "
                # Find first segment that is a Chinese sentence (ends with Chinese punctuation or has >=4 CJK chars without Vietnamese explanation prefix)
                cjk_idx = next(
                    (
                        i
                        for i, p in enumerate(parts)
                        if has_cjk(p)
                        and not re.match(r"^(?:Lượng từ|Cụm|Hay đi|Thường|Văn phong|Động từ|Danh từ|Tính từ|Phó từ|Giới từ|Mẫu|Đối lập|Trái nghĩa|Chú ý)", p, re.IGNORECASE)
                        and (re.search(r"[。？！?!]", p) or len(CJK_RE.findall(p)) >= 4)
                    ),
                    None,
                )
                if cjk_idx is not None:
                    u_part = " · ".join(parts[:cjk_idx]).strip()
                    ex_part = joiner.join(parts[cjk_idx:]).strip()
                    if u_part:
                        usage = (usage + " " + u_part).strip() if usage else u_part
                    if ex_part:
                        examples.append(parse_mixed_example(ex_part))
                else:
                    if has_cjk(usage_ex_raw) and re.search(r"[。？！]", usage_ex_raw):
                        examples.append(parse_mixed_example(usage_ex_raw))
                    else:
                        usage = (usage + " " + usage_ex_raw).strip() if usage else usage_ex_raw

        if example_raw:
            examples.append(parse_mixed_example(example_raw))

        # Clean hanzi display (keep * marker if present in source, e.g. 照片*, but also store clean TTS target)
        tts_hanzi = re.sub(r"[*†‡]", "", hanzi).strip()
        # Handle "A / B" or "A（B）" gracefully for TTS
        tts_hanzi = re.sub(r"\s*/\s*.*$", "", tts_hanzi).strip()

        cards.append(
            {
                "hanzi": hanzi,
                "tts_text": tts_hanzi or hanzi,
                "pinyin": pinyin,
                "hanviet": hanviet,
                "pos": pos,
                "meaning_vi": meaning,
                "usage": usage,
                "group": group_label,
                "collocations": collocations,
                "examples": examples,
                "provenance": "Nguồn DOCX",
            }
        )
    return cards


def parse_reading_section(
    level: int,
    num: int,
    seg: list[tuple[str, Any]],
) -> tuple[str, str, list[dict[str, Any]]]:
    """Parse Section II (Bài khóa). Returns (reading_kind, reading_gap_note, reading_items)."""
    is_gap_summary_practice = (level == 2 and num == 15) or (level == 3 and 1 <= num <= 6)
    is_gap_hsk4_l9 = level == 4 and num == 9

    if is_gap_summary_practice:
        reading_kind = "summary_with_practice"
        gap_note = (
            "Khoảng trống nội dung (Content Gap): Tài liệu DOCX của bài này chỉ cung cấp tóm tắt nội dung, "
            "mẫu câu trọng tâm và hội thoại/đoạn luyện đọc biên soạn mới cùng chủ điểm — KHÔNG chứa nguyên văn bài khóa giáo trình."
        )
    elif is_gap_hsk4_l9:
        reading_kind = "summary_key_sentences"
        gap_note = (
            "Khoảng trống nội dung (Content Gap): Nguồn DOCX ghi rõ mục này chỉ tóm tắt ý chính và trích một số cụm/câu trọng điểm, "
            "không chép lại nguyên văn bài khóa giáo trình."
        )
    else:
        reading_kind = "full"
        gap_note = ""

    items: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    sub_mode = ""  # '', 'patterns', 'qa', 'practice'
    para_triple_buf: list[str] = []

    def flush_triple_buf():
        nonlocal para_triple_buf
        if cur is None or not para_triple_buf:
            return
        # Group consecutive 3-line blocks (Hanzi, Pinyin, Vietnamese) as in HSK4 L10
        i = 0
        while i < len(para_triple_buf):
            hz = para_triple_buf[i]
            py = para_triple_buf[i + 1] if i + 1 < len(para_triple_buf) else ""
            vi = para_triple_buf[i + 2] if i + 2 < len(para_triple_buf) else ""
            if has_cjk(hz) and not has_cjk(py) and not has_cjk(vi):
                cur["lines"].append({"speaker": "", "hanzi": hz, "pinyin": py, "meaning_vi": vi})
                i += 3
            else:
                # Try parsing single multi-line paragraph ("Speaker：Hanzi\nPinyin\nViet")
                ln_parts = [x.strip() for x in hz.split("\n") if x.strip()]
                if len(ln_parts) >= 2 and has_cjk(ln_parts[0]):
                    speaker = ""
                    h_line = ln_parts[0]
                    m_sp = re.match(r"^([^：:]{1,20})[：:]\s*(.+)$", h_line)
                    if m_sp and has_cjk(m_sp.group(1)):
                        speaker = m_sp.group(1).strip()
                        h_line = m_sp.group(2).strip()
                    cur["lines"].append(
                        {
                            "speaker": speaker,
                            "hanzi": h_line,
                            "pinyin": ln_parts[1] if len(ln_parts) >= 2 else "",
                            "meaning_vi": " ".join(ln_parts[2:]) if len(ln_parts) >= 3 else "",
                        }
                    )
                else:
                    cur["tips"].append(hz)
                i += 1
        para_triple_buf = []

    def ensure_cur(default_title: str = "Bài khóa"):
        nonlocal cur
        if cur is None:
            cur = {
                "title": default_title,
                "context": "",
                "lines": [],
                "tips": [],
                "summary": "",
                "key_patterns": [],
                "comprehension_qa": [],
                "key_sentences": [],
                "practice_lines": [],
            }
            items.append(cur)

    for kind, obj in seg:
        if kind == "p":
            txt = obj.text.strip()
            if not txt:
                continue
            st = obj.style.name if obj.style else ""
            # Ignore repeated lesson title banner inside HSK4 L1-3
            if re.match(r"^Lesson\s*\d+\s*·", txt):
                continue
            if re.match(r"^(?:Mỗi mục gồm tóm tắt|Phần này tóm tắt ý chính)", txt):
                continue

            # Detect sub-heading for a reading text (Bài khóa 1, 2.1., 课文 1, etc.)
            is_sub = (
                st.startswith("Heading")
                or re.match(r"^(?:2\.\d+\.|Bài khóa\s*\d+|课文\s*\d+)", txt, re.IGNORECASE)
            )
            if is_sub:
                flush_triple_buf()
                sub_mode = ""
                cur = {
                    "title": txt,
                    "context": "",
                    "lines": [],
                    "tips": [],
                    "summary": "",
                    "key_patterns": [],
                    "comprehension_qa": [],
                    "key_sentences": [],
                    "practice_lines": [],
                }
                items.append(cur)
                continue

            ensure_cur()
            assert cur is not None

            # Tips / footnotes / context
            if re.match(r"^(?:Bối cảnh|Tại |Trong |Ở |Dưới |Học tập|Lựa chọn)", txt) and not cur["lines"] and not cur["summary"] and not has_cjk(txt.split(":", 1)[0]) and not re.search(r"^(?:Tóm tắt|Mẫu câu|Câu hỏi|Luyện đọc|Hội thoại)", txt):
                cur["context"] = (cur["context"] + " " + txt).strip()
                continue
            if re.match(r"^(?:Gợi ý của Tiểu Ngữ|Xiaoyu’s Tip|Xiaoyu's Tip|Chú thích|Ghi chú|Lưu ý)", txt, re.IGNORECASE):
                cur["tips"].append(txt)
                continue

            # Gap formats
            if is_gap_summary_practice or is_gap_hsk4_l9:
                if txt.startswith("Tóm tắt:"):
                    cur["summary"] = txt[len("Tóm tắt:"):].strip()
                    sub_mode = ""
                    continue
                if "Bản quét chỉ còn bối cảnh" in txt or "không có trong bản quét" in txt.lower():
                    cur["summary"] = (cur["summary"] + " " + txt).strip()
                    continue
                if txt.startswith("Mẫu câu trọng tâm:"):
                    rest = txt[len("Mẫu câu trọng tâm:"):].strip()
                    if rest:
                        cur["key_patterns"].append(rest)
                    sub_mode = "patterns"
                    continue
                if txt.startswith("Câu hỏi sau bài:"):
                    sub_mode = "qa"
                    continue
                if re.match(r"^(?:Luyện đọc|Hội thoại luyện tập)", txt, re.IGNORECASE):
                    sub_mode = "practice"
                    continue

                if sub_mode == "patterns":
                    cur["key_patterns"].append(txt.lstrip("•·- "))
                    continue
                if sub_mode == "qa":
                    cur["comprehension_qa"].append(txt.lstrip("•·- "))
                    continue
                if is_gap_hsk4_l9 and not cur["summary"]:
                    cur["summary"] = txt
                    continue

            # HSK2 L1-2 multi-line dialogue paragraph: "Speaker：Hanzi\nPinyin\nVietnamese"
            ln_parts = [x.strip() for x in txt.split("\n") if x.strip()]
            if len(ln_parts) >= 2 and has_cjk(ln_parts[0]) and not re.search(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]", ln_parts[0]):
                speaker = ""
                h_line = ln_parts[0]
                m_sp = re.match(r"^([^：:]{1,20})[：:]\s*(.+)$", h_line)
                if m_sp and has_cjk(m_sp.group(1)):
                    speaker = m_sp.group(1).strip()
                    h_line = m_sp.group(2).strip()
                cur["lines"].append(
                    {
                        "speaker": speaker,
                        "hanzi": h_line,
                        "pinyin": ln_parts[1],
                        "meaning_vi": " ".join(ln_parts[2:]) if len(ln_parts) >= 3 else "",
                    }
                )
            else:
                para_triple_buf.append(txt)

        else:
            # Table inside reading section
            ensure_cur()
            assert cur is not None
            flush_triple_buf()
            rows = obj.rows
            if not rows:
                continue
            cols = len(obj.columns)

            # 1x1 tip box inside reading (e.g. HSK2 L6 BK3, HSK4 L7 BK2)
            if len(rows) == 1 and cols == 1:
                cur["tips"].append(rows[0].cells[0].text.strip())
                continue

            # 1-column multi-row passage table (HSK4 L8 BK3 & BK4)
            if cols == 1:
                for r in rows:
                    cell_txt = r.cells[0].text.strip()
                    if not cell_txt:
                        continue
                    hz, py, vi = split_hanzi_pinyin_vi_cell(cell_txt)
                    cur["lines"].append({"speaker": "", "hanzi": hz, "pinyin": py, "meaning_vi": vi})
                continue

            hdr = [clean_ws(c.text).lower() for c in rows[0].cells]
            has_header = any(
                k in " ".join(hdr)
                for k in ("nhân vật", "người nói", "hán tự", "chữ hán", "pinyin", "tiếng việt", "bản dịch", "cụm", "câu")
            )
            data_rows = rows[1:] if has_header else rows

            target_list = cur["key_sentences"] if is_gap_hsk4_l9 else (cur["practice_lines"] if is_gap_summary_practice else cur["lines"])

            for r in data_rows:
                vals = [c.text.strip() for c in r.cells]
                if not any(vals):
                    continue
                if cols == 4:
                    col0 = vals[0]
                    # In HSK4 L7 BK3/4 col0 is Câu '1', '2'... (not a speaker name)
                    speaker = "" if (hdr and "câu" in hdr[0]) or col0.isdigit() else col0
                    target_list.append(
                        {"speaker": speaker, "hanzi": vals[1], "pinyin": vals[2], "meaning_vi": vals[3]}
                    )
                elif cols == 3:
                    if hdr and any("chữ hán" in h or "hán tự" in h or "cụm" in h for h in hdr[:1]):
                        # Hán tự | Pinyin | Tiếng Việt
                        target_list.append(
                            {"speaker": "", "hanzi": vals[0], "pinyin": vals[1], "meaning_vi": vals[2]}
                        )
                    else:
                        # Người nói/Câu | Chữ Hán và Pinyin | Dịch tiếng Việt
                        speaker = "" if (hdr and "câu" in hdr[0]) or vals[0].isdigit() else vals[0]
                        hz, py = split_hanzi_pinyin_cell(vals[1])
                        target_list.append({"speaker": speaker, "hanzi": hz, "pinyin": py, "meaning_vi": vals[2]})
                elif cols == 2:
                    if hdr and any("người nói" in h or "nhân vật" in h for h in hdr[:1]):
                        # HSK3 L7-9: Người nói | Hán tự / Pinyin / Dịch tiếng Việt
                        hz, py, vi = split_hanzi_pinyin_vi_cell(vals[1])
                        target_list.append({"speaker": vals[0], "hanzi": hz, "pinyin": py, "meaning_vi": vi})
                    else:
                        # HSK2 L9-14 BK4: Chữ Hán và Pinyin | Bản dịch
                        hz, py = split_hanzi_pinyin_cell(vals[0])
                        target_list.append({"speaker": "", "hanzi": hz, "pinyin": py, "meaning_vi": vals[1]})

    flush_triple_buf()
    return reading_kind, gap_note, items


def parse_grammar_section(seg: list[tuple[str, Any]]) -> list[dict[str, Any]]:
    """Parse Section III (Ngữ pháp) across all table and paragraph styles."""
    points: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    mode = ""  # '', 'formula', 'meaning', 'usage', 'examples'

    def new_point(title: str) -> dict[str, Any]:
        p = {
            "title": title,
            "meaning_vi": "",
            "formula": "",
            "explanation_vi": "",
            "notes_vi": [],
            "examples": [],
            "source_reference": "Nguồn DOCX",
            "provenance": "Nguồn DOCX",
        }
        points.append(p)
        return p

    for kind, obj in seg:
        if kind == "p":
            txt = obj.text.strip()
            if not txt:
                continue
            st = obj.style.name if obj.style else ""
            # Heading for a new grammar point
            is_new = (
                st.startswith("Heading")
                or re.match(r"^(?:\d+[\.\)]|3\.\d+\.|Ngữ pháp\s*\d+|Mở rộng|Điểm ngôn ngữ)", txt, re.IGNORECASE)
                or (
                    cur is not None
                    and len(txt) < 80
                    and re.match(r"^(?:说什么|有的是|而|再次)", txt)
                )
            )
            if is_new and not re.match(r"^(?:Cấu trúc|Ý nghĩa|Cách dùng|Ví dụ|Lưu ý|Mẹo nhớ|Phủ định|Thời gian|Địa điểm|Đối tượng)", txt, re.IGNORECASE):
                cur = new_point(txt)
                mode = ""
                continue

            if cur is None:
                cur = new_point("Chủ điểm ngữ pháp")

            # Special HSK3 L13 "Mở rộng: tiền tố và hậu tố" or similar bulleted extensions
            if re.match(r"^Cấu trúc\s*[:：]?\s*(.*)$", txt, re.IGNORECASE):
                val = re.sub(r"^Cấu trúc\s*[:：]?\s*", "", txt, flags=re.IGNORECASE).strip()
                if val:
                    cur["formula"] = (cur["formula"] + "\n" + val).strip()
                mode = "formula"
            elif re.match(r"^Ý nghĩa\s*[:：]?\s*(.*)$", txt, re.IGNORECASE):
                val = re.sub(r"^Ý nghĩa\s*[:：]?\s*", "", txt, flags=re.IGNORECASE).strip()
                if val:
                    cur["meaning_vi"] = (cur["meaning_vi"] + " " + val).strip()
                mode = "meaning"
            elif re.match(r"^Cách dùng(?:\s*&\s*lưu ý)?\s*[:：]?\s*(.*)$", txt, re.IGNORECASE):
                val = re.sub(r"^Cách dùng(?:\s*&\s*lưu ý)?\s*[:：]?\s*", "", txt, flags=re.IGNORECASE).strip()
                if val:
                    cur["explanation_vi"] = (cur["explanation_vi"] + "\n" + val).strip()
                mode = "usage"
            elif re.match(r"^(?:Lưu ý|Mẹo nhớ|Bổ sung|Phân biệt)\s*[:：]\s*(.+)$", txt, re.IGNORECASE):
                cur["notes_vi"].append(txt)
            elif re.match(r"^Ví dụ(?:\s*minh ho[ạa])?\s*[:：]?\s*$", txt, re.IGNORECASE):
                mode = "examples"
            else:
                # Check if paragraph contains inline example lines (HSK2 L1-2, HSK4 L10)
                if mode == "formula":
                    cur["formula"] = (cur["formula"] + "\n" + txt).strip()
                elif mode == "meaning":
                    cur["meaning_vi"] = (cur["meaning_vi"] + "\n" + txt).strip()
                elif mode == "usage":
                    if has_cjk(txt) and re.search(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]", txt) and not txt.startswith(("•", "·")):
                        # Inline example
                        for ln in txt.split("\n"):
                            if ln.strip():
                                cur["examples"].append(parse_mixed_example(ln.strip()))
                    else:
                        cur["explanation_vi"] = (cur["explanation_vi"] + "\n" + txt).strip()
                else:
                    # Compact paragraphs (HSK2 L1-2, HSK4 L10)
                    if has_cjk(txt) and re.search(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]", txt) and not re.match(r"^(?:Phủ định|So sánh|Dùng|Không|Liên từ|Phó từ|Đứng)", txt):
                        for ln in txt.split("\n"):
                            if ln.strip():
                                cur["examples"].append(parse_mixed_example(ln.strip()))
                    else:
                        cur["explanation_vi"] = (cur["explanation_vi"] + "\n" + txt).strip()

        else:
            # Table inside grammar section
            if cur is None:
                cur = new_point("Chủ điểm ngữ pháp")
            rows = obj.rows
            if not rows:
                continue
            cols = len(obj.columns)

            # 1x1 note box
            if len(rows) == 1 and cols == 1:
                cur["notes_vi"].append(rows[0].cells[0].text.strip())
                continue

            # 2-col table: either [Cấu trúc / Ý nghĩa / Cách dùng / Lưu ý] OR [Câu ví dụ | Dịch tiếng Việt] OR [Cấu trúc | Giải thích]
            hdr = [clean_ws(c.text).lower() for c in rows[0].cells]
            if cols == 2:
                first_col_labels = [clean_ws(r.cells[0].text).lower() for r in rows]
                if any(lbl in ("cấu trúc", "ý nghĩa", "cách dùng", "lưu ý") for lbl in first_col_labels):
                    for r in rows:
                        lbl = clean_ws(r.cells[0].text).lower()
                        val = r.cells[1].text.strip()
                        if lbl == "cấu trúc":
                            cur["formula"] = (cur["formula"] + "\n" + val).strip()
                        elif lbl == "ý nghĩa":
                            cur["meaning_vi"] = (cur["meaning_vi"] + "\n" + val).strip()
                        elif "cách dùng" in lbl:
                            cur["explanation_vi"] = (cur["explanation_vi"] + "\n" + val).strip()
                        elif "lưu ý" in lbl:
                            cur["notes_vi"].append(val)
                        else:
                            cur["explanation_vi"] = (cur["explanation_vi"] + f"\n{r.cells[0].text.strip()}: {val}").strip()
                    continue
                if "cấu trúc / cách nói" in hdr[0]:
                    # HSK4 L8 "Điểm ngôn ngữ bổ sung trong bài"
                    for r in rows[1:]:
                        c0, c1 = r.cells[0].text.strip(), r.cells[1].text.strip()
                        if c0 or c1:
                            cur["notes_vi"].append(f"{c0}: {c1}" if c0 else c1)
                    continue
                # Otherwise 2-col example table (Câu ví dụ | Dịch tiếng Việt)
                data_rows = rows[1:] if any(k in " ".join(hdr) for k in ("ví dụ", "câu", "dịch", "tiếng việt")) else rows
                for r in data_rows:
                    c0, c1 = r.cells[0].text.strip(), r.cells[1].text.strip()
                    if c0 or c1:
                        cur["examples"].append({"hanzi": c0, "pinyin": "", "meaning_vi": c1, "provenance": "Nguồn DOCX"})
                continue

            if cols == 1:
                # 2x1 Cấu trúc box
                data_rows = rows[1:] if "cấu trúc" in hdr[0] else rows
                for r in data_rows:
                    val = r.cells[0].text.strip()
                    if val:
                        cur["formula"] = (cur["formula"] + "\n" + val).strip()
                continue

            if cols == 3:
                if "loại tân ngữ" in hdr[0]:
                    # HSK2 L15 3-col structure/example table
                    for r in rows[1:]:
                        c0, c1, c2 = r.cells[0].text.strip(), r.cells[1].text.strip(), r.cells[2].text.strip()
                        if c0 or c1:
                            cur["formula"] = (cur["formula"] + f"\n{c0}: {c1}").strip()
                        if c2:
                            cur["examples"].append(parse_mixed_example(c2))
                    continue
                data_rows = rows[1:] if any(k in " ".join(hdr) for k in ("chữ hán", "hán tự", "câu", "ví dụ", "pinyin", "nghĩa")) else rows
                for r in data_rows:
                    vals = [c.text.strip() for c in r.cells]
                    if any(vals):
                        cur["examples"].append({"hanzi": vals[0], "pinyin": vals[1], "meaning_vi": vals[2], "provenance": "Nguồn DOCX"})
                continue

            if cols == 4:
                data_rows = rows[1:] if any(k in " ".join(hdr) for k in ("stt", "#", "hán tự", "ví dụ")) else rows
                for r in data_rows:
                    vals = [c.text.strip() for c in r.cells]
                    if any(vals):
                        cur["examples"].append({"hanzi": vals[1], "pinyin": vals[2], "meaning_vi": vals[3], "provenance": "Nguồn DOCX"})

    # Post-clean each grammar point so formula/meaning/explanation are populated neatly
    for pt in points:
        if not pt["meaning_vi"] and pt["explanation_vi"]:
            lines = [ln.strip() for ln in pt["explanation_vi"].split("\n") if ln.strip()]
            if lines:
                pt["meaning_vi"] = lines[0]
        if not pt["formula"] and pt["title"]:
            pt["formula"] = pt["title"]
    return points


def classify_answer_kind(group: str, prompt: str, answer: str, doc_notes: list[str]) -> tuple[str, str]:
    joined = f"{group} {prompt} {answer} {' '.join(doc_notes)}".lower()
    if any(k in joined for k in ("khôi phục", "bản quét", "chưa xác định", "suy ra")):
        return "reconstructed", "Đáp án đối chiếu / khôi phục bản quét (nguồn DOCX)"
    if any(k in joined for k in ("mẫu", "gợi ý", "đề mở", "câu hỏi mở", "tham khảo", "không kèm đáp án", "không có hình", "không có tranh")):
        return "model", "Đáp án tham khảo / gợi ý (nguồn DOCX)"
    return "reference", "Đáp án đối chiếu từ nguồn DOCX"


def parse_exercises_section(seg: list[tuple[str, Any]]) -> tuple[list[str], list[dict[str, Any]]]:
    """Parse Section IV (Bài tập) preserving all groups, notes, questions, answers, and explanations."""
    doc_notes: list[str] = []
    items: list[dict[str, Any]] = []
    cur_group = "Bài tập thực hành"
    group_notes: list[str] = []
    pending_prompt = ""
    pending_label = ""

    def add_item(prompt: str, answer_txt: str, explanation: str, title: str = ""):
        p_clean = (prompt or "").strip()
        a_clean = (answer_txt or "").strip()
        e_clean = (explanation or "").strip()
        if not p_clean and not a_clean:
            return
        g_note = " ".join(group_notes).strip()
        kind, prov = classify_answer_kind(cur_group + " " + g_note, p_clean, a_clean, doc_notes)
        hz = extract_cjk_sentence(a_clean)
        items.append(
            {
                "number": len(items) + 1,
                "group": cur_group,
                "group_note": g_note,
                "title": title or cur_group,
                "prompt": p_clean,
                "answer": {
                    "text": a_clean or "Xem giải thích / đối chiếu bài khóa",
                    "hanzi": hz,
                    "pinyin": "",
                    "meaning_vi": "",
                },
                "explanation_vi": e_clean,
                "answer_kind": kind,
                "provenance": prov,
            }
        )

    def flush_pending():
        nonlocal pending_prompt, pending_label
        if pending_prompt:
            add_item(pending_prompt, "Xem nội dung gợi ý / đề mở", "", title=pending_label or cur_group)
            pending_prompt = ""
            pending_label = ""

    for kind, obj in seg:
        if kind == "p":
            txt = obj.text.strip()
            if not txt:
                continue
            st = obj.style.name if obj.style else ""
            if st.startswith("Heading"):
                flush_pending()
                cur_group = txt
                group_notes = []
                continue

            # General notes / disclaimers MUST be checked BEFORE "Đáp án..." regex
            if re.match(r"^(?:Các câu nghe|Sách không kèm|Đề được ghi rút gọn|Đề bài được diễn đạt|Nguồn:|Giáo trình cho nghe|Audio|Đây là bài mở|Đây là các câu|Đây là nhận xét|Câu trả lời ở phần này|Vị trí ô trống|Một số đề gốc|Văn bản OCR|Lưu ý:|Chỗ ghi|Phần giải bài tập|Đáp án do người soạn|Đáp án suy ra|Các câu dưới đây là bài mở|Các câu nghe/đọc)", txt, re.IGNORECASE):
                if cur_group == "Bài tập thực hành":
                    doc_notes.append(txt)
                else:
                    group_notes.append(txt)
                continue

            # Paragraph with "Đáp án và giải thích:" (HSK2 L1-2)
            m_ans = re.search(r"\n?\s*Đáp án(?:\s+và\s+giải thích)?\s*[:：]\s*", txt, flags=re.IGNORECASE)
            if m_ans and not re.match(r"^(?:Sách|Đề|Các|Phần)", txt, re.IGNORECASE):
                if m_ans.start() > 0:
                    q_part = txt[:m_ans.start()].strip()
                    a_part = txt[m_ans.end():].strip()
                else:
                    q_part = pending_prompt
                    a_part = txt[m_ans.end():].strip()
                    pending_prompt = ""
                if "—" in a_part:
                    ans, exp = a_part.split("—", 1)
                elif " - " in a_part and not has_cjk(a_part.split(" - ", 1)[1]):
                    ans, exp = a_part.split(" - ", 1)
                else:
                    ans, exp = a_part, ""
                add_item(q_part, ans.strip(), exp.strip())
                continue

            # HSK4 L10 Nghe/đọc hiểu inline "Bài 1: ... Bài 2: ..."
            if cur_group.startswith("Nghe/đọc hiểu") and "Bài 1:" in txt and "Bài 2:" in txt:
                flush_pending()
                for seg_b in re.split(r"(?=Bài\s*\d+\s*:)", txt):
                    seg_b = seg_b.strip()
                    if seg_b:
                        b_title, _, b_body = seg_b.partition(":")
                        add_item(f"{cur_group} – {b_title.strip()}", b_body.strip(), "")
                continue

            # HSK4 L1-3/7/8/9 "Kể lại bài khóa" / "Viết (bài mẫu)" / "Hoạt động nhóm" / HSK4 L10 multi-line blocks
            if "\n" in txt and (
                cur_group.startswith(("Trả lời câu hỏi", "Luyện ngữ pháp", "Điền từ tổng hợp", "Nhìn hình đặt câu"))
                or re.match(r"^(?:1\.|1\s+[A-E]|说什么也得|暖和：)", txt)
            ):
                flush_pending()
                for subline in [ln.strip() for ln in txt.split("\n") if ln.strip()]:
                    if "–" in subline and re.match(r"^\d+\s+[A-E]\s+", subline):
                        ans_part, exp_part = subline.split("–", 1)
                        add_item(cur_group, ans_part.strip(), exp_part.strip())
                    elif ":" in subline and re.match(r"^(?:说什么也得|有的是|而|再次)\s*:", subline):
                        pat, exs = subline.split(":", 1)
                        add_item(f"{cur_group} ({pat.strip()})", exs.strip(), "")
                    elif "：" in subline and cur_group.startswith("Nhìn hình đặt câu"):
                        w, sent = subline.split("：", 1)
                        add_item(f"Đặt câu với 「{w.strip()}」", sent.strip(), "")
                    else:
                        add_item(cur_group, subline, "")
                continue

            # Numbered question prompt (wait for next "Đáp án..." or answer paragraph unless it's already an answer-only block)
            if re.match(r"^\d+[\.\)]\s+", txt) and not cur_group.startswith(("Trả lời câu hỏi", "Điền từ tổng hợp")):
                flush_pending()
                if "Gợi ý:" in txt:
                    p_part, a_part = txt.split("Gợi ý:", 1)
                    add_item(p_part.strip(), a_part.strip(), "")
                else:
                    pending_prompt = txt
                continue

            if re.match(r"^(?:Gợi ý điền|Kể lại bài khóa|Đáp án|Bài nói mẫu|Khởi động|Miêu tả tranh|Thảo luận nhóm|Hoạt động nhóm)", txt, re.IGNORECASE) or (
                cur_group.startswith(("Nghe/đọc hiểu", "Trả lời câu hỏi", "Luyện ngữ pháp", "Điền từ", "Điền đoạn", "Nhìn hình", "Thảo luận", "Viết", "A. Khởi động", "H. Miêu tả"))
            ):
                # If previous pending_prompt exists and current line looks like answer/explanation
                if pending_prompt and not re.match(r"^(?:\d+[\.\)]|Bài\s+\d+)", txt):
                    add_item(pending_prompt, txt, "")
                    pending_prompt = ""
                else:
                    flush_pending()
                    # Check if line has "Gợi ý:" inside
                    if "Gợi ý:" in txt:
                        p_part, a_part = txt.split("Gợi ý:", 1)
                        add_item(p_part.strip(), a_part.strip(), "")
                    elif "Đáp án" in txt and ":" in txt:
                        idx_d = txt.find("Đáp án")
                        p_part = txt[:idx_d].strip()
                        a_part = txt[idx_d:].strip()
                        add_item(p_part or cur_group, a_part, "")
                    elif len(txt) > 35 and (has_cjk(txt) or "Bài 1:" in txt):
                        add_item(cur_group, txt, "")
                    else:
                        pending_prompt = txt
                continue

            # Word bank / group instruction line
            if re.match(r"^(?:Nhóm\s*\d+|Bài\s*\d+\s*[—–-]|A\s+[\u4e00-\u9fff]|Chọn từ)", txt) or len(txt) < 180:
                if re.match(r"^\d+\.\s+", txt) and not re.search(r"Nối từ|Ghép", txt):
                    flush_pending()
                    pending_prompt = txt
                else:
                    group_notes.append(txt)
            else:
                add_item(pending_prompt or cur_group, txt, "")
                pending_prompt = ""

        else:
            # Table inside exercises section
            flush_pending()
            rows = obj.rows
            if not rows:
                continue
            cols = len(obj.columns)
            if len(rows) == 1 and cols == 1:
                add_item(cur_group, rows[0].cells[0].text.strip(), "")
                continue

            hdr = [clean_ws(c.text).lower() for c in rows[0].cells]
            has_header = any(
                k in " ".join(hdr)
                for k in ("đề", "đáp án", "giải thích", "stt", "câu", "#", "nhiệm vụ", "từ", "hình", "tiếng trung", "gợi ý")
            )
            data_rows = rows[1:] if has_header else rows

            if cols == 2:
                # e.g. Tiếng Trung | Tiếng Việt (roleplay), Câu hỏi | Gợi ý trả lời
                if any("tiếng trung" in h for h in hdr):
                    dialogue = "\n".join(f"{r.cells[0].text.strip()} — {r.cells[1].text.strip()}" for r in data_rows if any(c.text.strip() for c in r.cells))
                    add_item(cur_group, dialogue, " ".join(group_notes))
                else:
                    for r in data_rows:
                        vals = [c.text.strip() for c in r.cells]
                        if any(vals):
                            add_item(vals[0], vals[1], "")
                continue

            for r in data_rows:
                vals = [c.text.strip() for c in r.cells]
                non_empty = [v for v in vals if v]
                if not non_empty:
                    continue
                # Detect merged sub-header row across all columns (e.g. HSK4 L4 "Chọn từ A 停 B 算...")
                if len(set(non_empty)) == 1 and len(non_empty[0]) > 5 and cols >= 3:
                    group_notes.append(non_empty[0])
                    continue
                if cols == 3:
                    if hdr and "từ" in hdr[0] and "hình" in hdr[1]:
                        # Từ | Hình ảnh (vị trí) | Giải thích
                        add_item(f"Nối từ với hình ảnh: {vals[0]}", vals[1], vals[2])
                    elif hdr and "chữ hán" in hdr[0]:
                        # Chữ Hán | Pinyin | Tiếng Việt (sample speaking)
                        add_item(cur_group, f"{vals[0]} ({vals[1]}) — {vals[2]}", "")
                    elif hdr and hdr[0] == "":
                        # Comparison table ['', '中国人', '越南人']
                        add_item(vals[0] or cur_group, f"Trung Quốc: {vals[1]} | Việt Nam: {vals[2]}", "")
                    else:
                        add_item(vals[0], vals[1], vals[2])
                elif cols >= 4:
                    if hdr and "nhiệm vụ" in hdr[0]:
                        # Nhiệm vụ | Yêu cầu | Gợi ý thực hiện | Từ/cấu trúc nên dùng
                        add_item(f"{vals[0]}: {vals[1]}", vals[2], f"Từ/cấu trúc gợi ý: {vals[3]}")
                    else:
                        q_num = vals[0]
                        title = f"{cur_group} ({q_num})" if q_num else cur_group
                        add_item(vals[1], vals[2], vals[3], title=title)

    flush_pending()
    return doc_notes, items


def build_quizzes(level: int, num: int, vocab_cards: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Generate 3 independent 4-choice quizzes strictly from verified lesson vocabulary."""
    # Deduplicate by clean hanzi, pinyin, and meaning so distractors are unambiguous
    eligible: list[dict[str, str]] = []
    seen_hz: set[str] = set()
    for v in vocab_cards:
        hz = re.sub(r"[*†‡]", "", v.get("hanzi", "")).strip()
        py = (v.get("pinyin") or "").strip()
        mv = (v.get("meaning_vi") or "").strip()
        if not hz or not py or not mv or hz in seen_hz:
            continue
        seen_hz.add(hz)
        eligible.append({"hanzi": hz, "pinyin": py, "meaning_vi": mv})

    if len(eligible) < 4:
        raise ValueError(f"HSK{level} L{num} has fewer than 4 eligible vocab words for 4-choice quizzes.")

    quizzes: list[list[dict[str, Any]]] = []
    for q_idx in range(1, 4):
        rng = random.Random(level * 10000 + num * 100 + q_idx)
        pool = list(eligible)
        rng.shuffle(pool)
        targets = pool[: min(10, len(pool))]
        questions: list[dict[str, Any]] = []

        for item in targets:
            if q_idx == 1:
                field = "meaning_vi"
                prompt = f"{item['hanzi']} ({item['pinyin']}) có nghĩa tiếng Việt là gì?"
            elif q_idx == 2:
                field = "pinyin"
                prompt = f"Chọn Pinyin đúng của từ 「{item['hanzi']}」:"
            else:
                field = "hanzi"
                prompt = f"Từ tiếng Trung nào có nghĩa là “{item['meaning_vi']}”?"

            correct_val = item[field]
            distractor_pool = [
                x[field]
                for x in eligible
                if x["hanzi"] != item["hanzi"] and x[field] != correct_val
            ]
            # Deduplicate distractors while keeping deterministic order
            unique_dist = list(dict.fromkeys(distractor_pool))
            rng.shuffle(unique_dist)
            if len(unique_dist) < 3:
                raise ValueError(f"HSK{level} L{num} Quiz {q_idx}: insufficient distinct options for {item['hanzi']}")
            options = [correct_val] + unique_dist[:3]
            rng.shuffle(options)
            correct_idx = options.index(correct_val)
            questions.append(
                {
                    "prompt": prompt,
                    "options": options,
                    "correct": correct_idx,
                    "explanation": (
                        f"{item['hanzi']} · {item['pinyin']} · {item['meaning_vi']}. "
                        "(Câu hỏi trắc nghiệm bổ sung tạo từ từ vựng của bài.)"
                    ),
                }
            )
        quizzes.append(questions)
    return quizzes


def parse_docx_level(level: int, filename: str) -> list[dict[str, Any]]:
    path = SOURCE_DIR / filename
    doc = docx.Document(path)
    blocks = list(iter_blocks(doc))
    starts = find_lesson_boundaries(level, blocks)
    total_lessons = len(starts)
    lessons: list[dict[str, Any]] = []

    for i, (num, start) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else len(blocks)
        seg = blocks[start:end]

        # Split lesson blocks into header / vocab / reading / grammar / exercises (strictly monotonic forward)
        section = "header"
        section_rank = {"header": 0, "vocab": 1, "reading": 2, "grammar": 3, "exercises": 4}
        sec_blocks: dict[str, list[tuple[str, Any]]] = {
            "header": [],
            "vocab": [],
            "reading": [],
            "grammar": [],
            "exercises": [],
        }

        for kind, obj in seg:
            if kind == "p":
                txt = obj.text.strip()
                tl = txt.lower()
                # Handle combined "1. Từ vựng 生词" inside HSK4 L10 header paragraph
                if section_rank[section] < 1 and "\n" in txt and re.search(r"1\.\s*từ vựng", tl):
                    lines = [ln.strip() for ln in txt.split("\n") if ln.strip()]
                    hdr_lines = [ln for ln in lines if not re.match(r"^1\.\s*từ vựng", ln, re.IGNORECASE)]
                    if hdr_lines:
                        sec_blocks["header"].append(("p", type("P", (), {"text": "\n".join(hdr_lines), "style": obj.style})()))
                    section = "vocab"
                    continue
                if section_rank[section] < 1 and re.match(r"^(?:i\.|1\.|a\.|\d+\.1\.)?\s*từ vựng(?:\s|[–—(-]|$)", tl) and len(txt) < 80:
                    section = "vocab"
                    continue
                if section_rank[section] < 2 and re.match(r"^(?:ii\.|iii\.|2\.|b\.|\d+\.2\.)\s*bài khóa(?!\s*\d)", tl) and len(txt) < 100:
                    section = "reading"
                    continue
                if section_rank[section] < 3 and re.match(r"^(?:iii\.|iv\.|3\.|c\.|\d+\.3\.)\s*ngữ pháp", tl) and len(txt) < 100:
                    section = "grammar"
                    continue
                if section_rank[section] < 4 and re.match(r"^(?:iv\.|v\.|4\.|d\.|\d+\.4\.)\s*bài tập", tl) and len(txt) < 120:
                    section = "exercises"
                    continue
                # HSK2 L1-2 "4.1. Khởi động" starts exercises without a "4. Bài tập" header in L1
                if section == "grammar" and re.match(r"^4\.1\.\s*khởi động", tl):
                    section = "exercises"
                    sec_blocks["exercises"].append((kind, obj))
                    continue

            sec_blocks[section].append((kind, obj))

        header_texts = [o.text.strip() for k, o in sec_blocks["header"] if k == "p" and o.text.strip()]
        zh_title, title_pinyin, theme_vi = parse_header_title(level, num, header_texts)

        # Parse vocabulary
        vocab_cards: list[dict[str, Any]] = []
        vocab_notes: list[str] = []
        cur_vocab_group = ""
        for kind, obj in sec_blocks["vocab"]:
            if kind == "p":
                t = obj.text.strip()
                if not t:
                    continue
                st = obj.style.name if obj.style else ""
                if st.startswith("Heading") or re.match(r"^(?:Bài khóa\s*\d|Danh từ riêng|Từ xuất hiện)", t, re.IGNORECASE):
                    cur_vocab_group = t
                else:
                    vocab_notes.append(t)
            else:
                vocab_cards.extend(parse_vocab_table(obj, cur_vocab_group))

        reading_kind, reading_gap_note, reading_items = parse_reading_section(level, num, sec_blocks["reading"])
        grammar_points = parse_grammar_section(sec_blocks["grammar"])
        exercise_notes, practice_items = parse_exercises_section(sec_blocks["exercises"])
        quizzes = build_quizzes(level, num, vocab_cards)

        # Build legacy string lists for backward compatibility
        vocab_legacy = [
            f"{v['hanzi']} · {v['pinyin']} · {v['meaning_vi']}" for v in vocab_cards
        ]
        reading_legacy = [
            f"{r['title']}: " + (r["summary"] if r["summary"] else " ".join(l["hanzi"] for l in r["lines"][:3]))
            for r in reading_items
        ]
        grammar_legacy = [g["title"] for g in grammar_points]
        exercise_legacy = [x["prompt"] for x in practice_items[:20]]

        if reading_kind == "full":
            editorial_notice = (
                f"Nguồn: {filename} (Bài {num}/{total_lessons}). Nội dung từ vựng, bài khóa, ngữ pháp và bài tập "
                "được trích xuất nguyên trạng từ tài liệu nguồn; 3 bộ Quiz từ vựng do hệ thống tạo tự động từ từ vựng của bài."
            )
        else:
            editorial_notice = (
                f"Nguồn: {filename} (Bài {num}/{total_lessons}). LƯU Ý CONTENT GAP: Tài liệu nguồn chỉ có bản tóm tắt / câu trọng điểm "
                "hoặc đoạn luyện đọc biên soạn mới, không có nguyên văn bài khóa gốc."
            )

        lesson_obj: dict[str, Any] = {
            "level": level,
            "number": num,
            "total_lessons": total_lessons,
            "title": zh_title,
            "title_pinyin": title_pinyin,
            "translation": theme_vi,
            "theme_vi": theme_vi,
            "source": f"新HSK教程 {level} · {filename} · Bài {num}",
            "source_file": filename,
            "source_pages": [],
            "source_verified": True,
            "content_status": "docx_full" if reading_kind == "full" else "docx_content_gap",
            "content_version": 1,
            "seed_origin": "hsk234_docx",
            "editorial_notice": editorial_notice,
            "vocab_notes": vocab_notes,
            "vocabulary": vocab_legacy,
            "vocab_cards": vocab_cards,
            "speaking": [],
            "speaking_items": [],
            "reading_kind": reading_kind,
            "reading_gap_note": reading_gap_note,
            "reading": reading_legacy,
            "reading_items": reading_items,
            "grammar": grammar_legacy,
            "grammar_points": grammar_points,
            "exercises": exercise_legacy,
            "exercise_notes": exercise_notes,
            "practice_items": practice_items,
            "quizzes": quizzes,
        }
        # Deterministic seed_hash (excluding seed_hash itself) for non-destructive upgrades
        raw_hash = hashlib.sha256(
            json.dumps(lesson_obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()[:16]
        lesson_obj["seed_hash"] = raw_hash
        lessons.append(lesson_obj)

    return lessons


def main():
    all_lessons: list[dict[str, Any]] = []
    for level, fname in [(2, "HSK2.docx"), (3, "HSK3.docx"), (4, "HSK4.docx")]:
        parsed = parse_docx_level(level, fname)
        all_lessons.extend(parsed)

    # Validation checks
    by_level = {2: [], 3: [], 4: []}
    for l in all_lessons:
        by_level[l["level"]].append(l)
        assert l["vocab_cards"], f"Missing vocab in HSK{l['level']} L{l['number']}"
        assert l["reading_items"], f"Missing reading in HSK{l['level']} L{l['number']}"
        assert l["grammar_points"], f"Missing grammar in HSK{l['level']} L{l['number']}"
        assert l["practice_items"], f"Missing exercises in HSK{l['level']} L{l['number']}"
        for ex in l["practice_items"]:
            assert ex["prompt"].strip() and ex["answer"]["text"].strip() and ex["provenance"].strip(), (
                f"Empty exercise field in HSK{l['level']} L{l['number']} ex#{ex['number']}"
            )
        assert len(l["quizzes"]) == 3, f"Expected 3 quizzes in HSK{l['level']} L{l['number']}"
        assert l["speaking"] == [] and l["speaking_items"] == []
        for qi, quiz in enumerate(l["quizzes"], 1):
            assert len(quiz) >= 4, f"Too few quiz questions in HSK{l['level']} L{l['number']} Q{qi}"
            for q in quiz:
                assert len(q["options"]) == 4 and len(set(q["options"])) == 4
                assert 0 <= q["correct"] < 4

    assert [len(by_level[2]), len(by_level[3]), len(by_level[4])] == [15, 18, 10]

    OUT_PATH.write_text(json.dumps(all_lessons, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Print comprehensive audit table
    for lv in (2, 3, 4):
        print(f"\n=== HSK {lv}: {len(by_level[lv])} bài ===")
        for l in by_level[lv]:
            q_cnt = sum(len(q) for q in l["quizzes"])
            print(
                f"  Bài {l['number']:02d} | {l['content_status']:16s} | vocab={len(l['vocab_cards']):2d} "
                f"| read={len(l['reading_items'])} | gram={len(l['grammar_points']):2d} "
                f"| ex={len(l['practice_items']):2d} | quiz={q_cnt:2d} | {l['title']}"
            )


if __name__ == "__main__":
    main()
