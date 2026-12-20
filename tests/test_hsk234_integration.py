"""Integration and regression tests for HSK 2, HSK 3, and HSK 4 (all 43 lessons)."""
import importlib
import json
import shutil
import sqlite3
from pathlib import Path
from fastapi.testclient import TestClient
from test_core import client, signup


def test_all_43_hsk234_lessons_complete_and_separated(client):
    c, _ = client
    hdr = signup(c, "hsk234@learning.edu")

    catalog = c.get("/api/hsk").json()
    assert [(x["level"], x["total"]) for x in catalog] == [(1, 15), (2, 15), (3, 18), (4, 10)]

    expected_counts = {2: 15, 3: 18, 4: 10}
    gap_lessons = {(2, 15), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (4, 9)}
    seen_titles = {2: set(), 3: set(), 4: set()}

    for level, total in expected_counts.items():
        lst = c.get(f"/api/hsk/{level}").json()
        assert [x["number"] for x in lst] == list(range(1, total + 1))

        for num in range(1, total + 1):
            r = c.get(f"/api/hsk/{level}/{num}")
            assert r.status_code == 200, f"Failed HSK{level} L{num}: {r.text}"
            d = r.json()
            assert d["level"] == level
            assert d["number"] == num
            assert d["total_lessons"] == total
            assert d["seed_origin"] == "hsk234_docx"
            assert d["title"] not in seen_titles[level]
            seen_titles[level].add(d["title"])

            # Vocabulary
            assert len(d["vocab_cards"]) >= 11
            for v in d["vocab_cards"]:
                assert v["hanzi"] and v["pinyin"] and v["meaning_vi"]

            # No fake picture speaking for HSK 2-4
            assert d["speaking"] == []
            assert d["speaking_items"] == []
            assert d["source_pages"] == []

            # Reading & Content Gap labeling
            assert len(d["reading_items"]) >= 3
            if (level, num) in gap_lessons:
                assert d["content_status"] == "docx_content_gap"
                assert d["reading_kind"] in ("summary_with_practice", "summary_key_sentences")
                assert "Content Gap" in d["reading_gap_note"]
            else:
                assert d["content_status"] == "docx_full"
                assert d["reading_kind"] == "full"
                assert any(len(ri["lines"]) > 0 for ri in d["reading_items"])

            # Grammar & Exercises
            assert len(d["grammar_points"]) >= 3
            for g in d["grammar_points"]:
                assert g["title"] and g["formula"]
            assert len(d["practice_items"]) >= 10
            for ex in d["practice_items"]:
                assert ex["prompt"] and ex["answer"]["text"] and ex["provenance"]

            # 3 independent quizzes, 4 distinct options, answers stripped
            assert len(d["quizzes"]) == 3
            for quiz in d["quizzes"]:
                assert len(quiz) >= 4
                for q in quiz:
                    assert len(q["options"]) == 4 and len(set(q["options"])) == 4
                    assert "correct" not in q and "explanation" not in q

    # Ensure zero cross-level title collision
    assert not (seen_titles[2] & seen_titles[3])
    assert not (seen_titles[3] & seen_titles[4])
    assert not (seen_titles[2] & seen_titles[4])


def test_hsk234_quizzes_progress_save_word_and_user_isolation(client):
    c, _ = client
    hdr_a = signup(c, "userA@hsk.edu")

    from app.db import connect

    for level, num in [(2, 1), (3, 10), (4, 1)]:
        # Section state & save word
        assert c.post(f"/api/hsk/{level}/{num}/section", headers=hdr_a, json={"section": "grammar"}).status_code == 200
        assert c.post(f"/api/hsk/{level}/{num}/save-word", headers=hdr_a, json={"word_index": 0}).status_code == 200
        detail = c.get(f"/api/hsk/{level}/{num}").json()
        assert detail["last_section"] == "grammar"
        assert 0 in detail["saved_words"]

        with connect() as db:
            body = json.loads(
                db.execute("SELECT body FROM hsk_lessons WHERE level=? AND number=?", (level, num)).fetchone()[0]
            )
        for q_idx, qs in enumerate(body["quizzes"], 1):
            res = c.post(
                f"/api/hsk/{level}/{num}/quiz/{q_idx}",
                headers=hdr_a,
                json={"answers": [q["correct"] for q in qs]},
            )
            assert res.status_code == 200
            assert res.json()["score"] == len(qs)
        assert len(c.get(f"/api/hsk/{level}/{num}/history").json()) == 3

    cat_a = {x["level"]: x["completed"] for x in c.get("/api/hsk").json()}
    assert cat_a == {1: 0, 2: 1, 3: 1, 4: 1}

    # Verify HSK courses do not leak into personal Library
    assert c.get("/api/documents").json()["documents"] == []

    # Verify User B is completely isolated
    c.post("/api/auth/logout", headers=hdr_a)
    signup(c, "userB@hsk.edu")
    cat_b = {x["level"]: x["completed"] for x in c.get("/api/hsk").json()}
    assert cat_b == {1: 0, 2: 0, 3: 0, 4: 0}
    detail_b = c.get("/api/hsk/2/1").json()
    assert detail_b["results"] == {}
    assert detail_b["saved_words"] == []
    assert detail_b["last_section"] == "vocabulary"


def test_existing_database_migration_and_personal_library_regression(tmp_path, monkeypatch):
    """Verify migrating a snapshot of the existing pre-upgrade DB preserves users, docs, HSK1, and quiz results."""
    backup_db = Path(__file__).resolve().parents[1] / "data" / "tutor.sqlite3"
    if not backup_db.is_file():
        return
    test_data = tmp_path / "data"
    test_data.mkdir()
    shutil.copy2(backup_db, test_data / "tutor.sqlite3")

    # Simulate an old DB before HSK2-4 by removing level 2..4 rows, then run init_db()
    conn = sqlite3.connect(str(test_data / "tutor.sqlite3"))
    users_before = conn.execute("SELECT id, email FROM users ORDER BY id").fetchall()
    docs_before = conn.execute("SELECT id, user_id, title FROM documents ORDER BY id").fetchall()
    hsk1_before = conn.execute("SELECT number, title, body FROM hsk_lessons WHERE level=1 ORDER BY number").fetchall()
    res_before = conn.execute("SELECT user_id, level, number, quiz, score FROM hsk_results ORDER BY user_id, level, number, quiz").fetchall()
    conn.execute("DELETE FROM hsk_lessons WHERE level IN (2, 3, 4)")
    conn.commit()
    conn.close()

    monkeypatch.setenv("DATA_DIR", str(test_data))
    monkeypatch.setenv("SKIP_DOTENV", "1")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    import app.db
    import app.ai
    import app.main

    importlib.reload(app.db)
    importlib.reload(app.ai)
    importlib.reload(app.main)

    conn2 = sqlite3.connect(str(test_data / "tutor.sqlite3"))
    assert conn2.execute("SELECT id, email FROM users ORDER BY id").fetchall() == users_before
    assert conn2.execute("SELECT id, user_id, title FROM documents ORDER BY id").fetchall() == docs_before
    assert conn2.execute("SELECT number, title, body FROM hsk_lessons WHERE level=1 ORDER BY number").fetchall() == hsk1_before
    assert conn2.execute("SELECT user_id, level, number, quiz, score FROM hsk_results ORDER BY user_id, level, number, quiz").fetchall() == res_before
    assert conn2.execute("SELECT level, count(*) FROM hsk_lessons GROUP BY level ORDER BY level").fetchall() == [
        (1, 15),
        (2, 15),
        (3, 18),
        (4, 10),
    ]
    conn2.close()

    # Personal Library upload & roadmap flow still works independently
    with TestClient(app.main.app) as c:
        hdr = signup(c, "libcheck@hsk.edu")
        assert c.post("/api/learning-path/switch", headers=hdr, json={"track": "personalized", "acknowledge_override": True}).status_code == 200
        up = c.post(
            "/api/documents/upload",
            headers=hdr,
            files={"file": ("notes.txt", "你好。我们学习汉语语法。".encode("utf-8"), "text/plain")},
        )
        assert up.status_code == 200, up.text
        did = up.json()["document_id"]
        assert "你好" in c.get(f"/api/documents/{did}/pages/1").json()["page"]["content"]
        # Without OPENAI_API_KEY, /analyze cleanly returns 503 instead of faking AI output
        assert c.post(f"/api/documents/{did}/analyze", headers=hdr).status_code == 503
        # With analyze_document returning a valid outline, roadmap creation works cleanly
        monkeypatch.setattr(
            app.main,
            "analyze_document",
            lambda pages, name: {
                "title": "Tài liệu cá nhân",
                "note": "Lộ trình kiểm thử",
                "lessons": [{"title": "Bài 1", "zh_title": "第一课", "page_start": 1, "page_end": 1, "objectives": ["Đọc hiểu"], "prerequisites": []}],
            },
        )
        an = c.post(f"/api/documents/{did}/analyze", headers=hdr)
        assert an.status_code == 200, an.text
        assert an.json()["lesson_count"] == 1
        # Sample foundation roadmap also works offline
        sample = c.post("/api/documents/sample", headers=hdr)
        assert sample.status_code == 200
