import json
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, StrictInt
from .auth import require_user, check_csrf
from .db import connect
from .hsk1_seed import SOURCE_ROOT

router=APIRouter(prefix='/api/hsk',dependencies=[Depends(require_user)])

def course_lessons(db, uid, level):
    if level not in range(1,5):
        raise HTTPException(404,'Không có cấp HSK này.')
    rows=db.execute('''SELECT l.number,l.title,count(r.quiz) attempted,coalesce(sum(r.passed),0) passed
        FROM hsk_lessons l LEFT JOIN hsk_results r ON r.level=l.level AND r.number=l.number AND r.user_id=?
        WHERE l.level=? GROUP BY l.level,l.number ORDER BY l.number''',(uid,level))
    return [dict(row) for row in rows]

def get_lesson(db,level,number):
    row=db.execute('SELECT body FROM hsk_lessons WHERE level=? AND number=?',(level,number)).fetchone()
    if not row:
        raise HTTPException(404,'Bài học chưa được nhập.')
    return json.loads(row['body'])

@router.get('')
def catalog(uid=Depends(require_user)):
    with connect() as db:
        courses=[]
        for level in range(1,5):
            lessons=course_lessons(db,uid,level)
            courses.append(dict(level=level,total=len(lessons),completed=sum(l['passed']==3 for l in lessons)))
        return courses

@router.get('/{level}')
def course(level:int,uid=Depends(require_user)):
    with connect() as db:
        return course_lessons(db,uid,level)

@router.get('/{level}/{number}')
def lesson(level:int,number:int,uid=Depends(require_user)):
    with connect() as db:
        item=get_lesson(db,level,number)
        item['total_lessons']=db.execute('SELECT count(*) FROM hsk_lessons WHERE level=?',(level,)).fetchone()[0]
        for quiz in item.get('quizzes',[]):
            for question in quiz:
                question.pop('correct',None)
                question.pop('explanation',None)
        for i,picture in enumerate(item.get('speaking',[])):
            picture['url']=f'/api/hsk/{level}/{number}/images/{i}'
            picture.pop('file',None)
        rows=db.execute('SELECT quiz,answers,score,passed FROM hsk_results WHERE user_id=? AND level=? AND number=?',(uid,level,number))
        item['results']={r['quiz']:dict(answers=json.loads(r['answers']),score=r['score'],passed=r['passed']) for r in rows}
        state=db.execute('SELECT last_section FROM hsk_lesson_state WHERE user_id=? AND level=? AND number=?',(uid,level,number)).fetchone()
        item['last_section']=state['last_section'] if state else 'vocabulary'
        saves=db.execute('SELECT word_index FROM hsk_saved_vocabulary WHERE user_id=? AND level=? AND number=?',(uid,level,number)).fetchall()
        item['saved_words']=[r['word_index'] for r in saves]
    return item

@router.get('/{level}/{number}/images/{position}')
def image(level:int,number:int,position:int):
    with connect() as db:
        row=db.execute('SELECT mime,content FROM hsk_images WHERE level=? AND number=? AND position=?',(level,number,position)).fetchone()
    if not row:
        raise HTTPException(404,'Không tìm thấy ảnh.')
    return Response(row['content'],media_type=row['mime'])

class Submission(BaseModel):
    answers:list[StrictInt]

@router.post('/{level}/{number}/quiz/{quiz}',dependencies=[Depends(check_csrf)])
def submit(level:int,number:int,quiz:int,payload:Submission,uid=Depends(require_user)):
    with connect() as db:
        quizzes=get_lesson(db,level,number)['quizzes']
        if quiz not in range(1,4):
            raise HTTPException(404,'Không tìm thấy quiz.')
        questions=quizzes[quiz-1]
        answers=payload.answers
        if len(answers)!=len(questions) or any(not 0<=a<len(q['options']) for a,q in zip(answers,questions)):
            raise HTTPException(422,'Cần chọn một đáp án hợp lệ cho mỗi câu.')
        score=sum(a==q['correct'] for a,q in zip(answers,questions))
        feedback=[dict(correct=q['correct'],selected=a,ok=(a==q['correct']),explanation=q['explanation']) for a,q in zip(answers,questions)]
        db.execute('''INSERT INTO hsk_results VALUES(?,?,?,?,?,?,?)
          ON CONFLICT(user_id,level,number,quiz) DO UPDATE SET answers=excluded.answers,score=excluded.score,
          passed=max(hsk_results.passed,excluded.passed)''',(uid,level,number,quiz,json.dumps(answers),score,int(score==len(questions))))
        db.execute('''INSERT INTO hsk_quiz_history(user_id,level,number,quiz,score,question_count,answers) VALUES (?,?,?,?,?,?,?)''',
                   (uid,level,number,quiz,score,len(questions),json.dumps(answers)))
        return dict(score=score,total=len(questions),feedback=feedback)


@router.get('/{level}/{number}/source/{page}')
def textbook_page(level:int, number:int, page:int, uid=Depends(require_user)):
    # Never serve unrelated or personal Library documents through this route.
    if level!=1:
        raise HTTPException(404,'Bộ trang gốc hiện chỉ có cho HSK 1.')
    with connect() as db:
        lesson=get_lesson(db,level,number)
    if page not in lesson.get('source_pages',[]):
        raise HTTPException(404,'Trang không thuộc bài học này.')
    file=SOURCE_ROOT / f'{page:03d}.webp'
    if not file.is_file():
        raise HTTPException(404,'Chưa có ảnh trang gốc.')
    return FileResponse(file,media_type='image/webp',headers={'Cache-Control':'private, max-age=604800'})

class SectionState(BaseModel):
    section: Literal['vocabulary','speaking','reading','grammar','exercises','quiz','quiz1','quiz2','quiz3','source']

@router.post('/{level}/{number}/section', dependencies=[Depends(check_csrf)])
def save_section(level:int,number:int,payload:SectionState,uid=Depends(require_user)):
    with connect() as db:
        get_lesson(db,level,number)
        db.execute('''INSERT INTO hsk_lesson_state(user_id,level,number,last_section)
          VALUES(?,?,?,?) ON CONFLICT(user_id,level,number) DO UPDATE SET
          last_section=excluded.last_section,updated_at=CURRENT_TIMESTAMP''',
          (uid,level,number,payload.section))
    return {'ok':True,'section':payload.section}

class SaveWord(BaseModel):
    word_index:int

@router.post('/{level}/{number}/save-word',dependencies=[Depends(check_csrf)])
def save_word(level:int,number:int,payload:SaveWord,uid=Depends(require_user)):
    with connect() as db:
        lesson=get_lesson(db,level,number)
        words=lesson.get('vocab_cards',[])
        if not 0<=payload.word_index<len(words):
            raise HTTPException(404,'Từ vựng không thuộc bài học.')
        db.execute('''INSERT OR IGNORE INTO hsk_saved_vocabulary(user_id,level,number,word_index)
            VALUES(?,?,?,?)''',(uid,level,number,payload.word_index))
    return {'saved':True}

@router.get('/{level}/{number}/history')
def quiz_history(level:int,number:int,uid=Depends(require_user)):
    with connect() as db:
        get_lesson(db,level,number)
        return [dict(r) for r in db.execute('''SELECT quiz,score,question_count,created_at FROM hsk_quiz_history
            WHERE user_id=? AND level=? AND number=? ORDER BY id DESC LIMIT 100''',(uid,level,number))]
