"""Temporary fixtures exercise the importer and API. No fixture ships in the catalog."""
import io
import json
from zipfile import ZipFile
import pytest
from PIL import Image
from test_core import client, signup
from app.hsk_import import import_bundle

def fixture_lesson(number=98):
    q=dict(prompt='test',options=['A','B'],correct=1,explanation='test')
    return dict(level=4,number=number,title='fixture',source='test PDF p.1',
                vocabulary=['v'],reading=['r'],grammar=['g'],exercises=['e'],
                speaking=[dict(file='img.png',prompt='fixture')],
                quizzes=[[q,q],[q],[q]])

def fixture_bundle(tmp_path,lessons):
    path=tmp_path/'bundle.zip'
    pic=io.BytesIO()
    Image.new('RGB',(2,2)).save(pic,'PNG')
    with ZipFile(path,'w') as z:
        z.writestr('manifest.json',json.dumps(dict(version=1,lessons=lessons)))
        z.writestr('img.png',pic.getvalue())
    return path

def test_empty_catalog(client):
    c,_=client
    assert c.get('/api/hsk').status_code==401
    hdr=signup(c,'empty@example.org')
    assert [x['total'] for x in c.get('/api/hsk').json()]==[15,15,18,10]
    assert c.get('/api/hsk/4/99').status_code==404
    assert c.post('/api/hsk/4/99/quiz/1',headers=hdr,json={'answers':[0]}).status_code==404

def test_atomic_import(client,tmp_path):
    c,_=client
    signup(c,'import@example.org')
    item=fixture_lesson()
    bundle=fixture_bundle(tmp_path,[item])
    assert import_bundle(bundle,True)==(1,0)
    assert len(c.get('/api/hsk/4').json())==10
    assert import_bundle(bundle)==(1,0)
    assert import_bundle(bundle)==(0,1)
    with pytest.raises(ValueError):
        import_bundle(fixture_bundle(tmp_path,[fixture_lesson(99),dict(item,title='changed')]))
    assert len(c.get('/api/hsk/4').json())==11
    with pytest.raises(ValueError):
        import_bundle(fixture_bundle(tmp_path,[dict(item,quizzes=[])]))
    assert c.get('/api/hsk/4/98/images/0').headers['content-type']=='image/png'

def test_independent_progress(client,tmp_path):
    c,_=client
    hdr=signup(c,'learner@example.org')
    before=c.get('/api/progress').json()
    import_bundle(fixture_bundle(tmp_path,[fixture_lesson()]))
    detail=c.get('/api/hsk/4/98').json()
    assert detail['results']=={}
    assert 'correct' not in detail['quizzes'][0][0]
    submit='/api/hsk/4/98/quiz/'
    assert c.post(submit+'1',json={'answers':[1,1]}).status_code==403
    assert c.post(submit+'1',headers=hdr,json={'answers':[1]}).status_code==422
    for quiz,answers in enumerate(([1,0],[1],[1]),1):
        assert c.post(submit+str(quiz),headers=hdr,json={'answers':answers}).json()['score']==1
    assert c.get('/api/hsk').json()[3]['completed']==0
    assert c.post(submit+'1',headers=hdr,json={'answers':[1,1]}).json()['score']==2
    assert c.get('/api/hsk').json()[3]['completed']==1
    assert c.get('/api/documents').json()['documents']==[]
    assert c.get('/api/progress').json()==before
    c.post('/api/auth/logout',headers=hdr)
    signup(c,'another@example.org')
    assert c.get('/api/hsk/4/98').json()['results']=={}
    c.cookies.clear()
    c.post('/api/auth/login',json={'email':'learner@example.org','password':'LongSecurePass@2026'})
    assert c.get('/api/hsk/4/98').json()['results']['1']['score']==2
