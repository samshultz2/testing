"""Build data/dictionary/wordnet_en.json.gz, the offline English dictionary used
for word meanings in the novel reader when no AI is available (or before
there are AI credits). From Princeton WordNet 3.0 (free to use and share; its
licence is kept next to the file):

    curl -LO https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip
    unzip wordnet.zip && python scripts/build_dictionary.py wordnet

Keeps single words only, the 3 most common senses of each (part of speech and
the definition without its examples), and WordNet's irregular forms
("ran" -> "run", with the part of speech) for looking up inflected words."""
import gzip
import json
import os
import shutil
import sys

POS = {'noun': 'n', 'verb': 'v', 'adj': 'adj', 'adv': 'adv'}
SENSES = 3


def main(src):
    out = {}
    forms = {}
    for name, short in POS.items():
        gloss = {}
        with open(os.path.join(src, 'data.' + name), encoding='latin-1') as f:
            for ln in f:
                if ln.startswith('  '):
                    continue
                off, _, rest = ln.partition(' ')
                g = rest.split(' | ', 1)[1].strip() if ' | ' in rest else ''
                g = g.split('; "')[0].split(';"')[0].strip().rstrip(';').strip()
                gloss[off] = g[:160]
        with open(os.path.join(src, 'index.' + name), encoding='latin-1') as f:
            for ln in f:
                if ln.startswith('  '):
                    continue
                p = ln.split()
                lemma = p[0]
                if not lemma.isalpha() or len(lemma) > 30:
                    continue
                n_ptr = int(p[3])
                offs = p[4 + n_ptr + 2:]
                senses = out.setdefault(lemma, [])
                for o in offs[:SENSES]:
                    if gloss.get(o) and len([s for s in senses if s[0] == short]) < SENSES:
                        senses.append([short, gloss[o]])
        with open(os.path.join(src, name + '.exc'), encoding='latin-1') as f:
            for ln in f:
                p = ln.split()
                if len(p) >= 2 and p[0].isalpha() and p[1].isalpha():
                    forms.setdefault(p[0], [p[1], short])
    # most words have one part of speech; keep the whole list short
    for k, v in out.items():
        out[k] = v[:4]
    dest = os.path.join(os.path.dirname(__file__), '..', 'data', 'dictionary')
    os.makedirs(dest, exist_ok=True)
    with gzip.open(os.path.join(dest, 'wordnet_en.json.gz'), 'wt', encoding='utf-8', compresslevel=9) as f:
        json.dump({'words': out, 'forms': forms}, f, separators=(',', ':'), ensure_ascii=False)
    shutil.copy(os.path.join(src, 'LICENSE'), os.path.join(dest, 'WORDNET_LICENSE'))
    print(len(out), 'words,', len(forms), 'forms')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'wordnet')
