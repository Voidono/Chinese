import os
import sqlite3
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
_raw_data_dir = Path(os.getenv('DATA_DIR', './data'))
DATA_DIR = (_raw_data_dir if _raw_data_dir.is_absolute() else (ROOT_DIR / _raw_data_dir)).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / 'tutor.sqlite3'
UPLOAD_DIR = DATA_DIR / 'uploads'
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
 display_name TEXT NOT NULL, chinese_level TEXT DEFAULT 'Mới bắt đầu', english_level TEXT DEFAULT 'B1',
 learning_goal TEXT DEFAULT 'Hiểu giáo trình đại học', pace TEXT DEFAULT 'Vừa phải', minutes_per_day INTEGER DEFAULT 30,
 preferred_language TEXT DEFAULT 'vi', beginner_mode INTEGER DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS documents (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 filename TEXT NOT NULL, title TEXT NOT NULL, ext TEXT NOT NULL, size INTEGER NOT NULL,
 stored_path TEXT, is_demo INTEGER DEFAULT 0, status TEXT DEFAULT 'extracted',
 page_count INTEGER DEFAULT 0, extracted_chars INTEGER DEFAULT 0,
 analysis_note TEXT DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS document_pages (
 id INTEGER PRIMARY KEY, doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
 page_number INTEGER NOT NULL, content TEXT NOT NULL, extraction_method TEXT NOT NULL DEFAULT 'text',
 UNIQUE(doc_id,page_number)
);
CREATE TABLE IF NOT EXISTS lessons (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
 position INTEGER NOT NULL, title TEXT NOT NULL, zh_title TEXT DEFAULT '',
 page_start INTEGER, page_end INTEGER,
 objectives_json TEXT NOT NULL DEFAULT '[]', prerequisites_json TEXT NOT NULL DEFAULT '[]',
 content_json TEXT, origin TEXT DEFAULT 'ai', created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS vocabulary (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
 lesson_id INTEGER REFERENCES lessons(id) ON DELETE SET NULL,
 term TEXT NOT NULL, pinyin TEXT DEFAULT '', meaning_vi TEXT DEFAULT '', meaning_en TEXT DEFAULT '',
 part_of_speech TEXT DEFAULT '', context TEXT DEFAULT '', example_zh TEXT DEFAULT '', example_vi TEXT DEFAULT '',
 collocations_json TEXT DEFAULT '[]', confused_with TEXT DEFAULT '', source_page INTEGER,
 is_saved INTEGER DEFAULT 1, is_difficult INTEGER DEFAULT 0,
 repetitions INTEGER DEFAULT 0, interval_days INTEGER DEFAULT 0, ease REAL DEFAULT 2.5,
 next_review TEXT DEFAULT CURRENT_DATE, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(user_id,doc_id,term)
);
CREATE TABLE IF NOT EXISTS grammar (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
 lesson_id INTEGER REFERENCES lessons(id) ON DELETE SET NULL,
 structure TEXT NOT NULL, meaning TEXT DEFAULT '', formation TEXT DEFAULT '', usage TEXT DEFAULT '',
 avoid TEXT DEFAULT '', examples_json TEXT DEFAULT '[]', comparison TEXT DEFAULT '',
 mistakes TEXT DEFAULT '', source_page INTEGER,
 UNIQUE(user_id,doc_id,structure)
);
CREATE TABLE IF NOT EXISTS questions (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
 lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
 kind TEXT DEFAULT 'mcq', prompt TEXT NOT NULL, options_json TEXT DEFAULT '[]',
 answer TEXT NOT NULL, explanation TEXT NOT NULL, difficulty INTEGER DEFAULT 1,
 source_page INTEGER, concept TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS attempts (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
 answer TEXT NOT NULL, is_correct INTEGER NOT NULL, feedback TEXT NOT NULL,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS lesson_progress (
 user_id INTEGER NOT NULL REFERENCES users(id), lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
 status TEXT NOT NULL DEFAULT 'not_started', score REAL DEFAULT 0,
 updated_at TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(user_id,lesson_id)
);
CREATE TABLE IF NOT EXISTS chat_messages (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 doc_id INTEGER NOT NULL REFERENCES documents(id), lesson_id INTEGER REFERENCES lessons(id),
 role TEXT NOT NULL, content TEXT NOT NULL, mode TEXT DEFAULT '',
 created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_document_user ON documents(user_id);
CREATE INDEX IF NOT EXISTS idx_lessons_doc ON lessons(doc_id);
CREATE INDEX IF NOT EXISTS idx_vocab_due ON vocabulary(user_id,next_review);
CREATE INDEX IF NOT EXISTS idx_attempt_user ON attempts(user_id);
"""

def connect():
    connection = sqlite3.connect(str(DB_PATH), timeout=20)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys=ON')
    connection.execute('PRAGMA busy_timeout=5000')
    return connection

def init_db():
    with connect() as db:
        db.executescript(SCHEMA)
        db.executescript(Path(__file__).with_name("hsk_schema.sql").read_text(encoding="utf-8"))
        # Non-destructive migration for users of the original local MVP.
        existing={row['name'] for row in db.execute('PRAGMA table_info(users)')}
        for column, definition in {
            'onboarding_completed': 'INTEGER NOT NULL DEFAULT 0',
            'learning_track': "TEXT NOT NULL DEFAULT 'foundation'",
            'diagnostic_score': 'INTEGER NOT NULL DEFAULT 0',
        }.items():
            if column not in existing:
                db.execute(f'ALTER TABLE users ADD COLUMN {column} {definition}')
        from .hsk1_seed import seed_hsk1
        seed_hsk1(db)
        from .hsk234_seed import seed_hsk234
        seed_hsk234(db)
        db.executescript(Path(__file__).with_name("context_contrast_schema.sql").read_text(encoding="utf-8"))
        from .context_contrast import seed_context_contrast
        seed_context_contrast(db)
        db.commit()
