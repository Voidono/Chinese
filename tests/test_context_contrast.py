"""Offline integration tests for Context Contrast Studio (AI-independent MVP)."""
import json
from pathlib import Path
from test_core import client, signup


def test_seed_completeness_and_no_verbatim_overlap():
    seed_path = Path(__file__).resolve().parent.parent / 'app' / 'context_contrast_seed.json'
    groups = json.loads(seed_path.read_text(encoding='utf-8'))
    assert len(groups) == 5
    slugs = [g['slug'] for g in groups]
    assert slugs == [
        'kanwang-canguan-fangwen',
        'bangmang-bangzhu',
        'jingyan-jingli',
        'bianhua-gaibian',
        'liaojie-lijie',
    ]

    total_words = 0
    total_recall = 0
    required_word_fields = (
        'hanzi',
        'pinyin',
        'meaning_vi',
        'pos',
        'nuance',
        'target_scope',
        'structure_collocations',
        'example_zh',
        'example_pinyin',
        'example_vi',
        'inappropriate_cases',
    )

    for g in groups:
        assert len(g['words']) >= 2
        total_words += len(g['words'])
        for w in g['words']:
            for field in required_word_fields:
                assert str(w.get(field, '')).strip(), f"Missing {field} in {g['slug']}"
        assert g.get('diagnostic') is not None
        assert len(g.get('context_switching') or []) >= 3
        assert len(g.get('recall_cards') or []) >= 3
        total_recall += len(g['recall_cards'])
        assert len(g.get('challenge_questions') or []) >= 3
        assert len(g.get('review_questions') or []) >= 3
        assert 'chuyên gia kiểm duyệt độc lập' in g.get('provenance', '') or 'chưa gắn nhãn' in g.get('provenance', '')

        diag_prompt = g['diagnostic']['prompt'].strip()
        for ch in g['challenge_questions']:
            assert ch['prompt'].strip() != diag_prompt, (
                f"Challenge question {ch['id']} duplicates diagnostic prompt verbatim"
            )

    assert total_words == 11
    assert total_recall == 15


def test_auth_csrf_and_zero_fake_stats(client):
    c, _ = client
    assert c.get('/api/context-contrast/overview').status_code == 401
    assert c.get('/api/context-contrast/groups/kanwang-canguan-fangwen').status_code == 401
    assert c.get('/api/context-contrast/errors').status_code == 401

    hdr = signup(c, 'cc_fresh@example.edu')
    # Missing CSRF must fail with 403
    assert c.post(
        '/api/context-contrast/groups/kanwang-canguan-fangwen/stage',
        json={'stage': 'recall'},
    ).status_code == 403
    assert c.get('/api/context-contrast/groups/unknown-slug').status_code == 404

    ov = c.get('/api/context-contrast/overview').json()
    assert ov['summary'] == {
        'total_groups': 5,
        'completed_groups': 0,
        'started_groups': 0,
        'total_attempts': 0,
        'total_correct': 0,
        'total_errors': 0,
        'accuracy': 0,
        'review_needed_count': 0,
    }
    assert ov['review_queue'] == []
    assert ov['recent_reviews'] == []
    assert len(ov['groups']) == 5
    for g in ov['groups']:
        assert g['status'] == 'not_started'
        assert g['attempts'] == 0
        assert g['accuracy'] == 0


def test_no_answer_leakage_before_submission(client):
    c, _ = client
    signup(c, 'cc_noleak@example.edu')
    g = c.get('/api/context-contrast/groups/kanwang-canguan-fangwen').json()

    forbidden_q = {'preferred_answer', 'accepted_answers', 'explanation', 'why_correct', 'distractor_analysis'}
    assert not (forbidden_q & set(g['diagnostic'].keys()))
    for q in g['challenge_questions'] + g['review_questions']:
        assert not (forbidden_q & set(q.keys()))

    forbidden_rc = {'answer', 'pinyin', 'explanation', 'example'}
    for card in g['recall_cards']:
        assert not (forbidden_rc & set(card.keys()))
    assert g['attempts_map'] == {}


def test_full_90s_demo_journey_and_multiuser_isolation(client):
    c, _ = client
    hdr1 = signup(c, 'demo_user1@example.edu')
    slug = 'kanwang-canguan-fangwen'

    # 1. Intentionally pick wrong diagnostic answer A (参观) instead of B (看望)
    res_wrong = c.post(
        f'/api/context-contrast/groups/{slug}/answer',
        headers=hdr1,
        json={'stage': 'understand', 'question_id': 'g1_diag', 'answer': '参观'},
    )
    assert res_wrong.status_code == 200
    body_wrong = res_wrong.json()
    assert body_wrong['is_correct'] is False
    assert body_wrong['outcome'] == 'incorrect'
    assert body_wrong['preferred_answer'] == '看望'
    assert body_wrong['recorded_error'] is True
    assert set(body_wrong['distractor_analysis'].keys()) == {'参观', '看望', '访问'}
    assert body_wrong['metrics']['understand_done'] is True
    assert body_wrong['metrics']['needs_review'] is True
    assert body_wrong['metrics']['status'] == 'needs_review'

    # Group must appear in review_queue and errors endpoint
    ov1 = c.get('/api/context-contrast/overview').json()
    assert ov1['summary']['total_errors'] == 1
    assert ov1['summary']['review_needed_count'] == 1
    assert ov1['review_queue'][0]['slug'] == slug
    errs1 = c.get('/api/context-contrast/errors').json()['errors']
    assert len(errs1) == 1
    assert errs1[0]['selected_answer'] == '参观'
    assert errs1[0]['preferred_answer'] == '看望'

    # 2. Contextual Recall: reveal and rate all 3 cards
    for card_id in ('g1_rc1', 'g1_rc2', 'g1_rc3'):
        rev = c.post(
            f'/api/context-contrast/groups/{slug}/recall/{card_id}/reveal',
            headers=hdr1,
            json={},
        )
        assert rev.status_code == 200
        assert rev.json()['answer']
        rate = c.post(
            f'/api/context-contrast/groups/{slug}/recall/{card_id}',
            headers=hdr1,
            json={'status': 'remembered'},
        )
        assert rate.status_code == 200
    assert rate.json()['metrics']['recall_done'] is True
    assert rate.json()['metrics']['recall_remembered'] == 3

    # 3. Context Challenge (all 3 fresh questions)
    for qid, ans in [('g1_ch1', '看望'), ('g1_ch2', '参观。'), ('g1_ch3', '访问')]:
        r = c.post(
            f'/api/context-contrast/groups/{slug}/answer',
            headers=hdr1,
            json={'stage': 'apply', 'question_id': qid, 'answer': ans},
        )
        assert r.status_code == 200
        assert r.json()['outcome'] == 'preferred'
        assert r.json()['is_correct'] is True
    assert r.json()['metrics']['apply_done'] is True

    # 4. Error-based Review (cannot complete before answering)
    c.post('/api/context-contrast/groups/bangmang-bangzhu/review/complete', headers=hdr1, json={})
    empty_rv = c.post(
        '/api/context-contrast/groups/bangmang-bangzhu/review/complete',
        headers=hdr1,
        json={},
    )
    assert empty_rv.status_code == 422

    for qid, ans in [('g1_rv1', '看望'), ('g1_rv2', '参观'), ('g1_rv3', '访问')]:
        rr = c.post(
            f'/api/context-contrast/groups/{slug}/answer',
            headers=hdr1,
            json={'stage': 'review', 'question_id': qid, 'answer': ans},
        )
        assert rr.status_code == 200
        assert rr.json()['is_correct'] is True

    done_rv = c.post(
        f'/api/context-contrast/groups/{slug}/review/complete',
        headers=hdr1,
        json={},
    )
    assert done_rv.status_code == 200
    done_data = done_rv.json()
    assert done_data['passed'] is True
    assert done_data['session']['accuracy'] == 100
    assert done_data['session']['resolved_errors'] == 1
    assert done_data['metrics']['review_done'] is True
    assert done_data['metrics']['status'] == 'completed'
    assert done_data['metrics']['progress_pct'] == 100
    assert done_data['metrics']['unresolved_error_count'] == 0
    assert len(done_data['review_history']) == 1

    # 5. Multi-user isolation: User 2 must see a completely clean slate
    c.post('/api/auth/logout', headers=hdr1)
    signup(c, 'demo_user2@example.edu')
    ov2 = c.get('/api/context-contrast/overview').json()
    assert ov2['summary']['total_attempts'] == 0
    assert ov2['summary']['completed_groups'] == 0
    assert ov2['review_queue'] == []
    assert c.get('/api/context-contrast/errors').json()['errors'] == []
    g2 = c.get(f'/api/context-contrast/groups/{slug}').json()
    assert g2['attempts_map'] == {}
    assert g2['review_history'] == []
    assert g2['metrics']['status'] == 'not_started'


def test_non_mechanical_three_tier_grading(client):
    c, _ = client
    hdr = signup(c, 'nuance@example.edu')

    # Group 3: 经验 vs 经历 (accepted alternative)
    r_pref = c.post(
        '/api/context-contrast/groups/jingyan-jingli/answer',
        headers=hdr,
        json={'stage': 'review', 'question_id': 'g3_rv1', 'answer': '经验'},
    ).json()
    assert r_pref['outcome'] == 'preferred' and r_pref['is_correct'] is True

    r_acc = c.post(
        '/api/context-contrast/groups/jingyan-jingli/answer',
        headers=hdr,
        json={'stage': 'review', 'question_id': 'g3_rv1', 'answer': '经历'},
    ).json()
    assert r_acc['outcome'] == 'accepted' and r_acc['is_correct'] is True

    # Group 3 strict verb slot: 经验 must be rejected
    r_bad = c.post(
        '/api/context-contrast/groups/jingyan-jingli/answer',
        headers=hdr,
        json={'stage': 'review', 'question_id': 'g3_rv2', 'answer': '经验'},
    ).json()
    assert r_bad['outcome'] == 'incorrect' and r_bad['is_correct'] is False

    # Group 2 strict separable verb: 帮个忙
    r_bm_ok = c.post(
        '/api/context-contrast/groups/bangmang-bangzhu/answer',
        headers=hdr,
        json={'stage': 'review', 'question_id': 'g2_rv2', 'answer': '忙'},
    ).json()
    assert r_bm_ok['outcome'] == 'preferred' and r_bm_ok['is_correct'] is True
    r_bm_bad = c.post(
        '/api/context-contrast/groups/bangmang-bangzhu/answer',
        headers=hdr,
        json={'stage': 'review', 'question_id': 'g2_rv2', 'answer': '帮助'},
    ).json()
    assert r_bm_bad['outcome'] == 'incorrect' and r_bm_bad['is_correct'] is False

    # Group 2 nuanced sentence: 朋友主动来____我搬家
    r_nuance = c.post(
        '/api/context-contrast/groups/bangmang-bangzhu/answer',
        headers=hdr,
        json={'stage': 'review', 'question_id': 'g2_rv4', 'answer': '帮忙'},
    ).json()
    assert r_nuance['outcome'] == 'accepted' and r_nuance['is_correct'] is True

    # Group 5 nuanced & strict
    r_lj_acc = c.post(
        '/api/context-contrast/groups/liaojie-lijie/answer',
        headers=hdr,
        json={'stage': 'review', 'question_id': 'g5_rv2', 'answer': '了解'},
    ).json()
    assert r_lj_acc['outcome'] == 'accepted' and r_lj_acc['is_correct'] is True
    r_lj_bad = c.post(
        '/api/context-contrast/groups/liaojie-lijie/answer',
        headers=hdr,
        json={'stage': 'review', 'question_id': 'g5_rv4', 'answer': '理解'},
    ).json()
    assert r_lj_bad['outcome'] == 'incorrect' and r_lj_bad['is_correct'] is False


def test_hsk58_preserved_and_static_assets_served(client):
    c, _ = client
    signup(c, 'preserve@example.edu')
    courses = c.get('/api/hsk').json()
    assert [x['total'] for x in courses] == [15, 15, 18, 10]
    assert sum(x['total'] for x in courses) == 58

    cfg = c.get('/api/config').json()
    assert cfg['ai_enabled'] is False
    # Works completely without AI key
    assert c.get('/api/context-contrast/overview').status_code == 200

    for path in ('/', '/static/context_contrast.js', '/static/context_contrast.css', '/static/app.js', '/static/hsk.js'):
        resp = c.get(path)
        assert resp.status_code == 200
        assert len(resp.text) > 100
    index_html = c.get('/').text
    assert 'context_contrast.js' in index_html
    assert 'context_contrast.css' in index_html
