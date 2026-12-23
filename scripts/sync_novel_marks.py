"""Copy static/js/novel_marks.js into the student app as a string
(mobile/src/components/novelMarksJs.ts), so the website and the app share one
highlighter. tests/test_novel_marks.py checks the copy is up to date."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'static', 'js', 'novel_marks.js')
DST = os.path.join(ROOT, 'mobile', 'src', 'components', 'novelMarksJs.ts')


def generated():
    src = open(SRC, encoding='utf-8').read()
    return ('// Generated from static/js/novel_marks.js by scripts/sync_novel_marks.py: do not edit.\n'
            'export const NOVEL_MARKS_JS: string = ' + json.dumps(src) + ';\n')


if __name__ == '__main__':
    open(DST, 'w', encoding='utf-8').write(generated())
    print('wrote', os.path.relpath(DST, ROOT))
