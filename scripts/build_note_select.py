"""Copy static/js/note_select.js into the student app (mobile/src/components/noteSelectJs.ts).

    python scripts/build_note_select.py          write it
    python scripts/build_note_select.py --check  exit 1 if the app copy is out of date
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'static', 'js', 'note_select.js')
OUT = os.path.join(ROOT, 'mobile', 'src', 'components', 'noteSelectJs.ts')

APP_CALL = ("noteSelect(function(n){return !!n},function(p){var k=p?p.text:'';if(k===window.__nxLast)return;window.__nxLast=k;"
            "window.ReactNativeWebView&&ReactNativeWebView.postMessage(JSON.stringify({type:'sel',text:k,context:p?p.context:''}))});")


def build():
    js = open(SRC, encoding='utf-8').read()
    script = '<script>window.__nmSelect=true;' + js + APP_CALL + '</script>'
    lit = script.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
    return ('// Made by scripts/build_note_select.py from static/js/note_select.js: do not edit here.\n'
            '// "Explain this" in topic notes: tells the app what is highlighted or which formula was tapped.\n'
            'export const NOTE_SELECT_JS = `' + lit + '`;\n')


if __name__ == '__main__':
    text = build()
    if '--check' in sys.argv:
        sys.exit(0 if os.path.exists(OUT) and open(OUT, encoding='utf-8').read() == text else 1)
    open(OUT, 'w', encoding='utf-8').write(text)
    print('wrote', os.path.relpath(OUT, ROOT))
