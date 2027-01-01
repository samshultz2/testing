"""Copy static/js/note_select.js into the student app (mobile/src/components/noteSelectJs.ts),
static/js/math_wrap.js (long formulas break nicely) into mobile/src/components/mathWrapJs.ts,
and static/js/quick_check.js into mobile/src/components/quickCheckJs.ts.

    python scripts/build_note_select.py          write it
    python scripts/build_note_select.py --check  exit 1 if the app copy is out of date
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'static', 'js', 'note_select.js')
OUT = os.path.join(ROOT, 'mobile', 'src', 'components', 'noteSelectJs.ts')
WRAP_SRC = os.path.join(ROOT, 'static', 'js', 'math_wrap.js')
WRAP_OUT = os.path.join(ROOT, 'mobile', 'src', 'components', 'mathWrapJs.ts')
QC_SRC = os.path.join(ROOT, 'static', 'js', 'quick_check.js')
QC_OUT = os.path.join(ROOT, 'mobile', 'src', 'components', 'quickCheckJs.ts')

APP_CALL = ("noteSelect(function(n){return !!n},function(p){var k=p?p.text:'';if(k===window.__nxLast)return;window.__nxLast=k;"
            "window.ReactNativeWebView&&ReactNativeWebView.postMessage(JSON.stringify({type:'sel',text:k,context:p?p.context:''}))});")


def build():
    js = open(SRC, encoding='utf-8').read()
    script = '<script>window.__nmSelect=true;' + js + APP_CALL + '</script>'
    lit = script.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
    return ('// Made by scripts/build_note_select.py from static/js/note_select.js: do not edit here.\n'
            '// "Explain this" in topic notes: tells the app what is highlighted or which formula was tapped.\n'
            'export const NOTE_SELECT_JS = `' + lit + '`;\n')


def build_wrap():
    js = open(WRAP_SRC, encoding='utf-8').read()
    lit = js.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
    return ('// Made by scripts/build_note_select.py from static/js/math_wrap.js: do not edit here.\n'
            '// Long formulas break onto the next line at sensible places (every maths page in the app).\n'
            'export const MATH_WRAP_JS = `' + lit + '`;\n')


def build_qc():
    js = open(QC_SRC, encoding='utf-8').read()
    lit = ('<script>' + js + '</script>').replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
    return ('// Made by scripts/build_note_select.py from static/js/quick_check.js: do not edit here.\n'
            '// Quick check under each notes section: tap an option to mark it.\n'
            'export const QUICK_CHECK_JS = `' + lit + '`;\n')


if __name__ == '__main__':
    outs = [(OUT, build()), (WRAP_OUT, build_wrap()), (QC_OUT, build_qc())]
    if '--check' in sys.argv:
        sys.exit(0 if all(os.path.exists(o) and open(o, encoding='utf-8').read() == t for o, t in outs) else 1)
    for o, t in outs:
        open(o, 'w', encoding='utf-8').write(t)
        print('wrote', os.path.relpath(o, ROOT))
