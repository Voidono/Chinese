import json
import os
import re
import secrets
import sqlite3
import uuid
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Optional, Literal

from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parent.parent
if os.getenv('SKIP_DOTENV', '').strip() != '1':
    load_dotenv(ROOT/'.env')
from fastapi import FastAPI, File, UploadFile, Request, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.sessions import SessionMiddleware
from .db import connect, init_db, UPLOAD_DIR
from .auth import hash_password, verify_password, require_user, check_csrf, login_session
from .extraction import extract, ALLOWED
from .ai import enabled, ai_status_snapshot, test_connection, analyze_document, generate_lesson, tutor_reply, grade_free_answer
from .demo import seed_sample
from .specialized_demo import seed_specialized, MODULES

app=FastAPI(title='My Chinese Tutor',version='3.1.0',docs_url='/developer/docs',redoc_url=None)
_secret=os.getenv('SESSION_SECRET') or secrets.token_urlsafe(48)
app.add_middleware(SessionMiddleware,secret_key=_secret,https_only=os.getenv('COOKIE_SECURE','false').lower()=='true',same_site='lax',max_age=60*60*24*14)

@app.middleware('http')
async def no_stale_frontend_cache(request: Request, call_next):
    response = await call_next(request)
    p = request.url.path
    if p == '/' or p.startswith('/static/') and (p.endswith('.js') or p.endswith('.css') or p.endswith('.html')):
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response

app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
from .hsk import router as hsk_router
app.include_router(hsk_router)
from .context_contrast import router as context_contrast_router
app.include_router(context_contrast_router)
init_db()

class AuthData(BaseModel):
    email:str=Field(min_length=5,max_length=200)
    password:str=Field(min_length=8,max_length=128)
    display_name:str=''
class ProfileData(BaseModel):
    display_name:str=Field(min_length=1,max_length=80)
    chinese_level:str=Field(max_length=80)
    english_level:str=Field(max_length=80)
    learning_goal:str=Field(max_length=220)
    pace:str=Field(max_length=40)
    minutes_per_day:int=Field(ge=5,le=300)
    preferred_language:Literal['vi','zh','en']='vi'
    beginner_mode:bool=True
class AnswerData(BaseModel):
    answer:str=Field(min_length=1,max_length=2500)
class ChatData(BaseModel):
    doc_id:int
    lesson_id:Optional[int]=None
    mode:Literal['teach','beginner','translate','page','exam','test','ask']='ask'
    question:str=Field(min_length=1,max_length=3000)
    page:Optional[int]=None
class VocabChange(BaseModel):
    is_saved:Optional[bool]=None
    is_difficult:Optional[bool]=None
class ReviewData(BaseModel):
    rating:Literal['again','hard','good','easy']

# Server marks the diagnostic. Correct answers are not supplied to the browser.
# These three checks establish whether an experienced learner can skip foundations.
DIAGNOSTIC = [
    ('Trong mā, phần nào là 声母 (phụ âm đầu)?',['m','a','ā','Không có'],'m'),
    ('Pinyin dùng để làm gì?',['Ghi âm đọc bằng chữ La-tinh','Thay thế ngữ pháp','Chỉ chữ Hán cổ','Dịch sang tiếng Việt'],'Ghi âm đọc bằng chữ La-tinh'),
    ('Từ nào có nghĩa là ngựa?',['妈 mā','马 mǎ','骂 mà','麻 má'],'马 mǎ')
]

class OnboardingData(BaseModel):
    chinese_level: str = Field(default='Mới bắt đầu', max_length=80)
    learning_goal: str = Field(default='Xây nền tiếng Trung', max_length=220)
    minutes_per_day: int = Field(default=25, ge=5, le=300)
    prior_experience: Literal['new','experienced'] = 'new'
    diagnostic_answers: list[str] = Field(default_factory=list, max_length=3)

class TrackData(BaseModel):
    track: Literal['foundation','personalized']
    acknowledge_override: bool = False

def rowobj(r): return dict(r) if r else None

def own_doc(db,uid,did):
    doc=db.execute('SELECT * FROM documents WHERE id=? AND user_id=?',(did,uid)).fetchone()
    if not doc: raise HTTPException(404,'Không tìm thấy tài liệu.')
    return doc

def own_lesson(db,uid,lid):
    lesson=db.execute('SELECT * FROM lessons WHERE id=? AND user_id=?',(lid,uid)).fetchone()
    if not lesson: raise HTTPException(404,'Không tìm thấy bài học.')
    return lesson

def load_json(s,fallback):
    try: return json.loads(s) if s else fallback
    except (ValueError,TypeError): return fallback

def lesson_card(r, db=None,uid=None):
    d=dict(r)
    for k in ('objectives_json','prerequisites_json','content_json'):
        d[k.removesuffix('_json')]=load_json(d.pop(k),None if k=='content_json' else [])
    if db is not None and uid is not None:
        p=db.execute('SELECT status,score FROM lesson_progress WHERE lesson_id=? AND user_id=?',(d['id'],uid)).fetchone()
        d['status']=p['status'] if p else 'not_started';d['score']=p['score'] if p else 0
    return d

def question_card(r):
    d=dict(r)
    d['options']=load_json(d.pop('options_json'),[])
    d.pop('answer',None);d.pop('explanation',None)
    return d

def pages_for(db,did,start=None,end=None):
    if start is None:
        return [dict(x) for x in db.execute('SELECT page_number,content,extraction_method FROM document_pages WHERE doc_id=? ORDER BY page_number',(did,))]
    return [dict(x) for x in db.execute('SELECT page_number,content,extraction_method FROM document_pages WHERE doc_id=? AND page_number BETWEEN ? AND ? ORDER BY page_number',(did,max(1,start),max(1,end)))]

def userprofile(row):
    d=dict(row)
    for k in ('id','email','display_name','chinese_level','english_level','learning_goal','pace','minutes_per_day','preferred_language','beginner_mode','created_at','onboarding_completed','learning_track','diagnostic_score'):
        pass
    return {k:(bool(d[k]) if k in ('beginner_mode','onboarding_completed') else d[k]) for k in ('id','email','display_name','chinese_level','english_level','learning_goal','pace','minutes_per_day','preferred_language','beginner_mode','created_at','onboarding_completed','learning_track','diagnostic_score')}

@app.get('/')
def home(): return FileResponse(ROOT/'static'/'index.html')

@app.get('/api/config')
def config():
    snap=ai_status_snapshot()
    return {
        **snap,
        'max_upload_mb':int(os.getenv('MAX_UPLOAD_MB','15')),
        'supported_types':sorted(ALLOWED),
        'app_name':'My Chinese Tutor',
    }

@app.post('/api/ai/test')
def test_ai_connection(uid:int=Depends(require_user),_=Depends(check_csrf)):
    snap=test_connection()
    return {'ok':bool(snap.get('ai_verified')),**snap}

@app.post('/api/auth/register')
def register(payload:AuthData, request:Request):
    email=payload.email.strip().lower()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):raise HTTPException(422,'Email không hợp lệ.')
    name=payload.display_name.strip()[:80] or email.split('@')[0]
    with connect() as db:
        try:
            row=db.execute('INSERT INTO users(email,password_hash,display_name) VALUES (?,?,?)',(email,hash_password(payload.password),name))
            uid=row.lastrowid
            db.commit()
        except sqlite3.IntegrityError: raise HTTPException(409,'Email đã được sử dụng.')
    login_session(request,uid)
    return {'ok':True,'csrf':request.session['csrf']}

@app.post('/api/auth/login')
def login(payload:AuthData, request:Request):
    with connect() as db:
        row=db.execute('SELECT id,password_hash FROM users WHERE email=?',(payload.email.strip().lower(),)).fetchone()
        if not row or not verify_password(row['password_hash'],payload.password):
            raise HTTPException(401,'Email hoặc mật khẩu không đúng.')
        uid=row['id']
    login_session(request,uid)
    return {'ok':True,'csrf':request.session['csrf']}

@app.get('/api/me')
def me(request:Request):
    uid=request.session.get('uid')
    if not uid: return {'user':None}
    with connect() as db: row=db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    return {'user':userprofile(row) if row else None,'csrf':request.session.get('csrf')}

def path_status(db, uid, user=None):
    user=user or db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    # Four editorially curated, stable lessons are the required foundation.
    sample=db.execute('SELECT id FROM documents WHERE user_id=? AND filename=? AND is_demo=1 ORDER BY id LIMIT 1',(uid,'tai-lieu-hoc-thu.txt')).fetchone()
    did=sample['id'] if sample else None
    lessons=[]
    if did:
        lessons=[dict(r) for r in db.execute("SELECT l.id,l.title,l.zh_title,l.position,COALESCE(p.status,'not_started') status,COALESCE(p.score,0) score FROM lessons l LEFT JOIN lesson_progress p ON p.lesson_id=l.id AND p.user_id=? WHERE l.doc_id=? ORDER BY l.position",(uid,did))]
    mastered=sum(x['status']=='completed' for x in lessons)
    foundation_finished=len(lessons)>=4 and mastered>=4
    can_personalize=(user['learning_track']=='personalized' or foundation_finished)
    return {'onboarding_completed':bool(user['onboarding_completed']),
            'track':user['learning_track'],'diagnostic_score':user['diagnostic_score'],
            'foundation_document_id':did,'foundation_lessons':lessons,
            'foundation_completed':mastered,'foundation_total':4,
            'foundation_finished':foundation_finished,'can_personalize':can_personalize,
            'can_upload':True,
            'recommended_lesson_id':next((x['id'] for x in lessons if x['status']!='completed'),lessons[0]['id'] if lessons else None)}

@app.get('/api/learning-path')
def learning_path(uid:int=Depends(require_user)):
    with connect() as db:
        return path_status(db,uid)

@app.get('/api/onboarding/questions')
def diagnostic_questions(uid:int=Depends(require_user)):
    return {'questions':[{'prompt':prompt,'options':options} for prompt,options,_ in DIAGNOSTIC]}

@app.post('/api/onboarding')
def complete_onboarding(payload:OnboardingData,uid:int=Depends(require_user),_=Depends(check_csrf)):
    if payload.prior_experience=='experienced' and len(payload.diagnostic_answers)!=len(DIAGNOSTIC):
        raise HTTPException(422,'Hãy làm đủ 3 câu đầu vào để chọn lộ trình cá nhân hóa.')
    score=sum(payload.diagnostic_answers[i]==answer for i,(*_,answer) in enumerate(DIAGNOSTIC) if i<len(payload.diagnostic_answers)) if payload.prior_experience=='experienced' else 0
    track='personalized' if score>=2 and payload.prior_experience=='experienced' else 'foundation'
    note=('Bạn đã có nền tảng ban đầu; có thể nạp tài liệu học chuyên ngành.' if track=='personalized' else
          'Bắt đầu từ 4 bài nền tảng ngữ âm. Bạn có thể đổi lộ trình thủ công trong Cài đặt.')
    with connect() as db:
        db.execute('UPDATE users SET chinese_level=?,learning_goal=?,minutes_per_day=?,onboarding_completed=1,learning_track=?,diagnostic_score=?,beginner_mode=? WHERE id=?',
                   (payload.chinese_level,payload.learning_goal,payload.minutes_per_day,track,score,int(track=='foundation'),uid))
        db.commit()
        status=path_status(db,uid)
    return {'ok':True,'note':note,'path':status}

@app.post('/api/learning-path/switch')
def switch_path(payload:TrackData,uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        path=path_status(db,uid)
        if payload.track=='personalized' and not (path['foundation_finished'] or path['diagnostic_score']>=2 or payload.acknowledge_override):
            raise HTTPException(409,'Để bỏ qua lộ trình nền tảng, hãy xác nhận lựa chọn chuyển lộ trình.')
        db.execute('UPDATE users SET learning_track=?,onboarding_completed=1 WHERE id=?',(payload.track,uid))
        db.commit()
        return {'ok':True,'path':path_status(db,uid)}

@app.post('/api/auth/logout')
def logout(request:Request,uid:int=Depends(require_user),_=Depends(check_csrf)):
    request.session.clear()
    return {'ok':True}

@app.patch('/api/settings')
def settings(payload:ProfileData,uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        db.execute('UPDATE users SET display_name=?,chinese_level=?,english_level=?,learning_goal=?,pace=?,minutes_per_day=?,preferred_language=?,beginner_mode=? WHERE id=?',
                   (payload.display_name,payload.chinese_level,payload.english_level,payload.learning_goal,payload.pace,payload.minutes_per_day,payload.preferred_language,int(payload.beginner_mode),uid))
        db.commit()
    return {'ok':True}

@app.get('/api/documents')
def list_docs(uid:int=Depends(require_user)):
    with connect() as db:
        docs=[dict(r) for r in db.execute('SELECT id,filename,title,ext,size,is_demo,status,page_count,extracted_chars,analysis_note,created_at FROM documents WHERE user_id=? ORDER BY id DESC',(uid,))]
        for d in docs:
            d['lessons_count']=db.execute('SELECT count(*) FROM lessons WHERE doc_id=?',(d['id'],)).fetchone()[0]
    return {'documents':docs}

@app.post('/api/documents/upload')
async def upload(file:UploadFile=File(...),uid:int=Depends(require_user),_=Depends(check_csrf)):
    name=Path(file.filename or '').name[:180]
    ext=Path(name).suffix.lower()
    if ext not in ALLOWED:raise HTTPException(415,'Chỉ hỗ trợ PDF, DOCX, PPTX, TXT, JPG, PNG.')
    size_max=int(os.getenv('MAX_UPLOAD_MB','15'))*1024*1024
    target=UPLOAD_DIR/f'{uuid.uuid4().hex}{ext}'
    size=0
    try:
        with target.open('wb') as out:
            while chunk:=await file.read(1024*1024):
                size+=len(chunk)
                if size>size_max: raise HTTPException(413,f'Tệp vượt quá {size_max//(1024*1024)} MB.')
                out.write(chunk)
        if not size:raise HTTPException(422,'Tệp rỗng.')
        try: pages=extract(target,ext,use_multimodal=True)
        except Exception as exc:
            raise HTTPException(422,f'Không đọc được tài liệu: {str(exc)[:180]}')
        chars=sum(len(p['text']) for p in pages)
        used_vision=any(p.get('method')=='gemini_vision' for p in pages)
        note=(
            'Nội dung đã trích xuất. Cần cấu hình API AI để phân tích thành lộ trình.'
            if not enabled()
            else (
                'Đã trích xuất đa phương thức bằng Gemini Vision (hỗ trợ PDF scan/ảnh). Sẵn sàng tạo lộ trình học bằng AI.'
                if used_vision
                else 'Sẵn sàng tạo lộ trình học bằng AI.'
            )
        )
        with connect() as db:
            c=db.execute('INSERT INTO documents(user_id,filename,title,ext,size,stored_path,status,page_count,extracted_chars,analysis_note) VALUES (?,?,?,?,?,?,\'extracted\',?,?,?)',
                         (uid,name,Path(name).stem,ext,size,str(target),len(pages),chars,note))
            did=c.lastrowid
            db.executemany('INSERT INTO document_pages(doc_id,page_number,content,extraction_method) VALUES (?,?,?,?)',[(did,p['page'],p['text'],p['method']) for p in pages])
            db.commit()
        return {'document_id':did,'page_count':len(pages),'extracted_chars':chars,'needs_analysis':True}
    except Exception:
        target.unlink(missing_ok=True)
        raise
    finally:
        await file.close()

@app.post('/api/documents/sample')
def sample(uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        old=db.execute('SELECT id FROM documents WHERE user_id=? AND filename=? AND is_demo=1 ORDER BY id DESC LIMIT 1',(uid,'tai-lieu-hoc-thu.txt')).fetchone()
        if old:return {'document_id':old['id'],'existing':True}
        did=seed_sample(db,uid)
    return {'document_id':did,'existing':False}

@app.post('/api/documents/specialized/{topic}')
def specialized_sample(topic:str,uid:int=Depends(require_user),_=Depends(check_csrf)):
    if topic not in MODULES:raise HTTPException(404,'Chuyên ngành không có trong bộ demo.')
    with connect() as db:
        did,existing=seed_specialized(db,uid,topic)
    return {'document_id':did,'existing':existing,'topic':topic}

@app.get('/api/documents/{did}')
def get_doc(did:int,uid:int=Depends(require_user)):
    with connect() as db:
        d=own_doc(db,uid,did)
        lessons=[lesson_card(r,db,uid) for r in db.execute('SELECT * FROM lessons WHERE doc_id=? AND user_id=? ORDER BY position',(did,uid))]
        deless=dict(d); deless.pop('stored_path',None)
    return {'document':deless,'lessons':lessons}

@app.get('/api/documents/{did}/pages/{number}')
def get_page(did:int,number:int,uid:int=Depends(require_user)):
    with connect() as db:
        doc=own_doc(db,uid,did)
        p=db.execute('SELECT page_number,content,extraction_method FROM document_pages WHERE doc_id=? AND page_number=?',(did,number)).fetchone()
        if not p:raise HTTPException(404,'Không tìm thấy trang/phần này.')
    return {'page':dict(p),'is_demo':bool(doc['is_demo']),'source_note':'DOCX/TXT: số phần tự chia, không phải số trang in.' if doc['ext'] in ('.docx','.txt') else ''}

@app.post('/api/documents/{did}/analyze')
def analyze(did:int,uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        doc=own_doc(db,uid,did)
        if doc['is_demo']:raise HTTPException(409,'Tài liệu học thử đã có lộ trình.')
        if db.execute('SELECT count(*) FROM lessons WHERE doc_id=?',(did,)).fetchone()[0]:
            raise HTTPException(409,'Tài liệu đã có lộ trình. Không tự động ghi đè tiến độ.')
        pages=pages_for(db,did)
    outline=analyze_document(pages,doc['filename'])
    with connect() as db:
        own_doc(db,uid,did)
        if db.execute('SELECT count(*) FROM lessons WHERE doc_id=?',(did,)).fetchone()[0]:raise HTTPException(409,'Lộ trình đã được tạo bởi yêu cầu khác.')
        db.execute("UPDATE documents SET title=?,status='ready',analysis_note=? WHERE id=?",(outline['title'][:200],outline['note'][:500],did))
        for i,l in enumerate(outline['lessons'],1):
            db.execute('INSERT INTO lessons(user_id,doc_id,position,title,zh_title,page_start,page_end,objectives_json,prerequisites_json,origin) VALUES (?,?,?,?,?,?,?,?,?,\'ai\')',
                       (uid,did,i,str(l.get('title') or f'Bài {i}')[:180],str(l.get('zh_title') or '')[:150],l['page_start'],l['page_end'],json.dumps(l.get('objectives') or [],ensure_ascii=False),json.dumps(l.get('prerequisites') or [],ensure_ascii=False)))
        db.commit()
    return {'ok':True,'lesson_count':len(outline['lessons']),'note':outline['note']}

@app.get('/api/lessons/{lid}')
def get_lesson(lid:int,uid:int=Depends(require_user)):
    with connect() as db:
        l=own_lesson(db,uid,lid)
        lesson=lesson_card(l,db,uid)
        questions=[question_card(r) for r in db.execute('SELECT * FROM questions WHERE lesson_id=? AND user_id=? ORDER BY id',(lid,uid))]
        doc=own_doc(db,uid,l['doc_id'])
    return {'lesson':lesson,'questions':questions,'is_demo':bool(doc['is_demo'])}

@app.post('/api/lessons/{lid}/generate')
def generate(lid:int,uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        l=own_lesson(db,uid,lid)
        if l['content_json']: return {'ok':True,'already_generated':True}
        pages=pages_for(db,l['doc_id'],l['page_start'],l['page_end'])
        if not pages:raise HTTPException(422,'Bài học chưa có đoạn nguồn đủ để đọc.')
    result=generate_lesson(l,pages)
    content=result['content']
    valid_pages={p['page_number'] for p in pages}
    with connect() as db:
        own_lesson(db,uid,lid)
        current=db.execute('SELECT content_json FROM lessons WHERE id=?',(lid,)).fetchone()['content_json']
        if current:raise HTTPException(409,'Bài đã được tạo ở yêu cầu khác.')
        db.execute('UPDATE lessons SET content_json=? WHERE id=?',(json.dumps(content,ensure_ascii=False),lid))
        for x in result.get('questions',[])[:10]:
            if not isinstance(x,dict):continue
            kind=x.get('kind') if x.get('kind') in ('mcq','true_false','fill','short','matching','ordering','translation','correction','writing','application') else 'short'
            options=x.get('options') if isinstance(x.get('options'),list) else []
            answer=str(x.get('answer','')).strip()
            if not answer or not str(x.get('prompt','')).strip():continue
            if kind in ('mcq','true_false') and answer not in options:continue
            pg=x.get('source_page');pg=pg if isinstance(pg,int) and pg in valid_pages else None
            db.execute('INSERT INTO questions(user_id,doc_id,lesson_id,kind,prompt,options_json,answer,explanation,difficulty,source_page,concept) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                       (uid,l['doc_id'],lid,kind,str(x.get('prompt'))[:1600],json.dumps(options[:6],ensure_ascii=False),answer[:750],str(x.get('explanation',''))[:1500],max(1,min(5,int(x.get('difficulty') or 1))),pg,str(x.get('concept') or '')[:130]))
        for v in result.get('vocabulary',[])[:25]:
            if not isinstance(v,dict) or not str(v.get('term','')).strip():continue
            pg=v.get('source_page');pg=pg if isinstance(pg,int) and pg in valid_pages else None
            db.execute('INSERT OR IGNORE INTO vocabulary(user_id,doc_id,lesson_id,term,pinyin,meaning_vi,meaning_en,part_of_speech,context,example_zh,example_vi,collocations_json,confused_with,source_page) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                       (uid,l['doc_id'],lid,str(v.get('term'))[:90],str(v.get('pinyin') or '')[:90],str(v.get('meaning_vi') or '')[:240],str(v.get('meaning_en') or '')[:240],str(v.get('part_of_speech') or '')[:80],str(v.get('context') or '')[:700],str(v.get('example_zh') or '')[:700],str(v.get('example_vi') or '')[:700],json.dumps(v.get('collocations') or [],ensure_ascii=False),str(v.get('confused_with') or '')[:400],pg))
        for v in result.get('grammar',[])[:12]:
            if not isinstance(v,dict) or not str(v.get('structure','')).strip():continue
            pg=v.get('source_page');pg=pg if isinstance(pg,int) and pg in valid_pages else None
            db.execute('INSERT OR IGNORE INTO grammar(user_id,doc_id,lesson_id,structure,meaning,formation,usage,avoid,examples_json,comparison,mistakes,source_page) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',
                       (uid,l['doc_id'],lid,str(v['structure'])[:250],str(v.get('meaning') or '')[:600],str(v.get('formation') or '')[:700],str(v.get('usage') or '')[:1000],str(v.get('avoid') or '')[:600],json.dumps(v.get('examples') or [],ensure_ascii=False),str(v.get('comparison') or '')[:1000],str(v.get('mistakes') or '')[:900],pg))
        db.commit()
    return {'ok':True,'created':True}

@app.post('/api/questions/{qid}/answer')
def answer_question(qid:int,payload:AnswerData,uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        q=db.execute('SELECT * FROM questions WHERE id=? AND user_id=?',(qid,uid)).fetchone()
        if not q:raise HTTPException(404,'Không tìm thấy câu hỏi.')
        kind=q['kind']; user_answer=payload.answer.strip(); correct_answer=q['answer']
    if kind in ('mcq','true_false'):
        correct=(user_answer==correct_answer)
        feedback=('Chính xác! ' if correct else 'Chưa đúng. ')+q['explanation']
    elif enabled():
        correct,feedback=grade_free_answer(q,user_answer)
    else:
        correct=re.sub(r'\s+','',user_answer.casefold())==re.sub(r'\s+','',correct_answer.casefold())
        feedback=('Đúng theo đáp án đã lưu. ' if correct else 'Cần xem lại. ')+q['explanation']+' (Chấm khớp văn bản vì chưa kết nối AI.)'
    with connect() as db:
        db.execute('INSERT INTO attempts(user_id,question_id,answer,is_correct,feedback) VALUES (?,?,?,?,?)',(uid,qid,user_answer,int(correct),feedback))
        stats=db.execute("""SELECT count(*) total, sum(is_correct) correct FROM attempts
                          WHERE id IN (SELECT max(a.id) FROM attempts a JOIN questions q ON q.id=a.question_id
                            WHERE a.user_id=? AND q.lesson_id=? GROUP BY a.question_id)""",(uid,q['lesson_id'])).fetchone()
        score=round(100*(stats['correct'] or 0)/stats['total']) if stats['total'] else 0
        question_total=db.execute('SELECT count(*) FROM questions WHERE lesson_id=? AND user_id=?',(q['lesson_id'],uid)).fetchone()[0]
        # Mastery requires an attempt on every distinct question, not repeated guessing.
        status='completed' if question_total>=3 and stats['total']>=question_total and score>=70 else 'in_progress'
        db.execute("INSERT INTO lesson_progress(user_id,lesson_id,status,score) VALUES (?,?,?,?) ON CONFLICT(user_id,lesson_id) DO UPDATE SET status=excluded.status,score=excluded.score,updated_at=CURRENT_TIMESTAMP",(uid,q['lesson_id'],status,score))
        mistake_count=db.execute('SELECT count(*) FROM attempts a JOIN questions q ON q.id=a.question_id WHERE a.user_id=? AND q.lesson_id=? AND q.concept=? AND a.is_correct=0',(uid,q['lesson_id'],q['concept'])).fetchone()[0]
        db.commit()
    return {'correct':bool(correct),'correct_answer':correct_answer,'feedback':feedback,'score':score,'status':status,
            'answered_distinct':stats['total'],'question_total':question_total,
            'remedial':('Bạn đang gặp lại khó khăn với chủ đề '+q['concept']+'. Hãy mở chế độ “Giải thích như người mới” để học lại từ gốc.' if mistake_count>=2 else None)}

@app.post('/api/lessons/{lid}/continue')
def continue_lesson(lid:int,uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        own_lesson(db,uid,lid)
        db.execute("INSERT INTO lesson_progress(user_id,lesson_id,status) VALUES (?,?,'skipped') ON CONFLICT(user_id,lesson_id) DO UPDATE SET status='skipped',updated_at=CURRENT_TIMESTAMP",(uid,lid))
        db.commit()
    return {'ok':True,'status':'skipped'}

@app.get('/api/vocabulary')
def vocabulary(doc_id:Optional[int]=None,search:str='',difficult:bool=False,due:bool=False,uid:int=Depends(require_user)):
    sql='SELECT v.*,d.title document_title FROM vocabulary v JOIN documents d ON v.doc_id=d.id WHERE v.user_id=?'; params=[uid]
    if doc_id:sql+=' AND v.doc_id=?';params.append(doc_id)
    if search:sql+=' AND (v.term LIKE ? OR v.pinyin LIKE ? OR v.meaning_vi LIKE ?)';params.extend([f'%{search[:80]}%']*3)
    if difficult:sql+=' AND v.is_difficult=1'
    if due:sql+=' AND v.next_review<=? AND v.is_saved=1';params.append(date.today().isoformat())
    sql+=' ORDER BY v.is_difficult DESC,v.id DESC LIMIT 400'
    with connect() as db: items=[dict(r) for r in db.execute(sql,params)]
    for x in items:x['collocations']=load_json(x.pop('collocations_json'),[])
    return {'vocabulary':items}

@app.patch('/api/vocabulary/{vid}')
def edit_vocab(vid:int,payload:VocabChange,uid:int=Depends(require_user),_=Depends(check_csrf)):
    fields=[]; vals=[]
    if payload.is_saved is not None: fields.append('is_saved=?');vals.append(int(payload.is_saved))
    if payload.is_difficult is not None: fields.append('is_difficult=?');vals.append(int(payload.is_difficult))
    if not fields:return {'ok':True}
    with connect() as db:
        if not db.execute('SELECT 1 FROM vocabulary WHERE id=? AND user_id=?',(vid,uid)).fetchone():raise HTTPException(404,'Không tìm thấy từ.')
        db.execute(f"UPDATE vocabulary SET {','.join(fields)} WHERE id=? AND user_id=?",(*vals,vid,uid))
        db.commit()
    return {'ok':True}

@app.post('/api/vocabulary/{vid}/review')
def review(vid:int,payload:ReviewData,uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        card=db.execute('SELECT * FROM vocabulary WHERE id=? AND user_id=?',(vid,uid)).fetchone()
        if not card:raise HTTPException(404,'Không tìm thấy thẻ.')
        interval=int(card['interval_days']); reps=int(card['repetitions']); ease=float(card['ease']); rating=payload.rating
        # SM-2-inspired four-button scheduler
        if rating=='again': reps=0;interval=0;ease=max(1.3,ease-0.2);next_date=date.today()
        elif rating=='hard':reps+=1;interval=max(1,round(interval*1.2));ease=max(1.3,ease-0.15);next_date=date.today()+timedelta(days=interval)
        elif rating=='good':reps+=1;interval=(1 if reps==1 else 3 if reps==2 else max(1,round(interval*ease)));next_date=date.today()+timedelta(days=interval)
        else:reps+=1;ease=min(3.2,ease+0.15);interval=(3 if reps==1 else max(4,round(max(1,interval)*ease*1.3)));next_date=date.today()+timedelta(days=interval)
        db.execute('UPDATE vocabulary SET repetitions=?,interval_days=?,ease=?,next_review=? WHERE id=? AND user_id=?',(reps,interval,ease,next_date.isoformat(),vid,uid));db.commit()
    return {'ok':True,'next_review':next_date.isoformat(),'interval_days':interval}

@app.get('/api/grammar')
def grammar(doc_id:Optional[int]=None,uid:int=Depends(require_user)):
    sql='SELECT g.*,d.title document_title FROM grammar g JOIN documents d ON g.doc_id=d.id WHERE g.user_id=?';params=[uid]
    if doc_id:sql+=' AND g.doc_id=?';params.append(doc_id)
    sql+=' ORDER BY g.id DESC'
    with connect() as db: items=[dict(r) for r in db.execute(sql,params)]
    for x in items:x['examples']=load_json(x.pop('examples_json'),[])
    return {'grammar':items}

@app.get('/api/tutor/history')
def history(doc_id:int,uid:int=Depends(require_user)):
    with connect() as db:
        own_doc(db,uid,doc_id)
        messages=[dict(r) for r in db.execute('SELECT role,content,mode,created_at FROM chat_messages WHERE user_id=? AND doc_id=? ORDER BY id DESC LIMIT 60',(uid,doc_id))]
    return {'messages':list(reversed(messages))}

@app.post('/api/tutor/chat')
def tutor_chat(payload:ChatData,uid:int=Depends(require_user),_=Depends(check_csrf)):
    with connect() as db:
        doc=own_doc(db,uid,payload.doc_id)
        lesson=None
        if payload.lesson_id:
            lesson=own_lesson(db,uid,payload.lesson_id)
            if lesson['doc_id']!=payload.doc_id:raise HTTPException(400,'Bài học không thuộc tài liệu đã chọn.')
        if payload.page:
            pages=pages_for(db,payload.doc_id,payload.page,payload.page)
            if not pages:raise HTTPException(404,'Không tìm thấy trang đó.')
        elif lesson:pages=pages_for(db,payload.doc_id,lesson['page_start'],lesson['page_end'])
        else:
            all_pages=pages_for(db,payload.doc_id)
            # Keyword matching for Chinese / English, useful for long documents.
            terms=re.findall(r'[\u4e00-\u9fff]{2,}|[a-zA-Z]{3,}',payload.question.lower())[:20]
            scored=sorted(all_pages,key=lambda p:sum(3 if t in p['content'].lower() else 0 for t in terms),reverse=True)
            pages=sorted(scored[:5],key=lambda p:p['page_number'])
        if not pages:raise HTTPException(422,'Chưa có đoạn nguồn để trả lời.')
        msgs=[dict(x) for x in db.execute('SELECT role,content FROM chat_messages WHERE user_id=? AND doc_id=? ORDER BY id DESC LIMIT 8',(uid,payload.doc_id))]
        user=db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    reply=tutor_reply(pages,payload.question,payload.mode,list(reversed(msgs)),userprofile(user))
    with connect() as db:
        db.execute('INSERT INTO chat_messages(user_id,doc_id,lesson_id,role,content,mode) VALUES (?,?,?,?,?,?)',(uid,payload.doc_id,payload.lesson_id,'user',payload.question,payload.mode))
        db.execute('INSERT INTO chat_messages(user_id,doc_id,lesson_id,role,content,mode) VALUES (?,?,?,?,?,?)',(uid,payload.doc_id,payload.lesson_id,'assistant',reply['answer'],payload.mode))
        db.commit()
    return {'reply':reply['answer'],'citations':reply['citations']}

@app.get('/api/progress')
def progress(uid:int=Depends(require_user)):
    with connect() as db:
        count=lambda sql:db.execute(sql,(uid,)).fetchone()[0]
        docs=count('SELECT count(*) FROM documents WHERE user_id=?')
        lessons=count('SELECT count(*) FROM lessons WHERE user_id=?')
        complete=count("SELECT count(*) FROM lesson_progress WHERE user_id=? AND status='completed'")
        words=count('SELECT count(*) FROM vocabulary WHERE user_id=? AND is_saved=1')
        due=db.execute('SELECT count(*) FROM vocabulary WHERE user_id=? AND is_saved=1 AND next_review<=?',(uid,date.today().isoformat())).fetchone()[0]
        grammar_count=count('SELECT count(*) FROM grammar WHERE user_id=?')
        attempts=db.execute('SELECT count(*) total,sum(is_correct) correct FROM attempts WHERE user_id=?',(uid,)).fetchone()
        weak=[dict(r) for r in db.execute('SELECT q.concept,count(*) mistakes FROM attempts a JOIN questions q ON a.question_id=q.id WHERE a.user_id=? AND a.is_correct=0 AND q.concept != \'\' GROUP BY q.concept ORDER BY mistakes DESC LIMIT 6',(uid,))]
        series=[dict(r) for r in db.execute("SELECT substr(created_at,1,10) day,count(*) count FROM attempts WHERE user_id=? GROUP BY substr(created_at,1,10) ORDER BY day DESC LIMIT 14",(uid,))]
        books=[dict(r) for r in db.execute("SELECT d.id,d.title,d.is_demo,count(l.id) lessons,count(p.lesson_id) progressed,sum(CASE WHEN p.status='completed' THEN 1 ELSE 0 END) completed FROM documents d LEFT JOIN lessons l ON d.id=l.doc_id LEFT JOIN lesson_progress p ON p.lesson_id=l.id AND p.user_id=d.user_id WHERE d.user_id=? GROUP BY d.id ORDER BY d.id DESC",(uid,))]
        last=db.execute("SELECT l.id,l.title,l.doc_id,p.status,p.score FROM lesson_progress p JOIN lessons l ON l.id=p.lesson_id WHERE p.user_id=? ORDER BY p.updated_at DESC LIMIT 1",(uid,)).fetchone()
    total=attempts['total'] or 0
    return {'documents':docs,'lessons':lessons,'completed_lessons':complete,'vocabulary':words,'grammar':grammar_count,'due':due,
            'attempts':total,'accuracy':round(100*(attempts['correct'] or 0)/total) if total else 0,
            'weak_concepts':weak,'activity':list(reversed(series)),'books':books,'last_lesson':dict(last) if last else None}
