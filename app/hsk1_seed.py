"""Non-destructive seed/update of the supplied HSK1 Study Studio course.

Only replace a lesson row if its JSON body is byte-for-byte equivalent to the
previous generated seed. Teacher-edited/imported lesson content is never changed.
Progress and saved quiz attempts are stored in separate tables and untouched.
"""
import json
from pathlib import Path

SOURCE_ROOT=Path(__file__).resolve().parents[1] / 'resources' / 'hsk1_pages'
DATA_PATH=Path(__file__).with_name('hsk1_seed_data.json')
BASE_PATH=Path(__file__).with_name('hsk1_seed_base.json')

def seed_hsk1(db):
    if not DATA_PATH.is_file():
        return 0
    lessons=json.loads(DATA_PATH.read_text(encoding='utf-8'))
    base={l['number']:json.dumps(l,ensure_ascii=False) for l in json.loads(BASE_PATH.read_text(encoding='utf-8'))} if BASE_PATH.is_file() else {}
    changed=0
    for l in lessons:
        old=db.execute('SELECT body FROM hsk_lessons WHERE level=1 AND number=?',(l['number'],)).fetchone()
        new_body=json.dumps(l,ensure_ascii=False)
        if old is None:
            db.execute('INSERT INTO hsk_lessons(level,number,title,body) VALUES (?,?,?,?)',
                       (1,l['number'],l['title'],new_body))
            changed+=1
        elif old['body']==base.get(l['number']):
            # Only automatically migrate untouched v3-generated content.
            db.execute('UPDATE hsk_lessons SET title=?,body=? WHERE level=1 AND number=?',
                       (l['title'],new_body,l['number']))
            changed+=1
    return changed
