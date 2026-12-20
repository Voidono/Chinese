-- Additive, non-destructive schema for Context Contrast Studio.
-- Preserves all existing Library, AI Tutor, and HSK 1-4 tables untouched.

CREATE TABLE IF NOT EXISTS cc_groups (
  slug TEXT PRIMARY KEY,
  position INTEGER NOT NULL,
  title TEXT NOT NULL,
  pinyin_summary TEXT NOT NULL,
  meaning_summary TEXT NOT NULL,
  hsk_level TEXT NOT NULL,
  focus_tag TEXT NOT NULL,
  body_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cc_group_state (
  user_id INTEGER NOT NULL REFERENCES users(id),
  group_slug TEXT NOT NULL REFERENCES cc_groups(slug),
  current_stage TEXT NOT NULL DEFAULT 'understand' CHECK(current_stage IN ('understand','recall','apply','review')),
  understand_done INTEGER NOT NULL DEFAULT 0,
  recall_done INTEGER NOT NULL DEFAULT 0,
  apply_done INTEGER NOT NULL DEFAULT 0,
  review_done INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(user_id, group_slug)
);

CREATE TABLE IF NOT EXISTS cc_attempts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id),
  group_slug TEXT NOT NULL REFERENCES cc_groups(slug),
  stage TEXT NOT NULL CHECK(stage IN ('understand','apply','review')),
  question_id TEXT NOT NULL,
  selected_answer TEXT NOT NULL,
  outcome TEXT NOT NULL CHECK(outcome IN ('preferred','accepted','incorrect')),
  is_correct INTEGER NOT NULL,
  error_type TEXT NOT NULL DEFAULT '',
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cc_recall_progress (
  user_id INTEGER NOT NULL REFERENCES users(id),
  group_slug TEXT NOT NULL REFERENCES cc_groups(slug),
  card_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('remembered','needs_review')),
  attempts INTEGER NOT NULL DEFAULT 1,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(user_id, group_slug, card_id)
);

CREATE TABLE IF NOT EXISTS cc_review_sessions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id),
  group_slug TEXT NOT NULL REFERENCES cc_groups(slug),
  total_questions INTEGER NOT NULL,
  correct_count INTEGER NOT NULL,
  resolved_errors INTEGER NOT NULL DEFAULT 0,
  completed_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_cc_attempts_user_group ON cc_attempts(user_id, group_slug, created_at);
CREATE INDEX IF NOT EXISTS idx_cc_attempts_user_wrong ON cc_attempts(user_id, is_correct, group_slug);
CREATE INDEX IF NOT EXISTS idx_cc_recall_user ON cc_recall_progress(user_id, group_slug);
CREATE INDEX IF NOT EXISTS idx_cc_review_user ON cc_review_sessions(user_id, group_slug, completed_at);
