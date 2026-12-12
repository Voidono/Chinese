"""Unit and integration tests for Gemini provider, Free Tier controls, OpenAI fallback, and multimodal OCR."""
import importlib
import io
import json
from types import SimpleNamespace

import fitz
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw


def _reload_app(tmp_path, monkeypatch, env_vars: dict[str, str]):
    monkeypatch.setenv('DATA_DIR', str(tmp_path / 'data'))
    monkeypatch.setenv('SKIP_DOTENV', '1')
    for k in (
        'AI_PROVIDER',
        'GEMINI_API_KEY',
        'GEMINI_MODEL',
        'GEMINI_FALLBACK_MODEL',
        'GEMINI_ALLOW_PAID_MODELS',
        'GEMINI_MULTIMODAL_OCR',
        'GEMINI_MAX_VISION_PAGES',
        'OPENAI_API_KEY',
        'OPENAI_MODEL',
    ):
        monkeypatch.delenv(k, raising=False)
    for k, v in env_vars.items():
        monkeypatch.setenv(k, v)

    import app.db
    import app.ai
    import app.extraction
    import app.main

    importlib.reload(app.db)
    importlib.reload(app.ai)
    importlib.reload(app.extraction)
    importlib.reload(app.main)
    return app.ai, app.extraction, app.main


def _signup(c, email='gemini@study.edu'):
    r = c.post('/api/auth/register', json={'email': email, 'password': 'LongSecurePass@2026', 'display_name': 'Tester'})
    assert r.status_code == 200, r.text
    return {'X-CSRF-Token': r.json()['csrf']}


def _unlock_and_upload_txt(c, hdr, text='第一课 你好\nA: 你好！\nB: 你好！你们好吗？'):
    assert c.post('/api/learning-path/switch', headers=hdr, json={'track': 'personalized', 'acknowledge_override': True}).status_code == 200
    up = c.post('/api/documents/upload', headers=hdr, files={'file': ('lesson1.txt', text.encode('utf-8'), 'text/plain')})
    assert up.status_code == 200, up.text
    return up.json()['document_id']


class _FakeError(Exception):
    def __init__(self, message, code=None):
        super().__init__(message)
        self.code = code


def test_gemini_configured_without_openai_and_test_connection(tmp_path, monkeypatch):
    fake_secret = 'FAKE_GEMINI_SECRET_VALUE_999'
    ai_mod, _, main_mod = _reload_app(
        tmp_path,
        monkeypatch,
        {'AI_PROVIDER': 'gemini', 'GEMINI_API_KEY': fake_secret, 'GEMINI_MODEL': 'gemini-2.5-flash'},
    )
    assert ai_mod.provider() == 'gemini'
    assert ai_mod.enabled() is True

    with TestClient(main_mod.app) as c:
        cfg = c.get('/api/config').json()
        assert cfg['ai_enabled'] is True
        assert cfg['ai_configured'] is True
        assert cfg['ai_provider'] == 'gemini'
        assert cfg['ai_key_name'] == 'GEMINI_API_KEY'
        assert cfg['model'] == 'gemini-2.5-flash'
        assert cfg['ai_verified'] is False
        assert cfg['ai_status'] == 'configured_unverified'
        assert fake_secret not in json.dumps(cfg)

        class FakeModels:
            def generate_content(self, **kwargs):
                return SimpleNamespace(text='{"ok": true}')

        monkeypatch.setattr(ai_mod, '_gemini_client', lambda: SimpleNamespace(models=FakeModels()))
        hdr = _signup(c)
        res = c.post('/api/ai/test', headers=hdr)
        assert res.status_code == 200
        body = res.json()
        assert body['ok'] is True
        assert body['ai_verified'] is True
        assert body['ai_status'] == 'connected'
        assert fake_secret not in json.dumps(body)


def test_gemini_missing_key_reports_gemini_key_not_openai(tmp_path, monkeypatch):
    ai_mod, _, main_mod = _reload_app(tmp_path, monkeypatch, {'AI_PROVIDER': 'gemini'})
    assert ai_mod.enabled() is False
    with TestClient(main_mod.app) as c:
        hdr = _signup(c)
        did = _unlock_and_upload_txt(c, hdr)
        r = c.post(f'/api/documents/{did}/analyze', headers=hdr)
        assert r.status_code == 503
        assert 'GEMINI_API_KEY' in r.json()['detail']
        assert 'OPENAI_API_KEY' not in r.json()['detail']


def test_free_tier_guard_blocks_paid_model_unless_allowed(tmp_path, monkeypatch):
    ai_mod, _, main_mod = _reload_app(
        tmp_path,
        monkeypatch,
        {'AI_PROVIDER': 'gemini', 'GEMINI_API_KEY': 'FAKE_KEY_123456', 'GEMINI_MODEL': 'gemini-2.5-pro'},
    )
    with pytest.raises(Exception) as exc_info:
        ai_mod.active_model()
    assert getattr(exc_info.value, 'status_code', None) == 400
    snap = ai_mod.ai_status_snapshot()
    assert snap['ai_status'] == 'error'
    assert snap['ai_verified'] is False

    monkeypatch.setenv('GEMINI_ALLOW_PAID_MODELS', 'true')
    assert ai_mod.active_model() == 'gemini-2.5-pro'


def test_quota_exceeded_uses_single_free_fallback_and_never_calls_openai(tmp_path, monkeypatch):
    fake_secret = 'FAKE_SECRET_KEY_ABC123'
    ai_mod, _, main_mod = _reload_app(
        tmp_path,
        monkeypatch,
        {
            'AI_PROVIDER': 'gemini',
            'GEMINI_API_KEY': fake_secret,
            'GEMINI_MODEL': 'gemini-2.5-flash',
            'GEMINI_FALLBACK_MODEL': 'gemini-2.5-flash-lite',
        },
    )
    calls = []

    def fail_openai(*args, **kwargs):
        raise AssertionError('OpenAI must NEVER be called when AI_PROVIDER=gemini!')

    class QuotaModels:
        def generate_content(self, **kwargs):
            calls.append(kwargs['model'])
            raise _FakeError(f'429 RESOURCE_EXHAUSTED for key={fake_secret}', code=429)

    monkeypatch.setattr(ai_mod, '_openai_generate_json', fail_openai)
    monkeypatch.setattr(ai_mod, '_gemini_client', lambda: SimpleNamespace(models=QuotaModels()))

    with TestClient(main_mod.app) as c:
        hdr = _signup(c)
        did = _unlock_and_upload_txt(c, hdr)
        r = c.post(f'/api/documents/{did}/analyze', headers=hdr)
        assert r.status_code == 429
        assert calls == ['gemini-2.5-flash', 'gemini-2.5-flash-lite']
        assert fake_secret not in r.text
        cfg = c.get('/api/config').json()
        assert cfg['ai_status'] == 'quota_exceeded'
        assert cfg['ai_verified'] is False


def test_free_tier_unavailable_403_stops_without_retry_or_openai(tmp_path, monkeypatch):
    ai_mod, _, main_mod = _reload_app(
        tmp_path,
        monkeypatch,
        {
            'AI_PROVIDER': 'gemini',
            'GEMINI_API_KEY': 'FAKE_KEY_NO_FREE_TIER',
            'GEMINI_MODEL': 'gemini-2.5-flash',
            'GEMINI_FALLBACK_MODEL': 'gemini-2.5-flash-lite',
        },
    )
    calls = []

    class ForbiddenModels:
        def generate_content(self, **kwargs):
            calls.append(kwargs['model'])
            raise _FakeError('403 PERMISSION_DENIED: The Gemini API free tier is not available for this project.', code=403)

    monkeypatch.setattr(ai_mod, '_openai_generate_json', lambda *a, **kw: (_ for _ in ()).throw(AssertionError('No OpenAI')))
    monkeypatch.setattr(ai_mod, '_gemini_client', lambda: SimpleNamespace(models=ForbiddenModels()))

    with TestClient(main_mod.app) as c:
        hdr = _signup(c)
        did = _unlock_and_upload_txt(c, hdr)
        r = c.post(f'/api/documents/{did}/analyze', headers=hdr)
        assert r.status_code == 403
        assert calls == ['gemini-2.5-flash']
        assert c.get('/api/config').json()['ai_status'] == 'free_tier_unavailable'


def test_openai_optional_fallback_provider_works_when_selected(tmp_path, monkeypatch):
    ai_mod, _, main_mod = _reload_app(
        tmp_path,
        monkeypatch,
        {'AI_PROVIDER': 'openai', 'OPENAI_API_KEY': 'sk-fake-test-token-12345', 'OPENAI_MODEL': 'gpt-4.1-mini'},
    )
    assert ai_mod.provider() == 'openai'
    assert ai_mod.enabled() is True

    fake_resp = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps({'correct': True, 'feedback': 'Tốt!'})))]
    )
    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kw: fake_resp)))
    monkeypatch.setattr(ai_mod, 'client', lambda: fake_client)

    ok, fb = ai_mod.grade_free_answer({'prompt': 'Q', 'answer': 'A', 'explanation': 'E'}, 'A')
    assert ok is True and fb == 'Tốt!'


def test_full_personalized_flow_analyze_generate_and_tutor_with_gemini(tmp_path, monkeypatch):
    ai_mod, _, main_mod = _reload_app(
        tmp_path,
        monkeypatch,
        {'AI_PROVIDER': 'gemini', 'GEMINI_API_KEY': 'FAKE_KEY_FLOW_TEST'},
    )
    doc_text = '第一课 问候\nA: 你好！\nB: 你好！请问你叫什么名字？\n生词：你好 nǐ hǎo xin chào；叫 jiào tên là'

    def fake_generate_content(**kwargs):
        sys_inst = str(kwargs['config'].system_instruction or '')
        if 'Đề xuất lộ trình' in sys_inst:
            payload = {
                'title': 'Bài 1: Chào hỏi',
                'subject': 'Tiếng Trung giao tiếp',
                'note': 'Lộ trình 1 bài từ giáo trình.',
                'lessons': [
                    {
                        'title': 'Chào hỏi cơ bản',
                        'zh_title': '第一课 问候',
                        'page_start': 1,
                        'page_end': 1,
                        'objectives': ['Chào hỏi bằng 你好', 'Hỏi tên bằng 叫'],
                        'prerequisites': ['Pinyin cơ bản'],
                    }
                ],
            }
        elif 'Tạo MỘT bài học sư phạm' in sys_inst:
            payload = {
                'content': {
                    'objectives': ['Biết chào hỏi cơ bản'],
                    'prerequisites': ['Phát âm thanh 3'],
                    'reading_passages': [
                        {
                            'title': 'Hội thoại 1',
                            'zh': 'A: 你好！\nB: 你好！请问你叫什么名字？',
                            'pinyin': 'A: Nǐ hǎo!\nB: Nǐ hǎo! Qǐngwèn nǐ jiào shénme míngzi?',
                            'vi': 'A: Xin chào!\nB: Xin chào! Xin hỏi bạn tên là gì?',
                            'source_page': 1,
                        }
                    ],
                    'concepts': [
                        {
                            'zh': '你好',
                            'pinyin': 'nǐ hǎo',
                            'vi': 'Xin chào',
                            'simple': 'Lời chào phổ biến nhất.',
                            'academic': 'Cụm đại từ + tính từ dùng chào hỏi.',
                            'examples': [{'zh': '老师你好！', 'vi': 'Em chào thầy/cô!'}],
                            'comparison': 'Khác với 您好 (trang trọng hơn).',
                            'mistakes': 'Đọc sai biến điệu hai thanh 3.',
                            'exam_notes': 'Xuất hiện thường xuyên trong HSK 1.',
                            'source_page': 1,
                            'source_quote': '你好！',
                            'origin': 'source',
                        }
                    ],
                    'guided_examples': [{'question': 'Cách chào lịch sự?', 'steps': ['Dùng 你好'], 'answer': '你好！'}],
                    'summary': {'key_points': ['你好 = xin chào'], 'memorize': ['你好', '叫'], 'understand': ['Biến điệu thanh 3']},
                },
                'questions': [
                    {
                        'kind': 'mcq',
                        'prompt': '你好 nghĩa là gì?',
                        'options': ['Xin chào', 'Tạm biệt', 'Cảm ơn', 'Xin lỗi'],
                        'answer': 'Xin chào',
                        'explanation': '你好 là lời chào.',
                        'difficulty': 1,
                        'source_page': 1,
                        'concept': '你好',
                    },
                    {
                        'kind': 'true_false',
                        'prompt': '叫 dùng để hỏi hoặc nói tên.',
                        'options': ['Đúng', 'Sai'],
                        'answer': 'Đúng',
                        'explanation': 'Đúng theo hội thoại.',
                        'difficulty': 1,
                        'source_page': 1,
                        'concept': '叫',
                    },
                    {
                        'kind': 'short',
                        'prompt': 'Dịch sang tiếng Việt: 你好！',
                        'options': [],
                        'answer': 'Xin chào!',
                        'explanation': 'Chào hỏi.',
                        'difficulty': 1,
                        'source_page': 1,
                        'concept': '你好',
                    },
                ],
                'vocabulary': [
                    {
                        'term': '你好',
                        'pinyin': 'nǐ hǎo',
                        'meaning_vi': 'xin chào',
                        'meaning_en': 'hello',
                        'part_of_speech': 'cụm từ',
                        'context': 'Giao tiếp mở đầu',
                        'example_zh': '你好！',
                        'example_vi': 'Xin chào!',
                        'collocations': ['你们好'],
                        'confused_with': '您好',
                        'source_page': 1,
                    }
                ],
                'grammar': [
                    {
                        'structure': 'A + 叫 + 什么名字？',
                        'meaning': 'Hỏi tên ai đó',
                        'formation': 'Chủ ngữ + 叫 + 什么名字',
                        'usage': 'Dùng khi làm quen',
                        'avoid': 'Không dùng với người quá lớn tuổi khi cần trang trọng',
                        'examples': ['你叫什么名字？'],
                        'comparison': 'Khác với 您贵姓',
                        'mistakes': 'Thiếu 名字 cuối câu',
                        'source_page': 1,
                    }
                ],
            }
        else:
            payload = {
                'answer': 'Từ 你好 dùng để chào hỏi (Nguồn: trang 1). Bạn thử đặt 1 câu chào nhé!',
                'citations': [{'page': 1, 'quote': '你好！'}],
            }
        return SimpleNamespace(text=json.dumps(payload, ensure_ascii=False))

    monkeypatch.setattr(ai_mod, '_gemini_client', lambda: SimpleNamespace(models=SimpleNamespace(generate_content=fake_generate_content)))

    with TestClient(main_mod.app) as c:
        hdr = _signup(c)
        did = _unlock_and_upload_txt(c, hdr, doc_text)
        an = c.post(f'/api/documents/{did}/analyze', headers=hdr)
        assert an.status_code == 200, an.text
        lid = c.get(f'/api/documents/{did}').json()['lessons'][0]['id']

        gen = c.post(f'/api/lessons/{lid}/generate', headers=hdr)
        assert gen.status_code == 200, gen.text
        detail = c.get(f'/api/lessons/{lid}').json()
        assert detail['lesson']['content']['concepts'][0]['origin'] == 'source'
        assert len(detail['lesson']['content']['reading_passages']) == 1
        assert len(detail['questions']) == 3

        chat = c.post('/api/tutor/chat', headers=hdr, json={'doc_id': did, 'lesson_id': lid, 'mode': 'teach', 'question': '你好 nghĩa là gì?'})
        assert chat.status_code == 200, chat.text
        assert chat.json()['citations'][0]['page'] == 1
        assert 'Nguồn được xác minh' in chat.json()['reply']


def test_multimodal_extraction_and_ocr_fallback(tmp_path, monkeypatch):
    ai_mod, ext_mod, _ = _reload_app(
        tmp_path,
        monkeypatch,
        {'AI_PROVIDER': 'gemini', 'GEMINI_API_KEY': 'FAKE_KEY_VISION'},
    )

    # 1. Image extraction uses Gemini Vision when multimodal=True
    img = Image.new('RGB', (400, 120), 'white')
    ImageDraw.Draw(img).text((20, 40), 'Hello', fill='black')
    img_path = tmp_path / 'scan.png'
    img.save(img_path)

    monkeypatch.setattr(ai_mod, 'extract_image_with_gemini', lambda data, mime: '第一课 你好 nǐ hǎo')
    pages = ext_mod.extract(img_path, '.png', use_multimodal=True)
    assert pages == [{'page': 1, 'text': '第一课 你好 nǐ hǎo', 'method': 'gemini_vision'}]

    # 2. Image falls back to _ocr if Gemini Vision fails (e.g. 429 quota)
    def raise_quota(*a, **kw):
        from fastapi import HTTPException
        raise HTTPException(429, 'Quota exceeded')

    monkeypatch.setattr(ai_mod, 'extract_image_with_gemini', raise_quota)
    monkeypatch.setattr(ext_mod, '_ocr', lambda im: 'OCR fallback text')
    pages_fb = ext_mod.extract(img_path, '.png', use_multimodal=True)
    assert pages_fb == [{'page': 1, 'text': 'OCR fallback text', 'method': 'ocr'}]

    # 3. Scanned PDF (blank text layer) uses Gemini Vision chunk and leaves text pages untouched
    pdf = fitz.open()
    p1 = pdf.new_page()
    p1.insert_text((50, 50), 'This page has plenty of selectable digital text layer content.')
    pdf.new_page()  # scanned blank page without text layer
    pdf_path = tmp_path / 'mixed.pdf'
    pdf.save(pdf_path)
    pdf.close()

    monkeypatch.setattr(ai_mod, 'extract_pdf_chunk_with_gemini', lambda pdf_bytes, nums: {2: '第二页 扫描内容'})
    pdf_pages = ext_mod.extract(pdf_path, '.pdf', use_multimodal=True)
    assert pdf_pages[0]['method'] == 'text'
    assert pdf_pages[1] == {'page': 2, 'text': '第二页 扫描内容', 'method': 'gemini_vision'}



def test_new_user_uploads_and_analyzes_immediately_with_gemini_35_defaults(tmp_path, monkeypatch):
    ai_mod, _, main_mod = _reload_app(
        tmp_path,
        monkeypatch,
        {'AI_PROVIDER': 'gemini', 'GEMINI_API_KEY': 'FAKE_KEY_35'},
    )
    assert ai_mod.active_model() == 'gemini-3.5-flash'
    assert ai_mod._gemini_candidate_models() == ['gemini-3.5-flash', 'gemini-3.5-flash-lite']
    cfg_main = ai_mod._gemini_config('sys', 512, 'gemini-3.5-flash')
    cfg_lite = ai_mod._gemini_config('sys', 512, 'gemini-3.5-flash-lite')
    assert cfg_main.thinking_config is not None
    assert cfg_lite.thinking_config is None

    def fake_generate_content(**kwargs):
        return SimpleNamespace(
            text=json.dumps(
                {
                    'title': 'Giáo trình mới',
                    'subject': 'Tiếng Trung',
                    'note': 'Lộ trình',
                    'lessons': [
                        {
                            'title': 'Bài 1',
                            'zh_title': '第一课',
                            'page_start': 1,
                            'page_end': 1,
                            'objectives': ['Chào hỏi'],
                            'prerequisites': [],
                        }
                    ],
                },
                ensure_ascii=False,
            )
        )

    monkeypatch.setattr(ai_mod, '_gemini_client', lambda: SimpleNamespace(models=SimpleNamespace(generate_content=fake_generate_content)))

    with TestClient(main_mod.app) as c:
        hdr = _signup(c, 'instant_upload@study.edu')
        assert c.post('/api/onboarding', headers=hdr, json={'prior_experience': 'new'}).status_code == 200
        up = c.post('/api/documents/upload', headers=hdr, files={'file': ('instant.txt', '第一课 你好'.encode('utf-8'), 'text/plain')})
        assert up.status_code == 200, up.text
        did = up.json()['document_id']
        an = c.post(f'/api/documents/{did}/analyze', headers=hdr)
        assert an.status_code == 200, an.text
        assert an.json()['lesson_count'] == 1
