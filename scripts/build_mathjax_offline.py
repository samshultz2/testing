"""Build static/vendor/mathjax/tex-mml-svg-ext.js: MathJax's SVG build with its
TeX extensions inside, for the student app's offline copy (mobile/src/offline/maths.ts).

MathJax loads extensions (\\ce chemistry, \\cancel, \\boldsymbol, \\color …) as
separate files when a formula first uses one; a phone with no data can't fetch
them, and one failed fetch stops every formula on the page from drawing. This
puts them in the one saved file, behind a loader hook. html.js (\\href, \\style,
\\class) is left out: those commands only show their content (see the macros in
the MathJax configs).

Run after changing static/vendor/mathjax:  python scripts/build_mathjax_offline.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static', 'vendor', 'mathjax')
SKIP = {'html', 'all-packages', 'bussproofs'}


def build():
    ext = os.path.join(ROOT, 'input', 'tex', 'extensions')
    names = sorted(f[:-3] for f in os.listdir(ext) if f.endswith('.js') and f[:-3] not in SKIP)
    files = {n: open(os.path.join(ext, n + '.js'), encoding='utf-8').read() for n in names}
    pre = ("/* EduSyncra: tex-mml-svg.js (MathJax 3.2.2) with its TeX extensions inside, for the student app's\n"
           " * offline copy: \\\\ce, \\\\cancel, \\\\boldsymbol, \\\\color … load from here instead of the network.\n"
           " * Built by scripts/build_mathjax_offline.py (all extensions but html, which makes links). */\n"
           "(function(){var X=" + json.dumps(files, separators=(',', ':')) + ";"
           "var M=window.MathJax=window.MathJax||{};if(M.version)return;M.loader=M.loader||{};"
           "M.loader.require=function(u){var m=String(u).match(/extensions\\/([\\w-]+)\\.js$/);"
           "if(m&&X[m[1]]){(0,eval)(X[m[1]]);return Promise.resolve()}"
           "return new Promise(function(ok,no){var s=document.createElement('script');s.src=u;s.onload=ok;s.onerror=no;"
           "document.head.appendChild(s)})};})();\n")
    main = open(os.path.join(ROOT, 'tex-mml-svg.js'), encoding='utf-8').read()
    with open(os.path.join(ROOT, 'tex-mml-svg-ext.js'), 'w', encoding='utf-8') as f:
        f.write(pre + main)
    return names


if __name__ == '__main__':
    print('built with', ', '.join(build()))
