"""Shared myschool.ng past-questions scraper — used by both the standalone
``waec_scraper.py`` CLI and the in-app one-click harvest.

Everything here is pure/importable (no Flask or DB dependency): it fetches a
question's detail page, parses the stem / four options / correct answer, detects
figure-dependent and table questions, captures a stem image URL when one is
actually present, and keyword-maps each question to the app's own
section / topic / sub-topic taxonomy (the seeded syllabus + a topic→blueprint
section map).

The taxonomy is imported from ``utils.syllabus_data`` so there is a single
source of truth; the section map and keyword boosts live here.
"""
from __future__ import annotations

import html as _html
import re
import time

try:
    from utils.syllabus_data import FULL_SYLLABUS
except Exception:                       # pragma: no cover - detached use
    FULL_SYLLABUS = {}


BASE = "https://myschool.ng/classroom"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


# --- subject name -> myschool slug ----------------------------------------
SUBJECT_SLUGS = {
    "mathematics": "mathematics", "maths": "mathematics", "math": "mathematics",
    "english": "english-language", "english language": "english-language",
    "use of english": "english-language",
    "physics": "physics", "chemistry": "chemistry", "biology": "biology",
    "economics": "economics", "commerce": "commerce", "government": "government",
    # myschool spells these with the subject abbreviation in the slug.
    "accounting": "accounts-principles-of-accounts",
    "principles of accounts": "accounts-principles-of-accounts",
    "financial accounting": "accounts-principles-of-accounts",
    "literature": "literature-in-english", "literature in english": "literature-in-english",
    "geography": "geography", "agricultural science": "agricultural-science",
    "agriculture": "agricultural-science", "agric": "agricultural-science",
    "christian religious studies": "christian-religious-knowledge-crk",
    "christian religious knowledge": "christian-religious-knowledge-crk",
    "crs": "christian-religious-knowledge-crk", "crk": "christian-religious-knowledge-crk",
    "islamic studies": "islamic-religious-knowledge-irk",
    "islamic religious studies": "islamic-religious-knowledge-irk",
    "islamic religious knowledge": "islamic-religious-knowledge-irk",
    "irs": "islamic-religious-knowledge-irk", "irk": "islamic-religious-knowledge-irk",
    "civic education": "civic-education", "civics": "civic-education",
    "further mathematics": "further-mathematics",
    "computer studies": "computer-studies", "computer science": "computer-studies",
    "digital technologies": "digital-technologies", "digital technology": "digital-technologies",
    "data processing": "data-processing", "history": "history",
    "fine art": "fine-arts", "fine arts": "fine-arts",
    "home economics": "home-economics", "physical education": "physical-education",
    "marketing": "marketing", "insurance": "insurance",
    "book keeping": "book-keeping", "office practice": "office-practice",
}


# A subject whose own myschool list is still empty borrows another subject's
# questions until it has some: myschool has a Digital Technologies page but no
# questions on it yet, so Digital Technologies downloads Computer Studies
# questions (into Digital Technologies) and switches to its own list by itself
# once myschool fills it. Question pages open under either name (myschool's
# question numbers are site-wide), so saved links keep working.
STAND_IN_SLUGS = {"digital-technologies": "computer-studies"}


def listing_slugs(slug):
    """The slugs to try for a subject's question list, its own first."""
    return [slug] + ([STAND_IN_SLUGS[slug]] if slug in STAND_IN_SLUGS else [])


def subject_slug(name):
    key = re.sub(r"\s+", " ", (name or "").strip().lower())
    if key in SUBJECT_SLUGS:
        return SUBJECT_SLUGS[key]
    return re.sub(r"[^a-z0-9]+", "-", key).strip("-")


# Subjects myschool actually carries under JAMB/UTME (normalised names), verified
# against the live site. Used to flag subjects that would download nothing under
# JAMB — Civic Education, Further Maths, Data Processing and the trade subjects
# (Insurance, Book-keeping, Office Practice, Marketing, …) are WAEC-only on
# myschool, or not there at all.
JAMB_SUBJECTS = {
    "english language", "mathematics", "physics", "chemistry", "biology",
    "agricultural science", "economics", "commerce", "government", "geography",
    "literature in english", "history",
    "accounting", "principles of accounts",
    "christian religious studies", "christian religious knowledge",
    "islamic religious studies", "islamic studies", "islamic religious knowledge",
    "computer studies", "home economics", "physical education", "fine art",
    "music", "french", "hausa", "igbo", "yoruba",
}


def on_jamb(subject_name):
    """Whether myschool offers this subject under JAMB (best-effort, by name)."""
    return norm_subject(subject_name) in JAMB_SUBJECTS


# JAMB's recommended English novel rotates by year. myschool DOES label the text
# on each year's listing page (a badge — see ``scrape_novel_title``), which is the
# authoritative source; this table is only a fallback for years whose badge is
# absent (e.g. older papers). (title — author, matching the blueprint editor's
# suggestions.) Edit/extend as JAMB announces new texts.
JAMB_ENGLISH_NOVELS = [
    ((2016, 2020), "The Last Days at Forcados High School — A.H. Mohammed"),
    ((2021, 2024), "The Life Changer — Khadija Abubakar Jalli"),
    ((2025, 2026), "The Lekki Headmaster — Kabir Alabi Garba"),
    # JAMB's text for the 2027 UTME; assumed to run on until JAMB names the next one
    ((2027, 2030), "Wounds to Wings — Samuel Adekoya"),
]

# Every recommended text offered as a one-tap choice when a novel is picked
# (mock blueprint, bank tagging): the year table above plus other JAMB texts.
# The stored value is "Title — Author"; matching elsewhere is tolerant, so an
# older tag of just the title still lines up.
OTHER_JAMB_NOVELS = [
    "Sweet Sixteen — Bolaji Abdullahi",
    "In Dependence — Sarah Ladipo Manyika",
    "The Successor — Jerry Agada",
    "The Potter's Wheel — Chukwuemeka Ike",
]


CUSTOM_NOVELS_KEY = 'jamb_novels_custom'


def custom_novels():
    """Novels the school added itself (Study area → JAMB novels): a list of
    ``{title, author, first, last, characters}``. [] outside the app."""
    try:
        from flask import g, has_app_context
        if not has_app_context():
            return []
        cached = getattr(g, '_custom_novels', None)
        if cached is not None:
            return cached
        from models import SchoolSettings
        rows = SchoolSettings.get(CUSTOM_NOVELS_KEY, []) or []
        rows = [r for r in rows if isinstance(r, dict) and (r.get('title') or '').strip()]
        g._custom_novels = rows
        return rows
    except Exception:
        return []


def _full(r):
    t, a = (r.get('title') or '').strip(), (r.get('author') or '').strip()
    return f"{t} — {a}" if a else t


def _year_table():
    """[((first, last), "Title — Author")] — the school's own entries first (they
    win where years overlap), then the built-in list."""
    own = []
    for r in custom_novels():
        try:
            lo = int(r.get('first') or 0)
        except (TypeError, ValueError):
            lo = 0
        if not lo:
            continue
        try:
            hi = int(r.get('last') or 0) or 9999
        except (TypeError, ValueError):
            hi = 9999
        own.append(((lo, hi), _full(r)))
    return own + list(JAMB_ENGLISH_NOVELS)


def novel_catalogue():
    """[{value, title, author, years, custom}] newest first."""
    out, seen = [], set()
    for (lo, hi), full in sorted(_year_table(), key=lambda x: -x[0][0]):
        title, _, author = full.partition(" — ")
        if title.lower() in seen:
            continue
        out.append({"value": full, "title": title, "author": author,
                    "years": str(lo) if lo == hi else (f"{lo} onwards" if hi == 9999 else f"{lo}–{hi}")})
        seen.add(title.lower())
    for full in [_full(r) for r in custom_novels() if not r.get('first')] + list(OTHER_JAMB_NOVELS):
        title, _, author = full.partition(" — ")
        if title.lower() not in seen:
            out.append({"value": full, "title": title, "author": author, "years": ""})
            seen.add(title.lower())
    return out


# Character / place names per recommended text, to recognise a novel question
# that only names a character ("What did Mr Bepo tell the staff?"). ``strong``
# names are distinctive and count on their own; ``weak`` ones are everyday names
# that also turn up in grammar sentences, so they count only with a title
# (Mr/Mrs/Chief…) or together with another of the book's names. Spellings vary
# between study guides, so common variants are listed.
NOVEL_CHARACTERS = {
    # from the school's own character list (Bepo's family, Stardom staff, parents,
    # students, landlord, other schools)
    "The Lekki Headmaster": {
        "strong": ["Bepo", "Adebepo", "Adebeop", "Ibidun", "Stardom", "David Aje", "Apeh", "Jeremi",
                   "Fafore", "Ayesoro", "Owala", "Ope Wande", "Wande", "Justus", "Anabel", "Oyelana",
                   "Ladele", "Guta", "Banky", "Tosh", "Didi Ogba", "Ogba", "Bibi", "Ogunwale",
                   "Egi Meko", "Meko", "Beesway", "Fruitful Future", "Nku", "Oloja"],
        "weak": ["Seri", "Nike", "Kike", "Jide", "Kemi", "Tai", "Sola", "Audu", "Ibe", "Ignatius",
                 "Favour", "Ogo", "Grace", "Amos", "Adewale", "Gloss", "Mary", "Aje", "Egi"],
    },
    "The Last Days at Forcados High School": {
        "strong": ["Aliya", "Ansa", "Efua", "Forcados"],
        "weak": ["Jimi"],
    },
    "The Life Changer": {
        "strong": ["Ummi", "Bint", "Talle", "Teemah", "Labeeb", "Zainab", "Salma", "Omar"],
        "weak": ["Zara", "Kabir", "Hakeem", "Rabiu"],
    },
}
_TITLE_WORD = r"(?:Mr|Mrs|Miss|Ms|Dr|Prof|Chief|Alhaji|Mallam|Malam|Aunty|Uncle|Madam)\.?\s+"


def book_from_characters(text):
    """The recommended text whose characters a question names, or None."""
    t = text or ''
    books = dict(NOVEL_CHARACTERS)
    for r in custom_novels():
        names = [n.strip() for n in (r.get('characters') or '').split(',') if len(n.strip()) >= 3]
        if names:
            books[(r.get('title') or '').strip()] = {'strong': names, 'weak': []}
    for book, ns in books.items():
        strong = [n for n in ns['strong'] if re.search(r"\b%s\b" % re.escape(n), t)]
        weak = [n for n in ns['weak'] if re.search(r"\b%s\b" % re.escape(n), t)]
        titled = [n for n in ns['weak'] if re.search(_TITLE_WORD + re.escape(n) + r"\b", t)]
        if strong or titled or len(weak) >= 2:
            full = next((c['value'] for c in novel_catalogue() if c['title'] == book), book)
            return full
    return None


GENERIC_NOVEL_TAGS = {'', 'novel', 'recommended novel', 'recommendednovel', 'the novel',
                      'recommended text', 'prescribed text', 'reading text'}


def novel_key(text):
    """A spelling-proof key for a novel title: the title only (an author after
    " — " / " - " / " by " is dropped), letters and digits only, no leading
    "The". So "The Lekki Headmaster — Kabir Alabi Garba", "the lekki head
    master." and "“Lekki Headmaster”" all give "lekkiheadmaster"."""
    t = (text or '').replace('\u00a0', ' ').strip()
    t = re.split(r"\s+(?:—|–|-|by)\s+", t, maxsplit=1)[0]
    t = re.sub(r"[^a-z0-9 ]+", " ", t.lower()).split()
    if t and t[0] == 'the':
        t = t[1:]
    return ''.join(t)


# A question only belongs to the Novel section when its wording is about a book:
# words like "style", "setting" or "themes" alone also turn up in lexis and
# comprehension questions, so they never decide it on their own.
_NOVEL_CUE = re.compile(r"\b(novel|novelist|narrator|narrates|narrative|protagonist|antagonist|the author|"
                        r"the writer|in the text|in the book|chapter|character|characters)\b", re.I)


def looks_like_novel_question(text):
    """Does a question's wording refer to a book (novel, narrator, character…)?"""
    t = text or ''
    if _NOVEL_CUE.search(t) or book_from_characters(t):
        return True
    return any(novel_key(c['title']) and novel_key(c['title']) in novel_key(t)
               for c in novel_catalogue())


def is_generic_novel_tag(text):
    """A Novel-section tag that names no actual book (e.g. "Recommended Novel")."""
    return re.sub(r"[^a-z ]+", "", (text or '').lower()).strip() in GENERIC_NOVEL_TAGS


def same_novel(a, b):
    """Do two novel titles / tags name the same book? Tolerant of spacing,
    punctuation, case, a missing "The" and an author added or left off."""
    ka, kb = novel_key(a), novel_key(b)
    if not ka or not kb or is_generic_novel_tag(a) or is_generic_novel_tag(b):
        return False
    return ka == kb or (len(min(ka, kb, key=len)) >= 6 and (ka in kb or kb in ka))


def current_novel(utme_year):
    """The novel to preselect for a NEW mock preparing for ``utme_year``: that
    year's text, or the latest known one for a year past the table (texts run
    for several years). Existing mocks keep whatever they have saved."""
    t = novel_for_year(utme_year)
    if t:
        return t
    try:
        y = int(str(utme_year)[:4])
    except (TypeError, ValueError):
        return None
    table = _year_table()
    latest = max(table, key=lambda x: (x[0][0], x[0][1]))
    return latest[1] if y > latest[0][1] else None


def novel_for_year(year):
    """The JAMB-recommended English novel for a UTME year, or None if unknown."""
    try:
        y = int(str(year)[:4])
    except (TypeError, ValueError):
        return None
    for (lo, hi), title in _year_table():
        if lo <= y <= hi:
            return title
    return None


# myschool renders a per-question instruction block (a ``div.prevent-copy``) above
# the stem: for a Novel question it reads "…based on <author>'s novel, <title>";
# for Comprehension/Cloze it holds the shared reading passage. Both let us tag and
# group English questions faithfully, server-side.
_NOVEL_NOTE = re.compile(r"based on .*\bnovel\b|from the novel|recommended (?:novel|text)", re.I)
# A numbered cloze gap however it is printed: "...1...", "…1…", "-1-", "__1__",
# "[1]", "(1)", "1._____" — or an unnumbered run of underscores.
_CLOZE_GAP = re.compile(
    r"_{3,}"
    r"|\(\s*\d{1,2}\s*\)|\[\s*\d{1,2}\s*\]"
    r"|(?:\.{2,}|…|-{1,3}|_{1,})\s*\d{1,2}\s*(?:\.{2,}|…|-{1,3}|_{1,})"
    r"|\b\d{1,2}\s*\.?\s*(?:\.{4,}|_{3,})")
# The instruction JAMB prints above a cloze passage.
CLOZE_INSTRUCTION = re.compile(
    r"numbered (?:gaps?|spaces?|blanks?)|gaps? (?:in the (?:following )?passage|indicates?)|"
    r"fill (?:in )?(?:each of )?the (?:numbered )?(?:gaps?|blanks?|spaces?)|cloze", re.I)
# A cloze item's own stem is just its gap: "...1...", "1", "(1)" or nothing.
_BARE_STEM = re.compile(r"^[\s.\-_…()\[\]\d]*$")


def _novel_title_from_note(text):
    """Pull the book title out of a novel instruction note, preferring the quoted
    title (``…novel, "The Life Changer"``)."""
    m = re.search(r'[\"“”]([^\"“”]{2,140}?)[\"“”]', text or "")
    if m:
        return clean(m.group(1))
    m = re.search(r"novel[,;:]?\s+(.{2,80})$", text or "", re.I)
    return clean(m.group(1)) if m else None


def passage_kind(passage_text, stem=""):
    """Classify a reading stimulus as a JAMB ``cloze`` passage (numbered gaps to
    fill) or ordinary ``comprehension``. The passage decides: three or more gaps
    in its body, or the cloze instruction. A cloze item's stem is usually just
    its gap number, so a bare stem counts too. A blank inside an ordinary stem
    does NOT ("According to the passage, the farmer was ____" is comprehension)."""
    body = passage_text or ""
    if len(_CLOZE_GAP.findall(body)) >= 3 or CLOZE_INSTRUCTION.search(body[:400]):
        return "cloze"
    st = (stem or "").strip()
    if st and _BARE_STEM.match(st):
        return "cloze"
    return "comprehension"


_PASSAGE_LEADIN = re.compile(
    r"^\s*(?:use the (?:passage|following)[^:]*?below\b[:.]?\s*"
    r"|read the (?:passage|following)[^:]*?follows?\b[:.]?\s*)", re.I)


def _clean_passage(text):
    """Drop the repeated instructional lead-in ("Use the passage… Read the passage
    carefully and answer the questions that follow:") so the stored passage is the
    text itself and dedupes cleanly."""
    t = clean(text or "")
    for _ in range(3):
        new = _PASSAGE_LEADIN.sub("", t)
        if new == t:
            break
        t = new.strip()
    return t


def _novel_from_listing_html(html):
    """The JAMB recommended-novel name off a myschool listing page: it renders the
    year's set text in a badge — ``<div class="… bg-primary_accent …"><strong>Title
    </strong></div>``. Returns the title, or None when the badge isn't present
    (e.g. older years, or a non-English subject)."""
    if not html:
        return None
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    for div in soup.select(".bg-primary_accent"):
        strong = div.find("strong")
        if strong:
            txt = clean(strong.get_text(" ", strip=True))
            if txt:
                return txt
    return None


def scrape_novel_title(subject, exam, year, session=None):
    """Read the recommended-novel badge off the English listing page for a year,
    so novel-section questions can be tagged with the actual set text even when
    the hardcoded ``JAMB_ENGLISH_NOVELS`` map is stale (e.g. 2025 → "The Lekki
    Headmaster"). Only meaningful for English; returns None for other subjects or
    when the badge is absent."""
    if norm_subject(subject) != "english language":
        return None
    sess = session or _session()
    slug = subject_slug(subject)
    html = fetch(f"{BASE}/{slug}?exam_type={exam}&exam_year={year}&page=1", sess)
    return _novel_from_listing_html(html)


def norm_subject(name):
    """Casefold + de-alias to the taxonomy keys (mirror of
    utils.jamb_blueprint.norm_subject, duplicated so this stays importable
    without the app)."""
    key = re.sub(r"[^a-z0-9]", "", (name or "").lower())
    aliases = {
        "maths": "mathematics", "math": "mathematics",
        "english": "english language", "useofenglish": "english language",
        "englishlanguage": "english language",
        "bio": "biology", "chem": "chemistry", "phy": "physics", "physic": "physics",
        "econs": "economics", "econ": "economics", "govt": "government", "gov": "government",
        "lit": "literature in english", "literature": "literature in english",
        "literatureinenglish": "literature in english",
        "crs": "christian religious studies", "crk": "christian religious studies",
        "geo": "geography", "accounts": "accounting", "principlesofaccounts": "accounting",
        "financialaccounting": "accounting", "agric": "agricultural science",
        "agriculture": "agricultural science", "civic": "civic education",
        "civics": "civic education", "furthermaths": "further mathematics",
    }
    if key in aliases:
        return aliases[key]
    return " ".join(re.findall(r"[a-z]+|[0-9]+", (name or "").lower())).strip()


# topic -> blueprint section key, per subject.
TOPIC_SECTION = {
    "mathematics": {
        "Number and Numeration": "number", "Algebra": "algebra",
        "Geometry and Trigonometry": "geometry", "Calculus": "calculus",
        "Statistics": "statistics",
    },
    "physics": {
        "Measurement and Units": "measurement", "Scalars and Vectors": "mechanics",
        "Motion": "mechanics", "Work, Energy and Power": "mechanics",
        "Momentum & Gravitation": "mechanics", "Fields, Fluids & Elasticity": "mechanics",
        "Heat and Thermal Physics": "thermal", "Waves": "waves_optics",
        "Optics (Light)": "waves_optics", "Electricity and Magnetism": "electromagnetism",
        "Modern Physics & Electronics": "modern",
    },
    "chemistry": {
        "Separation of Mixtures & Purification": "separation",
        "Chemical Combination & Stoichiometry": "stoichiometry",
        "States of Matter & Gas Laws": "states_gas",
        "Atomic Structure & Bonding": "atomic_bonding",
        "Air, Water & Solubility": "states_gas",
        "Acids, Bases and Salts": "acids_bases_salts",
        "Oxidation-Reduction & Electrochemistry": "redox_electro",
        "Energetics, Rates & Equilibrium": "energetics_rates",
        "Non-metals and Their Compounds": "periodic_metals",
        "Metals and Their Compounds": "periodic_metals",
        "Organic Chemistry": "organic", "Chemistry and Industry": "periodic_metals",
    },
    "biology": {
        "Living Organisms & Cells": "cell", "Nutrition": "nutrition",
        "Transport": "transport_respiration", "Respiration": "transport_respiration",
        "Excretion": "excretion_regulation", "Support and Movement": "support_movement",
        "Coordination and Regulation": "excretion_regulation",
        "Reproduction, Growth & Development": "reproduction", "Ecology": "ecology",
        "Heredity and Evolution": "genetics_evolution",
        "Micro-organisms & Diseases": "ecology",
    },
    "english language": {
        "Comprehension": "comprehension", "Summary": "summary",
        "Lexis and Structure": "lexis_structure",
        "Oral English (Test of Orals)": "oral", "Registers": "registers",
        "Recommended Novel": "novel",
    },
    "economics": {
        "Basic Economic Concepts": "micro", "Production": "micro",
        "Demand, Supply & Price": "micro", "Market Structures": "micro",
        "Money and Finance": "macro", "Public Finance": "development",
        "National Income": "macro",
        "Development & International Economics": "international",
    },
    "government": {
        "Basic Concepts": "concepts", "Political Ideas & Systems": "concepts",
        "Structures of Government": "constitution", "Political Processes": "constitution",
        "Nigerian Government & Politics": "nigeria",
        "International Relations": "international",
    },
    "commerce": {
        "Introduction to Commerce": "trade", "Trade": "trade", "Aids to Trade": "trade",
        "Business Organisations": "business",
        "Business Finance & Institutions": "finance",
        "Business Environment": "business",
    },
    "accounting": {
        "Nature & Principles of Accounting": "principles",
        "Double Entry & Books of Account": "principles",
        "Final Accounts": "final", "Adjustments & Corrections": "final",
        "Specialised Accounts": "specialised", "Interpretation & Public Sector": "specialised",
    },
    "geography": {
        "Practical Geography": "practical", "Physical Geography": "physical",
        "Human Geography": "human", "Regional Geography of Nigeria": "regional",
    },
    "literature in english": {
        # Prose covers the recommended novels; Drama the plays; Poetry the poems.
        "Literary Terms & Appreciation": "appreciation",
        "Drama": "drama", "Prose": "prose", "Poetry": "poetry",
    },
}

ENGLISH_SUBTOPIC_SECTION = {
    "Synonyms": "synonyms", "Antonyms": "antonyms",
    "Sentence interpretation / nearest in meaning": "sentence_interpretation",
}

KEYWORD_BOOSTS = {
    "mathematics": {
        "Number bases: conversion & operations in different bases":
            ["base", "binary", "octal", "denary", "convert to base", "in base"],
        "Indices, logarithms & standard form": ["log", "antilog", "index", "exponent", "standard form"],
        "Sets: notation, operations, Venn diagrams & applications":
            ["set", "venn", "union", "intersection", "subset", "complement", "universal set",
             "offered", "class of", "at least", "neither", "how many students"],
        "Surds (radicals)": ["surd", "rationalize", "rationalise", "sqrt", "root of"],
        "Binary operations": ["binary operation", "defined by", "otimes", "oplus", "ast"],
        "Fractions, decimals, approximations & percentages":
            ["percentage", "percent", "fraction", "decimal", "ratio of",
             "significant figure", "correct to", "decimal place", "approximate", "nearest"],
        "Quadratic equations & expressions": ["quadratic", "roots", "x^2", "completing the square",
                                              "maximum value", "minimum value", "turning point"],
        "Progressions: arithmetic (AP) & geometric (GP)":
            ["arithmetic progression", "geometric progression", "common difference", "common ratio",
             "nth term", "first term", "last term", "the sequence", "series"],
        "Matrices & determinants": ["matrix", "matrices", "determinant"],
        "Circle theorems": ["circle", "chord", "tangent", "cyclic", "arc", "sector"],
        "Mensuration: perimeter, area & volume": ["area", "volume", "perimeter", "surface area", "cylinder", "cone", "sphere"],
        "Coordinate geometry of straight lines": ["gradient", "midpoint", "coordinate", "straight line", "slope"],
        "Trigonometric ratios & identities": ["sin", "cos", "tan", "trig", "angle"],
        "Bearings": ["bearing", "due north", "due east"],
        "Sine & cosine rules": ["sine rule", "cosine rule"],
        "Measures of central tendency (mean, median, mode)": ["mean", "median", "mode", "average"],
        "Measures of dispersion (range, variance, standard deviation)":
            ["variance", "standard deviation", "range", "mean deviation"],
        "Permutations & combinations": ["permutation", "combination", "arrange", "arranged",
                                        "arrangement", "ways can", "nPr", "nCr", "selected"],
        "Probability: single & combined events": ["probability", "dice", "coin", "at random", "chance"],
        "Differentiation of algebraic & trigonometric functions": ["differentiate", "derivative", "dy/dx"],
        "Integration of algebraic & trigonometric functions": ["integrate", "integral", "with respect to"],
        "Polynomials: factorisation, remainder & factor theorem":
            ["factorize", "factorise", "factor theorem", "remainder theorem", "polynomial", "expand"],
        "Change of subject of formula": ["subject of the formula", "subject of formula", "make", "in terms of"],
        "Simultaneous linear/quadratic equations": ["simultaneous", "simultaneously"],
        "Variation: direct, inverse, joint & partial":
            ["varies", "variation", "proportional", "directly proportional", "inversely proportional",
             "jointly", "partly"],
        "Inequalities: linear & quadratic":
            ["inequality", "inequalities", "greater than or equal", "less than or equal", "shaded region"],
        "Angles, triangles & polygons":
            ["polygon", "triangle", "interior angle", "exterior angle", "isosceles", "quadrilateral",
             "parallelogram", "trapezium", "sum of angles", "pentagon", "hexagon"],
        "Similarity & congruence": ["similar triangles", "congruent", "similar figures"],
        "Loci": ["locus", "loci", "equidistant"],
        "Angles of elevation & depression": ["elevation", "depression", "angle of elevation", "angle of depression"],
        "Ratio, proportion & rates":
            ["ratio", "proportion", "in the ratio", "divided in the ratio", "shared", "rate"],
        "Number sequences": ["sequence", "next term", "the pattern"],
        "Collection, tabulation & representation of data":
            ["pie chart", "bar chart", "histogram", "frequency table", "pictogram", "frequency distribution"],
        "Cumulative frequency & percentiles":
            ["cumulative frequency", "percentile", "quartile", "ogive", "interquartile"],
        "Application of differentiation: rate, maxima & minima":
            ["maximum value", "minimum value", "rate of change", "stationary point", "maxima", "minima"],
        "Application of integration: area under a curve": ["area under", "area bounded", "under the curve"],
    },
    "commerce": {
        "Meaning & scope of commerce": ["commerce", "commercial", "auxiliaries", "aids to trade"],
        "Occupations & production": ["production", "extractive", "manufacturing", "primary production",
                                     "secondary production", "tertiary", "occupation"],
        "Home trade: retail & wholesale": ["retail", "wholesale", "retailer", "wholesaler", "home trade",
                                           "middlemen", "chain store", "supermarket", "hire purchase"],
        "Foreign trade: import, export & documents":
            ["import", "export", "foreign trade", "balance of trade", "balance of payment", "bill of lading",
             "invoice", "indent", "customs", "tariff", "entrepot", "quota", "letter of credit"],
        "Transportation": ["transport", "transportation", "carriage", "haulage", "pipeline", "containerisation",
                           "containerization"],
        "Communication": ["postal", "telecommunication", "courier", "e-mail", "telephone"],
        "Warehousing": ["warehouse", "warehousing", "storage", "bonded"],
        "Advertising & sales promotion": ["advertising", "advertisement", "sales promotion", "publicity",
                                          "branding", "trademark"],
        "Insurance": ["insurance", "premium", "policy", "underwriter", "indemnity", "assurance", "actuary",
                     "utmost good faith", "subrogation", "insurable interest"],
        "Banking & finance": ["bank", "banking", "cheque", "overdraft", "current account", "savings account",
                             "central bank", "clearing"],
        "Sole proprietorship & partnership": ["sole proprietor", "sole trader", "partnership", "partner",
                                              "one-man business"],
        "Limited liability companies": ["limited liability", "shareholder", "dividend", "shares", "debenture",
                                        "prospectus", "annual general meeting", "board of directors"],
        "Co-operatives & public enterprises": ["co-operative", "cooperative", "public enterprise",
                                               "public corporation", "nationalisation", "privatisation"],
        "Sources of business finance": ["capital", "loan", "equity", "trade credit", "retained profit",
                                        "working capital"],
        "Money & capital markets": ["money market", "capital market", "treasury bill", "treasury certificate"],
        "Stock exchange": ["stock exchange", "stockbroker", "securities", "bull", "bear", "speculator"],
        "Trade associations & chambers of commerce": ["chamber of commerce", "trade association"],
        "Business ethics & social responsibility": ["business ethics", "social responsibility"],
        "Government & business": ["subsidy", "subvention", "nationalised", "regulation of business"],
    },
    "physics": {
        "Newton's laws of motion": ["newton", "force", "acceleration", "f = ma"],
        "Projectile motion": ["projectile", "range", "trajectory"],
        "Simple harmonic motion": ["harmonic", "oscillation", "amplitude", "period", "pendulum"],
        "Gas laws & the ideal gas equation": ["boyle", "charles", "pressure", "gas law", "volume of gas"],
        "Current, potential difference & Ohm's law": ["ohm", "resistance", "current", "voltage", "e.m.f", "resistor"],
        "Radioactivity": ["radioactive", "half-life", "decay", "alpha", "beta", "gamma"],
        "Reflection at plane & curved mirrors": ["mirror", "reflection", "image"],
        "Refraction through media & prisms": ["refraction", "refractive index", "prism"],
        "Lenses & optical instruments": ["lens", "focal length", "magnification"],
        "Latent heat & change of state": ["latent heat", "melting", "boiling", "fusion", "vaporisation"],
        "Quantity of heat: heat capacity & specific heat": ["specific heat", "heat capacity", "calorimeter"],
        "Resistance & networks of resistors": ["resistor", "parallel", "series", "network", "combination"],
        "Electrical energy & power": ["domestic lighting", "power rating", "kilowatt", "watt",
                                      "consumption", "mains", "fuse", "electrical energy"],
        "Machines (levers, pulleys, inclined plane)": ["machine", "lever", "pulley", "mechanical advantage",
                                                       "velocity ratio", "efficiency", "inclined plane"],
        "Work done & energy": ["work done", "kinetic energy", "potential energy", "joule"],
        "Types & properties of waves": ["wavelength", "frequency", "amplitude", "transverse", "longitudinal"],
        "Semiconductors, diodes & transistors": ["semiconductor", "diode", "transistor", "doping",
                                                 "n-type", "p-type", "rectifier"],
        "Energy quantisation & the photoelectric effect": ["photoelectric", "photon", "work function", "threshold"],
        "Magnets & magnetic fields": ["magnet", "magnetic field", "flux", "magnetic pole"],
        "Electromagnetic induction & generators": ["induction", "generator", "dynamo", "lenz", "induced e.m.f"],
        "Electrostatics & capacitors": ["charge", "capacitor", "capacitance", "electrostatic", "coulomb"],
        "Archimedes’ principle & floatation": ["archimedes", "upthrust", "floatation", "buoyancy", "density"],
        "Pressure in solids, liquids & gases": ["pressure", "pascal", "barometer", "manometer"],
        "Types of motion & rectilinear motion (equations)": ["velocity", "acceleration", "displacement",
                                                             "uniform motion", "retardation"],
        "Elasticity & Hooke’s law": ["hooke", "elastic", "extension", "spring", "elastic limit"],
        "Models of the atom": ["electron", "proton", "neutron", "discovered by", "cathode ray",
                               "thomson", "rutherford", "millikan", "bohr", "atomic model"],
        "Dispersion & the electromagnetic spectrum": ["dispersion", "spectrum", "primary colour",
                                                      "secondary colour", "pigment", "colour", "wavelength"],
        "Radioactivity": ["radioactive", "half-life", "decay", "alpha", "beta", "gamma", "isotope"],
    },
    "chemistry": {
        "Mole concept & Avogadro's number": ["mole", "avogadro", "molar mass", "moles"],
        "Electrolysis & Faraday's laws": ["electrolysis", "faraday", "cathode", "anode", "electrode"],
        "pH, indicators & neutralisation": ["ph", "indicator", "litmus", "neutralise"],
        "Titration & acid-base calculations": ["titration", "titre", "burette", "pipette"],
        "The periodic table & periodicity": ["periodic table", "group", "period", "periodicity"],
        "Chemical bonding: ionic, covalent & metallic": ["ionic", "covalent", "metallic bond", "bonding"],
        "Alkanes, alkenes & alkynes": ["alkane", "alkene", "alkyne", "hydrocarbon", "saturated",
                                       "unsaturated", "isomer", "isomerism", "structural isomer"],
        "Atomic models & sub-atomic particles": ["electron", "proton", "neutron", "discovered by",
                                                 "chadwick", "thomson", "rutherford", "cathode ray",
                                                 "sub-atomic", "nucleus"],
        "Alkanols (alcohols) & alkanoic acids": ["alcohol", "alkanol", "ethanol", "carboxylic", "alkanoic"],
        "Rates of chemical reaction & factors": ["rate of reaction", "catalyst", "collision"],
        "Esters, fats & oils": ["ester", "iupac", "esterification", "fat", "oil", "saponification", "-oate"],
        "Polymers & petrochemicals": ["polymer", "polymerisation", "polymerization", "rubber", "monomer",
                                      "nylon", "plastic", "petrochemical", "condensation polymer", "addition polymer"],
        "Properties of acids, bases & salts": ["precipitate", "acid", "base", "salt", "alkali", "soluble"],
        "Preparation of salts": ["precipitate", "preparation of salt", "insoluble salt", "double decomposition"],
        "Oxidation numbers & redox reactions": ["oxidation number", "redox", "oxidising agent",
                                                "reducing agent", "oxidation state"],
        "Electrochemical cells & the reactivity series": ["reactivity series", "electrochemical cell",
                                                          "galvanic", "half cell", "electrode potential"],
        "Nitrogen & its compounds": ["nitrogen", "ammonia", "nitrate", "nitric acid", "haber process"],
        "Oxygen & sulphur": ["oxygen", "sulphur", "sulphuric acid", "sulphur dioxide", "contact process"],
        "Halogens": ["halogen", "chlorine", "chloride", "bromine", "iodine", "fluorine"],
        "Carbon & its oxides": ["carbon", "carbon dioxide", "carbon monoxide", "allotrope"],
        "Iron & the transition metals": ["iron", "transition metal", "rust", "complex ion", "coloured ion"],
        "Extraction of metals & alloys": ["extraction", "alloy", "ore", "smelting", "blast furnace"],
        "Environmental pollution & control": ["pollution", "pollutant", "acid rain", "greenhouse", "effluent"],
        "Chemical bonding: ionic, covalent & metallic": ["ionic", "covalent", "metallic bond", "bonding",
                                                         "dative", "coordinate bond", "electrovalent"],
        "Solubility & solubility curves": ["solubility", "saturated solution", "solubility curve", "solute"],
        "Chemical equilibrium & Le Chatelier’s principle": ["equilibrium", "le chatelier", "reversible",
                                                            "forward reaction", "backward reaction"],
    },
    "biology": {
        "Autotrophic nutrition & photosynthesis": ["photosynthesis", "chlorophyll", "chloroplast"],
        "Mendelian genetics & inheritance": ["gene", "allele", "genotype", "phenotype", "dominant", "recessive", "mendel"],
        "The kidney & osmoregulation": ["kidney", "nephron", "osmoregulation", "urine"],
        "Circulatory system & blood": ["blood", "heart", "artery", "vein", "circulation"],
        "Energy flow & food chains/webs": ["food chain", "food web", "trophic", "producer", "consumer"],
        "Classification of living organisms": ["classification", "kingdom", "phylum", "taxonomy", "species",
                                               "mollusc", "snail", "arthropod", "invertebrate", "vertebrate",
                                               "annelid", "coelenterate", "nematode", "protozoa"],
        "Asexual & sexual reproduction": ["mitosis", "meiosis", "cell division", "chromosome", "equator",
                                          "asexual", "sexual reproduction", "binary fission"],
        "Sex determination & applications of genetics": ["sex determination", "chromosome", "xx", "xy",
                                                         "genetics application"],
        "Pollution & conservation of natural resources": ["pollution", "pollutant", "air pollution",
                                                          "conservation", "sewage", "deforestation"],
        "Ecological factors & the ecosystem": ["ecosystem", "habitat", "succession", "biome", "savanna",
                                               "vegetation zone", "rainforest", "ecological factor"],
        "Excretory products & organs": ["excretion", "skin", "sweat", "metabolic waste", "urea", "excretory"],
        "The skeleton & types": ["skeleton", "bone", "exoskeleton", "endoskeleton", "vertebral column"],
        "Digestion in mammals": ["digestion", "enzyme", "alimentary canal", "intestine", "absorption"],
        "Circulatory system & blood": ["blood", "heart", "artery", "vein", "circulation", "haemoglobin"],
        "Reproduction in plants (flowers, pollination, fertilisation)": ["pollination", "flower", "stamen",
                                                                        "pistil", "fertilisation", "ovule", "pollen"],
        "Reproduction in mammals": ["implantation", "embryo", "uterus", "placenta", "gestation",
                                    "ovulation", "menstrual", "zygote"],
        "Metamorphosis & development": ["metamorphosis", "larva", "pupa", "nymph", "termite", "caste"],
        "Transport in plants": ["xylem", "phloem", "transpiration", "translocation", "root pressure"],
        "Nervous coordination": ["nerve", "neurone", "reflex", "synapse", "central nervous"],
        "Hormonal coordination": ["hormone", "endocrine", "insulin", "adrenaline", "gland"],
        "Carriers & vectors of disease": ["vector", "mosquito", "tsetse", "housefly", "carrier of disease"],
        "Common diseases & their control": ["disease", "malaria", "cholera", "tuberculosis", "pathogen", "infection"],
        "Micro-organisms in action": ["micro-organism", "bacteria", "fungi", "virus", "microbe", "decay"],
        "Variation in populations": ["variation", "continuous variation", "discontinuous", "phenotype"],
        "Theories of evolution & evidence": ["evolution", "darwin", "lamarck", "natural selection", "adaptation"],
        "Aerobic & anaerobic respiration": ["respiration", "aerobic", "anaerobic", "fermentation", "glycolysis"],
        "Autotrophic nutrition & photosynthesis": ["photosynthesis", "chlorophyll", "chloroplast", "autotrophic"],
    },
    "commerce": {
        "Banking & finance": ["bank", "cheque", "overdraft", "central bank", "loan"],
        "Insurance": ["insurance", "premium", "policy", "indemnity", "underwriter"],
        "Advertising & sales promotion": ["advert", "advertising", "sales promotion", "publicity"],
        "Warehousing": ["warehouse", "warehousing", "storage"],
        "Transportation": ["transport", "haulage", "carrier", "freight"],
        "Communication": ["communication", "postal", "telecommunication"],
        "Stock exchange": ["stock exchange", "shares", "stockbroker", "securities"],
        "Occupations & production": ["occupation", "extractive", "construction", "manufacturing",
                                     "primary production", "secondary production", "industry"],
        "Meaning & scope of commerce": ["commerce", "trade", "aids to trade", "buying and selling"],
        "Home trade: retail & wholesale": ["retail", "wholesale", "retailer", "wholesaler", "middlemen"],
        "Foreign trade: import, export & documents": ["import", "export", "foreign trade",
                                                       "balance of trade", "bill of lading", "invoice"],
        "Sole proprietorship & partnership": ["sole proprietor", "partnership", "sole trader"],
        "Limited liability companies": ["limited liability", "shareholder", "public company", "private company"],
        "Co-operatives & public enterprises": ["cooperative", "co-operative", "public corporation", "parastatal"],
    },
    "economics": {
        "Elasticity of demand & supply": ["elasticity", "elastic", "inelastic"],
        "Theory of demand & supply": ["demand", "supply", "demand curve"],
        "Money: functions & value": ["money", "medium of exchange", "legal tender"],
        "Inflation & deflation": ["inflation", "deflation"],
        "Government revenue & taxation": ["tax", "taxation", "revenue", "tariff"],
        "Concepts & measurement of national income": ["gross domestic product", "gdp", "gnp",
                                                       "national income", "per capita", "net national product"],
        "Wants, scarcity, choice & opportunity cost": ["scarcity", "opportunity cost", "wants", "choice"],
        "Factors of production & their rewards": ["land", "labour", "capital", "entrepreneur",
                                                  "factors of production", "rent", "wages", "interest", "profit"],
        "Division of labour & scale of production": ["division of labour", "specialisation", "scale of production"],
        "Perfect competition": ["perfect competition", "price taker"],
        "Monopoly & monopolistic competition": ["monopoly", "monopolistic"],
        "Financial institutions & the central bank": ["central bank", "commercial bank", "financial institution"],
        "International trade & balance of payments": ["balance of payments", "balance of trade",
                                                      "international trade", "exchange rate", "tariff"],
        "Population & labour": ["population", "labour force", "birth rate", "death rate", "census"],
    },
    "agricultural science": {
        "Meaning & importance of agriculture": ["agriculture", "farming", "agrarian", "importance of agriculture"],
        "Branches & systems of agriculture": ["horticulture", "agronomy", "mixed farming", "shifting cultivation",
                                              "nomadic", "pastoral", "crop husbandry", "branches of agriculture"],
        "Problems of agricultural development": ["land tenure", "problems of agriculture", "inadequate capital",
                                                 "poor storage", "agricultural development"],
        "Agricultural ecology & environment": ["ecology", "ecosystem", "habitat", "biotic", "abiotic", "environment"],
        "Soil formation, types & properties": ["soil", "weathering", "loam", "clay", "sandy soil", "soil texture",
                                               "soil structure", "soil profile", "humus", "porosity", "loamy"],
        "Soil fertility & conservation": ["soil fertility", "erosion", "leaching", "cover crop", "crop rotation",
                                          "mulching", "terracing", "conservation"],
        "Fertilisers & manures": ["fertiliser", "fertilizer", "manure", "npk", "compost", "green manure",
                                  "organic manure", "nitrogen", "phosphorus", "potassium"],
        "Classification of crops": ["cereal", "legume", "tuber", "arable", "perennial crop", "annual crop",
                                    "cash crop", "food crop", "classification of crops"],
        "Land preparation & cultural practices": ["germination", "seed", "seedling", "seedbed", "nursery",
                                                  "sowing", "drilling", "broadcasting", "transplanting", "thinning",
                                                  "spacing", "planting", "weeding", "staking", "pruning", "harvesting",
                                                  "land preparation", "tillage", "ploughing", "harrowing", "ridging",
                                                  "clearing", "supplying", "pricking out", "cultural practice"],
        "Cropping systems": ["cropping system", "monocropping", "mono cropping", "mixed cropping",
                             "intercropping", "sole cropping"],
        "Pests & diseases of crops": ["pest", "insecticide", "pesticide", "fungicide", "weevil", "aphid",
                                      "nematode", "fungus", "blight", "rot", "disease of crop"],
        "Weeds & their control": ["weed", "herbicide", "weeding", "weed control"],
        "Farm animals & their characteristics": ["livestock", "cattle", "poultry", "goat", "sheep", "pig",
                                                 "ruminant", "monogastric", "farm animal"],
        "Animal nutrition & feeds": ["feed", "ration", "roughage", "concentrate", "forage", "silage", "hay",
                                     "animal nutrition"],
        "Animal reproduction & breeding": ["breeding", "gestation", "mating", "crossbreeding",
                                           "artificial insemination", "oestrus", "heat period", "incubation"],
        "Pests & diseases of livestock": ["tick", "parasite", "vaccination", "anthrax", "newcastle",
                                          "foot and mouth", "rinderpest", "tsetse", "trypanosomiasis"],
        "Farm records & accounts": ["farm record", "farm account", "inventory", "farm inventory"],
        "Marketing of agricultural produce": ["marketing board", "middlemen", "agricultural produce", "commodity"],
        "Agricultural finance & insurance": ["agricultural finance", "farm credit", "agricultural insurance",
                                             "cooperative society"],
        "Agricultural extension & rural development": ["extension", "extension agent", "rural development", "adoption"],
        "Farm tools, machinery & implements": ["cutlass", "hoe", "plough", "harrow", "farm tool", "implement", "machinery"],
        "Farm mechanisation": ["mechanisation", "mechanization", "tractor"],
        "Irrigation & drainage": ["irrigation", "drainage"],
    },
    "geography": {
        "Population: growth, distribution & migration": ["birth rate", "death rate", "fertility", "mortality",
                                                         "population growth", "census", "migration", "immigration",
                                                         "emigration", "population density"],
        "Economic activities & resources": ["lumbering", "forestry", "timber", "mining", "fishing", "quarrying",
                                            "farming", "manufacturing"],
        "Rocks & the earth’s crust": ["igneous", "sedimentary", "metamorphic", "rock", "crust"],
        "Landforms & denudation processes": ["erosion", "weathering", "denudation", "deposition", "landform",
                                             "plateau", "valley", "escarpment"],
        "Weather, climate & climatic elements": ["weather", "climate", "rainfall", "temperature", "humidity",
                                                 "pressure", "wind"],
        "The earth as a planet & its motions": ["rotation", "revolution", "equinox", "solstice", "latitude", "longitude"],
        "Settlement types & patterns": ["settlement", "rural", "urban", "nucleated", "dispersed"],
        "Map reading & interpretation": ["map", "contour", "gradient", "scale", "bearing"],
        "Scale, distance & direction": ["scale", "distance", "direction", "representative fraction"],
    },
    "accounting": {
        "Accounting concepts & conventions": ["capital expenditure", "revenue expenditure", "capitalised",
                                              "going concern", "accrual", "prudence", "consistency", "matching"],
        "The accounting equation": ["accounting equation", "assets", "liabilities", "capital", "owner's equity"],
        "Ledger & double entry": ["ledger", "double entry", "debit", "credit", "posting"],
        "Source documents & subsidiary books": ["invoice", "receipt", "voucher", "day book", "subsidiary book",
                                                "sales journal", "purchases journal"],
        "The trial balance": ["trial balance"],
        "Cash book & bank reconciliation": ["cash book", "bank reconciliation", "petty cash", "contra"],
        "Trading, profit & loss account": ["carriage inwards", "carriage outwards", "gross profit", "net profit",
                                           "cost of goods sold", "trading account", "purchases", "sales"],
        "Balance sheet": ["balance sheet", "fixed asset", "current asset", "current liability"],
        "Adjustments: accruals, prepayments & depreciation": ["depreciation", "accrual", "prepayment",
                                                              "straight line", "reducing balance"],
        "Bad & doubtful debts": ["bad debt", "doubtful debt", "provision for doubtful"],
        "Correction of errors & suspense account": ["suspense account", "correction of error", "error of omission",
                                                    "error of commission"],
        "Control accounts": ["control account", "debtors control", "creditors control"],
        "Partnership accounts": ["partnership", "appropriation account", "goodwill", "current account"],
        "Company accounts": ["company account", "shares", "debenture", "dividend"],
        "Manufacturing accounts": ["manufacturing account", "prime cost", "work in progress"],
        "Not-for-profit organisations": ["not-for-profit", "receipts and payments", "income and expenditure",
                                         "accumulated fund", "subscription"],
        "Accounting ratios & interpretation": ["ratio", "current ratio", "gross profit margin", "mark-up",
                                               "working capital"],
    },
    "christian religious studies": {
        "Creation & the fall": ["creation", "garden of eden", "adam", "eve", "the fall", "serpent"],
        "The call of Abraham & the covenant": ["abraham", "covenant", "isaac", "sacrifice", "canaan"],
        "The Exodus & the Passover": ["exodus", "passover", "plague", "egypt", "pharaoh", "moses", "red sea"],
        "The Ten Commandments & the covenant at Sinai": ["ten commandments", "sinai", "commandment", "law of moses"],
        "Joshua & the conquest": ["joshua", "jericho", "conquest", "promised land"],
        "The judges": ["judge", "gideon", "samson", "deborah"],
        "Samuel, Saul, David & Solomon": ["samuel", "saul", "david", "solomon", "goliath", "temple"],
        "Amos & social justice": ["amos", "social justice", "injustice"],
        "Hosea & God’s love": ["hosea", "unfaithful", "gomer"],
        "Isaiah & Jeremiah": ["isaiah", "jeremiah", "prophecy"],
        "The teachings & parables of Jesus": ["parable", "sermon on the mount", "beatitudes", "kingdom of god"],
        "Miracles of Jesus": ["miracle", "healed", "raised", "lazarus", "feeding"],
        "Passion, death & resurrection": ["crucifixion", "resurrection", "calvary", "golgotha", "last supper",
                                          "betrayal", "judas"],
        "Pentecost & the birth of the Church": ["pentecost", "holy spirit", "apostles", "tongues of fire"],
        "The ministry of Peter & Paul": ["peter", "paul", "saul of tarsus", "damascus", "conversion", "missionary"],
    },
    "government": {
        "Meaning & scope of government": ["government", "governance", "the state"],
        "Power, authority & legitimacy": ["power", "authority", "legitimacy"],
        "Political culture & socialisation": ["political culture", "political socialisation"],
        "State, nation & sovereignty": ["sovereignty", "nation", "nation-state"],
        "Democracy & rule of law": ["democracy", "rule of law", "democratic"],
        "Fundamental human rights": ["human rights", "fundamental rights", "civil liberties"],
        "Ideologies: capitalism, socialism, communism": ["capitalism", "socialism", "communism", "ideology"],
        "Separation of powers & checks and balances": ["separation of powers", "checks and balances"],
        "The legislature, executive & judiciary": ["legislature", "executive", "judiciary", "bill",
                                                   "second reading", "parliament", "assembly", "veto", "bicameral"],
        "Federalism, unitarism & confederalism": ["federalism", "unitary", "confederal", "federation", "devolution"],
        "Constitutions & constitutionalism": ["constitution", "constitutionalism", "rigid constitution"],
        "Public opinion & political parties": ["public opinion", "political party", "one-party", "multi-party"],
        "Electoral systems & suffrage": ["electoral", "suffrage", "franchise", "ballot", "constituency",
                                         "proportional representation", "electoral commission"],
        "Pressure groups": ["pressure group", "interest group", "lobby", "trade union"],
        "Public administration & the civil service": ["civil service", "bureaucracy", "public administration",
                                                      "civil servant", "public corporation"],
        "Colonial administration & nationalism": ["colonial", "nationalism", "indirect rule", "colonialism"],
        "Constitutional development in Nigeria": ["clifford constitution", "richards constitution",
                                                  "macpherson", "lyttleton", "independence constitution"],
        "Political parties & elections in Nigeria": ["npc", "ncnc", "action group", "political party", "election"],
        "Foreign policy & Nigeria’s foreign relations": ["foreign policy", "diplomacy", "non-aligned",
                                                         "foreign relations"],
        "Organisations: OAU/AU, ECOWAS, UNO, Commonwealth": ["ecowas", "united nations", "commonwealth",
                                                             "african union", "oau", "uno", "security council"],
    },
    "civic education": {
        "Meaning & types of citizenship": ["citizenship", "citizen", "naturalisation", "naturalization"],
        "Rights & duties of citizens": ["rights", "duties", "obligation", "civic responsibility"],
        "Fundamental human rights": ["human rights", "fundamental rights"],
        "National values & symbols": ["national value", "national symbol", "coat of arms", "national flag",
                                      "national anthem", "national pledge"],
        "Honesty, integrity & discipline": ["honesty", "integrity", "discipline"],
        "Patriotism & national unity": ["patriotism", "national unity", "loyalty"],
        "Meaning & pillars of democracy": ["democracy", "pillars of democracy"],
        "Rule of law & constitutional democracy": ["rule of law", "constitutional democracy"],
        "Arms of government & their functions": ["arms of government", "legislature", "executive", "judiciary"],
        "Civil society & community relationships": ["civil society", "community", "non-governmental", "ngo"],
        "Public opinion & political participation": ["public opinion", "political participation"],
        "Elections & responsible citizenship": ["election", "voting", "responsible citizenship", "electorate"],
        "Drug abuse & trafficking": ["drug abuse", "drug trafficking", "narcotic", "substance abuse", "hard drug"],
        "Human trafficking": ["human trafficking", "trafficking in persons", "child trafficking"],
        "Cultism & its effects": ["cultism", "secret cult", "cult"],
        "HIV/AIDS awareness": ["hiv", "aids", "hiv/aids", "sexually transmitted"],
        "Corruption & its consequences": ["corruption", "bribery", "embezzlement", "fraud", "nepotism"],
    },
    "literature in english": {
        "Figures of speech & literary devices": ["figure of speech", "metaphor", "simile", "personification",
                                                 "hyperbole", "irony", "alliteration", "onomatopoeia", "oxymoron",
                                                 "euphemism", "litotes", "metonymy", "synecdoche", "apostrophe",
                                                 "assonance", "consonance", "literary device", "pun", "paradox"],
        "Elements of drama, prose & poetry": ["playwright", "novelist", "poet", "protagonist", "antagonist",
                                              "prologue", "epilogue", "soliloquy", "aside", "act", "scene",
                                              "stanza", "muse", "genre", "dialogue", "monologue", "chorus"],
        "Literary appreciation & criticism": ["appreciation", "criticism", "tone", "mood", "diction",
                                              "odd item", "odd one", "theme of", "figurative"],
        "Tragedy, comedy & tragicomedy": ["tragedy", "comedy", "tragicomedy", "tragic hero", "catharsis", "farce"],
        "Plot, character & theme in drama": ["plot", "climax", "denouement", "conflict", "flashback", "dramatic irony"],
        "African & non-African drama": ["drama", "play", "stage", "dramatist"],
        "Types of the novel": ["novel", "novella", "picaresque", "epistolary", "bildungsroman", "fiction"],
        "Narrative technique & point of view": ["narrator", "point of view", "first person", "third person",
                                                "omniscient", "flashback", "narrative technique"],
        "Characterisation & setting": ["characterisation", "characterization", "character", "setting", "foil"],
        "African & non-African prose": ["prose", "novelist", "prose fiction"],
        "Forms & structure of poems": ["sonnet", "ode", "elegy", "ballad", "epic", "lyric", "couplet",
                                       "quatrain", "verse", "stanza", "limerick"],
        "Sound devices: rhythm, rhyme & meter": ["rhythm", "rhyme", "meter", "metre", "refrain", "onomatopoeia",
                                                 "sound device", "rhyme scheme"],
        "Imagery & symbolism": ["imagery", "symbolism", "symbol", "image", "figurative", "vanity"],
        "African & non-African poetry": ["poem", "poet", "poetry", "poetic"],
    },
    "english language": {
        "Sports register": ["sports", "football", "referee", "athlete", "goalkeeper", "pitch", "tournament",
                            "penalty", "striker"],
        "Medical register": ["doctor", "patient", "diagnosis", "surgery", "symptom", "prescription",
                            "clinic", "nurse", "medication"],
        "Legal register": ["court", "judge", "plaintiff", "defendant", "verdict", "litigation", "lawyer",
                          "plea", "witness", "bail", "jury"],
        "Commerce & finance register": ["invoice", "dividend", "shares", "creditor", "debtor", "ledger",
                                       "overdraft", "collateral"],
        "Religious register": ["worship", "congregation", "sermon", "pilgrimage", "liturgy", "sacrament"],
        "Motor/automobile register": ["engine", "clutch", "gear", "brake", "accelerator", "carburettor",
                                     "mechanic", "ignition", "windscreen"],
        "Idioms & figurative expressions": ["idiom", "figurative", "expression means", "figuratively",
                                           "as used in", "means that", "this means"],
        "Synonyms": ["synonym", "nearest in meaning", "similar in meaning", "closest in meaning",
                     "same meaning"],
        "Antonyms": ["antonym", "opposite in meaning", "opposite", "contrary", "most nearly opposite"],
        "Sentence interpretation / nearest in meaning": ["nearest in meaning", "interpretation",
                                                        "best interpretation", "which of the following means"],
        "Sentence completion": ["complete the", "best completes", "fill the gap", "fills the gap",
                               "gap in the sentence", "completes the sentence"],
        "Concord (subject-verb agreement)": ["concord", "subject-verb agreement", "agrees with"],
        "Word stress": ["stress", "stressed syllable", "primary stress"],
        "Intonation": ["intonation", "rising tone", "falling tone"],
        "Vowels: monophthongs & diphthongs": ["vowel", "monophthong", "diphthong"],
        "Consonants & consonant clusters": ["consonant", "consonant cluster"],
        "Rhymes & homophones": ["rhyme with", "homophone", "same sound", "same vowel"],
        "Silent letters": ["silent letter", "silent consonant"],
    },
}


_STOP = set("""a an the of and or to in for with without by on at from into as is are be was
were being been this that these those it its their his her our your my not no nor etc within
different single combined simple types type kind nature basic concept concepts meaning scope
application applications their they them use uses using various value values general which
what when where who whom whose why how find given following above below shown show table figure
diagram evaluate simplify solve calculate correct nearest whole number numbers answer result
expression equation equations term terms set sets real means mean nil none each every all both
one two three four five six seven eight nine ten first second third last next figure fig
statement statements true false option options if then than more most less least many much
some any other others another such same only also just even still very more question if
""".split())


def _strip_latex(text):
    return re.sub(r"[{}\\^_$]", " ", text or "")


def _stem(word):
    for suf in ("ies", "es", "s"):
        if len(word) > 4 and word.endswith(suf):
            return word[: -len(suf)] + ("y" if suf == "ies" else "")
    return word


def _tokens(text):
    out = []
    for w in re.findall(r"[a-z]+", _strip_latex(text).lower()):
        if len(w) > 2 and w not in _STOP:
            out.append(_stem(w))
    return out


from functools import lru_cache


@lru_cache(maxsize=64)
def _build_index(subject):
    key = norm_subject(subject)
    syl = FULL_SYLLABUS.get(key)
    if not syl:
        return []
    tsec = TOPIC_SECTION.get(key, {})
    # normalise curly/straight apostrophes so a boost keyed "Ohm's law" still matches
    # the syllabus's "Ohm’s law" (and vice-versa) — otherwise the boost silently
    # never applies and that sub-topic's recall quietly drops.
    boosts = {_norm_apos(k): v for k, v in KEYWORD_BOOSTS.get(key, {}).items()}
    index = []
    for topic, subs in syl:
        for sub in subs:
            section = tsec.get(topic)
            if key == "english language":
                section = ENGLISH_SUBTOPIC_SECTION.get(sub, section)
            kws = set(_tokens(sub)) | set(_tokens(topic))
            for phrase in boosts.get(_norm_apos(sub), []):
                kws.add(phrase.lower())
                kws.update(_tokens(phrase))
            index.append((section, topic, sub, kws))
    return index


def _norm_apos(s):
    """Fold curly apostrophes/quotes to straight so boost keys match syllabus
    strings regardless of which style either was typed with."""
    return (s or "").replace("’", "'").replace("‘", "'")


def classify(subject, text, year=None, novel_title=None):
    """Keyword-match a question to (section, topic, subtopic); for English the
    section is then fitted to the active blueprint from the question's wording
    (see ``utils.english_sections``)."""
    return _fit_english(subject, text, _classify_raw(subject, text, year, novel_title))


def classify_confident(subject, text, year=None, novel_title=None):
    """Like ``classify`` but only on a genuine match (no guessed section)."""
    out = _classify_confident_raw(subject, text, year, novel_title)
    if norm_subject(subject) == "english language" and out[0] is None:
        try:
            from utils.english_sections import rule_section, active_sections
            r = rule_section(text)
            act = active_sections(subject)
            if r and (not act or r in act):
                return (r, None, None)
        except Exception:
            pass
    return _fit_english(subject, text, out)


def _fit_english(subject, text, out):
    if norm_subject(subject) != "english language" or not out or out[0] is None:
        return out
    try:
        from utils.english_sections import fit_section
        sec = fit_section(subject, out[0], text)
    except Exception:
        return out
    return (sec, out[1], out[2]) if sec else (None, out[1], out[2])


def _classify_raw(subject, text, year=None, novel_title=None):
    """Keyword-match a question to (section, topic, subtopic).

    For English, a question confidently classified into the Novel section has its
    ``topic`` set to the JAMB-recommended novel, so it lines up with a mock that
    names that novel — the app serves Novel questions whose topic matches the
    mock's ``novel_title``. The novel is taken from ``novel_title`` when supplied
    (the name scraped off the listing page, authoritative), else from the
    hardcoded ``year`` map."""
    if norm_subject(subject) == "english language":
        book = book_from_characters(text)
        if book and not re.search(r"nearest in meaning|opposite in meaning|in italics|vowel sound|best completes", text or "", re.I):
            # names one of a recommended text's characters: a Novel question on that book
            return ("novel", (novel_title or "").strip() or book, "Characters & characterisation")
    index = _build_index(subject)
    if not index:
        return (None, None, None)
    low = (text or "").lower()
    toks = set(_tokens(text))
    best, best_score = None, 0
    novel_ok = looks_like_novel_question(text)
    for section, topic, sub, kws in index:
        if section == "novel" and not novel_ok:
            continue                      # never file a question as Novel on stray words
        score = 0
        for kw in kws:
            if " " in kw:
                if kw in low:
                    score += 3
            elif kw in toks:
                score += 1
        if score > best_score:
            best_score, best = score, (section, topic, sub)
    if best and best_score > 0:
        section, topic, sub = best
        # tag the actual novel (only on a genuine novel match): prefer the name
        # scraped off the listing page, fall back to the year map.
        if section == "novel" and topic == "Recommended Novel":
            nv = (novel_title or "").strip() or book_from_characters(text) or novel_for_year(year)
            if nv:
                topic = nv
        return (section, topic, sub)
    sections = []
    for section, _t, _s, _k in index:
        if section == "novel":
            continue                      # Novel is never a guess
        if section and section not in sections:
            sections.append(section)
    if not sections:
        return (None, None, None)
    return (sections[sum(ord(c) for c in (text or "")) % len(sections)], None, None)


def _classify_confident_raw(subject, text, year=None, novel_title=None):
    """Like ``classify`` but returns a match ONLY on a genuine keyword hit — no
    hash-based section fallback. Returns ``(section, topic, subtopic)`` or
    ``(None, None, None)`` when nothing matched. Used by the bank auto-tagger so a
    question is never given a made-up topic/section it doesn't actually belong to."""
    if norm_subject(subject) == "english language":
        book = book_from_characters(text)
        if book and not re.search(r"nearest in meaning|opposite in meaning|in italics|vowel sound|best completes", text or "", re.I):
            # names one of a recommended text's characters: a Novel question on that book
            return ("novel", (novel_title or "").strip() or book, "Characters & characterisation")
    index = _build_index(subject)
    if not index:
        return (None, None, None)
    low = (text or "").lower()
    toks = set(_tokens(text))
    best, best_score = None, 0
    novel_ok = looks_like_novel_question(text)
    for section, topic, sub, kws in index:
        if section == "novel" and not novel_ok:
            continue                      # never file a question as Novel on stray words
        score = 0
        for kw in kws:
            if " " in kw:
                if kw in low:
                    score += 3
            elif kw in toks:
                score += 1
        if score > best_score:
            best_score, best = score, (section, topic, sub)
    if not (best and best_score > 0):
        return (None, None, None)
    section, topic, sub = best
    if section == "novel" and topic == "Recommended Novel":
        nv = (novel_title or "").strip() or book_from_characters(text) or novel_for_year(year)
        if nv:
            topic = nv
    return (section, topic, sub)


def english_vocab_fallback(question_text, options):
    """A truthful umbrella tag for the bare English *vocabulary* items that carry
    no directive text.

    JAMB's antonym / synonym / lexis sections are scraped as a short headword plus
    four one-word options, while the "choose the word opposite/nearest in meaning"
    instruction sits in a section header that isn't repeated on each row. With no
    directive, antonym vs synonym is genuinely indistinguishable — but the item is
    unambiguously an English *Lexis and Structure* (vocabulary) question, so we can
    file it there confidently. That makes it both drawable and no-longer-"untagged"
    without inventing a precise sub-type it doesn't state.

    Returns ``("lexis_structure", "Lexis and Structure", None)`` for a vocabulary-
    shaped item, else ``None`` (so a normal sentence-length question is left to the
    keyword classifier / ensure-section fallback).
    """
    words = (question_text or "").split()
    if not words or len(words) > 6:              # sentence-length -> not a bare headword
        return None
    opts = [o.strip() for o in (options or []) if o and o.strip()]
    if len(opts) < 3:                            # need a real option set to be a lexis item
        return None
    # options are short words/phrases (the shape of a synonym/antonym choice list)
    shortish = sum(1 for o in opts if len(o.split()) <= 3)
    if shortish < 3:
        return None
    return ("lexis_structure", "Lexis and Structure", None)


# ===========================================================================
# HTTP + parsing
# ===========================================================================
def _session():
    import requests
    return requests.Session()


def fetch(url, session, retries=3):
    import requests
    for attempt in range(retries):
        try:
            r = session.get(url, headers=HEADERS, timeout=25)
            if r.status_code == 200:
                return r.text
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(1.5 * (attempt + 1))
    return None


def clean(text):
    t = _html.unescape(text or "")
    t = t.replace("\t", " ").replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", t).strip()


# figure-reference words: a stem that leans on a picture we couldn't capture.
_FIGURE_WORDS = re.compile(
    r"\b(diagram|figure|fig\.?|graph|the (?:sketch|drawing|circuit|structure)|"
    r"shown (?:above|below)|in the (?:figure|diagram|graph)|from the graph|"
    r"the (?:map|chart) (?:above|below))\b", re.I)


def _points_at_figure(text):
    """Does the wording point at a picture shown with the question? (The same
    rule as the needs-images queue — see utils.mock_figures.find_figure.)"""
    from utils.mock_figures import find_figure
    return bool(find_figure(text))


_IMG_REJECT = ("placeholder", "emojione", "emoji", "/members/", "/comments/",
               "avatar", "logo", "/icons/", "sprite", "gravatar", "flag")


_REJECT_WORDS = {"placeholder", "emojione", "emoji", "avatar", "avatars", "logo", "logos", "icon",
                 "icons", "sprite", "sprites", "gravatar", "flag", "flags", "favicon", "badge", "spinner",
                 "loader", "loading", "blank", "pixel", "spacer"}
_REJECT_PATHS = ("/members/", "/comments/", "/icons/", "/avatars/", "gravatar.com", "googlesyndication",
                 "doubleclick", "facebook.com", "google-analytics", "/flags/")


def _rejected(src):
    """A logo / icon / avatar / tracking pixel — judged on whole words of the file
    name, so 'flagellum.png' or 'catalogue.jpg' are not caught by 'flag'/'logo'."""
    s = (src or "").strip().lower()
    if any(p in s for p in _REJECT_PATHS):
        return True
    name = s.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1]
    return any(tok in _REJECT_WORDS for tok in re.split(r"[^a-z0-9]+", name) if tok)


def _real_image_src(src):
    """True for a genuine question figure, not an avatar / placeholder / emoji /
    comment attachment / logo."""
    s = (src or "").strip().lower()
    if not s or s.startswith("data:"):
        return False
    if "/storage/classroom/" in s and not any(x in s for x in ("/members/", "/comments/", "avatar")):
        return True
    if _rejected(s):
        return False
    base = s.split("?", 1)[0].split(" ", 1)[0]
    if base.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp")):
        return True
    # myschool's image service paths often carry no extension (/_ipx/…, /storage/…)
    return "/storage/" in base or "/_ipx/" in base


def _size_ok(el):
    """False only when the tag itself says it's tiny (an icon / spacer)."""
    def num(v):
        try:
            return float(re.sub(r"[^0-9.]", "", str(v or "")) or 0)
        except ValueError:
            return 0
    w, h = num(el.get("width")), num(el.get("height"))
    return not ((w and w < 40) or (h and h < 30))


def _img_candidates(im):
    """Every URL an <img> exposes — eager/lazy attributes plus each srcset entry —
    so a real hosted figure can be preferred over a base64 placeholder that a
    NuxtImg often carries in ``src`` while the real image sits in ``srcset``."""
    out = []
    for attr in ("src", "data-src", "data-original", "data-lazy", "data-echo",
                 "data-lazy-src", "data-image"):
        v = (im.get(attr) or "").strip()
        if v:
            out.append(v)
    pic = im.find_parent("picture")
    sources = [im] + (pic.find_all("source") if pic is not None else [])
    for el in sources:
        for key in ("srcset", "data-srcset"):
            for part in (el.get(key) or "").strip().split(","):
                u = part.strip().split(" ")[0]
                if u:
                    out.append(u)
    return out


def _img_src(im):
    """The best single URL from an <img> (compat shim over _img_candidates)."""
    cands = _img_candidates(im)
    return cands[0] if cands else ""


def _real_data_uri(src):
    """True for an inline base64 raster that is an actual figure — myschool embeds
    some diagrams straight into the HTML as ``data:image/…;base64,…``. Tiny blur /
    LQIP placeholders and 1×1 spacers are excluded by payload size."""
    s = (src or "").strip()
    if not s.lower().startswith("data:image/"):
        return False
    payload = s.split(",", 1)[1] if "," in s else ""
    return len(payload) > 1200                # ~1KB+ decoded → a real (small) figure


def _serialize_table(table):
    """Render a myschool <table> as readable text: rows joined by ' | ',
    rows separated by ' ; ' — keeps the data legible in a plain-text stem."""
    rows = []
    for tr in table.select("tr"):
        cells = []
        for td in tr.find_all(["th", "td"], recursive=False) or tr.select("th,td"):
            # keep EMPTY cells: "copy and complete the table" leaves blanks, and
            # dropping them slid the given values into the wrong columns
            txt = clean(td.get_text(" ", strip=True)).replace("|", "/").replace(";", ",")
            # a stray ']' would end the [table: …] marker early — but keep the
            # app's own [b]…[/b] / [u]…[/u] marks (they're fine inside a cell)
            txt = re.sub(r"(?<!\[b)(?<!\[/b)(?<!\[u)(?<!\[/u)\]", ")", txt)
            cells.append(txt)
            try:
                span = max(1, min(int(td.get("colspan") or 1), 20))
            except (TypeError, ValueError):
                span = 1
            cells.extend([""] * (span - 1))
        if any(cells):
            rows.append(" | ".join(cells))
    return " ; ".join(rows)


_SUP = str.maketrans("0123456789+-−=()nixyk", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿⁱˣʸᵏ")
_SUB = str.maketrans("0123456789+-−=()", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎")


def _script_text(text, table, marker):
    """Superscript/subscript text in Unicode when every character has a form
    (x² , H₂O, 10⁻³), else ``^(…)`` / ``_(…)`` so nothing reads as a plain digit."""
    t = re.sub(r"\s+", "", text or "")
    if not t:
        return ""
    if all(ch in "0123456789+-−=()nixyk" for ch in t) and (marker == "^" or all(ch in "0123456789+-−=()" for ch in t)):
        return t.translate(table)
    return f"{marker}({t})"          # bracketed, so "V_(o)sin" can't run on into the next word


def _mathjax_to_tex(soup):
    """myschool's maths is MathJax output: a deep tree of positioned <span>s
    (read as text it gives "1x2" for 1/x²) next to the source in
    ``<script type="math/tex">``. Keep the source as ``\\( … \\)`` (rendered by
    MathJax here too) and drop the rendered copy."""
    for sc in soup.find_all("script"):
        typ = (sc.get("type") or "").lower()
        if not typ.startswith("math/tex"):
            continue
        tex = (sc.string or sc.get_text() or "").strip()
        if not tex:
            sc.decompose()
            continue
        sc.replace_with("\\[" + tex + "\\]" if "mode=display" in typ else "\\(" + tex + "\\)")
    for el in soup.select(".MathJax_Preview, .MathJax, .MathJax_Display, .MJX_Assistive_MathML, "
                          ".MathJax_SVG, .MathJax_CHTML, mjx-container"):
        if el.parent is not None:
            el.decompose()
    return soup


def _flatten_scripts(soup):
    """myschool writes powers and chemical formulas with <sup>/<sub>; reading the
    text with spaces turned "x<sup>2</sup>" into "x 2". Swap them for Unicode
    (x², H₂O) before the text is read."""
    for tag, table, marker in (("sup", _SUP, "^"), ("sub", _SUB, "_")):
        for el in soup.find_all(tag):
            el.replace_with(_script_text(el.get_text("", strip=True), table, marker))
    return soup


def _underlined(el):
    """Is this element an underline mark-up? <u>/<ins>, an inline
    ``text-decoration: underline`` or a CSS ``underline`` class (Tailwind) —
    never a link, and never a big block."""
    if el.name in ("u", "ins"):
        return True
    if el.name == "a":
        return False
    style = (el.get("style") or "").replace(" ", "").lower()
    if "text-decoration:underline" in style or "text-decoration-line:underline" in style:
        return True
    return "underline" in (el.get("class") or [])


def _mark_underlines(soup):
    """English questions underline the word or letters they ask about ("the
    vowel sound of the letters underlined"); reading the text dropped that.
    Keep it as ``[u]…[/u]`` (drawn as a real underline by question_html)."""
    for el in list(soup.find_all(True)):
        if el.parent is None or not _underlined(el):
            continue
        txt = el.get_text("", strip=False)
        if not txt.strip() or len(txt) > 80 or el.find(["p", "div", "h1", "li", "table"]):
            continue
        lead = txt[:len(txt) - len(txt.lstrip())]
        tail = txt[len(txt.rstrip()):]
        el.replace_with(lead + "[u]" + txt.strip() + "[/u]" + tail)
    return soup


def _bolded(el):
    if el.name in ("b", "strong"):
        return True
    style = (el.get("style") or "").replace(" ", "").lower()
    if "font-weight:bold" in style or "font-weight:700" in style:
        return True
    return "font-bold" in (el.get("class") or [])


def _mark_bold(soup, extra_roots=()):
    """Instructions put the key words in bold ("choose the option OPPOSITE IN
    MEANING to…"). Keep that as ``[b]…[/b]`` — only inside the question
    heading and the option rows: elsewhere bold carries meaning for the
    importer itself (the novel box names the book in <strong>)."""
    roots = list(soup.find_all("h1")) + [r for r in extra_roots if r is not None]
    for sp in soup.select("span.uppercase"):
        p = sp.find_next("p")
        if p is not None:
            roots.append(p)
    for root in roots:
        for el in list(root.find_all(True)):
            if el.parent is None or not _bolded(el):
                continue
            txt = el.get_text("", strip=False)
            if not txt.strip() or len(txt) > 160 or el.find(["p", "div", "h1", "li", "table"]):
                continue
            lead = txt[:len(txt) - len(txt.lstrip())]
            tail = txt[len(txt.rstrip()):]
            el.replace_with(lead + "[b]" + txt.strip() + "[/b]" + tail)
    return soup


def _in_option_row(el):
    """True when ``el`` sits inside an option row (A/B/C/D)."""
    node = el
    for _ in range(4):
        node = node.parent if node is not None else None
        if node is None or not hasattr(node, "select_one"):
            return False
        if node.find("h1") is not None:          # reached the question card itself
            return False
        sp = node.select_one("span.uppercase")
        if sp is not None and sp.get_text(strip=True).lower() in ("a", "b", "c", "d"):
            return True
    return False


def _svg_is_figure(svg):
    """An inline <svg> that is a diagram, not a UI icon."""
    cls = " ".join(svg.get("class") or []).lower()
    if any(k in cls for k in ("icon", "svg-inline", "fa-", "logo", "spinner")):
        return False
    if svg.find_parent(["button", "a", "nav", "header", "footer"]) is not None:
        return False
    def num(v):
        try:
            return float(re.sub(r"[^0-9.]", "", v or "") or 0)
        except ValueError:
            return 0
    w, h = num(svg.get("width")), num(svg.get("height"))
    vb = (svg.get("viewbox") or svg.get("viewBox") or "").split()
    if len(vb) == 4:
        w, h = w or num(vb[2]), h or num(vb[3])
    shapes = len(svg.find_all(["path", "line", "circle", "rect", "polygon", "polyline", "ellipse", "text"]))
    return (w >= 60 and h >= 40) or shapes >= 6


def _find_figure(soup, h1, first_opt):
    """(image_url, data_uri, svg_markup, debug) — the question's figure, looked for
    in widening rings around the stem; ``debug`` says what was seen and skipped."""
    scopes = []
    if h1 is not None:
        node = h1.parent
        for _ in range(6):
            if node is None:
                break
            scopes.append(node)
            if first_opt is not None and first_opt in node.descendants:
                break                                   # reached the question card
            node = node.parent
    for d in soup.select("div.prevent-copy"):           # instruction / passage block
        if not d.select_one("span.uppercase"):
            scopes.append(d)
    if not scopes:
        scopes = [soup]
    seen, skipped = set(), []
    data_uri = plain = None
    for scope in scopes:
        for im in scope.find_all("img"):
            if id(im) in seen:
                continue
            seen.add(id(im))
            if _in_option_row(im):
                skipped.append("in an option")
                continue
            hosted = None
            cands = _img_candidates(im)
            for cand in cands:
                if cand.startswith("data:"):
                    if data_uri is None and _real_data_uri(cand):
                        data_uri = cand
                    elif not _real_data_uri(cand):
                        skipped.append("tiny placeholder")
                elif _real_image_src(cand):
                    hosted = cand
                    break
                else:
                    skipped.append("logo/icon")
            if not hosted and plain is None and _size_ok(im):
                # any other ordinary picture beside the question (e.g. an image
                # host with extension-less links) — used if nothing better turns up
                plain = next((c for c in cands if not c.startswith("data:") and not _rejected(c)
                              and (c.startswith(("http://", "https://", "//", "/")))), None)
            if hosted:
                return hosted, data_uri, None, ""
        if data_uri:
            return None, data_uri, None, ""
        if plain:
            return plain, None, None, ""
        for el in scope.find_all(style=re.compile(r"background-image", re.I)):
            m = re.search(r"url\((['\"]?)([^'\")]+)\1\)", el.get("style") or "")
            if m and not _rejected(m.group(2)) and not _in_option_row(el):
                return m.group(2), None, None, ""
        for svg in scope.find_all("svg"):
            if id(svg) in seen:
                continue
            seen.add(id(svg))
            if not _in_option_row(svg) and _svg_is_figure(svg):
                return None, None, str(svg), ""
    if skipped:
        from collections import Counter
        parts = [f"{n} {why}" for why, n in Counter(skipped).items()]
        return None, None, None, "skipped pictures: " + ", ".join(parts)
    return None, None, None, "no picture on the page"


def has_option_letters(html):
    """Does the page show lettered answer options (A, B, C…)? Then it is an
    objective question, even when its options couldn't be read in full."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html or "", "html.parser")
    letters = {sp.get_text(strip=True).lower() for sp in soup.select("span.uppercase")}
    return len(letters & {"a", "b", "c", "d", "e"}) >= 2


def parse_detail(html):
    """Parse a question detail page into a dict:

    ``{stem, options[4], correct, image_url, has_table, needs_review, flags}``
    or ``None`` if the essentials (stem / 4 options / correct) can't be read.
    """
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    _mathjax_to_tex(soup)
    _flatten_scripts(soup)
    _mark_underlines(soup)
    _mark_bold(soup)
    soup = BeautifulSoup(str(soup), "html.parser")   # merge the new text into its neighbours

    options = {}
    for sp in soup.select("span.uppercase"):
        letter = sp.get_text(strip=True).lower()
        if letter in ("a", "b", "c", "d", "e") and letter not in options:
            p = sp.find_next("p")
            if p:
                options[letter] = clean(p.get_text(" ", strip=True))
    # a typo on myschool's page letters two options alike ("a, a, c, d"): when the
    # option rows are otherwise complete, letter them by position instead.
    rows = [sp for sp in soup.select("span.uppercase")
            if sp.get_text(strip=True).lower() in ("a", "b", "c", "d", "e")
            and "correct option" not in sp.parent.get_text(" ", strip=True).lower()
            and sp.find_next("p") is not None]
    seq = [sp.get_text(strip=True).lower() for sp in rows]
    if len(seq) in (4, 5) and len(set(seq)) < len(seq) and set(seq) <= set("abcde"[:len(seq)]):
        options = {L: clean(sp.find_next("p").get_text(" ", strip=True)) for L, sp in zip("abcde", rows)}
    if len(options) < 2:
        return None

    # locate the stem <h1> and its container (so we can inspect it for a figure
    # image or a data table).
    stem, container = "", None
    first_opt = next((sp for sp in soup.select("span.uppercase")
                      if sp.get_text(strip=True).lower() == "a"), None)
    h1 = None
    if first_opt:
        block = first_opt
        for _ in range(6):
            block = block.find_parent() if block else None
            if not block:
                break
            cand = block.find_previous("h1")
            if cand and cand.get_text(strip=True):
                h1 = cand
                break
    if h1 is None:
        h1 = soup.find("h1")
    if h1 is not None:
        stem = clean(h1.get_text(" ", strip=True))
        container = h1.parent

    # a data table inside the stem → serialise it, remove it from the stem (so its
    # cells don't leak in as flattened run-on text), and append a structured
    # ``[table: …]`` marker the UI renders as a real table.
    has_table = False
    if container is not None:
        table = container.find("table")
        if table is not None:
            has_table = True
            table_text = _serialize_table(table)
            table.extract()                                  # drop the table node…
            if h1 is not None:                               # …then re-read a clean stem
                stem = clean(h1.get_text(" ", strip=True))
            if table_text:
                stem = (stem + " [table: " + table_text + "]").strip()
    if not stem:
        return None

    # the question's figure. myschool server-renders these as a NuxtImg pointing at
    # /storage/classroom/…, embeds them inline as base64, or draws them as an inline
    # <svg>. The figure is usually beside the stem but sometimes in a sibling block
    # between the stem and the options, or in the instruction block — so look in
    # widening rings around the stem, never inside an option row (picture options
    # are not the question's figure).
    image_url, data_uri, svg, debug = _find_figure(soup, h1, first_opt)
    if image_url and image_url.startswith("//"):
        image_url = "https:" + image_url
    if image_url and image_url.startswith("/"):        # absolutise site-relative
        image_url = "https://myschool.ng" + image_url
    if not image_url:                                  # inline base64 figure
        image_url = data_uri

    # correct answer badge.
    correct = ""
    node = soup.find(string=re.compile(r"Correct Option", re.I))
    if node:
        el = node.parent
        for _ in range(5):
            if el is None:
                break
            sp = el.select_one("span.uppercase") if hasattr(el, "select_one") else None
            if sp and sp.get_text(strip=True).lower() in ("a", "b", "c", "d", "e"):
                correct = sp.get_text(strip=True).upper()
                break
            el = el.parent
    if correct not in ("A", "B", "C", "D", "E"):
        return None

    # four options (JAMB, newer WAEC) or five (older WAEC papers: A–E)
    ordered = [options.get(k, "") for k in ("a", "b", "c", "d")]
    if any(not o for o in ordered):
        return None
    if options.get("e"):
        ordered.append(options["e"])
    elif correct == "E":
        return None

    # instruction / reading passage / recommended-novel note — the shared stimulus
    # myschool renders in a ``prevent-copy`` block (never the stem or an option row).
    instruction, passage_text, novel_title, is_novel = "", "", None, False
    for d in soup.select(".prevent-copy"):      # a div, or the novel box — an <a> to the book's page
        if d.select_one("span.uppercase"):       # an option row → not an instruction
            continue
        if d.find_parent(class_="prevent-copy"):  # nested: the outer block is read already
            continue
        t = clean(d.get_text(" ", strip=True))
        if not t or t == stem:
            continue
        if _NOVEL_NOTE.search(t):
            is_novel = True
            instruction = instruction or t
            novel_title = novel_title or _novel_title_from_note(t)
        elif len(t) > len(passage_text):
            passage_text = t                     # keep the longest = the passage
    if not is_novel:
        # newer pages show the book in a small box of its own above the question
        # ("From the novel; <strong>The Lekki Headmaster</strong>") rather than a
        # prevent-copy block: find the smallest short block saying so, outside the
        # options and away from menus / links (myschool's "Novels" menu).
        best = None
        for el in soup.find_all(["div", "p", "span", "section", "aside", "small", "em", "a"]):
            if el.find_parent(["nav", "header", "footer", "ul", "li"]) or el.select_one("span.uppercase, h1"):
                continue
            t = clean(el.get_text(" ", strip=True))
            if not t or len(t) > 220 or t == stem or not _NOVEL_NOTE.search(t):
                continue
            if best is None or len(t) <= len(best[1]):
                best = (el, t)
        if best:
            el, t = best
            is_novel = True
            strong = el.find(["strong", "b"])
            novel_title = novel_title or (clean(strong.get_text(" ", strip=True)) if strong else None) \
                or _novel_title_from_note(t)
            instruction = instruction or t
    if len(passage_text) < 120:                  # too short to be a real passage
        passage_text = ""
    else:
        passage_text = _clean_passage(passage_text)
    instruction = instruction or passage_text

    flags = []
    if has_table:
        flags.append("table")
    # figure-dependent but we captured no image → needs a human to add the figure.
    figure_dependent = _points_at_figure(stem) and not image_url
    if figure_dependent:
        flags.append("figure")
    if image_url:
        flags.append("image")
    if is_novel:
        flags.append("novel")
    if passage_text:
        flags.append("passage")

    return {
        "stem": stem, "options": ordered, "correct": correct,
        "image_url": image_url, "image_svg": svg if not image_url else None,
        "image_debug": debug, "has_table": has_table,
        "figure_dependent": figure_dependent,
        "needs_review": figure_dependent, "flags": flags,
        "instruction": instruction, "passage_text": passage_text,
        "is_novel": is_novel, "novel_title": novel_title,
    }


# ---- Theory (WAEC / NECO written papers) ---------------------------------
# A theory question has no A–D options: the question (often with (a)/(b) parts)
# and, under an "Explanation" / "Answer" / "Solution" heading, the model answer.
_ANSWER_HEAD = re.compile(r"^\s*(explanation|answer|answers|solution|solutions|correct answer|"
                          r"suggested answer|marking (?:scheme|guide))\b\s*:?", re.I)


def _block_text(el):
    """Readable text of an element, keeping its paragraph / line breaks."""
    from bs4 import NavigableString
    out = []
    for node in el.descendants:
        if isinstance(node, NavigableString):
            out.append(str(node))
        elif node.name in ("br",):
            out.append("\n")
        elif node.name in ("p", "div", "li", "tr", "h2", "h3", "h4", "h5", "h6"):
            out.append("\n")
    t = _html.unescape("".join(out)).replace("\r", "")
    t = re.sub(r"[ \t\u00a0]+", " ", t)
    t = re.sub(r" *\n *", "\n", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def _answer_block(head):
    """The content that belongs to an "Explanation" heading. On myschool the
    heading sits alone in a small title row and the answer is the next block
    after that row, so climb until something follows."""
    node = head
    for _ in range(4):
        # a block counts if it has text OR a picture (the worked table is often an image)
        sibs = [x for x in node.find_next_siblings()
                if getattr(x, "name", None) and (_block_text(x) or x.find("img") is not None)]
        if sibs:
            return sibs
        if node.parent is None:
            break
        node = node.parent
    return []


_ANSWER_JUNK = re.compile(r"detailed ai explanation|video explanation|no video available|"
                          r"ask a question|report an error|download offline app|add to bookmark", re.I)


def _nuxt_strings(html, keys=("explanation", "solution", "answer_text", "answer")):
    """myschool.ng is a Nuxt site: the explanation can arrive in the page's
    embedded data and only be drawn into the box by the browser. Find it there —
    Nuxt 3's devalue array in ``<script id="__NUXT_DATA__">`` or a plain
    ``"explanation":"…"`` JSON field. Returns candidate HTML strings."""
    import json
    out = []
    m = re.search(r'<script[^>]*id="__NUXT_DATA__"[^>]*>(.*?)</script>', html or "", re.S)
    if m:
        try:
            data = json.loads(m.group(1))
        except Exception:
            data = None
        if isinstance(data, list):
            for node in data:
                if not isinstance(node, dict):
                    continue
                for k in keys:
                    if k in node:
                        v = node[k]
                        if isinstance(v, int) and 0 <= v < len(data):
                            v = data[v]
                        if isinstance(v, str) and len(v.strip()) > 3:
                            out.append(v)
    for k in keys:
        for raw in re.findall(r'"%s"\s*:\s*"((?:\\.|[^"\\])*)"' % k, html or ""):
            try:
                v = json.loads('"' + raw + '"')
            except Exception:
                continue
            if len(v.strip()) > 3:
                out.append(v)
    return out


def _answer_from_html(fragment):
    """Readable answer text from an explanation's HTML (tables, pictures,
    maths and bold kept as the app's markers)."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(fragment or "", "html.parser")
    _mathjax_to_tex(soup)
    _flatten_scripts(soup)
    _mark_underlines(soup)
    _mark_bold(soup, extra_roots=[soup])
    _answer_media(soup)
    soup = BeautifulSoup(str(soup), "html.parser")
    return _block_text(soup).strip()


def _answer_media(root):
    """In an answer: tables become [table: …] lines and pictures [img: url]
    lines (the worked solution is often a picture of a table or graph)."""
    for t in list(root.find_all("table")):
        if t.parent is None or t.find_parent("table") is not None:
            continue
        body = _serialize_table(t)
        t.replace_with(("\n[table: " + body + "]\n") if body else "")
    for im in list(root.find_all("img")):
        if im.parent is None:
            continue
        src = next((c for c in _img_candidates(im) if _real_image_src(c)), "")
        if src.startswith("//"):
            src = "https:" + src
        elif src.startswith("/"):
            src = "https://myschool.ng" + src
        im.replace_with(("\n[img: " + src + "]\n") if src else "")


def parse_theory(html):
    """Parse a theory question page into ``{stem, answer, image_url, image_svg,
    figure_dependent}`` or None when there's no question. ``answer`` may be ''
    (myschool hasn't one for every question)."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    _mathjax_to_tex(soup)
    _flatten_scripts(soup)
    _mark_underlines(soup)
    # the answer head: a short element whose text is just "Explanation" / "Answer"…
    head = None
    for el in soup.find_all(["h2", "h3", "h4", "h5", "h6", "strong", "b", "span", "div", "p"]):
        own = el.get_text(" ", strip=True)
        if own and len(own) <= 40 and not el.find(["div", "p"]) and _ANSWER_HEAD.match(own) \
                and not _ANSWER_HEAD.sub("", own).strip():
            head = el
            break
    blocks = _answer_block(head) if head is not None else []
    _mark_bold(soup, extra_roots=blocks)
    for b in blocks:
        _answer_media(b)
    # a data table (frequency tables…) → the [table: …] marker question_html draws
    # as a real table, on its own line — not one cell per line
    for t in soup.find_all("table"):
        if t.find_parent("table") is not None:
            continue
        body = _serialize_table(t)
        t.replace_with(("\n[table: " + body + "]\n") if body else "")
    soup2 = BeautifulSoup(str(soup), "html.parser")
    # re-find after re-parsing (the bold marks are now plain text)
    h1 = soup2.find("h1")
    if h1 is None or not h1.get_text(strip=True):
        return None
    head = None
    for el in soup2.find_all(["h2", "h3", "h4", "h5", "h6", "strong", "b", "span", "div", "p"]):
        own = el.get_text(" ", strip=True)
        if own and len(own) <= 40 and not el.find(["div", "p"]) and _ANSWER_HEAD.match(own) \
                and not _ANSWER_HEAD.sub("", own).strip():
            head = el
            break
    answer = ""
    if head is not None:
        parts = []
        for b in _answer_block(head):
            t = _block_text(b)
            if re.match(r"^(contributions?|comments?|discussion|report)\b", t, re.I):
                break
            if _ANSWER_JUNK.search(t):        # the AI-explanation / video buttons after the box
                keep = [ln for ln in t.split("\n") if ln.strip() and not _ANSWER_JUNK.search(ln)]
                if keep and len(" ".join(keep)) > 40:
                    parts.append("\n".join(keep))
                break
            parts.append(t)
        answer = "\n".join(p for p in parts if p).strip()
    words = re.sub(r"\[(?:img|table):[^\]]*\]", "", answer).strip()
    if len(words) < 20:
        # the box holds no written solution in the downloaded page (only a picture,
        # or nothing): the browser fills the text in from Nuxt's embedded data
        for frag in _nuxt_strings(html):
            a = _answer_from_html(frag)
            if a and not _ANSWER_JUNK.search(a[:60]):
                answer = (answer + "\n" + a).strip() if answer else a
                break
    stem_parts, stem_els = [_block_text(h1)], [h1]
    for sib in h1.find_next_siblings():          # (a)/(b) parts right after the heading
        if head is not None and (sib is head or head in sib.descendants):
            break
        if sib.select_one("span.uppercase"):
            break
        if sib.find("a", href=True) and not sib.find(["p", "table"]) and sib.find("img"):
            continue                              # a linked banner (myschool promo), not the question
        t = _block_text(sib)
        if t and len(t) < 3000 and not _ANSWER_HEAD.match(t):
            stem_parts.append(t)
            stem_els.append(sib)
        elif not t and any("/storage/classroom/" in c.lower()
                           for im in sib.find_all("img") for c in _img_candidates(im)):
            stem_els.append(sib)                  # a question diagram on its own line
    stem = "\n".join(p for p in stem_parts if p).strip()
    stem = "\n".join(clean(line) for line in stem.split("\n") if line.strip())
    # A figure only counts when it sits INSIDE the question (heading / its parts):
    # searching outward picked up myschool's promo banners ("CBT Challenge").
    image_url, svg = None, None
    for el in stem_els:
        for im in el.find_all("img"):
            if im.find_parent("a", href=True) is not None:
                continue                          # images that are links are adverts
            for src in _img_candidates(im):
                if _real_image_src(src) or _real_data_uri(src):
                    image_url = src
                    break
            if image_url:
                break
        if image_url:
            break
        sv = el.find("svg")
        if sv is not None and _svg_is_figure(sv):
            svg = str(sv)
    if image_url and image_url.startswith("//"):
        image_url = "https:" + image_url
    if image_url and image_url.startswith("/"):
        image_url = "https://myschool.ng" + image_url
    return {"stem": stem, "answer": answer, "image_url": image_url,
            "image_svg": svg if not image_url else None,
            "figure_dependent": _points_at_figure(stem) and not image_url}


def listing_url(slug, exam, year, page=1, kind="objective"):
    """A myschool listing page; theory lists live under ``&type=theory``."""
    u = f"{BASE}/{slug}?exam_type={exam}&exam_year={year}&page={page}"
    return u + ("&type=theory" if kind == "theory" else "")


def list_question_ids(slug, exam, year, session, max_pages=60, delay=0.6, kind="objective"):
    """Every question detail-page id for one subject/exam/year (paginated)."""
    ids, seen = [], set()
    for page in range(1, max_pages + 1):
        html = fetch(listing_url(slug, exam, year, page, kind), session)
        if not html:
            break
        found = re.findall(rf"/classroom/{re.escape(slug)}/(\d+)\?exam_type={exam}", html)
        new = [i for i in found if i not in seen]
        if not new:
            break
        for i in new:
            seen.add(i)
            ids.append(i)
        time.sleep(delay)
    return ids


def list_ids_and_texts(slug, exam, year, session, max_pages=60, delay=0.6, kind="objective"):
    """Like ``list_question_ids`` but also returns ``{qid: recommended-text}`` — the
    set-text name shown in the listing badge on each page. English has one novel a
    year (the same badge on every page); Literature's badge is the specific
    prose/drama/poetry text for that page, so the map is per-question."""
    ids, seen, texts = [], set(), {}
    for page in range(1, max_pages + 1):
        html = fetch(listing_url(slug, exam, year, page, kind), session)
        if not html:
            break
        badge = _novel_from_listing_html(html)
        found = re.findall(rf"/classroom/{re.escape(slug)}/(\d+)\?exam_type={exam}", html)
        new = [i for i in found if i not in seen]
        if not new:
            break
        for i in new:
            seen.add(i)
            ids.append(i)
            if badge:
                texts[i] = badge
        time.sleep(delay)
    return ids, texts


def question_url(slug, exam, year, qid, kind="objective"):
    return f"{BASE}/{slug}/{qid}?exam_type={exam}&exam_year={year}" + ("&type=theory" if kind == "theory" else "")


def scrape_year(subject, exam, year, session=None, max_pages=60, delay=0.6,
                detail_fetch=None):
    """Yield parsed question dicts for one subject/exam/year, each augmented with
    ``subject``, ``year`` and the classified ``section/topic/subtopic``. Skips
    unparseable pages. The caller de-duplicates and decides what to store.

    ``detail_fetch(url) -> html`` overrides how detail pages are fetched (e.g. a
    Playwright renderer that also exposes JS-injected figure images)."""
    sess = session or _session()
    slug = subject_slug(subject)
    novel_title = scrape_novel_title(subject, exam, year, sess)   # English only
    for qid in list_question_ids(slug, exam, year, sess, max_pages, delay):
        html = (detail_fetch(question_url(slug, exam, year, qid)) if detail_fetch
                else fetch(question_url(slug, exam, year, qid), sess))
        if not html:
            continue
        parsed = parse_detail(html)
        time.sleep(delay)
        if not parsed:
            continue
        # trust myschool's own instruction block (novel note / reading passage)
        # over keyword classification, exactly as the in-app harvest does.
        if parsed.get("is_novel"):
            section, topic, subtopic = "novel", (
                parsed.get("novel_title") or novel_title or novel_for_year(year)
                or "Recommended Novel"), None
        elif parsed.get("passage_text"):
            section = passage_kind(parsed["passage_text"], parsed["stem"])
            topic, subtopic = None, None
        else:
            section, topic, subtopic = classify(
                subject, parsed["stem"] + " " + " ".join(parsed["options"]),
                year=year, novel_title=novel_title)
        parsed.update(subject=subject, year=str(year), qid=qid,
                      section=section, topic=topic, subtopic=subtopic)
        yield parsed


# ---- one novel's question list (myschool.ng/classroom/english-language?novel=…) ----
_NOVEL_LINK = re.compile(r"myschool\.ng/classroom/([a-z0-9-]+)/?(?:\d+/?)?\?(?:[^#\s]*&)?novel=([a-z0-9-]+)", re.I)


def novel_slug(title):
    """myschool's slug for a novel: "Wounds to Wings" → "wounds-to-wings"."""
    return re.sub(r"[^a-z0-9]+", "-", (title or "").lower().replace("'", "").replace("’", "")).strip("-")


def parse_novel_link(url):
    """(subject slug, novel slug) from a myschool novel link, e.g.
    https://myschool.ng/classroom/english-language?novel=wounds-to-wings — or
    None when the link isn't one."""
    m = _NOVEL_LINK.search((url or "").strip())
    return (m.group(1).lower(), m.group(2).lower()) if m else None


def novel_listing_url(slug, novel, page=1):
    return f"{BASE}/{slug}?novel={novel}" + (f"&page={page}" if page > 1 else "")


def novel_question_url(slug, novel, qid):
    return f"{BASE}/{slug}/{qid}?novel={novel}"


def list_novel_ids(slug, novel, session, max_pages=120, delay=0.6):
    """Every question id listed for one novel (paginated, five a page)."""
    ids, seen = [], set()
    for page in range(1, max_pages + 1):
        html = fetch(novel_listing_url(slug, novel, page), session)
        if not html:
            break
        found = re.findall(rf"/classroom/{re.escape(slug)}/(\d+)\?novel={re.escape(novel)}", html)
        new = [i for i in found if i not in seen]
        if not new:
            break
        for i in new:
            seen.add(i)
            ids.append(i)
        time.sleep(delay)
    return ids


def question_exam_year(html, slug):
    """(exam, year) a question page is filed under — its subject/year link,
    e.g. ``?exam_type=jamb&exam_year=2027`` — or (None, None)."""
    m = re.search(rf"/classroom/{re.escape(slug)}\?exam_type=([a-z-]+)&(?:amp;)?exam_year=(\d{{4}})", html or "")
    return (m.group(1), m.group(2)) if m else (None, None)
