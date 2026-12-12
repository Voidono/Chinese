"""Regressions for richer HSK1 cards, separated sources and non-destructive migration."""
import json
from pathlib import Path
from test_core import client, signup

def test_fifteen_enriched_lessons_and_source_separation(client):
    c,_=client
    hdr=signup(c,'enhanced@learning.test')
    totals={'vocab':0,'grammar':0,'exercise':0,'speaking':0}
    all_pages=set()
    for n in range(1,16):
        r=c.get(f'/api/hsk/1/{n}')
        assert r.status_code==200,r.text
        data=r.json()
        assert data['content_version']==2
        for v in data['vocab_cards']:
            assert v['collocations'] and v['examples']
            assert v['collocations'][0]['provenance'].startswith('Bổ sung')
            assert v['examples'][0]['pinyin'] and v['examples'][0]['meaning_vi']
        for g in data['grammar_points']:
            assert g['formula'] and g['explanation_vi'] and g['examples']
            assert 'bổ sung' in g['provenance'].lower()
        for ex in data['practice_items']:
            assert ex['answer']['hanzi'] and 'bổ sung' in ex['provenance'].lower()
        assert len(data['quizzes'])==3
        assert not any('correct' in q for quiz in data['quizzes'] for q in quiz)
        totals['vocab']+=len(data['vocab_cards'])
        totals['grammar']+=len(data['grammar_points'])
        totals['exercise']+=len(data['practice_items'])
        totals['speaking']+=len(data['speaking_items'])
        all_pages.update(data['source_pages'])
        if data['speaking_items']:
            p=data['speaking_items'][0]['image_page']
            assert c.get(f'/api/hsk/1/{n}/source/{p}').status_code==200
        for page in data['source_pages']:
            assert c.get(f'/api/hsk/1/{n}/source/{page}').status_code==200
    assert totals==dict(vocab=96,grammar=42,exercise=42,speaking=12)
    assert all_pages==set(range(1,122))
    assert c.post('/api/hsk/1/5/section',headers=hdr,json={'section':'quiz'}).status_code==200
    assert c.get('/api/hsk/1/5').json()['last_section']=='quiz'
    assert c.get('/api/documents').json()['documents']==[]

def test_migrate_previous_seed_and_preserve_progress(client):
    c,_=client
    hdr=signup(c,'old@learning.test')
    from app.db import connect,init_db
    from app.hsk1_seed import BASE_PATH
    old=json.loads(BASE_PATH.read_text(encoding='utf8'))
    with connect() as db:
        # Simulate installed previous release and one student with HSK progress.
        db.execute('UPDATE hsk_lessons SET body=? WHERE level=1 AND number=1',
                   (json.dumps(old[0],ensure_ascii=False),))
        db.execute('INSERT INTO hsk_lesson_state(user_id,level,number,last_section) VALUES (?,?,?,?)',
                   (1,1,1,'reading'))
        # Teacher-customized lessons must not be overwritten.
        custom={'title':'Lớp học riêng - không sửa'}
        db.execute('UPDATE hsk_lessons SET body=? WHERE level=1 AND number=2',
                   (json.dumps(custom,ensure_ascii=False),))
    init_db()
    with connect() as db:
        updated=json.loads(db.execute('SELECT body FROM hsk_lessons WHERE level=1 AND number=1').fetchone()[0])
        untouched=json.loads(db.execute('SELECT body FROM hsk_lessons WHERE level=1 AND number=2').fetchone()[0])
        progress=db.execute('SELECT last_section FROM hsk_lesson_state WHERE user_id=1 AND level=1 AND number=1').fetchone()[0]
    assert updated['content_version']==2
    assert untouched==custom
    assert progress=='reading'
