"""Formula sheets cover every syllabus topic, with shortcuts, and no dollar maths."""
import importlib
import re

import pytest

from utils import fact_sheets as fs
from utils import topic_notes as tn

DONE = {'mathematics': 'mathematics', 'physics': 'physics', 'chemistry': 'chemistry',
        'further mathematics': 'further_mathematics', 'economics': 'economics',
        'accounting': 'accounting', 'geography': 'geography',
        'biology': 'biology'}          # sheet key -> ready_notes module (its PLAN = syllabus topics)


@pytest.mark.parametrize('key,mod', sorted(DONE.items()))
def test_every_topic_has_a_section(key, mod):
    body = fs.SHEETS[key]
    heads = re.findall(r'^## (.+)$', body, re.M)
    plan = importlib.import_module('utils.ready_notes.' + mod).PLAN
    assert [t for t in plan if t not in heads] == []
    assert '$' not in body
    assert body.count('\\(') == body.count('\\)')
    for part in re.split(r'^## ', body, flags=re.M)[1:]:
        assert part.count('\n- ') >= 2, part.splitlines()[0]
    html = str(tn.render(body))
    assert html.count('tn-ex-t sc') >= len(plan) and 'tn-ex wh' in html


def test_shortcut_cards_stay_one_sentence():
    h = str(tn.render('- **A:** x ⚡ Where: a = 1; b = 2 ⚡ Shortcut: do this; then that'))
    assert 'tn-ex sc' in h and 'tn-ex wh' in h and 'class="tn-ln"' not in h


def test_further_maths_subject_gets_its_sheet():
    from types import SimpleNamespace as NS
    assert 'Binomial Theorem' in fs.ready_body(NS(name='Further Mathematics'))
    assert 'Binomial Theorem' not in fs.ready_body(NS(name='Mathematics'))
