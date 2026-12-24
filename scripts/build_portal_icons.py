"""Build the small Font Awesome subset used by the student-facing pages (the
exam portal, Mock JAMB sitting, study area and the sign-in pages).

The full Font Awesome set costs ~170 KB on a phone's first visit (22 KB CSS +
150 KB solid font, more with regular/brands) — several seconds on a slow
network, for a few dozen icons. This script scans those pages' templates (and
the partials and scripts they pull in) for ``fa-*`` names and writes:

    static/vendor/fontawesome/portal/fa-portal.css
    static/vendor/fontawesome/portal/fa-solid.woff2 / fa-regular.woff2 / fa-brands.woff2

Run it after adding an icon to one of those pages (tests/test_portal_speed.py
fails until you do):

    pip install fonttools brotli      # build-time only
    python scripts/build_portal_icons.py
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TPL = os.path.join(ROOT, 'templates')
STATIC = os.path.join(ROOT, 'static')
FA = os.path.join(STATIC, 'vendor', 'fontawesome')
OUT = os.path.join(FA, 'portal')

LAYOUTS = ('cbt/portal_base.html', 'auth/_layout.html')
# Student pages that are complete documents of their own (no layout).
STANDALONE = ('cbt/portal_take.html',)
# Names that are font-awesome utility classes, not icons.
UTILITY = {'fa-spin', 'fa-pulse', 'fa-fw', 'fa-lg', 'fa-xs', 'fa-sm', 'fa-xl', 'fa-2x', 'fa-3x', 'fa-1x',
           'fa-solid', 'fa-regular', 'fa-brands', 'fa-classic', 'fa-beat', 'fa-fade', 'fa-shake', 'fa-bounce',
           'fa-flip', 'fa-rotate-90', 'fa-rotate-180', 'fa-rotate-270', 'fa-stack', 'fa-stack-1x', 'fa-stack-2x',
           'fa-inverse', 'fa-ul', 'fa-li', 'fa-border', 'fa-portal', 'fa-pull-left', 'fa-pull-right', 'fa-2xs', 'fa-2xl'}

# Icon names the pages build at render time (flash messages: "fa-{{ icon }}").
EXTRA = {'fa-circle-exclamation', 'fa-circle-check', 'fa-triangle-exclamation', 'fa-circle-info',
         # study badges (utils/badges.py FAMILIES: "fa-{{ f.icon }}")
         'fa-pen', 'fa-fire', 'fa-bolt', 'fa-file-lines', 'fa-trophy', 'fa-star', 'fa-handshake'}
# Python modules whose data feeds icon names into these pages.
PY_SOURCES = ('routes/cbt.py', 'routes/mock_jamb.py', 'utils/study.py', 'utils/study_coach.py',
              'utils/student_activity.py', 'utils/student_presence.py', 'utils/mock_jamb_sitting.py')

_EXTENDS = re.compile(r"""{%-?\s*extends\s+["']([^"']+)["']""")
_REFS = re.compile(r"""{%-?\s*(?:include|import|from|extends)\s+["']([^"']+)["']""")
_STATIC_JS = re.compile(r"""(?:filename=|bundle_url\()\s*["']((?:js|css)/[^"']+\.(?:js|css))["']""")
_ICON = re.compile(r"fa-[a-z0-9]+(?:-[a-z0-9]+)*")


def _read(p):
    try:
        with open(p, encoding='utf-8') as f:
            return f.read()
    except OSError:
        return ''


def portal_templates():
    """Templates that render inside the student / sign-in layouts, plus every
    partial they include or import, transitively."""
    all_t = {}
    for d, _dirs, files in os.walk(TPL):
        for fn in files:
            if fn.endswith('.html'):
                rel = os.path.relpath(os.path.join(d, fn), TPL).replace(os.sep, '/')
                all_t[rel] = _read(os.path.join(d, fn))

    def chain(rel, seen=()):
        m = _EXTENDS.search(all_t.get(rel, ''))
        if not m or m.group(1) in seen:
            return []
        return [m.group(1)] + chain(m.group(1), seen + (m.group(1),))

    roots = {rel for rel in all_t if rel in LAYOUTS or rel in STANDALONE or any(x in LAYOUTS for x in chain(rel))}
    todo, done = list(roots), set()
    while todo:
        t = todo.pop()
        if t in done or t not in all_t:
            continue
        done.add(t)
        todo.extend(_REFS.findall(all_t[t]))
    return {t: all_t[t] for t in done}


def used_icons():
    tpls = portal_templates()
    text = list(tpls.values())
    for src in tpls.values():
        for js in _STATIC_JS.findall(src):
            if js.endswith('.js'):
                text.append(_read(os.path.join(STATIC, js)))
    for py in PY_SOURCES:
        text.append(_read(os.path.join(ROOT, py)))
    for d, _dirs, files in os.walk(os.path.join(ROOT, 'utils')):
        for fn in files:
            if fn.startswith(('study', 'mock_jamb_portal')) and fn.endswith('.py'):
                text.append(_read(os.path.join(d, fn)))
    names = set(EXTRA)
    for t in text:
        names.update(_ICON.findall(t))
    return sorted(n for n in names if n not in UTILITY), sorted(tpls)


_GLYPH = re.compile(r'((?:\.fa-[a-z0-9-]+:before,?)+)\{content:"\\([0-9a-f]+)"\}')
_FONTFACE = re.compile(r'@font-face\{[^}]*\}')


def build(write=True):
    css = _read(os.path.join(FA, 'css', 'all.min.css'))
    names, tpls = used_icons()
    want = set(names)
    codepoints, known = set(), set()

    def keep(m):
        sels = [s for s in m.group(1).split(',') if s]
        for s in sels:
            known.add(s[1:-len(':before')])
        mine = [s for s in sels if s[1:-len(':before')] in want]
        if not mine:
            return ''
        codepoints.add(int(m.group(2), 16))
        return ','.join(mine) + '{content:"\\%s"}' % m.group(2)

    out = _GLYPH.sub(keep, css)
    out = _FONTFACE.sub('', out)
    # drop the v4/v5 compatibility font-family shims that only point at the dropped faces
    header = ('/* Font Awesome Free 6.4.0 subset for the student pages — generated by '
              'scripts/build_portal_icons.py; do not edit. License: https://fontawesome.com/license/free */\n')
    body = re.sub(r'/\*!.*?\*/', '', out, flags=re.S).strip()
    missing = sorted(n for n in names if n not in known)
    versions = {}
    if write:
        import hashlib
        from fontTools import subset
        os.makedirs(OUT, exist_ok=True)
        for src, dst in (('fa-solid-900.ttf', 'fa-solid.woff2'), ('fa-regular-400.ttf', 'fa-regular.woff2'),
                         ('fa-brands-400.ttf', 'fa-brands.woff2')):
            opts = subset.Options()
            opts.flavor = 'woff2'
            opts.layout_features = ['*']
            opts.notdef_outline = True
            font = subset.load_font(os.path.join(FA, 'webfonts', src), opts)
            have = set(font.getBestCmap() or {})
            sub = subset.Subsetter(opts)
            sub.populate(unicodes=sorted(codepoints & have) or [0x20])
            sub.subset(font)
            path = os.path.join(OUT, dst)
            subset.save_font(font, path, opts)
            with open(path, 'rb') as f:
                versions[dst] = hashlib.sha1(f.read()).hexdigest()[:10]

    def face(family, weight, fn):
        v = ('?v=' + versions[fn]) if fn in versions else ''
        return ('@font-face{font-family:"%s";font-style:normal;font-weight:%d;font-display:block;'
                'src:url(%s%s) format("woff2")}' % (family, weight, fn, v))

    out = (header + face('Font Awesome 6 Free', 900, 'fa-solid.woff2') + face('Font Awesome 6 Free', 400, 'fa-regular.woff2')
           + face('Font Awesome 6 Brands', 400, 'fa-brands.woff2') + body)
    if write:
        import json
        with open(os.path.join(OUT, 'fa-portal.css'), 'w', encoding='utf-8') as f:
            f.write(out)
        # The pages preload the solid font by this exact URL (same ?v= as the CSS).
        with open(os.path.join(OUT, 'versions.json'), 'w', encoding='utf-8') as f:
            json.dump(versions, f, indent=1, sort_keys=True)
    return {'icons': names, 'missing': missing, 'templates': tpls, 'css_bytes': len(out)}


if __name__ == '__main__':
    r = build(write='--check' not in sys.argv)
    print('%d templates, %d icons, css %d bytes' % (len(r['templates']), len(r['icons']), r['css_bytes']))
    if r['missing']:
        print('Not Font Awesome icons (ignored):', ', '.join(r['missing']))
