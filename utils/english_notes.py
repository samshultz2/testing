"""Ready-made Use of English notes for the parts JAMB tests on their own:
the five oral forms, basic grammar and concord.

Each note has the rules, examples, the usual traps and practice questions
with answers. They are installed once per school (as published topic notes
a teacher can edit or unpublish); a teacher's later edits or deletions are
never overwritten. Each note's "What JAMB asked" list comes from the bank's
questions in the matching English section (see ``questions_query``).
"""
from __future__ import annotations

import re

VERSION = '2'
SETTING = 'english_notes_installed'

# note title -> the English sections whose questions it covers
SECTIONS = {
    'Vowels': ('vowels',),
    'Consonants': ('consonants',),
    'Rhymes': ('rhymes',),
    'Word Stress': ('word_stress',),
    'Emphatic Stress': ('emphatic_stress',),
    'Basic Grammar': ('basic_grammar', 'lexis_structure'),
    'Concord': ('basic_grammar', 'lexis_structure'),
}
# a question in one of these sections goes to this note (concord is picked out by its wording)
SECTION_NOTE = {'vowels': 'Vowels', 'consonants': 'Consonants', 'rhymes': 'Rhymes',
                'word_stress': 'Word Stress', 'emphatic_stress': 'Emphatic Stress',
                'basic_grammar': 'Basic Grammar'}
_CONCORD = re.compile(r'concord|agree(s|ment)?\b|singular verb|plural verb|subject[- ]verb', re.I)


def note_topic(q):
    """The ready-made note a question belongs to, or None."""
    sec = (q.section or '')
    if sec in ('basic_grammar', 'lexis_structure') and _CONCORD.search(
            '%s %s' % (q.question_text or '', q.explanation or '')):
        return 'Concord'
    return SECTION_NOTE.get(sec)


def is_english(subject):
    from utils.jamb_blueprint import norm_subject
    return bool(subject) and norm_subject(subject.name) == 'english language'


def questions_query(subject_id, topic, base):
    """Narrow ``base`` (a bank query) to the questions a ready-made note covers;
    None when ``topic`` isn't one of them."""
    if topic not in SECTIONS:
        return None
    from models import db, Subject, MockJAMBQuestion as Q
    if not is_english(db.session.get(Subject, subject_id)):
        return None
    base = base.filter(Q.section.in_(SECTIONS[topic]))
    if topic == 'Concord':
        words = ('%concord%', '%agree%', '%singular verb%', '%plural verb%', '%subject-verb%', '%subject verb%')
        from sqlalchemy import or_
        base = base.filter(or_(*([Q.question_text.ilike(w) for w in words] + [Q.explanation.ilike(w) for w in words])))
    elif topic == 'Basic Grammar':
        base = base.filter(Q.section == 'basic_grammar')
    return base


_done: set = set()

# fingerprints of earlier versions of each note: a note still holding one of
# these (not edited by a teacher) is replaced by the new text
OLD_BODIES = {
    'Vowels': ('538c14223d4c159a04a6f10639f7029919a7b5c1',),
    'Consonants': ('e1cfc481651ee8c5634dd257d480c309d0ad1190',),
    'Rhymes': ('b133d59ebdc7e07c1873e7a8ca162a82b0307b3e',),
    'Word Stress': ('e7c38852ba3c16da8f3e8fce18b8d86f1f96949a',),
    'Emphatic Stress': ('84a16143e1f4100d99394f8f98a8d7be58c89795',),
    'Basic Grammar': ('885957d936c7866ae61f45a19912a845a1fdb57e',),
    'Concord': ('7e2203ef05a992d4f744d698a6bde38fcd58db5c',),
}


def _sha(text):
    import hashlib
    return hashlib.sha1((text or '').encode()).hexdigest()


def ensure(subject_id):
    """Install the notes for the English subject once (per school, per VERSION)."""
    if not subject_id or subject_id in _done:
        return
    _done.add(subject_id)
    from models import db, Subject, TopicNote, SchoolSettings
    try:
        if not is_english(db.session.get(Subject, subject_id)):
            return
        key = '%s:%s' % (VERSION, subject_id)
        if key in (SchoolSettings.get(SETTING, '') or '').split(','):
            return
        before = (SchoolSettings.get(SETTING, '') or '').split(',')
        had_old = any(x.endswith(':%s' % subject_id) for x in before if x)     # an earlier version was installed
        rows = {r.topic: r for r in TopicNote.query.filter_by(subject_id=subject_id).all()}
        for title, body in NOTES.items():
            row = rows.get(title)
            if row is None:
                if not had_old:            # missing after an earlier install = a teacher deleted it: leave it
                    db.session.add(TopicNote(subject_id=subject_id, topic=title, body=body.strip() + '\n',
                                             status='published', source='staff', question_count=0))
            elif _sha(row.body) in OLD_BODIES.get(title, ()):   # still exactly our earlier text: update it
                row.body = body.strip() + '\n'
        done = [x for x in before if x] + [key]
        SchoolSettings.set(SETTING, ','.join(done), 'string', 'Ready-made English notes installed')
        db.session.commit()
    except Exception:
        db.session.rollback()
        _done.discard(subject_id)


# ---------------------------------------------------------------------------
NOTES = {}

NOTES['Vowels'] = r"""
## In one minute
- A **vowel sound** is a sound you make with your mouth open and nothing blocking the air: "ah", "ee", "oo".
- English has only 5 vowel **letters** (a e i o u) but **20 vowel sounds**.
- JAMB tests the **sound**, not the spelling. So always **say the word out loud** (or in your head).
- The symbols in slashes, like /ɔː/, are just names for sounds. Two dots ( ː ) mean "hold it longer".

### 🧠 Remember it
- **"Eyes lie, ears don't."** Spelling tricks you. Listen instead.
- **"A dozen pure and eight that glide."** 12 pure vowels + 8 gliding vowels (diphthongs) = 20.
- **Two dots = take your time.** /iː/ in "sheep" is long; /ɪ/ in "ship" is short.

## The 12 pure vowels, each with a memory sentence
Every word in each sentence has the **same vowel sound**. Say the sentence; you will hear it.
- **/ɪ/ short "i"**: "**Big Jim is busy in the village with women.**" (busy says "bizzy", women says "wimmin")
- **/iː/ long "ee"**: "**Pete sees people eat beans with a key.**"
- **/e/ short "e"**: "**Ten friends said any bread is ready.**" (said, any, friend, bread all say "e")
- **/æ/ short "a"**: "**A fat cat sat on a black mat.**"
- **/ʌ/ short "u"**: "**My mother's son loves honey and money.**" (the letter o often makes this sound: son, love, come, some, Monday, blood, flood)
- **/ɑː/ long "ah"**: "**Father's heart is calm in the dark car park.**" (the l in calm and half is silent)
- **/ɒ/ short "o"**: "**What a hot pot of coffee! Want a lot?**"
- **/ɔː/ long "aw"**: "**Four tall daughters bought chalk and walked to the door.**"
- **/ʊ/ short "oo"**: "**A good cook took a look at the book and stood on one foot.**"
- **/uː/ long "oo"**: "**Two blue shoes threw food through the school.**"
- **/ɜː/ "er"**: "**The early bird heard the first word at work.**"
- **/ə/ the lazy "uh"**: the weak sound in **a**bout, teach**er**, doct**or**, sof**a**. It is the commonest sound in English and is never stressed.

## The 8 gliding vowels (diphthongs)
A diphthong slides from one sound to another in one beat. "Di" means two.

### 🧠 Remember all 8 with one sentence
"**Say, my boy, go now: here's hair for the poor.**"
- s**ay** /eɪ/ (day, rain, great, eight, they)
- m**y** /aɪ/ (buy, eye, height, sign)
- b**oy** /ɔɪ/ (oil, voice, buoy)
- g**o** /əʊ/ (boat, though, sew, soul, know)
- n**ow** /aʊ/ (house, bough, cow)
- h**ere** /ɪə/ (beer, idea, fierce)
- h**air** /eə/ (care, there, their, bear, wear)
- p**oor** /ʊə/ (tour, cure, sure)

**Triphthongs** ("tri" means three) are a diphthong plus "uh": f**ire**, p**ower**, pl**ayer**, empl**oyer**, l**ower**.

## Spelling traps (the same letters, different sounds)
- **oo**: f**oo**d (long oo) · b**oo**k (short oo) · bl**oo**d ("u" as in cup) · d**oo**r ("aw")
- **ea**: s**ea**t (ee) · h**ea**d (e) · gr**ea**t (ay) · h**ea**rt (ah) · b**ea**r (air) · l**ea**rn (er)
- **ou**: **ou**t (ow) · s**ou**p (oo) · s**ou**l (oh) · t**ou**ch (u) · c**ou**gh (o) · c**ou**ld (short oo)
- **o**: g**o** · d**o** · s**o**n · h**o**t · w**o**men (i!) · w**o**man (short oo)
- **u**: c**u**t · p**u**t · r**u**le · b**u**sy (i!) · b**u**ry (e!)

### 🧠 Remember the odd ones
- **"Women are busy"**: both have the short /ɪ/ sound ("wimmin are bizzy").
- **"Bury the berry"**: bury sounds exactly like berry.
- **Double letters in pairs**: sh**ee**p is longer than sh**i**p, f**oo**l is longer than f**u**ll, p**oo**l is longer than p**u**ll.

## Sounds we often mix up in Nigeria
- ship / sheep · live / leave · full / fool · cot / caught · cat / cart / cut
- "bird", "work" and "girl" have /ɜː/: not "bed" or "bad".

## How to answer a JAMB vowel question (3 steps)
1. Say the given word and **hear** the underlined sound.
2. Say each option out loud in your head.
3. Pick the one with the **same** sound (or the different one, if they ask for that). Ignore the spelling.

## Try these
1. Same vowel as b**oo**k: (A) food (B) put (C) boot (D) cool
2. Same vowel as h**ea**rt: (A) heard (B) hurt (C) calm (D) hat
3. Same vowel as s**o**n: (A) sun (B) song (C) soon (D) shone
4. Which word has /ɜː/? (A) bard (B) bird (C) bud (D) bed
5. Different vowel sound: (A) great (B) break (C) steak (D) speak
6. Same vowel as w**o**men: (A) woman (B) busy (C) wombat (D) whom
7. Which word has /əʊ/? (A) though (B) through (C) thought (D) tough
8. Same vowel as c**augh**t: (A) cot (B) court (C) coat (D) cut
9. Which word has /eə/? (A) here (B) hair (C) her (D) hire
10. Same vowel as b**u**ry: (A) bush (B) burn (C) berry (D) busy

## Answers
1. **B** put. (Think "good cook, book, foot".)
2. **C** calm. (Think "father's heart is calm".)
3. **A** sun. (Think "mother's son loves honey".)
4. **B** bird. (Think "the early bird".)
5. **D** speak has "ee"; the others have "ay".
6. **B** busy. (Women are busy.)
7. **A** though sounds like "go".
8. **B** court. (Four tall daughters…)
9. **B** hair.
10. **C** berry. (Bury the berry.)
"""

NOTES['Consonants'] = r"""
## In one minute
- A **consonant sound** is made by **blocking** the air a little: with your lips (p, b, m), teeth (f, v), or tongue (t, d, s).
- English has **24 consonant sounds**.
- Like vowels, JAMB tests the **sound**, not the letter. The same letters can make different sounds (**ch**urch, **ch**emistry, ma**ch**ine).

### 🧠 Remember it
- **Hand-on-throat test**: say "zzzz" then "ssss". You feel a buzz for **z** (voiced) and nothing for **s** (voiceless). Pairs that differ only by this buzz: p/b, t/d, k/g, f/v, s/z, "th" in thin/this, sh/zh, ch/j.

## The tricky letters
### th has 2 sounds
- Whisper "th" (no buzz): **th**in, **th**ink, **th**ree, bo**th**, me**th**od.
- Buzzing "th": **th**is, **th**at, **th**e, **th**ey, mo**th**er, brea**th**e.
- 🧠 **"The little pointing words buzz"**: the, this, that, these, those, they, them, there, then all have the buzzing th.
- 🧠 **"Breath is a noun and whispers; breathe is a verb and buzzes."**

### ch has 3 sounds
- "ch" as in **ch**urch, **ch**air, wat**ch** (normal English words).
- "k" in science-type words from Greek: **ch**emistry, **ch**oir, **ch**aracter, **ch**aos, s**ch**ool, stoma**ch**, a**ch**e, e**ch**o.
- "sh" in French words: **ch**ef, ma**ch**ine, **ch**ampagne, **ch**alet, mousta**ch**e.
- 🧠 **"The chemistry choir had chaos and a stomach ache"** (all k).
- 🧠 **"The chef in the chalet drank champagne"** (all sh).

### c and g go soft before e, i, y
- **c**: "k" in **c**at, **c**ot, **c**ut · "s" in **c**ell, **c**ity, **c**ycle.
- **g**: "g" in **g**ame, **g**o · "j" in **g**em, **g**iant, **g**ym.
- 🧠 **"E, I, Y make C and G go soft."** Exceptions to learn: **g**et, **g**ive, **g**irl, ti**g**er.

### s can sound like 4 things
- "s" in bu**s** · "z" in i**s**, ha**s**, ro**s**e, bu**s**y, mu**s**ic · "sh" in **s**ure, **s**ugar · "zh" in mea**s**ure, plea**s**ure, vi**s**ion, u**s**ual.
- 🧠 **"Treasure, measure, pleasure: the zh treasure box."** Words ending -sure after a vowel and -sion after a vowel have the "zh" sound: vision, decision, occasion.
- "-tion" and "-cian" say "shun": na**tion**, musi**cian**, spe**cial**, o**cean**.

### x, ph, gh
- x: "ks" in bo**x** · "gz" in e**x**am, e**x**act, e**x**ist · "z" in **x**ylophone.
- ph: "f" in **ph**one (but "v" in Ste**ph**en).
- gh: "f" in lau**gh**, rou**gh**, enou**gh**, cou**gh** · silent in ni**gh**t, dau**gh**ter, thou**gh** · "g" in **gh**ost.

## The -ed ending (past tense): 3 sounds
- **"id"** after t or d: want**ed**, need**ed**, start**ed**.
- **"t"** after a whispered sound (p, k, f, s, sh, ch): stopp**ed**, walk**ed**, laugh**ed**, kiss**ed**, wash**ed**, watch**ed**.
- **"d"** after everything else: play**ed**, call**ed**, liv**ed**, clean**ed**.
- 🧠 **"T or D? Add an extra beat."** (want-ed has two beats.)
- 🧠 **"Stop, walk, laugh, kiss, wash, watch"**: all end in "t" in the past.

## The -s ending (plurals and he/she verbs): 3 sounds
- **"iz"** after hissing and buzzing sounds (s, z, sh, ch, j): bus**es**, ros**es**, wish**es**, church**es**, judg**es**.
- **"s"** after other whispered sounds: cat**s**, book**s**, cup**s**.
- **"z"** after everything else: dog**s**, bag**s**, boy**s**, pen**s**.
- 🧠 **"Hissers and buzzers get an extra beat"** (bus-es).

## Silent letters
- 🧠 **K before N sleeps**: **k**nife, **k**now, **k**nee, **k**nock.
- 🧠 **W before R sleeps**: **w**rite, **w**rong, **w**rap (also ans**w**er, s**w**ord).
- 🧠 **B after M sleeps**: cli**mb**, co**mb**, bo**mb**, thu**mb**, la**mb** (and B before T: de**b**t, dou**b**t).
- 🧠 **L sleeps in "walk, talk, chalk, calm, palm, half" and "could, would, should".**
- 🧠 **"An honest heir arrived in an hour"**: silent h (that's why we say "an").
- Others: lis**t**en, cas**t**le, Chris**t**mas, autum**n**, colum**n**, **p**sychology, recei**p**t, si**g**n, forei**g**n, i**s**land, We**d**nesday.

## Clusters (consonants side by side)
**str**ong, **spl**ash, a**sked**, te**xts**, mon**ths**. Say them together; don't add a vowel. 🧠 **"No extra vowels: strong, not sitrong; film, not filim."**

## Sounds we often mix up in Nigeria
thin / tin · they / day · share / chair · wash / watch · prize / price · light / right · hair / air

## Try these
1. Same sound as **ch** in **ch**emistry: (A) church (B) machine (C) character (D) chair
2. Same sound as **s** in mea**s**ure: (A) pressure (B) vision (C) sure (D) sun
3. Which word has the buzzing th? (A) thick (B) breathe (C) Thomas (D) breath
4. Which word's -ed says "t"? (A) wanted (B) played (C) laughed (D) needed
5. Which plural ending says "iz"? (A) cats (B) judges (C) dogs (D) books
6. Which word has a silent letter? (A) blink (B) debt (C) belt (D) brand
7. Same sound as **x** in e**x**am: (A) box (B) exist (C) six (D) xylophone
8. Same sound as **g** in **g**em: (A) get (B) give (C) giant (D) girl
9. Same sound as **ti** in na**ti**on: (A) question (B) ocean (C) vision (D) time
10. Same sound as **ch** in ma**ch**ine: (A) chef (B) choir (C) cheap (D) echo

## Answers
1. **C** character (the chemistry choir…).
2. **B** vision (the zh treasure box).
3. **B** breathe (breathe is a verb and buzzes).
4. **C** laughed (stop, walk, laugh…).
5. **B** judges (hissers and buzzers get an extra beat).
6. **B** debt (B before T sleeps).
7. **B** exist ("gz").
8. **C** giant (E, I, Y make G soft).
9. **B** ocean ("sh").
10. **A** chef (the chef in the chalet).
"""

NOTES['Rhymes'] = r"""
## In one minute
- Two words **rhyme** when they **end with the same sound**: c**at** – h**at**, c**ough** – **off**.
- Look at the sound from the **strong vowel to the end**. The first sound can be different.
- JAMB also counts **homophones**: words that sound **exactly the same** but are spelt differently (right – write).
- Spelling is no help here. **Say both words** and listen to the endings.

### 🧠 Remember it
- **"Eyes lie, ears don't."**
- **"Same tail, different head."** Rhyming words share the tail (ending sound); only the head (first sound) changes: **c**ow – **n**ow – **b**ough.

## The famous "-ough" family
Same letters, six different sounds. Learn each with an easy partner:
- thr**ough** rhymes with **too**
- th**ough** rhymes with **go**
- t**ough** and r**ough** rhyme with **stuff**
- c**ough** rhymes with **off**
- b**ough** and pl**ough** rhyme with **cow**
- th**ought** and b**ought** rhyme with **taught**
🧠 Silly sentence to remember them: "**Though** the **tough** man had a **cough**, he walked **through** the farm, under the **bough**, and **thought**."

## Other families that trick students
- **-ear**: b**ear**, w**ear** go with **hair** · h**ear**, f**ear** go with **here** · h**ear**d, l**ear**n go with **bird** · h**ear**t goes with **art**
- **-ood**: f**ood**, m**ood** go with **too** · g**ood**, w**ood** go with **book** · bl**ood**, fl**ood** go with **mud**
- **-ove**: l**ove**, gl**ove** go with **"of"** · m**ove**, pr**ove** go with **groove** · dr**ove**, st**ove** go with **grove**
- **-ead**: b**ead**, pl**ead** go with **need** · h**ead**, br**ead** go with **red**
- **-ose**: l**ose**, wh**ose** go with **news** · ch**ose**, r**ose** go with **goes** · d**ose** goes with **close** (near)
- **-ow**: c**ow**, n**ow** (ow!) · l**ow**, sh**ow** (oh)
- **-ome**: h**ome** (oh) · c**ome**, s**ome** (u)
- **-int**: m**int**, h**int**, t**int** · but p**int** goes with **line**

### 🧠 Pairs that look different but rhyme
- go – sew – though – toe · now – bough – cow · off – cough
- shoe – through – true – do · stuff – rough – enough · eight – great – weight – straight
- said – bed – head · one – sun – son – won · word – bird – heard · four – door – saw – more

## Homophones (sound the same, spelt differently)
right / write · their / there / they're · sea / see · knight / night · hour / our · flour / flower · pair / pear · sole / soul · steal / steel · peace / piece · whole / hole · weather / whether · waist / waste · plain / plane · by / buy · bare / bear · threw / through · story / storey · break / brake · meat / meet · aloud / allowed · course / coarse

### 🧠 Tricks to spell them right
- **Their** has "heir" (something you own) · **there** has "here" (a place) · **they're** = they are.
- **StationEry** has E for **E**nvelopes · **stationAry** has A for st**A**nding still.
- **PrincipAL** is your **PAL** (a person) · **principLE** is a ru**LE**.
- A **piece of pie** (piece has "pie" in it) · **peace** has "ea" like a pe**a**ceful s**ea**.
- **Hear** has an **ear** in it.
- **Whole** = all of it · **hole** = a gap ("a hole is empty, so it lost its w").
- **Meat** you **eat** (meat has "eat") · **meet** a friend.
- **Coarse** is rough · **course** is a road or a lesson ("our course").

## Homographs (spelt the same, sound different)
lead (metal) / lead (to guide) · wind (air) / wind (to turn) · tear (from crying) / tear (to rip) · bow (to bend) / bow (a ribbon) · live (I live here) / live (a live show). Read the sentence to know which sound is meant.

## How to answer
1. Say the given word and cut off its **tail** (the sound from the strong vowel to the end).
2. Say each option and cut off its tail.
3. Pick the matching tail.

## Try these
1. Rhymes with **cough**: (A) tough (B) off (C) through (D) bough
2. Rhymes with **sew**: (A) few (B) now (C) go (D) saw
3. Rhymes with **bough**: (A) cow (B) low (C) rough (D) bought
4. Rhymes with **heard**: (A) beard (B) bird (C) bared (D) hard
5. Rhymes with **love**: (A) move (B) drove (C) glove (D) groove
6. Rhymes with **blood**: (A) mood (B) wood (C) flood (D) food
7. Rhymes with **lose**: (A) close (B) whose (C) dose (D) rose
8. Which word does NOT rhyme with the others? (A) mint (B) hint (C) pint (D) tint
9. Sounds the same as **coarse**: (A) curse (B) course (C) cause (D) cross
10. Rhymes with **great**: (A) treat (B) threat (C) straight (D) greet

## Answers
1. **B** off.
2. **C** go.
3. **A** cow.
4. **B** bird.
5. **C** glove.
6. **C** flood ("mud").
7. **B** whose ("news").
8. **C** pint (it goes with "line").
9. **B** course.
10. **C** straight ("eight").
"""

NOTES['Word Stress'] = r"""
## In one minute
- In a word with 2 or more parts (syllables), **one part is said louder and longer**. That part is **stressed**.
- JAMB shows the stressed part in CAPITALS: phoTOgraphy, TAble.
- Wrong stress can change the word: a **RE**cord (a thing) and to re**CORD** (an action).

### 🧠 How to find the stress
- **Call a friend test**: say the word as if calling someone across the road. The part you **shout** is the stressed one: "TA-ble!", "ho-TEL!"
- **Hum it**: "da-DA" (hoTEL) or "DA-da" (TAble).

## Rule 1: two-part THINGS and DESCRIBING words: stress the FRONT
TAble, DOCtor, MOther, WAter, HAPpy, CLEver, PENcil, GARden.

## Rule 2: two-part ACTION words: stress the BACK
beGIN, reLAX, deCIDE, forGET, preFER, alLOW.

### 🧠 Remember rules 1 and 2
**"Nouns in front, verbs at the back."** N comes before V in the alphabet, so **N**ouns are stressed first and **V**erbs last.

Words that break the rule (learn them): hoTEL, poLICE, maCHINE, guiTAR, aBROAD, adVICE, deSIGN (stressed at the back) and ANswer, VISit, OFfer, ENter, LISten, HAPpen, TRAvel, PROmise (stressed at the front).

## Rule 3: same word, two jobs: the stress moves
- a **RE**cord / to re**CORD** · a **PRE**sent / to pre**SENT** · an **OB**ject / to ob**JECT**
- an **IN**crease / to in**CREASE** · an **EX**port / to ex**PORT** · a **PRO**test / to pro**TEST**
- a **SUS**pect / to sus**PECT** · a **RE**bel / to re**BEL** · **CON**duct / con**DUCT** · **PER**mit / per**MIT**
🧠 **"I will preSENT you with a PREsent."** The action (preSENT) is stressed at the back; the thing (PREsent) at the front.
These do NOT move: reGRET, conTROL, rePORT, reSPECT, surPRISE (always back) · PROmise, VISit, TRAvel, ANswer (always front).

## Rule 4: "show-off" endings take the stress themselves
-ee, -eer, -ese, -ique, -oon, -ade, -ette
🧠 **"The ChiNESE engiNEER gave his employEE lemoNADE, a balLOON and a uNIQUE cigaRETTE."**
(Careful: comMITtee and COFfee are exceptions.)

## Rule 5: "pointing" endings stress the part JUST BEFORE them
-tion, -sion, -ic, -ical, -ity, -ian, -ial, -ious, -logy, -graphy
- eduCAtion, deCIsion · ecoNOmic, poLItical · aBIlity, uniVERsity · muSIcian · esSENtial · luxURious · biOlogy, phoTOgraphy
🧠 **"-tion, -ic and -ity point back one step."** The part right before them gets the stress.
(Exceptions: ARabic, POlitics, LUnatic, CAtholic.)

## Rule 6: long words ending in -ate, -ise, -ify: count 3 back
CONcentrate, comMUnicate, EDucate, CRIticise, REcognise, iDENtify.
🧠 **"-ate: count 3, 2, 1, and stress."** Start from the end and count back 3 parts.

## Rule 7: "quiet guest" endings don't move anything
-ment, -ness, -ful, -less, -ly, -er, -ing, -able
deVELop → deVELopment · HAPpy → HAPpiness · BEAUty → BEAUtiful · COMfort → COMfortable
🧠 **"Quiet guests don't move the furniture."**

## Rule 8: joined words (compounds)
- Compound **nouns**: stress the first part: BLACKboard, CLASSroom, AIRport, TOOTHpaste.
- 🧠 A **BLACK**board hangs in a classroom; a black **BOARD** is any board painted black.
- Phrasal verbs stress the little word: give **UP**, turn **OFF** · but the nouns stress the front: **BREAK**down, **TAKE**off.

## Word families: the stress jumps around
PHOtograph · phoTOgrapher · photoGRAphic
DEmocrat · deMOcracy · demoCRAtic
POlitics · poLItical · poliTIcian
🧠 Say them as a little song, clapping on the capitals.

## Words students often get wrong
CALendar, CHAracter, COMfortable, deVELopment, enVIronment, hoTEL, poLICE, comMITtee, inTERpret, deTERmine, perCENTage, ARchitect, CAtegory, VEgetable, TEMperature, adVANtage, sucCESS, aCHIEVEment, eQUIPment, oRIginal, CEremony.

## Try these
1. Stressed on the second part: (A) TAble (B) hoTEL (C) WAter (D) PENcil
2. The verb: (A) REcord (B) reCORD
3. Stressed on the first part: (A) employee (B) engineer (C) comfortable (D) Chinese
4. Correct: (A) PHOtography (B) photoGRAphy (C) phoTOgraphy (D) photograPHY
5. Different stress pattern: (A) begin (B) decide (C) answer (D) relax
6. Correct: (A) ecoNOmic (B) eCOnomic (C) Economic (D) economIC
7. Stressed on the third part: (A) education (B) electric (C) development (D) beautiful
8. The noun (a gift): (A) preSENT (B) PREsent
9. Different stress pattern: (A) police (B) machine (C) hotel (D) teacher
10. Correct: (A) CHAracter (B) chaRACter (C) charACter (D) characTER

## Answers
1. **B** hoTEL (a rule-breaker).
2. **B** reCORD (verbs at the back).
3. **C** COMfortable. The others have show-off endings.
4. **C** phoTOgraphy (-graphy points back).
5. **C** ANswer; the others are stressed at the back.
6. **A** ecoNOmic (-ic points back).
7. **A** eduCAtion: e-du-CA-tion.
8. **B** PREsent (nouns in front).
9. **D** TEAcher; the others are stressed at the back.
10. **A** CHAracter.
"""

NOTES['Emphatic Stress'] = r"""
## In one minute
- When we talk, we say the **important** word louder. That is **emphatic stress**.
- JAMB writes that word in CAPITALS: "My SISTER bought the car."
- The loud word is the **new or corrected** information. So the sentence is the answer to a question **about that word**.

### 🧠 Remember it
- **"The loud word is the news."**
- **The question-word swap**: cover the CAPITAL word and put a question word in its place. That gives you the question.
  - "My **SISTER** bought the car." → **Who** bought the car?
  - "My sister bought the **CAR**." → **What** did your sister buy?
- **The wrong-guess swap**: the sentence can also correct a wrong guess. Swap the CAPITAL word for a **different** one: "Did your **brother** buy the car?" (No, my SISTER did.)

## Which question word goes with which word?
- a person doing it → **Who …?** (or "Did [someone else] …?")
- the action (verb) → "Did she **sell / borrow / rent** it?" (a different action)
- a thing → **What …?** (or "Did she buy a **bus**?")
- my / your / his → **Whose …?** (or "Did she buy **your** car?")
- a time → **When …?** · a place → **Where …?** · a number → **How many …?**
- a describing word (red, new) → **Which / what kind …?** (or "Did she buy a **blue** car?")
- DID / IS / NOT in capitals → the speaker is **arguing back** against "She didn't …, did she?"
🧠 **"Person-Who, Thing-What, Owner-Whose, Time-When, Place-Where, Number-How many."**

## One sentence, six meanings
"Ada bought a red car yesterday."
- **ADA** bought … → Who bought a red car yesterday? / Did Uche buy …?
- Ada **BOUGHT** … → Did Ada borrow (or sell) a red car?
- Ada bought a **RED** car … → Did Ada buy a blue car?
- Ada bought a red **CAR** … → Did Ada buy a red bus? / What did Ada buy?
- … **YESTERDAY** → When did Ada buy it? / Did she buy it today?
- Ada **DID** buy … → Ada didn't buy a red car, did she?

## 4 steps in the exam
1. Find the CAPITAL word.
2. Ask: is it a person, action, thing, owner, time, place, number or description?
3. Choose the option that asks about **exactly that**, or that changes **only that word** to something else.
4. Check: the rest of the option must match the sentence.

## Traps
- An option that asks about a **different** word (e.g. "When?" when the person is in capitals).
- An option that changes **two** things. The right one changes only the CAPITAL word.

## The reverse question
JAMB may give the question and ask for the sentence. "Who stole the money?" → pick the sentence with the **person** in capitals: "The CLERK stole the money." "Where did you keep the key?" → "I kept the key in the DRAWER."

## Try these
1. "My SISTER bought the car." (A) What did your sister buy? (B) Who bought the car? (C) Did your sister sell the car? (D) Whose car is it?
2. "My sister BOUGHT the car." (A) Did your sister steal the car? (B) Who bought the car? (C) What did your sister buy? (D) Did your brother buy the car?
3. "The meeting is on FRIDAY." (A) Where is the meeting? (B) Is the party on Friday? (C) Is the meeting on Thursday? (D) What is on Friday?
4. "I left MY book in the class." (A) Did you leave your bag in the class? (B) Did you leave Ada's book in the class? (C) Where did you leave your book? (D) Who left a book in the class?
5. "We have THREE cars." (A) How many cars do you have? (B) What do you have? (C) Who has three cars? (D) Do you have three buses?
6. "She DID pay the fees." (A) Who paid the fees? (B) She didn't pay the fees, did she? (C) What did she pay? (D) When did she pay?
7. Which sentence answers "Where did the boy hide the ball?" (A) The BOY hid the ball under the bed. (B) The boy HID the ball under the bed. (C) The boy hid the BALL under the bed. (D) The boy hid the ball under the BED.
8. "The principal punished the STUDENTS." (A) Did the principal punish the teachers? (B) Who punished the students? (C) Did the principal praise the students? (D) Why did the principal punish them?

## Answers
1. **B** (person → Who).
2. **A** (action → a different action).
3. **C** (time → a different day).
4. **B** (owner → whose book).
5. **A** (number → how many).
6. **B** (DID argues back).
7. **D** (place → under the BED).
8. **A** (thing/people → a different group).
"""

NOTES['Basic Grammar'] = r"""
## In one minute
- Grammar is the set of rules for putting words together correctly.
- JAMB keeps testing the same patterns. Learn the short sayings below and you will get most of them right.

## The 8 parts of speech
- **Noun**: a name (Ada, Lagos, book, love)
- **Pronoun**: stands in for a noun (he, they, it, who)
- **Verb**: an action or state (run, eat, is, seem)
- **Adjective**: describes a noun (tall, red, three)
- **Adverb**: describes a verb or adjective (quickly, very, often)
- **Preposition**: shows position or link (in, on, at, by, with)
- **Conjunction**: joins (and, but, because, although)
- **Interjection**: a cry of feeling (Oh! Wow! Alas!)

### 🧠 Remember all 8
"**N**ice **P**eople **V**isit **A**unty **A**da **P**eacefully **C**arrying **I**ce-cream."
(Noun, Pronoun, Verb, Adjective, Adverb, Preposition, Conjunction, Interjection)
🧠 **"The job decides the name."** "a **fast** car" (adjective) · "he runs **fast**" (adverb) · "a three-day **fast**" (noun).

## Tenses made simple
- **Simple present**: habits and facts. "She **goes** to church every Sunday." "Water **boils** at 100°C."
- **Present perfect** (have/has + done): something done, time not said, still matters now. "I **have eaten**."
- **Simple past**: a finished time is named. "I **ate** yesterday."
- **Past perfect** (had + done): the **earlier** of two past actions. "The bus **had left** before we arrived."
🧠 **"Yesterday has no have."** Never use have/has with yesterday, ago, last week, in 2010. ("I have seen him yesterday" is wrong; "I saw him yesterday" is right.)
🧠 **"Had = the first of two."**

## The patterns JAMB loves
- **It's time + past**: "It's time you **went** home." 🧠 **"Time is up, so use the past."**
- **If I were**: "If I **were** you, …", "I wish I **were** rich." 🧠 **"In wishes and ifs, I WERE."**
- **The 3 if-sentences** 🧠 **"Real, Dream, Regret"**
  - Real (could happen): If it **rains**, we **will** stay.
  - Dream (unlikely): If I **won**, I **would** buy a car.
  - Regret (too late): If he **had worked**, he **would have passed**.
  - 🧠 **"No 'would' after 'if'."**
- **used to / be used to**: "He **used to smoke**" (a past habit) · "He **is used to waking** early" (he's accustomed). 🧠 **"Be used to + -ing."**
- **look forward to, object to, with a view to + -ing**: "I look forward to **hearing** from you." 🧠 **"Here 'to' is a preposition, so add -ing."**
- **insist / demand / suggest / it is important that + plain verb**: "The doctor insisted that he **rest**." "It is vital that she **be** there." 🧠 **"Bossy verbs take the bare verb."**
- **Reported speech goes one step back**: "I am tired" → she said she **was** tired · will → would · can → could · today → that day.

## Question tags 🧠 "Ping-pong"
- Positive sentence → negative tag; negative sentence → positive tag. "She is here, **isn't she**?" "He can't swim, **can he**?"
- No helping verb? Use do/does/did: "You know him, **don't you**?"
- Special ones: **I am → aren't I?** · **Let's → shall we?** · orders → **will you?** · **There is → isn't there?** · everybody/nobody → **they**.
- 🧠 **"Hidden 'nots'"**: never, hardly, scarcely, seldom, nobody, nothing, few, little already make the sentence negative, so the tag is **positive**: "He hardly eats, **does he**?"

## Comparing
- Short words: -er, -est (tall, taller, tallest). Long words: more, most (more careful).
- 🧠 **"Never both."** "more better" and "most tallest" are wrong.
- good → better → best · bad → worse → worst · little → less → least · many/much → more → most.
- 🧠 **"Perfect can't get more perfect."** Don't compare unique, perfect, complete, round, dead.
- 🧠 **"-IOR words take TO"**: senior, junior, superior, inferior, prior (and preferable) are followed by **to**, not than. "He is senior **to** me."

## Pronouns
- 🧠 **"Cover-up test"**: in "between you and ___" or "for Ada and ___", cover the other person: "for **me**" sounds right, so it's "for Ada and **me**". After a preposition always use me, him, her, us, them.
- "He is taller than **I** (am)." 🧠 **"Finish the sentence in your head."**
- **who** does the action, **whom** receives it. 🧠 **"He = who, him = whom"** (both end with m: hi**m** / who**m**).
- **its** = belonging to it · **it's** = it is. 🧠 **"If you can say 'it is', use it's."**

## a or an? 🧠 "Listen to the first SOUND, not the first letter."
- **an** hour, **an** honest man, **an** MBA (all start with a vowel sound)
- **a** university, **a** European, **a** one-way road (they start with a "y" or "w" sound)

## Nouns that never take -s
information, advice, furniture, equipment, luggage, news, evidence, research, knowledge, jewellery.
🧠 **"Fine Ladies Never Ask Extra Information"** (Furniture, Luggage, News, Advice, Equipment, Information).
Say "a piece of advice", "an item of furniture", never "advices" or "furnitures".

## Verbs that need NO preposition
"We **discussed** the plan (not discussed about), **entered** the room (not entered into), **requested** help (not requested for), **emphasised** the point (not emphasised on), and the book **comprises** five parts (not comprises of)."
🧠 Read that sentence twice: it holds the five most common mistakes.

## Words often misused
- **borrow** = take · **lend** = give. 🧠 **"Borrow FROM, lend TO."** "She **lent** me a pen."
- Say "my **elder** brother", not "my senior brother". Say "**switch off** the light", not "off the light".

## Try these
1. It is high time you ___ your work. (A) do (B) did (C) have done (D) will do
2. If I ___ you, I would apologise. (A) am (B) was being (C) were (D) had
3. She is used to ___ early. (A) wake (B) waking (C) woke (D) have woken
4. Let's go, ___? (A) will we (B) shall we (C) don't we (D) won't we
5. He hardly attends lectures, ___? (A) doesn't he (B) does he (C) isn't he (D) is he
6. This is ___ honest offer. (A) a (B) an (C) the a (D) no article
7. The committee requested ___ more funds. (A) for (B) about (C) on (D) no word
8. Ada is senior ___ me. (A) than (B) to (C) from (D) over
9. The doctor insisted that he ___ in bed. (A) stays (B) stayed (C) stay (D) will stay
10. Between you and ___, he is wrong. (A) I (B) me (C) myself (D) mine
11. She gave me some useful ___. (A) advices (B) advice (C) an advice (D) advise
12. I look forward to ___ you. (A) see (B) seeing (C) saw (D) be seeing

## Answers
1. **B** did (time is up, use the past).
2. **C** were (in wishes and ifs, I were).
3. **B** waking (be used to + -ing).
4. **B** shall we (Let's → shall we).
5. **B** does he (hardly is a hidden "not").
6. **B** an (honest starts with a vowel sound).
7. **D** no word (requested help, not requested for).
8. **B** to (-IOR words take to).
9. **C** stay (bossy verbs take the bare verb).
10. **B** me (cover-up test: "between me").
11. **B** advice (Fine Ladies Never Ask…).
12. **B** seeing.
"""

NOTES['Concord'] = r"""
## In one minute
- **Concord** means **agreement**: the parts of a sentence must match.
- One person or thing → a **singular** verb. More than one → a **plural** verb.
- In the present tense, a singular verb usually ends in **-s**: "The boy run**s**." "The boy**s** run."

### 🧠 The S see-saw
**"Only one S."** If the noun has the -s (boy**s**), the verb doesn't (run). If the noun has no -s (boy), the verb takes it (run**s**). The S sits on one side of the see-saw, never both.

## Rule 1: find the real subject 🧠 "Cut the 'of'"
Put the "of …" part in brackets and read the sentence without it.
- "The box (of pencils) **is** on the table." (the box is)
- "One (of the boys) **has** a car." (one has)
- "The quality (of the mangoes) **was** poor."

## Rule 2: AND makes it plural 🧠 "One plus one is two"
- "Ada **and** Uche **are** here."
- But if both names are **one person or one dish**, it's singular: "The secretary and treasurer **is** absent" (one person doing both jobs). "Rice and beans **is** my favourite food."
- **Each** or **every** in front keeps it singular: "**Every** boy and girl **has** a book." 🧠 **"Every and each count one by one."**

## Rule 3: tag-alongs don't count 🧠 "Tag-alongs don't count"
as well as, together with, along with, including, accompanied by, in addition to
- "The principal, as well as the teachers, **is** here." (the principal is)
- "The minister, together with his aides, **has** arrived."
Think of the tag-along part as being inside brackets.

## Rule 4: either/or, neither/nor 🧠 "Nearest neighbour wins"
The verb agrees with the subject **closest** to it.
- "Neither the teacher nor the **students were** there."
- "Neither the students nor the **teacher was** there."
- Alone, "either" and "neither" are singular: "Neither of the answers **is** correct."

## Rule 5: everyone, somebody, nothing… are singular
🧠 **"-ONE, -BODY, -THING = one person, one body, one thing."**
everyone, everybody, everything, someone, somebody, no one, nobody, nothing, each, either, neither, one.
- "Everybody **has** his or her book." "Each of the girls **was** given a prize."
- Always plural: both, few, many, several. "Many **were** called."
- 🧠 **SANAM** (Some, Any, None, All, Most): these **look at the word after "of"**.
  - "Some of the **water is** dirty." (water = one mass)
  - "Some of the **books are** torn." (books = many)
  - For **none**, the singular is the safest exam choice: "None of them **is** ready."

## Rule 6: group words (collective nouns) 🧠 "Together = is, arguing = are"
- The group acts as **one**: "The committee **has** made its decision."
- The members act **separately**: "The committee **are** divided in their opinions."
- 🧠 **"The Police Chased the People's Cattle"**: police, people and cattle are **always plural**. "The police **are** here."
- 🧠 **"-ics subjects and the news are single."** Mathematics, physics, economics, news and measles take **is**: "Mathematics **is** my best subject."
- 🧠 **"Two legs, two blades, two lenses = plural."** trousers, scissors, spectacles, pliers: "My trousers **are** torn." But "A **pair** of trousers **is** on the bed" (one pair).

## Rule 7: A number / The number 🧠 "A = Are, The = Is"
- "**A** number of students **are** absent." (= many students)
- "**The** number of students **is** rising." (= the figure)

## Rule 8: amounts are one parcel 🧠 "Money, time and distance come in one parcel"
- "Ten years **is** a long time." "Five thousand naira **is** too much." "Two kilometres **is** not far."

## Rule 9: titles and countries are one thing
"*Things Fall Apart* **is** a great novel." "The United States **is** big."

## Rule 10: "There is / there are": look AFTER the verb
- "There **are** many reasons." "There **is** a pen and two books." (the first thing, a pen, decides)
- "Here **come** the boys."

## Rule 11: who/which point back
- "He is one of the **students who have** passed." (who = the students)
- "He is **the only one** of the students **who has** passed." (who = the only one)
🧠 **"Who copies the word it points to."**

## Rule 12: little rules that come up often
- 🧠 **"Many a man walks alone"**: "many a" + singular. "Many a student **has** failed."
- **More than one** + singular: "More than one student **was** absent."
- **The rich, the poor, the young** = plural: "The rich **are** not always happy."
- An **-ing** word as subject is singular: "Swimming **is** fun." "To err **is** human."

## Rule 13: pronouns must match too
- "Each of the girls brought **her** book." (one girl at a time)
- "The jury gave **its** verdict." (one body)
- "**One** must do **one's** best."

## Quick summary
1. Cut the "of".
2. AND = plural (unless it's one thing, or each/every comes first).
3. Tag-alongs don't count.
4. Nearest neighbour wins (either/or, neither/nor).
5. -one, -body, -thing = singular; SANAM looks after "of".
6. Police, people, cattle = plural; -ics subjects and news = singular; pairs = plural.
7. A number = are; the number = is.
8. Money, time, distance = one parcel.

## Try these
1. The box of oranges ___ on the table. (A) are (B) is (C) were (D) have been
2. Neither the principal nor the teachers ___ present. (A) was (B) is (C) were (D) has been
3. The minister, together with his aides, ___ arrived. (A) have (B) has (C) are (D) were
4. Mathematics ___ my best subject. (A) are (B) were (C) is (D) have been
5. A number of candidates ___ absent. (A) was (B) is (C) has been (D) were
6. The number of accidents ___ increasing. (A) are (B) is (C) were (D) have been
7. Every boy and girl ___ a uniform. (A) have (B) has (C) are having (D) were having
8. He is one of the boys who ___ won prizes. (A) has (B) have (C) is (D) was
9. The police ___ looking into the matter. (A) is (B) was (C) are (D) has been
10. Ten thousand naira ___ too much for a shirt. (A) are (B) is (C) were (D) have been
11. Many a man ___ fallen into this trap. (A) have (B) has (C) are (D) were
12. The jury gave ___ verdict. (A) their (B) its (C) it's (D) theirs
13. Some of the water ___ spilt. (A) were (B) are (C) was (D) have been
14. There ___ a pen and two pencils in the bag. (A) are (B) is (C) were (D) have been
15. My trousers ___ torn. (A) is (B) was (C) are (D) has been

## Answers
1. **B** is (cut the "of": the box is).
2. **C** were (nearest neighbour: teachers).
3. **B** has (tag-alongs don't count).
4. **C** is (-ics subjects are single).
5. **D** were (A = Are).
6. **B** is (The = Is).
7. **B** has (every counts one by one).
8. **B** have (who points to "the boys").
9. **C** are (The Police Chased the People's Cattle).
10. **B** is (money is one parcel).
11. **B** has (many a man walks alone).
12. **B** its (the jury as one body).
13. **C** was (SANAM: water is one mass).
14. **B** is (the first thing, a pen).
15. **C** are (two legs = plural).
"""
