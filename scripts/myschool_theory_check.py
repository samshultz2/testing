"""Check how one myschool.ng theory page reads — paste a question page link:

    .venv/bin/python scripts/myschool_theory_check.py "https://myschool.ng/classroom/mathematics/75923?exam_type=waec&exam_year=2025"

Prints what the downloaded page holds (the Explanation box, embedded Nuxt data)
and the question and model answer the importer gets from it. Changes nothing.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    from utils import myschool as ms
    url = sys.argv[1]
    html = ms.fetch(url, ms._session())
    if not html:
        print('Could not download the page.'); return
    print('Downloaded %d characters.' % len(html))
    i = html.find('Explanation')
    print('"Explanation" found in page: %s' % (i >= 0))
    if i >= 0:
        snippet = re.sub(r'\s+', ' ', html[i:i + 700])
        print('Around it: ' + snippet[:700])
    print('Has __NUXT_DATA__ script: %s' % ('__NUXT_DATA__' in html))
    print('Has "explanation" data field: %s' % bool(re.search(r'"explanation"\s*:', html)))
    found = ms._nuxt_strings(html)
    print('Embedded answer candidates: %d' % len(found))
    if found:
        print('  first: ' + re.sub(r'\s+', ' ', found[0])[:300])
    p = ms.parse_theory(html)
    if not p:
        print('\nThe importer found NO question on this page.'); return
    print('\nQUESTION:\n' + p['stem'][:800])
    print('\nMODEL ANSWER:\n' + (p['answer'][:1200] or '(none found)'))
    print('\nPICTURE: %s' % (p.get('image_url') or '(none)'))


if __name__ == '__main__':
    main()
