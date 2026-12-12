"""Validate and import reviewed course bundles using python -m app.hsk_import."""
import argparse
import io
import json
from pathlib import Path
from typing import Annotated, Literal
from zipfile import ZipFile, BadZipFile
from PIL import Image
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / '.env')
from .db import init_db, connect

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Section = Annotated[list[Text], Field(min_length=1)]

class Entry(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)

class Picture(Entry):
    file: Text
    prompt: Text

class Question(Entry):
    prompt: Text
    options: Annotated[list[Text], Field(min_length=2)]
    correct: int = Field(ge=0)
    explanation: Text

    @model_validator(mode='after')
    def verify_options(self):
        if self.correct >= len(self.options) or len(set(self.options)) != len(self.options):
            raise ValueError('Đáp án ngoài phạm vi hoặc lựa chọn trùng.')
        return self

class Lesson(Entry):
    level: int = Field(ge=1, le=4)
    number: int = Field(ge=1)
    title: Text
    source: Text
    vocabulary: Section
    speaking: list[Picture] = Field(default_factory=list)
    reading: Section
    grammar: Section
    exercises: Section
    quizzes: Annotated[list[Annotated[list[Question], Field(min_length=1)]], Field(min_length=3,max_length=3)]

class Bundle(Entry):
    version: Literal[1]
    lessons: Annotated[list[Lesson], Field(min_length=1)]

def import_bundle(path, dry_run=False):
    imported = existing = 0
    with ZipFile(path) as archive, connect() as db:
        names=archive.namelist()
        if len(names)!=len(set(names)):
            raise ValueError('Tên tệp trùng trong ZIP.')
        bundle=Bundle.model_validate_json(archive.read('manifest.json'))
        seen=set()
        db.execute('BEGIN IMMEDIATE')
        for lesson in bundle.lessons:
            key=(lesson.level,lesson.number)
            if key in seen:
                raise ValueError(f'Bài bị trùng trong manifest: {key}')
            seen.add(key)
            body=lesson.model_dump_json()
            row=db.execute('SELECT body FROM hsk_lessons WHERE level=? AND number=?',key).fetchone()
            if row and row['body']!=body:
                raise ValueError(f'Bài {key} đã tồn tại với nội dung khác.')
            if not row:
                db.execute('INSERT INTO hsk_lessons VALUES(?,?,?,?)',(*key,lesson.title,body))
            for i,picture in enumerate(lesson.speaking):
                data=archive.read(picture.file)
                with Image.open(io.BytesIO(data)) as img:
                    if img.format not in ('JPEG','PNG'):
                        raise ValueError('Ảnh luyện nói cần dùng PNG hoặc JPEG.')
                    mime=Image.MIME[img.format]
                    img.verify()
                if row:
                    stored=db.execute('SELECT content FROM hsk_images WHERE level=? AND number=? AND position=?',(*key,i)).fetchone()
                    if not stored or stored[0]!=data:
                        raise ValueError(f'Ảnh đã thay đổi trong bài {key}.')
                else:
                    db.execute('INSERT INTO hsk_images VALUES(?,?,?,?,?)',(*key,i,mime,data))
            existing+=int(bool(row))
            imported+=int(not row)
        if dry_run:
            db.rollback()
    return imported,existing

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip',nargs='?')
    parser.add_argument('--check',action='store_true',help='Kiểm tra gói và hoàn tác dữ liệu thử.')
    parser.add_argument('--schema',action='store_true')
    args=parser.parse_args()
    if args.schema:
        print(json.dumps(Bundle.model_json_schema(),ensure_ascii=False,indent=2))
    elif args.zip:
        init_db()
        try:
            added,unchanged=import_bundle(args.zip,args.check)
        except (OSError,KeyError,ValueError,BadZipFile) as error:
            parser.exit(1,f'Import thất bại: {error}\n')
        print(f'{"Kiểm tra đạt" if args.check else "Đã nhập"} · bài mới: {added} · bài trùng khớp: {unchanged}')
    else:
        parser.error('Chọn file ZIP hoặc --schema.')
