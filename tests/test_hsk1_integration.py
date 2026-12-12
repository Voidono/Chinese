"""Regression coverage for the source-backed HSK1 extension."""
from test_core import client, signup

def test_hsk1_books_source_and_3_quizzes(client):
    c,_=client
    token=signup(c,'hsk1@learning.edu')
    courses=c.get('/api/hsk').json()
    assert [x['total'] for x in courses]==[15,15,18,10]
    assert c.get('/api/hsk/1/1/source/1').status_code==200
    assert c.get('/api/hsk/1/1/source/5').status_code==404
    assert c.get('/api/hsk/2/1/source/1').status_code==404
    for i in range(1,16):
        detail=c.get(f'/api/hsk/1/{i}').json()
        assert detail['number']==i
        assert len(detail['vocab_cards'])>=6
        assert len(detail['quizzes'])==3
        assert len(detail['source_pages'])>=4
        assert detail['quizzes'][0][0].get('correct') is None
        last=detail['source_pages'][-1]
        assert c.get(f'/api/hsk/1/{i}/source/{last}').status_code==200
    book=c.get('/api/hsk/1/1').json()
    assert len(book['reading_items'])==3
    assert sum(len(r['lines']) for r in book['reading_items'])==10
    assert c.get('/api/hsk/1/1/history').json()==[]
    assert c.post('/api/hsk/1/1/section',headers=token,json={'section':'reading'}).status_code==200
    assert c.get('/api/hsk/1/1').json()['last_section']=='reading'
    assert c.post('/api/hsk/1/1/save-word',headers=token,json={'word_index':0}).status_code==200
    assert 0 in c.get('/api/hsk/1/1').json()['saved_words']
    import json
    from app.db import connect
    with connect() as db:
        data=json.loads(db.execute('SELECT body FROM hsk_lessons WHERE level=1 AND number=1').fetchone()[0])
    for k,questions in enumerate(data['quizzes'],1):
        answers=[q['correct'] for q in questions]
        res=c.post(f'/api/hsk/1/1/quiz/{k}',headers=token,json={'answers':answers})
        assert res.status_code==200,res.text
        assert res.json()['score']==len(questions)
        assert res.json()['feedback'][0]['ok'] is True
    assert c.get('/api/hsk').json()[0]['completed']==1
    assert len(c.get('/api/hsk/1/1/history').json())==3
    assert c.get('/api/documents').json()['documents']==[]
    c.post('/api/auth/logout',headers=token)
    token2=signup(c,'hsk2@learning.edu')
    assert c.get('/api/hsk/1/1').json()['results']=={}
    assert c.get('/api/hsk/1/1').json()['saved_words']==[]
    assert c.get('/api/hsk/1/1').json()['last_section']=='vocabulary'
    assert c.get('/api/hsk/1/1/history').json()==[]
