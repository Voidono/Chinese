"""Context Contrast Studio — AI-independent lexical precision module.

Follows the Hiểu – Nhớ – Dùng – Ôn learning loop.
All progress, error logs, and review queues are persisted per user in SQLite.
Answers and explanations are never leaked before submission.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from . import db as db_mod
from .auth import check_csrf, require_user

SEED_PATH = Path(__file__).with_name('context_contrast_seed.json')
STAGES = ('understand', 'recall', 'apply', 'review')

router = APIRouter(
    prefix='/api/context-contrast',
    dependencies=[Depends(require_user)],
)


def _load_seed() -> list[dict[str, Any]]:
    raw = SEED_PATH.read_text(encoding='utf-8')
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError('context_contrast_seed.json must contain a list of groups.')
    return data


def seed_context_contrast(db) -> int:
    """Idempotently upsert all Context Contrast MVP word groups into SQLite."""
    groups = _load_seed()
    for item in groups:
        db.execute(
            '''INSERT INTO cc_groups(slug, position, title, pinyin_summary, meaning_summary, hsk_level, focus_tag, body_json)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(slug) DO UPDATE SET
                 position=excluded.position,
                 title=excluded.title,
                 pinyin_summary=excluded.pinyin_summary,
                 meaning_summary=excluded.meaning_summary,
                 hsk_level=excluded.hsk_level,
                 focus_tag=excluded.focus_tag,
                 body_json=excluded.body_json''',
            (
                item['slug'],
                int(item['position']),
                item['title'],
                item['pinyin_summary'],
                item['meaning_summary'],
                item['hsk_level'],
                item['focus_tag'],
                json.dumps(item, ensure_ascii=False),
            ),
        )
    return len(groups)


_STRIP_RE = re.compile(r'[\s。！？.,!?;；:：、"\'“”‘’()（）\[\]【】]+')


def _normalize_answer(text: str) -> str:
    return _STRIP_RE.sub('', str(text or '').strip()).casefold()


def _grade_question(question: dict[str, Any], raw_answer: str) -> dict[str, Any]:
    norm_user = _normalize_answer(raw_answer)
    preferred = str(question.get('preferred_answer', '')).strip()
    accepted = [str(x).strip() for x in (question.get('accepted_answers') or []) if str(x).strip()]

    if norm_user and norm_user == _normalize_answer(preferred):
        outcome = 'preferred'
        is_correct = True
    elif norm_user and any(norm_user == _normalize_answer(a) for a in accepted):
        outcome = 'accepted'
        is_correct = True
    else:
        outcome = 'incorrect'
        is_correct = False

    return {
        'outcome': outcome,
        'is_correct': is_correct,
        'preferred_answer': preferred,
        'accepted_answers': accepted,
        'explanation': question.get('explanation') or question.get('why_correct') or '',
        'why_correct': question.get('why_correct') or question.get('explanation') or '',
        'distractor_analysis': question.get('distractor_analysis') or {},
        'error_type': question.get('error_type') or 'Phân biệt ngữ cảnh',
    }


def _sanitize_question(q: dict[str, Any]) -> dict[str, Any]:
    hidden = {'preferred_answer', 'accepted_answers', 'explanation', 'why_correct', 'distractor_analysis'}
    return {k: v for k, v in q.items() if k not in hidden}


def _sanitize_recall_card(card: dict[str, Any], progress: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        'id': card['id'],
        'category': card.get('category', ''),
        'prompt': card['prompt'],
        'status': progress['status'] if progress else 'unseen',
        'attempts': int(progress['attempts']) if progress else 0,
        'updated_at': progress['updated_at'] if progress else None,
    }


def _fetch_group(db, slug: str) -> dict[str, Any]:
    row = db.execute('SELECT body_json FROM cc_groups WHERE slug=?', (slug,)).fetchone()
    if not row:
        raise HTTPException(404, 'Không tìm thấy nhóm từ trong Context Contrast Studio.')
    return json.loads(row['body_json'])


def _questions_for_stage(body: dict[str, Any], stage: str) -> list[dict[str, Any]]:
    if stage == 'understand':
        diag = body.get('diagnostic')
        return [diag] if diag else []
    if stage == 'apply':
        return list(body.get('challenge_questions') or [])
    if stage == 'review':
        return list(body.get('review_questions') or [])
    return []


def _find_question(body: dict[str, Any], stage: str, question_id: str) -> dict[str, Any] | None:
    for q in _questions_for_stage(body, stage):
        if q.get('id') == question_id:
            return q
    return None


def _question_prompt_lookup(body: dict[str, Any]) -> dict[str, tuple[str, dict[str, Any]]]:
    out: dict[str, tuple[str, dict[str, Any]]] = {}
    for st in ('understand', 'apply', 'review'):
        for q in _questions_for_stage(body, st):
            out[q['id']] = (st, q)
    return out


def _get_state_row(db, uid: int, slug: str) -> dict[str, Any]:
    row = db.execute(
        'SELECT current_stage, understand_done, recall_done, apply_done, review_done, updated_at '
        'FROM cc_group_state WHERE user_id=? AND group_slug=?',
        (uid, slug),
    ).fetchone()
    if not row:
        return {
            'current_stage': 'understand',
            'understand_done': False,
            'recall_done': False,
            'apply_done': False,
            'review_done': False,
            'updated_at': None,
        }
    return {
        'current_stage': row['current_stage'],
        'understand_done': bool(row['understand_done']),
        'recall_done': bool(row['recall_done']),
        'apply_done': bool(row['apply_done']),
        'review_done': bool(row['review_done']),
        'updated_at': row['updated_at'],
    }


def _compute_group_metrics(db, uid: int, slug: str, body: dict[str, Any]) -> dict[str, Any]:
    state = _get_state_row(db, uid, slug)
    attempt_rows = [
        dict(r) for r in db.execute(
            'SELECT id, stage, question_id, selected_answer, outcome, is_correct, error_type, created_at '
            'FROM cc_attempts WHERE user_id=? AND group_slug=? ORDER BY id ASC',
            (uid, slug),
        )
    ]
    total_attempts = len(attempt_rows)
    correct_attempts = sum(1 for r in attempt_rows if r['is_correct'])
    wrong_attempts = total_attempts - correct_attempts
    accuracy = round(100 * correct_attempts / total_attempts) if total_attempts else 0

    latest_by_q: dict[str, dict[str, Any]] = {}
    for r in attempt_rows:
        latest_by_q[r['question_id']] = r

    review_qs = body.get('review_questions') or []
    review_q_ids = {q['id'] for q in review_qs}
    challenge_qs = body.get('challenge_questions') or []
    challenge_q_ids = {q['id'] for q in challenge_qs}

    # Unresolved review errors: any review question whose latest attempt is incorrect.
    unresolved_review_wrong = sum(
        1 for qid in review_q_ids
        if qid in latest_by_q and not latest_by_q[qid]['is_correct']
    )

    # Unresolved understand/apply errors: clear once the user completes a passing review session
    # after the mistake (tracked deterministically via state['review_done']).
    latest_diag_apply_wrong = sum(
        1 for qid, r in latest_by_q.items()
        if r['stage'] in ('understand', 'apply') and not r['is_correct']
    )
    unresolved_error_count = unresolved_review_wrong + (
        0 if state['review_done'] else latest_diag_apply_wrong
    )

    # Recall progress
    recall_cards = body.get('recall_cards') or []
    recall_rows = db.execute(
        'SELECT card_id, status FROM cc_recall_progress WHERE user_id=? AND group_slug=?',
        (uid, slug),
    ).fetchall()
    recall_map = {r['card_id']: r['status'] for r in recall_rows}
    recall_remembered = sum(1 for c in recall_cards if recall_map.get(c['id']) == 'remembered')
    recall_needs_review = sum(1 for c in recall_cards if recall_map.get(c['id']) == 'needs_review')
    recall_rated = sum(1 for c in recall_cards if c['id'] in recall_map)

    review_sessions_count = db.execute(
        'SELECT count(*) FROM cc_review_sessions WHERE user_id=? AND group_slug=?',
        (uid, slug),
    ).fetchone()[0]

    challenge_attempted = sum(1 for qid in challenge_q_ids if qid in latest_by_q)
    review_attempted = sum(1 for qid in review_q_ids if qid in latest_by_q)

    stages_completed = sum([
        int(state['understand_done']),
        int(state['recall_done']),
        int(state['apply_done']),
        int(state['review_done']),
    ])
    progress_pct = round(100 * stages_completed / 4)

    has_activity = total_attempts > 0 or recall_rated > 0 or review_sessions_count > 0
    needs_review = unresolved_error_count > 0 or recall_needs_review > 0

    if stages_completed == 4 and not needs_review:
        status = 'completed'
    elif needs_review:
        status = 'needs_review'
    elif has_activity or state['understand_done']:
        status = 'in_progress'
    else:
        status = 'not_started'

    return {
        'current_stage': state['current_stage'],
        'understand_done': state['understand_done'],
        'recall_done': state['recall_done'],
        'apply_done': state['apply_done'],
        'review_done': state['review_done'],
        'stages_completed': stages_completed,
        'progress_pct': progress_pct,
        'attempts': total_attempts,
        'correct_attempts': correct_attempts,
        'error_count': wrong_attempts,
        'unresolved_error_count': unresolved_error_count,
        'accuracy': accuracy,
        'recall_total': len(recall_cards),
        'recall_rated': recall_rated,
        'recall_remembered': recall_remembered,
        'recall_needs_review': recall_needs_review,
        'challenge_total': len(challenge_qs),
        'challenge_attempted': challenge_attempted,
        'review_total': len(review_qs),
        'review_attempted': review_attempted,
        'review_sessions_count': review_sessions_count,
        'needs_review': needs_review,
        'status': status,
    }


def _ensure_state_row(db, uid: int, slug: str) -> None:
    db.execute(
        '''INSERT INTO cc_group_state(user_id, group_slug, current_stage)
           VALUES (?, ?, 'understand')
           ON CONFLICT(user_id, group_slug) DO NOTHING''',
        (uid, slug),
    )


def _group_errors(db, uid: int, slug: str, body: dict[str, Any]) -> list[dict[str, Any]]:
    lookup = _question_prompt_lookup(body)
    rows = db.execute(
        '''SELECT id, stage, question_id, selected_answer, outcome, error_type, created_at
           FROM cc_attempts
           WHERE user_id=? AND group_slug=? AND is_correct=0
           ORDER BY id DESC LIMIT 40''',
        (uid, slug),
    ).fetchall()
    errors: list[dict[str, Any]] = []
    for r in rows:
        item = lookup.get(r['question_id'])
        q = item[1] if item else {}
        errors.append({
            'id': r['id'],
            'stage': r['stage'],
            'question_id': r['question_id'],
            'prompt': q.get('prompt', ''),
            'selected_answer': r['selected_answer'],
            'preferred_answer': q.get('preferred_answer', ''),
            'explanation': q.get('explanation') or q.get('why_correct') or '',
            'error_type': r['error_type'] or q.get('error_type') or 'Phân biệt ngữ cảnh',
            'created_at': r['created_at'],
        })
    return errors


def _review_history(db, uid: int, slug: str) -> list[dict[str, Any]]:
    rows = db.execute(
        '''SELECT id, total_questions, correct_count, resolved_errors, completed_at
           FROM cc_review_sessions
           WHERE user_id=? AND group_slug=?
           ORDER BY id DESC LIMIT 15''',
        (uid, slug),
    ).fetchall()
    return [
        {
            'id': r['id'],
            'total_questions': r['total_questions'],
            'correct_count': r['correct_count'],
            'accuracy': round(100 * r['correct_count'] / r['total_questions']) if r['total_questions'] else 0,
            'resolved_errors': r['resolved_errors'],
            'completed_at': r['completed_at'],
        }
        for r in rows
    ]


class StagePayload(BaseModel):
    stage: Literal['understand', 'recall', 'apply', 'review']
    mark_understand_done: bool = False


class AnswerPayload(BaseModel):
    stage: Literal['understand', 'apply', 'review']
    question_id: str = Field(min_length=1, max_length=80)
    answer: str = Field(min_length=1, max_length=120)


class RecallRatePayload(BaseModel):
    status: Literal['remembered', 'needs_review']


@router.get('/overview')
def overview(uid: int = Depends(require_user)):
    with db_mod.connect() as db:
        rows = db.execute(
            'SELECT slug, position, title, pinyin_summary, meaning_summary, hsk_level, focus_tag, body_json '
            'FROM cc_groups ORDER BY position ASC'
        ).fetchall()
        groups = []
        review_queue = []
        total_attempts = 0
        total_correct = 0
        total_errors = 0
        completed_groups = 0
        started_groups = 0

        for r in rows:
            body = json.loads(r['body_json'])
            metrics = _compute_group_metrics(db, uid, r['slug'], body)
            total_attempts += metrics['attempts']
            total_correct += metrics['correct_attempts']
            total_errors += metrics['error_count']
            if metrics['status'] == 'completed':
                completed_groups += 1
            if metrics['status'] != 'not_started':
                started_groups += 1
            summary = {
                'slug': r['slug'],
                'position': r['position'],
                'title': r['title'],
                'pinyin_summary': r['pinyin_summary'],
                'meaning_summary': r['meaning_summary'],
                'hsk_level': r['hsk_level'],
                'focus_tag': r['focus_tag'],
                'word_count': len(body.get('words') or []),
                'recall_count': len(body.get('recall_cards') or []),
                'challenge_count': len(body.get('challenge_questions') or []),
                'review_count': len(body.get('review_questions') or []),
                **metrics,
            }
            groups.append(summary)
            if metrics['needs_review']:
                review_queue.append({
                    'slug': r['slug'],
                    'title': r['title'],
                    'pinyin_summary': r['pinyin_summary'],
                    'meaning_summary': r['meaning_summary'],
                    'unresolved_error_count': metrics['unresolved_error_count'],
                    'recall_needs_review': metrics['recall_needs_review'],
                    'accuracy': metrics['accuracy'],
                    'current_stage': metrics['current_stage'],
                })

        recent_reviews_rows = db.execute(
            '''SELECT s.id, s.group_slug, g.title AS group_title, s.total_questions,
                      s.correct_count, s.resolved_errors, s.completed_at
               FROM cc_review_sessions s
               JOIN cc_groups g ON g.slug = s.group_slug
               WHERE s.user_id=?
               ORDER BY s.id DESC LIMIT 6''',
            (uid,),
        ).fetchall()
        recent_reviews = [
            {
                'id': x['id'],
                'group_slug': x['group_slug'],
                'group_title': x['group_title'],
                'total_questions': x['total_questions'],
                'correct_count': x['correct_count'],
                'accuracy': round(100 * x['correct_count'] / x['total_questions']) if x['total_questions'] else 0,
                'resolved_errors': x['resolved_errors'],
                'completed_at': x['completed_at'],
            }
            for x in recent_reviews_rows
        ]

    overall_accuracy = round(100 * total_correct / total_attempts) if total_attempts else 0
    return {
        'brand': {
            'name': 'Context Contrast Studio',
            'tagline': 'Biết từ. Dùng đúng từ.',
            'keyword': 'Lexical Precision',
        },
        'summary': {
            'total_groups': len(groups),
            'completed_groups': completed_groups,
            'started_groups': started_groups,
            'total_attempts': total_attempts,
            'total_correct': total_correct,
            'total_errors': total_errors,
            'accuracy': overall_accuracy,
            'review_needed_count': len(review_queue),
        },
        'groups': groups,
        'review_queue': review_queue,
        'recent_reviews': recent_reviews,
    }


@router.get('/groups/{slug}')
def get_group(slug: str, uid: int = Depends(require_user)):
    with db_mod.connect() as db:
        body = _fetch_group(db, slug)
        metrics = _compute_group_metrics(db, uid, slug, body)

        recall_rows = db.execute(
            'SELECT card_id, status, attempts, updated_at FROM cc_recall_progress '
            'WHERE user_id=? AND group_slug=?',
            (uid, slug),
        ).fetchall()
        recall_map = {r['card_id']: dict(r) for r in recall_rows}

        # Build attempts_map ONLY for questions the user has already answered.
        attempt_rows = db.execute(
            'SELECT stage, question_id, selected_answer, outcome, is_correct, error_type, created_at '
            'FROM cc_attempts WHERE user_id=? AND group_slug=? ORDER BY id ASC',
            (uid, slug),
        ).fetchall()
        latest_attempts: dict[str, dict[str, Any]] = {}
        for r in attempt_rows:
            latest_attempts[r['question_id']] = dict(r)

        lookup = _question_prompt_lookup(body)
        attempts_map: dict[str, dict[str, Any]] = {}
        for qid, att in latest_attempts.items():
            entry = lookup.get(qid)
            if not entry:
                continue
            _, q = entry
            attempts_map[qid] = {
                'stage': att['stage'],
                'selected_answer': att['selected_answer'],
                'outcome': att['outcome'],
                'is_correct': bool(att['is_correct']),
                'preferred_answer': q.get('preferred_answer', ''),
                'accepted_answers': q.get('accepted_answers') or [],
                'explanation': q.get('explanation') or q.get('why_correct') or '',
                'why_correct': q.get('why_correct') or q.get('explanation') or '',
                'distractor_analysis': q.get('distractor_analysis') or {},
                'error_type': att['error_type'] or q.get('error_type') or '',
                'created_at': att['created_at'],
            }

        errors = _group_errors(db, uid, slug, body)
        history = _review_history(db, uid, slug)

    return {
        'slug': body['slug'],
        'position': body['position'],
        'title': body['title'],
        'pinyin_summary': body['pinyin_summary'],
        'meaning_summary': body['meaning_summary'],
        'hsk_level': body['hsk_level'],
        'focus_tag': body['focus_tag'],
        'overview_note': body.get('overview_note', ''),
        'provenance': body.get('provenance', ''),
        'words': body.get('words') or [],
        'diagnostic': _sanitize_question(body['diagnostic']) if body.get('diagnostic') else None,
        'context_switching': body.get('context_switching') or [],
        'recall_cards': [
            _sanitize_recall_card(c, recall_map.get(c['id']))
            for c in (body.get('recall_cards') or [])
        ],
        'challenge_questions': [
            _sanitize_question(q) for q in (body.get('challenge_questions') or [])
        ],
        'review_questions': [
            _sanitize_question(q) for q in (body.get('review_questions') or [])
        ],
        'attempts_map': attempts_map,
        'errors': errors,
        'review_history': history,
        'metrics': metrics,
    }


@router.post('/groups/{slug}/stage', dependencies=[Depends(check_csrf)])
def update_stage(slug: str, payload: StagePayload, uid: int = Depends(require_user)):
    with db_mod.connect() as db:
        body = _fetch_group(db, slug)
        _ensure_state_row(db, uid, slug)
        if payload.mark_understand_done:
            db.execute(
                'UPDATE cc_group_state SET current_stage=?, understand_done=1, updated_at=CURRENT_TIMESTAMP '
                'WHERE user_id=? AND group_slug=?',
                (payload.stage, uid, slug),
            )
        else:
            db.execute(
                'UPDATE cc_group_state SET current_stage=?, updated_at=CURRENT_TIMESTAMP '
                'WHERE user_id=? AND group_slug=?',
                (payload.stage, uid, slug),
            )
        db.commit()
        metrics = _compute_group_metrics(db, uid, slug, body)
    return {'ok': True, 'stage': payload.stage, 'metrics': metrics}


@router.post('/groups/{slug}/answer', dependencies=[Depends(check_csrf)])
def submit_answer(slug: str, payload: AnswerPayload, uid: int = Depends(require_user)):
    with db_mod.connect() as db:
        body = _fetch_group(db, slug)
        question = _find_question(body, payload.stage, payload.question_id)
        if not question:
            raise HTTPException(404, 'Không tìm thấy câu hỏi trong giai đoạn này.')

        graded = _grade_question(question, payload.answer)
        _ensure_state_row(db, uid, slug)

        db.execute(
            '''INSERT INTO cc_attempts(user_id, group_slug, stage, question_id, selected_answer, outcome, is_correct, error_type)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                uid,
                slug,
                payload.stage,
                payload.question_id,
                payload.answer.strip(),
                graded['outcome'],
                int(graded['is_correct']),
                graded['error_type'],
            ),
        )

        # Update stage completion flags deterministically.
        if payload.stage == 'understand':
            db.execute(
                'UPDATE cc_group_state SET understand_done=1, current_stage=\'understand\', '
                'review_done=CASE WHEN ?=0 THEN 0 ELSE review_done END, updated_at=CURRENT_TIMESTAMP '
                'WHERE user_id=? AND group_slug=?',
                (int(graded['is_correct']), uid, slug),
            )
        elif payload.stage == 'apply':
            ch_ids = {q['id'] for q in (body.get('challenge_questions') or [])}
            done_ids = {
                r['question_id']
                for r in db.execute(
                    'SELECT DISTINCT question_id FROM cc_attempts WHERE user_id=? AND group_slug=? AND stage=\'apply\'',
                    (uid, slug),
                ).fetchall()
            }
            apply_done = int(bool(ch_ids) and ch_ids.issubset(done_ids))
            db.execute(
                'UPDATE cc_group_state SET apply_done=max(apply_done, ?), current_stage=\'apply\', '
                'review_done=CASE WHEN ?=0 THEN 0 ELSE review_done END, updated_at=CURRENT_TIMESTAMP '
                'WHERE user_id=? AND group_slug=?',
                (apply_done, int(graded['is_correct']), uid, slug),
            )
        elif payload.stage == 'review':
            rv_qs = body.get('review_questions') or []
            rv_ids = {q['id'] for q in rv_qs}
            rows = db.execute(
                'SELECT question_id, is_correct FROM cc_attempts '
                'WHERE user_id=? AND group_slug=? AND stage=\'review\' ORDER BY id ASC',
                (uid, slug),
            ).fetchall()
            latest_rv = {r['question_id']: bool(r['is_correct']) for r in rows}
            all_answered = bool(rv_ids) and rv_ids.issubset(latest_rv.keys())
            correct_rv = sum(1 for qid in rv_ids if latest_rv.get(qid))
            min_pass = math.ceil(len(rv_ids) * 0.67) if rv_ids else 1
            rv_done = int(all_answered and correct_rv >= min_pass)
            db.execute(
                'UPDATE cc_group_state SET review_done=?, current_stage=\'review\', updated_at=CURRENT_TIMESTAMP '
                'WHERE user_id=? AND group_slug=?',
                (rv_done, uid, slug),
            )

        db.commit()
        metrics = _compute_group_metrics(db, uid, slug, body)
        errors = _group_errors(db, uid, slug, body)

    return {
        'ok': True,
        'stage': payload.stage,
        'question_id': payload.question_id,
        'selected_answer': payload.answer.strip(),
        'recorded_error': not graded['is_correct'],
        **graded,
        'metrics': metrics,
        'errors': errors,
    }


@router.post('/groups/{slug}/recall/{card_id}/reveal', dependencies=[Depends(check_csrf)])
def reveal_recall_card(slug: str, card_id: str, uid: int = Depends(require_user)):
    with db_mod.connect() as db:
        body = _fetch_group(db, slug)
    card = next((c for c in (body.get('recall_cards') or []) if c['id'] == card_id), None)
    if not card:
        raise HTTPException(404, 'Không tìm thấy flashcard.')
    return {
        'card_id': card['id'],
        'answer': card['answer'],
        'pinyin': card.get('pinyin', ''),
        'explanation': card.get('explanation', ''),
        'example': card.get('example', ''),
    }


@router.post('/groups/{slug}/recall/{card_id}', dependencies=[Depends(check_csrf)])
def rate_recall_card(slug: str, card_id: str, payload: RecallRatePayload, uid: int = Depends(require_user)):
    with db_mod.connect() as db:
        body = _fetch_group(db, slug)
        cards = body.get('recall_cards') or []
        card = next((c for c in cards if c['id'] == card_id), None)
        if not card:
            raise HTTPException(404, 'Không tìm thấy flashcard.')

        _ensure_state_row(db, uid, slug)
        db.execute(
            '''INSERT INTO cc_recall_progress(user_id, group_slug, card_id, status, attempts, updated_at)
               VALUES (?, ?, ?, ?, 1, CURRENT_TIMESTAMP)
               ON CONFLICT(user_id, group_slug, card_id) DO UPDATE SET
                 status=excluded.status,
                 attempts=cc_recall_progress.attempts + 1,
                 updated_at=CURRENT_TIMESTAMP''',
            (uid, slug, card_id, payload.status),
        )

        card_ids = {c['id'] for c in cards}
        rated_ids = {
            r['card_id']
            for r in db.execute(
                'SELECT card_id FROM cc_recall_progress WHERE user_id=? AND group_slug=?',
                (uid, slug),
            ).fetchall()
        }
        recall_done = int(bool(card_ids) and card_ids.issubset(rated_ids))
        db.execute(
            'UPDATE cc_group_state SET recall_done=max(recall_done, ?), current_stage=\'recall\', '
            'updated_at=CURRENT_TIMESTAMP WHERE user_id=? AND group_slug=?',
            (recall_done, uid, slug),
        )
        db.commit()

        row = db.execute(
            'SELECT card_id, status, attempts, updated_at FROM cc_recall_progress '
            'WHERE user_id=? AND group_slug=? AND card_id=?',
            (uid, slug, card_id),
        ).fetchone()
        metrics = _compute_group_metrics(db, uid, slug, body)

    return {
        'ok': True,
        'card': dict(row),
        'metrics': metrics,
    }


@router.post('/groups/{slug}/review/complete', dependencies=[Depends(check_csrf)])
def complete_review(slug: str, uid: int = Depends(require_user)):
    with db_mod.connect() as db:
        body = _fetch_group(db, slug)
        rv_qs = body.get('review_questions') or []
        rv_ids = {q['id'] for q in rv_qs}
        rows = db.execute(
            'SELECT question_id, is_correct FROM cc_attempts '
            'WHERE user_id=? AND group_slug=? AND stage=\'review\' ORDER BY id ASC',
            (uid, slug),
        ).fetchall()
        if not rows:
            raise HTTPException(422, 'Hãy làm ít nhất 1 câu Error-based Review trước khi hoàn thành phiên ôn.')

        latest_rv = {r['question_id']: bool(r['is_correct']) for r in rows}
        answered_rv = [qid for qid in rv_ids if qid in latest_rv]
        correct_count = sum(1 for qid in answered_rv if latest_rv[qid])
        total_questions = len(rv_ids) if len(answered_rv) == len(rv_ids) else len(answered_rv)
        min_pass = math.ceil(total_questions * 0.67) if total_questions else 1
        passed = correct_count >= min_pass

        prior_metrics = _compute_group_metrics(db, uid, slug, body)
        if passed:
            resolved_errors = db.execute(
                'SELECT count(DISTINCT question_id) FROM cc_attempts '
                'WHERE user_id=? AND group_slug=? AND is_correct=0',
                (uid, slug),
            ).fetchone()[0]
        else:
            resolved_errors = 0

        _ensure_state_row(db, uid, slug)
        cursor = db.execute(
            '''INSERT INTO cc_review_sessions(user_id, group_slug, total_questions, correct_count, resolved_errors)
               VALUES (?, ?, ?, ?, ?)''',
            (uid, slug, total_questions, correct_count, resolved_errors),
        )
        session_id = cursor.lastrowid
        if passed:
            db.execute(
                'UPDATE cc_group_state SET review_done=1, current_stage=\'review\', updated_at=CURRENT_TIMESTAMP '
                'WHERE user_id=? AND group_slug=?',
                (uid, slug),
            )
        db.commit()

        session_row = dict(
            db.execute(
                'SELECT id, total_questions, correct_count, resolved_errors, completed_at '
                'FROM cc_review_sessions WHERE id=?',
                (session_id,),
            ).fetchone()
        )
        session_row['accuracy'] = (
            round(100 * session_row['correct_count'] / session_row['total_questions'])
            if session_row['total_questions']
            else 0
        )
        session_row['passed'] = passed

        metrics = _compute_group_metrics(db, uid, slug, body)
        history = _review_history(db, uid, slug)

    return {
        'ok': True,
        'passed': passed,
        'session': session_row,
        'metrics': metrics,
        'review_history': history,
    }


@router.get('/errors')
def list_all_errors(uid: int = Depends(require_user)):
    with db_mod.connect() as db:
        groups_rows = db.execute(
            'SELECT slug, title, body_json FROM cc_groups ORDER BY position ASC'
        ).fetchall()
        group_map: dict[str, tuple[str, dict[str, tuple[str, dict[str, Any]]]]] = {}
        for r in groups_rows:
            body = json.loads(r['body_json'])
            group_map[r['slug']] = (r['title'], _question_prompt_lookup(body))

        rows = db.execute(
            '''SELECT id, group_slug, stage, question_id, selected_answer, outcome, error_type, created_at
               FROM cc_attempts
               WHERE user_id=? AND is_correct=0
               ORDER BY id DESC LIMIT 100''',
            (uid,),
        ).fetchall()

        errors = []
        for r in rows:
            title, lookup = group_map.get(r['group_slug'], (r['group_slug'], {}))
            entry = lookup.get(r['question_id'])
            q = entry[1] if entry else {}
            errors.append({
                'id': r['id'],
                'group_slug': r['group_slug'],
                'group_title': title,
                'stage': r['stage'],
                'question_id': r['question_id'],
                'prompt': q.get('prompt', ''),
                'selected_answer': r['selected_answer'],
                'preferred_answer': q.get('preferred_answer', ''),
                'explanation': q.get('explanation') or q.get('why_correct') or '',
                'error_type': r['error_type'] or q.get('error_type') or 'Phân biệt ngữ cảnh',
                'created_at': r['created_at'],
            })
    return {'errors': errors}
