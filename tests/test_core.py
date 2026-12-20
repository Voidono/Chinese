"""Offline integration tests: persistence, document extraction, ownership and scoring."""
import importlib
import io
import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('DATA_DIR',str(tmp_path/'data'))
    monkeypatch.setenv('SKIP_DOTENV','1')
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    monkeypatch.delenv('AI_PROVIDER',raising=False)
    import app.db
    import app.ai
    import app.main
    importlib.reload(app.db)
    importlib.reload(app.ai)
    importlib.reload(app.main)
    with TestClient(app.main.app) as client:
        yield client, app.main

def signup(c,email):
    r=c.post('/api/auth/register',json={'email':email,'password':'LongSecurePass@2026','display_name':'Student'})
    assert r.status_code==200, r.text
    return {'X-CSRF-Token':r.json()['csrf']}

def test_account_sample_quiz_flashcard_progress(client):
    c,_=client
    hdr=signup(c,'one@example.edu')
    assert c.get('/api/me').json()['user']['email']=='one@example.edu'
    result=c.post('/api/documents/sample',headers=hdr).json()
    did=result['document_id']
    assert c.post('/api/documents/sample',headers=hdr).json()['existing'] is True
    lessons=c.get(f'/api/documents/{did}').json()['lessons']
    assert len(lessons)==4
    lid=lessons[0]['id']
    payload=c.get(f'/api/lessons/{lid}').json()
    assert payload['lesson']['content']['concepts'][0]['origin']=='source'
    question=payload['questions'][0]
    assert 'answer' not in question and 'explanation' not in question
    r=c.post(f"/api/questions/{question['id']}/answer",headers=hdr,json={'answer':'m'}).json()
    assert r['correct'] is True
    for q in payload['questions'][1:]:
        ans='Sai' if q['kind']=='true_false' else q['options'][0]
        c.post(f"/api/questions/{q['id']}/answer",headers=hdr,json={'answer':ans})
    progress=c.get('/api/progress').json()
    assert progress['documents']==1 and progress['lessons']==4 and progress['attempts']==3
    words=c.get('/api/vocabulary').json()['vocabulary']
    assert len(words)>=10
    vid=words[0]['id']
    r=c.post(f'/api/vocabulary/{vid}/review',headers=hdr,json={'rating':'good'}).json()
    assert r['interval_days']==1
    assert c.patch(f'/api/vocabulary/{vid}',headers=hdr,json={'is_difficult':True}).json()['ok']
    assert c.get('/api/vocabulary?difficult=true').json()['vocabulary'][0]['id']==vid

def test_csrf_and_multi_account_isolation(client):
    c,_=client
    h1=signup(c,'first@example.edu')
    did=c.post('/api/documents/sample',headers=h1).json()['document_id']
    lid=c.get(f'/api/documents/{did}').json()['lessons'][0]['id']
    qid=c.get(f'/api/lessons/{lid}').json()['questions'][0]['id']
    assert c.post('/api/documents/sample').status_code==403
    assert c.get(f'/api/documents/{did}').status_code==200
    c.post('/api/auth/logout',headers=h1)
    assert c.get('/api/vocabulary').status_code==401
    h2=signup(c,'second@example.edu')
    assert c.get(f'/api/documents/{did}').status_code==404
    assert c.get(f'/api/lessons/{lid}').status_code==404
    assert c.post(f'/api/questions/{qid}/answer',headers=h2,json={'answer':'m'}).status_code==404
    assert c.get(f'/api/documents/{did}/pages/1').status_code==404

def test_upload_extract_text_and_ai_not_faked(client):
    c,_=client
    h=signup(c,'upload@example.edu')
    # Explicitly unlock customization; initial beginners cannot upload prematurely.
    assert c.post('/api/learning-path/switch',headers=h,json={'track':'personalized','acknowledge_override':True}).status_code==200
    content='第一节 声母。\n第二节 韵母。\nAcademic phonetics principles.'
    r=c.post('/api/documents/upload',headers=h,files={'file':('mytext.txt',content.encode('utf8'),'text/plain')})
    assert r.status_code==200,r.text
    did=r.json()['document_id']
    assert r.json()['extracted_chars']>=len(content)
    assert '声母' in c.get(f'/api/documents/{did}/pages/1').json()['page']['content']
    r=c.post(f'/api/documents/{did}/analyze',headers=h)
    assert r.status_code==503
    assert 'OPENAI_API_KEY' in r.json()['detail']
    assert c.get(f'/api/documents/{did}').json()['lessons']==[]

def test_pdf_docx_pptx_ocr_extraction(tmp_path):
    from app.extraction import extract
    import fitz
    from docx import Document
    from pptx import Presentation
    from PIL import Image,ImageDraw
    doc=Document();doc.add_heading('汉语语音',0);doc.add_paragraph('声母 和 韵母');wd=tmp_path/'book.docx';doc.save(wd)
    assert '声母' in extract(wd,'.docx')[0]['text']
    deck=Presentation();s=deck.slides.add_slide(deck.slide_layouts[1]);s.shapes.title.text='中文课';sp=tmp_path/'class.pptx';deck.save(sp)
    assert '中文' in extract(sp,'.pptx')[0]['text']
    pdf=fitz.open();p=pdf.new_page();p.insert_text((50,50),'University learning');pd=tmp_path/'book.pdf';pdf.save(pd)
    assert 'University' in extract(pd,'.pdf')[0]['text']
    img=Image.new('RGB',(900,250),'white');ImageDraw.Draw(img).text((30,80),'English phonetics',fill='black',stroke_width=0)
    ip=tmp_path/'scan.png';img.save(ip)
    assert 'English' in extract(ip,'.png')[0]['text']


def test_beginner_onboarding_and_diagnostic_track(client):
    c,_=client
    hdr=signup(c,'beginner@example.edu')
    first=c.get('/api/learning-path').json()
    assert first['onboarding_completed'] is False and first['can_upload'] is True
    r=c.post('/api/onboarding',headers=hdr,json={'prior_experience':'new','chinese_level':'Mới bắt đầu'})
    assert r.status_code==200 and r.json()['path']['track']=='foundation'
    # Beginners can upload documents immediately after login without finishing 4 lessons.
    assert c.post('/api/documents/upload',headers=hdr,files={'file':('test.txt',b'abc','text/plain')}).status_code==200
    sample=c.post('/api/documents/sample',headers=hdr).json()['document_id']
    path=c.get('/api/learning-path').json()
    assert path['foundation_document_id']==sample and len(path['foundation_lessons'])==4
    assert c.post('/api/learning-path/switch',headers=hdr,json={'track':'personalized'}).status_code==409
    assert c.post('/api/learning-path/switch',headers=hdr,json={'track':'personalized','acknowledge_override':True}).status_code==200
    assert c.get('/api/learning-path').json()['can_personalize'] is True
    assert c.post('/api/learning-path/switch',headers=hdr,json={'track':'foundation'}).status_code==200

    c.post('/api/auth/logout',headers=hdr)
    hdr=signup(c,'expert@example.edu')
    q=c.get('/api/onboarding/questions').json()['questions']
    answers=['m','Ghi âm đọc bằng chữ La-tinh','马 mǎ']
    assert len(q)==3 and 'answer' not in q[0]
    r=c.post('/api/onboarding',headers=hdr,json={'prior_experience':'experienced','diagnostic_answers':answers})
    assert r.json()['path']['track']=='personalized' and r.json()['path']['diagnostic_score']==3


def test_repeated_answer_does_not_falsify_mastery(client):
    c,_=client
    hdr=signup(c,'mastery@example.edu')
    did=c.post('/api/documents/sample',headers=hdr).json()['document_id']
    lid=c.get(f'/api/documents/{did}').json()['lessons'][0]['id']
    qs=c.get(f'/api/lessons/{lid}').json()['questions']
    for _ in range(5):
        answer=c.post(f"/api/questions/{qs[0]['id']}/answer",headers=hdr,json={'answer':'m'}).json()
        assert answer['status']=='in_progress' and answer['answered_distinct']==1
    for q,correct in zip(qs[1:],['Sai','声调']):
        answer=c.post(f"/api/questions/{q['id']}/answer",headers=hdr,json={'answer':correct}).json()
    assert answer['status']=='completed' and answer['score']==100

def test_two_specialized_lectures_are_real_offline_content(client):
    c,_=client
    hdr=signup(c,'specialist@example.edu')
    for topic,required in [('business','询盘'),('technical','设备')]:
        r=c.post(f'/api/documents/specialized/{topic}',headers=hdr)
        assert r.status_code==200,r.text
        did=r.json()['document_id']
        lessons=c.get(f'/api/documents/{did}').json()['lessons']
        assert len(lessons)==1
        detail=c.get(f'/api/lessons/{lessons[0]["id"]}').json()
        assert detail['is_demo'] and detail['lesson']['content']['concepts'][0]['zh']==required
        assert len(detail['questions'])==3 and 'answer' not in detail['questions'][0]
        assert c.post(f'/api/documents/specialized/{topic}',headers=hdr).json()['existing'] is True
    foundation=c.post('/api/documents/sample',headers=hdr).json()['document_id']
    assert len(c.get(f'/api/documents/{foundation}').json()['lessons'])==4
    assert c.get('/api/learning-path').json()['foundation_document_id']==foundation

def test_mastering_all_foundation_lessons_unlocks_documents(client):
    c,_=client
    hdr=signup(c,'graduated@example.edu')
    c.post('/api/onboarding',headers=hdr,json={'prior_experience':'new'})
    did=c.post('/api/documents/sample',headers=hdr).json()['document_id']
    lessons=c.get(f'/api/documents/{did}').json()['lessons']
    from app.demo import LESSON_DATA
    for l, data in zip(lessons,LESSON_DATA):
        questions=c.get(f"/api/lessons/{l['id']}").json()['questions']
        for question,source in zip(questions,data['questions']):
            response=c.post(f"/api/questions/{question['id']}/answer",headers=hdr,json={'answer':source[3]})
            assert response.status_code==200
        assert response.json()['status']=='completed'
    path=c.get('/api/learning-path').json()
    assert path['foundation_completed']==4 and path['foundation_finished'] and path['can_personalize']
    r=c.post('/api/documents/upload',headers=hdr,files={'file':('book.txt','汉语学习资料'.encode(),'text/plain')})
    assert r.status_code==200,r.text
