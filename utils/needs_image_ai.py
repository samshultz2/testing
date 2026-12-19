"""AI second opinion for the Mock JAMB "needs images" queue.

The queue holds bank questions flagged as needing a picture they don't have:
flagged on import, or worded around a figure ("the diagram above", "Fig. 2").
Some are false alarms: the word "diagram" is incidental, or everything needed
is already in the text. This asks Claude, a few questions at a time, whether a
student would really have to SEE a picture to answer. A question is cleared
(marked "no image needed") only when the model is confident the text alone is
enough; anything uncertain stays in the queue for a person to look at.

Never cleared, whatever the model says:
- a question whose picture file went missing (it clearly had one), and
- a question someone marked "image required".

Only the question text, its options, its passage (if any) and why it was
flagged are sent. Uses the same Anthropic key and model as the bank's topic
tagging (Settings → OCR, or ANTHROPIC_API_KEY).
"""
from __future__ import annotations

import json
import re

BATCH = 8                    # questions per call (one request, well inside the worker timeout)
_TAGS = re.compile(r'<[^>]+>')


def config():
    """(ok, cfg_or_error_message)."""
    from utils.waec_ocr import _vision_config
    cfg = _vision_config()
    if not cfg['installed']:
        return False, 'The AI package is not installed on the server (pip install anthropic).'
    if not cfg['has_key']:
        return False, 'No AI key is set up. Add an Anthropic API key in Settings → OCR.'
    return True, cfg


def _plain(html, cap):
    t = _TAGS.sub(' ', html or '')
    t = (t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<')
          .replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'"))
    return re.sub(r'\s+', ' ', t).strip()[:cap]


def locked_reason(q):
    """Why this question must stay in the queue without asking, or None."""
    from utils import mock_figures
    if mock_figures._has(q.image_url) and mock_figures.local_missing(q.image_url):
        return 'It had a picture whose file is missing'
    if q.passage is not None and mock_figures._has(q.passage.image_url) \
            and mock_figures.local_missing(q.passage.image_url):
        return "Its passage's picture file is missing"
    if getattr(q, 'image_required', False):
        return 'Marked "image required"'
    return None


def _prompt(rows, subj_name):
    from utils import mock_figures
    items = []
    for q in rows:
        opts = {L: _plain(getattr(q, 'option_' + L.lower(), ''), 300)
                for L in 'ABCDE' if getattr(q, 'option_' + L.lower(), None)}
        item = {'id': q.id, 'subject': subj_name.get(q.subject_id, ''),
                'flagged_because': mock_figures.reason(q),
                'question': _plain(q.question_text, 1500), 'options': opts}
        if q.passage is not None and q.passage.body:
            item['passage'] = _plain(q.passage.body, 1500)
        items.append(item)
    return (
        "You review exam questions (Nigerian JAMB/WAEC past questions) that were automatically "
        "flagged as needing a picture (diagram, figure, graph, chart, map, circuit, table image, "
        "structure drawing) that the question does not have.\n\n"
        "For each question decide: would a student need to SEE a picture that is not in the text "
        "below to answer it correctly?\n"
        "- needed=true when the question depends on a figure that isn't written out: e.g. \"in the "
        "diagram above\", \"the graph shows\", \"use the figure\", \"the shaded region\", a labelled "
        "drawing, readings from a chart, or any data the student cannot get from the text.\n"
        "- needed=false only when everything required is already in the text: the figure word is "
        "incidental (e.g. \"draw a diagram\" in a theory prompt, \"a Venn diagram\" whose sets are "
        "listed, \"the table\" when the numbers are given), or the question is fully solvable from "
        "the values and options given.\n"
        "- Mathematical notation written as text or LaTeX counts as text, not a picture.\n"
        "Set confident=true only when you are sure. If in doubt, needed=true.\n\n"
        "Reply with ONLY a JSON array, one object per question, in this form:\n"
        '[{"id": <id>, "needed": true|false, "confident": true|false, "why": "<at most 15 words>"}]\n\n'
        "Questions:\n" + json.dumps(items, ensure_ascii=False)
    )


def _extract(text):
    from utils.mock_bank_ai_retag import _extract_json_array
    out = {}
    for obj in _extract_json_array(text) or []:
        if not isinstance(obj, dict):
            continue
        try:
            qid = int(obj.get('id'))
        except (TypeError, ValueError):
            continue
        out[qid] = {'needed': obj.get('needed') is not False,
                    'confident': obj.get('confident') is True,
                    'why': str(obj.get('why') or '').strip()[:160]}
    return out


def ask(rows, subj_name, cfg):
    """{id: {'needed', 'confident', 'why'}} from the model for these rows."""
    import anthropic
    from utils.ai_tag_params import create
    client = anthropic.Anthropic(api_key=cfg['key'], timeout=90.0)
    resp = create(client, cfg['model'], 1500,
                  messages=[{'role': 'user', 'content': _prompt(rows, subj_name)}])
    if getattr(resp, 'stop_reason', None) == 'refusal':
        return {}
    text = ''.join(getattr(b, 'text', '') or '' for b in (resp.content or []) if getattr(b, 'type', '') == 'text')
    return _extract(text)


def check(rows, subj_name):
    """Check these flagged questions and clear the false alarms.

    Returns ``{'cleared': [{id, why}], 'kept': [{id, why}], 'error': str|None}``.
    Clearing sets ``needs_image=False, image_not_needed=True`` (the same as
    "No image needed"); the caller commits."""
    ok, cfg = config()
    if not ok:
        return {'cleared': [], 'kept': [], 'error': cfg}
    cleared, kept, todo = [], [], []
    for q in rows:
        why = locked_reason(q)
        if why:
            kept.append({'id': q.id, 'why': why})
        else:
            todo.append(q)
    if todo:
        try:
            verdicts = ask(todo, subj_name, cfg)
        except Exception as e:                 # API down, bad key, rate limit…
            msg = str(e)
            low = msg.lower()
            if 'authentication' in low or 'api key' in low or '401' in msg:
                err = 'The AI key was refused. Check the key in Settings → OCR.'
            elif 'rate' in low or '429' in msg or 'overloaded' in low or '529' in msg:
                err = 'The AI service is busy. Wait a minute and try again.'
            else:
                err = 'The AI check could not be completed. Try again shortly.'
            return {'cleared': [], 'kept': kept, 'error': err}
        for q in todo:
            v = verdicts.get(q.id)
            if v and not v['needed'] and v['confident']:
                q.needs_image = False
                q.image_not_needed = True
                cleared.append({'id': q.id, 'why': v['why'] or 'The text has everything needed.'})
            else:
                kept.append({'id': q.id, 'why': (v or {}).get('why') or 'Looks like it needs a picture.'})
    return {'cleared': cleared, 'kept': kept, 'error': None}
