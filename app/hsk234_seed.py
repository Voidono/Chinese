"""Non-destructive seed/update of the HSK 2, HSK 3, and HSK 4 courses from DOCX.

Never touches level=1 (HSK 1), personal Library tables, users, or progress/quiz tables.
Only inserts missing (level, number) lessons or updates rows that still carry our
`seed_origin == 'hsk234_docx'` marker with a different `seed_hash`. Teacher-edited
or custom-imported rows without that marker are never overwritten.
"""
import json
from pathlib import Path

DATA_PATH = Path(__file__).with_name("hsk234_seed_data.json")


def seed_hsk234(db) -> int:
    if not DATA_PATH.is_file():
        return 0
    lessons = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    changed = 0
    for item in lessons:
        level = int(item["level"])
        number = int(item["number"])
        if level not in (2, 3, 4):
            continue
        new_body = json.dumps(item, ensure_ascii=False)
        old = db.execute(
            "SELECT body FROM hsk_lessons WHERE level=? AND number=?",
            (level, number),
        ).fetchone()
        if old is None:
            db.execute(
                "INSERT INTO hsk_lessons(level, number, title, body) VALUES (?, ?, ?, ?)",
                (level, number, item["title"], new_body),
            )
            changed += 1
        else:
            try:
                old_obj = json.loads(old["body"])
            except (ValueError, TypeError):
                continue
            if (
                old_obj.get("seed_origin") == "hsk234_docx"
                and old_obj.get("seed_hash") != item.get("seed_hash")
            ):
                db.execute(
                    "UPDATE hsk_lessons SET title=?, body=? WHERE level=? AND number=?",
                    (item["title"], new_body, level, number),
                )
                changed += 1
    return changed
