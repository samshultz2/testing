"""The website's explanation layout (static/js/explain_format.js,
static/css/explain.css) is built from the student app's
mobile/src/components/steps.ts. If this fails, run:
    bash scripts/build_explain_js.sh"""
import hashlib
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _hash():
    with open(os.path.join(ROOT, 'mobile/src/components/steps.ts'), 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()[:12]


def test_website_copy_is_built_from_the_app_file():
    for rel in ('static/js/explain_format.js', 'static/css/explain.css'):
        with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
            head = f.readline()
        m = re.search(r'steps\.ts \(([0-9a-f]{12})\)', head)
        assert m and m.group(1) == _hash(), rel + ' is out of date: run bash scripts/build_explain_js.sh'


def test_study_pages_load_the_layout():
    with open(os.path.join(ROOT, 'templates/mock_jamb/_mathjax.html'), encoding='utf-8') as f:
        t = f.read()
    assert 'js/explain_format.js' in t and 'css/explain.css' in t
