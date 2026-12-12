CREATE TABLE IF NOT EXISTS hsk_lessons (
 level INTEGER NOT NULL CHECK(level BETWEEN 1 AND 4),
 number INTEGER NOT NULL CHECK(number>0),
 title TEXT NOT NULL, body TEXT NOT NULL,
 PRIMARY KEY(level,number)
);
CREATE TABLE IF NOT EXISTS hsk_images (
 level INTEGER NOT NULL, number INTEGER NOT NULL, position INTEGER NOT NULL,
 mime TEXT NOT NULL, content BLOB NOT NULL,
 PRIMARY KEY(level,number,position),
 FOREIGN KEY(level,number) REFERENCES hsk_lessons(level,number)
);
CREATE TABLE IF NOT EXISTS hsk_results (
 user_id INTEGER NOT NULL REFERENCES users(id),
 level INTEGER NOT NULL, number INTEGER NOT NULL, quiz INTEGER NOT NULL CHECK(quiz BETWEEN 1 AND 3),
 answers TEXT NOT NULL, score INTEGER NOT NULL, passed INTEGER NOT NULL,
 PRIMARY KEY(user_id,level,number,quiz),
 FOREIGN KEY(level,number) REFERENCES hsk_lessons(level,number)
);

-- New tables are additive and never alter the original Library's progress tables.
CREATE TABLE IF NOT EXISTS hsk_lesson_state (
 user_id INTEGER NOT NULL REFERENCES users(id),
 level INTEGER NOT NULL, number INTEGER NOT NULL,
 last_section TEXT NOT NULL DEFAULT 'vocabulary',
 updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY (user_id,level,number),
 FOREIGN KEY(level,number) REFERENCES hsk_lessons(level,number)
);
CREATE TABLE IF NOT EXISTS hsk_saved_vocabulary (
 user_id INTEGER NOT NULL REFERENCES users(id),
 level INTEGER NOT NULL, number INTEGER NOT NULL, word_index INTEGER NOT NULL,
 saved_at TEXT DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(user_id,level,number,word_index),
 FOREIGN KEY(level,number) REFERENCES hsk_lessons(level,number)
);
CREATE TABLE IF NOT EXISTS hsk_quiz_history (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL REFERENCES users(id),
 level INTEGER NOT NULL, number INTEGER NOT NULL,
 quiz INTEGER NOT NULL CHECK(quiz BETWEEN 1 AND 3),
 score INTEGER NOT NULL, question_count INTEGER NOT NULL,
 answers TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(level,number) REFERENCES hsk_lessons(level,number)
);
