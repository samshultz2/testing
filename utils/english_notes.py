"""Ready-made Use of English notes for the parts JAMB tests on their own:
the five oral forms, basic grammar and concord.

Each note has two parts, shown as two tabs: the full notes (rules,
examples, the usual traps, practice questions with answers) and, after the
topic_notes.TRICKS line, "Easy ways to remember": the same topic in very
plain words with memory tricks. They are installed once per school (as published topic notes
a teacher can edit or unpublish); a teacher's later edits or deletions are
never overwritten. Each note's "What JAMB asked" list comes from the bank's
questions in the matching English section (see ``questions_query``).
"""
from __future__ import annotations

import re

VERSION = '20'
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
    'Sentence Interpretation': ('sentence_interpretation',),
    'Synonyms': ('synonyms',),
    'Antonyms': ('antonyms',),
}
# notes added after the first install, with the version that added them: a
# school that installed an earlier version gets them once (a later deletion
# by a teacher is then left alone)
ADDED_IN = {'Sentence Interpretation': 11, 'Synonyms': 11, 'Antonyms': 11}
# a question in one of these sections goes to this note (concord is picked out by its wording)
SECTION_NOTE = {'vowels': 'Vowels', 'consonants': 'Consonants', 'rhymes': 'Rhymes',
                'word_stress': 'Word Stress', 'emphatic_stress': 'Emphatic Stress',
                'basic_grammar': 'Basic Grammar', 'sentence_interpretation': 'Sentence Interpretation',
                'synonyms': 'Synonyms', 'antonyms': 'Antonyms'}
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
_V2 = {   # the memory-tricks-only version
    'Vowels': '9f35d9fcb97a33667ee7c8384f28c0fafcbf0720',
    'Consonants': 'c60a818c5bbd64dd8f70d448af3a7e19d56a5f6f',
    'Rhymes': '1a6f87bfb3238cfda16720efad8f08706f8af818',
    'Word Stress': '5b2d1ca2e43d895427b538182759f9f60d6014b7',
    'Emphatic Stress': '212855156d8befb5d1198db0cfd307f73aaf1bfe',
    'Basic Grammar': '6ec1ba20aa1009d0cc8dcd8e893eb4433b336f3f',
    'Concord': '6601ffaadd8288579ab631f75f3f8394819eddbe',
}
_V3 = {   # full notes + memory tricks, before the "Learn in steps" step lines
    'Vowels': 'f02272c5b38a297013de8881498bc5bd8df0f182',
    'Consonants': '44c2ae7f7349edccc37e9ffce21c57ec383aea95',
    'Rhymes': '1ea1447473c11cd4697dee64d6518837d952cad1',
    'Word Stress': '718ba56f4079ed36e965538a547a52dd0606cb56',
    'Emphatic Stress': '5e6cf2e41a4ae789e38a9a40d8bf8ba8b26e9417',
    'Basic Grammar': 'bf9fcd844eaf8d4730a156739aa66bb584106d5a',
    'Concord': 'a163a372be64a918bf3910f1a35f8e14fe65592f',
}
for _t in _V2:
    OLD_BODIES[_t] = OLD_BODIES[_t] + (_V2[_t], _V3[_t])
# with step lines, before the rule-breaker memory tricks
OLD_BODIES['Word Stress'] += ('9fb31fe6392ee42b587753a1ceeab1483fd6c032',   # with step lines
                              '900baa1f29df1a28151dd2d91ce11a12ce423ddc',   # first try at the rule-breaker tricks
                              'b60756e61f27127750429f29c00125bc0fef112b')   # before "Endings beat Rule 1"

# the notes before strong/weak syllables, past questions step by step and Shortcuts
for _t, _fp in (('Vowels', '5637bc7a8386a9b3c3b3dc1e74daa3ece02ed5ca'),
                ('Consonants', 'fb568e35b88ac560beb296bbc4236c4800729469'),
                ('Rhymes', '68bef627393084f609e590157660ba5c6ca59b67'),
                ('Word Stress', 'fbeade7659643968a7f26beface52f8fdf06c019'),
                ('Emphatic Stress', '23d3f85315a2c1285750abc4a1ccb3b852ee6696'),
                ('Basic Grammar', '30643c022d5eb80d86e668e723f7e04ae7eeab6e'),
                ('Concord', '075cf75b45a496e3c54d0c7a95b95c706d08d46d')):
    OLD_BODIES[_t] += (_fp,)
# version 10: strong and weak syllables and past questions, before the never-fail tricks
for _t, _fp in (('Vowels', '14e0f3e29d95c80be336b10a91f1cd2b0b13e685'),
                ('Consonants', '84b26e850cc8cdb49a6460ac3ade537349bdfc16'),
                ('Rhymes', '521a18b0614ab34c102cad0d103c7e6b9e2ec011'),
                ('Word Stress', '11a0c0516fc2fb0460466b14ac4bd8db0b5c78d1'),
                ('Emphatic Stress', '95571bd5a248cc075cb04720004bf7d008a71b7e'),
                ('Basic Grammar', 'd5ad622a1873b5a0fcb5810476dffcf1f3307c1d'),
                ('Concord', 'dbea5c1c9da0803a78b947920d9534c7db8176ce')):
    OLD_BODIES[_t] += (_fp,)
# version 11: never-fail tricks and the three new notes, before every rule was explained
for _t, _fp in (
        ('Vowels', '6d6e8e2e4f415d714edcf06c01e8d4d76d02366d'),
        ('Consonants', 'c60b49a743110a76a3af4f6572c4121f55b1172a'),
        ('Rhymes', '1303d783fae6399cc5ae55a9b49f4a04b3b36e37'),
        ('Word Stress', 'beef23e47ea57d654f6304deeeab45c746c34dd8'),
        ('Emphatic Stress', '111ef1248f96cbe75e4b1f1727f0d33be1ecc849'),
        ('Basic Grammar', '5d24885def4f0201d8263c9c181584d5632b6bf3'),
        ('Concord', '1bfdc4a190528b7870573e26eba75d16cda82dff'),
        ('Sentence Interpretation', '6caeae796f8d0ad3a7ddaeedb0cdcf25e3f16199'),
        ('Synonyms', '26c1aa5244378b7c596d8b8aa0c260dbbd8a1830'),
        ('Antonyms', '9c776d9ad09c6d252ecd8b6624325c3dd54e3404'),):
    OLD_BODIES[_t] = OLD_BODIES.get(_t, ()) + (_fp,)
# version 12: every rule explained, before the short emphatic stress rules and options on past questions
for _t, _fp in (
        ('Vowels', '9f082cd807639827f12375d074b3ce4e8c143197'),
        ('Consonants', 'bcdd8f1fe5b566d5f2dd08fac2fe2d137c10ec7b'),
        ('Rhymes', '6894d0c093a2e8c82a4e66f4508744c6d8cbd70f'),
        ('Word Stress', 'ca93c703d327548e236f45ab452d8f332521f8c0'),
        ('Emphatic Stress', '7926cb3597bd8161c7752bc9761c1fdaf85fcc5f'),
        ('Basic Grammar', '59f7a7643849acb241bd9c4ecc36018311c6abf2'),
        ('Concord', '3d158ae4367abbe6003aea344037750ef8334c12'),
        ('Sentence Interpretation', '423019fbc5b9a6010dd716e63d7369757ff40c57'),
        ('Synonyms', '47dba2a007c0025be79e23f2671298e10f39305a'),
        ('Antonyms', '4482a64b755df0a498ce1260c9ebeb270d6afd9a'),):
    OLD_BODIES[_t] = OLD_BODIES.get(_t, ()) + (_fp,)
# version 13: before the word stress quick method and all its past questions
for _t, _fp in (
        ('Word Stress', '3dd91f02a6789623df541daeab9e1499e0403aac'),):
    OLD_BODIES[_t] = OLD_BODIES.get(_t, ()) + (_fp,)
# version 14: past questions before options-first layout and the Solution heading
for _t, _fp in (
        ('Vowels', '3d3782cf5eeefbe59e1e9e6fe0dae54ffe73acba'),
        ('Consonants', '00f4a0c8a1229769549b31bc862626afab58edba'),
        ('Rhymes', '4d789bff91dc5b3e4f2ff4765a5766af97fcc80e'),
        ('Word Stress', '12c3c241810f4bf899ec38207b0ebfa0b66c15f9'),
        ('Emphatic Stress', '487c379405d87c0946c72470f5df34fb42cf0b57'),
        ('Basic Grammar', '47e0463b10871b5030cd717befd6d609ff5cebee'),
        ('Concord', '034d530715c9652bdd565ddebdc6286bd9f0dcc3'),
        ('Sentence Interpretation', '55039a1bcfff5f33e104bba3550e457682a0cf37'),
        ('Synonyms', '8586b1534f411e55120a79e1ca691263e8584901'),
        ('Antonyms', '05239848fcdaa5ebc42270c3244af64e9f597cce'),):
    OLD_BODIES[_t] = OLD_BODIES.get(_t, ()) + (_fp,)
# version 15: before every vowel, consonant and rhyme past question, and the grammar sets
for _t, _fp in (
        ('Vowels', 'bae4252d731b6500eb3c8edcdd4a887f56b0e9c7'),
        ('Consonants', '92fea53cc3132de8a708cc882d2eb23eb4f07783'),
        ('Rhymes', '84d4d367dda28f2056c695251982529f80379659'),
        ('Basic Grammar', 'eb12fd25c633f4ae333a40e0c97de69eb951bf0b'),
        ('Concord', '9f87aff4460c511b36fb1e9a9c297b4c344960f6'),
        ('Sentence Interpretation', '99ac60cb863882ea30a05c91ad5809c87f1ba382'),
        ('Synonyms', '59ea9be25778eadf451a8b713811019d4c882f86'),
        ('Antonyms', 'e4fedb088873a746be2165784b33f71366bbecb6'),):
    OLD_BODIES[_t] = OLD_BODIES.get(_t, ()) + (_fp,)
# version 16: before numbered questions, lettered options and one-line option reasons
for _t, _fp in (
        ('Vowels', '0e26e4407dba1622ecf8724989e7e9c258b47bc0'),
        ('Consonants', '8fbbdd864ddb773d256fa16460427ff5eec0fc30'),
        ('Rhymes', '3b22323b5f9e354c0d7207650e28d846cbeb2550'),
        ('Word Stress', '3a8d66e3bb4ca23f2afdb7f69105d2ece17d917f'),
        ('Emphatic Stress', 'e4f2f80420df8cbbdd81c999e599f668167b6588'),
        ('Basic Grammar', '0e175de4f7823d677a778fc846bf29d04c636f1b'),
        ('Concord', '136a0373b42d63bbe81fa73fa455f92675ad8ba4'),
        ('Sentence Interpretation', 'eb42007f5d493a11e84f4b7934e527f567c2e5de'),
        ('Synonyms', '76f15fc747d85e453a2c9c7803e7717f99d269a8'),
        ('Antonyms', '85bb0cb3d83fb637316904f75100ab48d428db69'),):
    OLD_BODIES[_t] = OLD_BODIES.get(_t, ()) + (_fp,)
# version 17: Rhymes before the short "sounds the same at the end" wording
OLD_BODIES['Rhymes'] = OLD_BODIES.get('Rhymes', ()) + ('92451ddfa95f2a182648d3e46a57c8d623c208af',)
# version 18: Vowels and Consonants before the short "same sound / different sound" wording
OLD_BODIES['Vowels'] = OLD_BODIES.get('Vowels', ()) + ('fa932cad89f3e69fe9a2795fe197df9e7e3ff92b',)
OLD_BODIES['Consonants'] = OLD_BODIES.get('Consonants', ()) + ('b0d585a8897abbf55caba95eec2b7409d58f24c8',)
# version 19: Word Stress before the short "stressed on the second syllable" wording
OLD_BODIES['Word Stress'] = OLD_BODIES.get('Word Stress', ()) + ('680f2e18fd3d874eff2dae16616cc79f1e2da51b',)


def _sha(text):
    import hashlib
    return hashlib.sha1((text or '').encode()).hexdigest()


def fingerprint(body):
    """The fingerprint kept in OLD_BODIES: of the note as saved (trimmed, one
    newline at the end). Use this, not _sha of the raw NOTES text."""
    return _sha((body or '').strip() + '\n')


def ensure(subject_id):
    """Install the notes for the English subject once (per school, per VERSION).
    Other subjects' ready-made notes (utils.ready_notes) are installed here too."""
    try:
        from utils import ready_notes
        ready_notes.ensure(subject_id)
    except Exception:  # noqa: BLE001
        pass
    from utils.ready_notes import seen, forget
    if not subject_id or seen('english', subject_id):   # checked already in this request
        return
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
                had = [int(x.split(':')[0]) for x in before
                       if x.endswith(':%s' % subject_id) and x.split(':')[0].isdigit()]
                new_since = title in ADDED_IN and not any(v >= ADDED_IN[title] for v in had)
                if not had_old or new_since:   # missing after an earlier install = a teacher deleted it: leave it
                    db.session.add(TopicNote(subject_id=subject_id, topic=title, body=body.strip() + '\n',
                                             status='published', source='staff', question_count=0))
            elif not had_old or row.source != 'staff':   # first install, or AI notes: ours replace them
                row.body, row.source, row.error, row.status = body.strip() + '\n', 'staff', None, 'published'
            elif fingerprint(row.body) in OLD_BODIES.get(title, ()):   # still exactly our earlier text: update it
                row.body = body.strip() + '\n'
        done = [x for x in before if x] + [key]
        SchoolSettings.set(SETTING, ','.join(done), 'string', 'Ready-made English notes installed')
        db.session.commit()
    except Exception:
        db.session.rollback()
        forget('english', subject_id)


# ---------------------------------------------------------------------------
FULL = {}

FULL['Vowels'] = r"""
## What a vowel sound is
A vowel is a sound made with the air flowing freely through the mouth: nothing blocks it. English spelling has only five vowel letters (a, e, i, o, u), but spoken English (the RP accent JAMB uses) has **20 vowel sounds**: 12 pure vowels (monophthongs) and 8 diphthongs. JAMB tests the **sound**, never the spelling.

## The golden rules
- **Listen, don't look.** The same letters can stand for different sounds (f**oo**d, b**oo**k, bl**oo**d, d**oo**r) and different letters can stand for the same sound (s**ee**, s**ea**, k**ey**, p**eo**ple, rec**ei**ve, mach**i**ne).
- Say each word **naturally and in full**, the way it sounds in a sentence, then compare only the underlined part.
- A **long** vowel (marked ː) is a different sound from its short partner: /iː/ (sheep) is not /ɪ/ (ship).
- A **diphthong** glides from one vowel to another inside one syllable (d**ay**, n**ow**). A **triphthong** is a diphthong plus /ə/ (f**ire**, p**ower**).
- In unstressed syllables most vowels weaken to /ə/ (the commonest sound in English): **a**bout, teach**er**, doct**or**, Lond**o**n.

## The 12 pure vowels
### Short vowels
- **/ɪ/** sit, ship, women, busy, village, pretty, build, minute (time), English, cottage
- **/e/** bed, head, said, says, friend, any, many, bury, leopard, again
- **/æ/** cat, man, bag, plait, have, salmon
- **/ʌ/** cup, son, come, love, blood, flood, rough, touch, does, country, money
- **/ɒ/** hot, what, want, wash, quarrel, knowledge, cough, because, sausage, yacht
- **/ʊ/** book, put, full, could, should, woman, wolf, sugar, cushion
- **/ə/** **a**bout, sof**a**, teach**er**, doct**or**, po**lice**, the (weak form)

### Long vowels
- **/iː/** seat, see, key, people, receive, field, machine, police, quay
- **/ɑː/** car, father, heart, clerk, half, calm, aunt, laugh, sergeant, bazaar
- **/ɔː/** saw, caught, bought, law, door, floor, warm, water, board, four, walk
- **/uː/** food, blue, shoe, through, juice, fruit, two, move, group, rule
- **/ɜː/** bird, word, learn, turn, journey, worse, were, colonel, earth, firm

## The 8 diphthongs
- **/eɪ/** day, rain, great, break, steak, eight, they, vein, gauge
- **/aɪ/** my, buy, height, eye, aisle, sign, guide, lie
- **/ɔɪ/** boy, oil, voice, buoy, poison
- **/əʊ/** go, boat, though, sew, soul, toe, know, brooch, shoulder
- **/aʊ/** now, house, bough, drought, cow, plough
- **/ɪə/** here, beer, idea, fierce, weird, pier, cereal
- **/eə/** hair, care, there, their, bear, wear, mayor, scarce
- **/ʊə/** poor, tour, cure, sure, jury (many speakers now say /ɔː/ in poor and sure)

## The 5 triphthongs
- /eɪə/ player, layer · /aɪə/ fire, tyre, liar · /ɔɪə/ employer, royal · /əʊə/ lower, mower · /aʊə/ power, flower, our, hour

## Spelling traps JAMB loves
- **oo**: food, moon /uː/ · book, good /ʊ/ · blood, flood /ʌ/ · door, floor /ɔː/ · brooch /əʊ/
- **ea**: seat /iː/ · head, bread /e/ · great, break /eɪ/ · heart /ɑː/ · bear /eə/ · learn, earth /ɜː/ · idea /ɪə/
- **ou**: out /aʊ/ · soup, group /uː/ · soul /əʊ/ · touch, country /ʌ/ · cough /ɒ/ · could /ʊ/ · journey /ɜː/ · four /ɔː/
- **o**: go /əʊ/ · do /uː/ · son, come /ʌ/ · hot /ɒ/ · women /ɪ/ · woman /ʊ/
- **u**: cut /ʌ/ · put /ʊ/ · rule /uː/ · busy /ɪ/ · bury /e/
- **ei / ie**: receive /iː/ · height /aɪ/ · eight /eɪ/ · friend /e/ · field /iː/ · their /eə/
- **a**: cat /æ/ · father /ɑː/ · water /ɔː/ · many /e/ · what /ɒ/ · day /eɪ/

## Pairs Nigerian speakers often mix up
- /ɪ/ and /iː/: ship – sheep, live – leave, fill – feel, bit – beat
- /æ/, /ɑː/ and /ʌ/: cat – cart – cut, hat – heart – hut
- /ɒ/ and /ɔː/: cot – caught, shot – short, pot – port
- /ʊ/ and /uː/: full – fool, pull – pool
- /ɜː/ (bird, work, girl) is not /e/ or /a/: never "bed" for bird.
- /eɪ/ and /e/: late – let, pain – pen · /əʊ/ and /ɔː/: coat – caught, so – saw

## How JAMB asks
- "Choose the word that has the **same** vowel sound as the one underlined."
- "Choose the word that has a **different** vowel sound from the others."
- "Which of the words contains the sound /ɔː/?"
Method: say the given word, name its sound, then say each option and test only that sound.

## Try these
1. Same vowel as b**oo**k: (A) food (B) put (C) boot (D) cool
2. Same vowel as h**ea**rt: (A) heard (B) hurt (C) calm (D) hat
3. Same vowel as s**o**n: (A) sun (B) song (C) soon (D) shone
4. Which word contains /ɜː/? (A) bard (B) bird (C) bud (D) bed
5. Different vowel sound: (A) great (B) break (C) steak (D) speak
6. Same vowel as w**o**men: (A) woman (B) busy (C) wombat (D) whom
7. Which word contains the diphthong /əʊ/? (A) though (B) through (C) thought (D) tough
8. Same vowel as c**augh**t: (A) cot (B) court (C) coat (D) cut
9. Which word contains /eə/? (A) here (B) hair (C) her (D) hire
10. Same vowel as b**u**ry: (A) bush (B) burn (C) berry (D) busy

## Answers
1. **B** put: /ʊ/ like book. food, boot and cool have /uː/.
2. **C** calm /ɑː/ like heart (the l is silent).
3. **A** sun /ʌ/ like son.
4. **B** bird.
5. **D** speak /iː/; the others have /eɪ/.
6. **B** busy /ɪ/ like women. woman has /ʊ/.
7. **A** though /əʊ/.
8. **B** court /ɔː/.
9. **B** hair.
10. **C** berry /e/ like bury.
"""

FULL['Consonants'] = r"""
## What a consonant sound is
A consonant is made by blocking or narrowing the air somewhere in the mouth or throat (lips, teeth, tongue, roof of the mouth). English has **24 consonant sounds**. As with vowels, JAMB tests the **sound**, not the letter.

## The 24 consonant sounds
- **/p/** pen, happy · **/b/** bat, rubber · **/t/** top, walked · **/d/** dog, played
- **/k/** cat, kick, chemistry, queue · **/g/** go, ghost, egg
- **/f/** fan, phone, laugh · **/v/** van, of, Stephen
- **/θ/** thin, think, both, method · **/ð/** this, mother, breathe, smooth
- **/s/** sun, city, science, psychology · **/z/** zoo, is, rose, busy, xylophone
- **/ʃ/** shoe, sure, sugar, nation, machine, special · **/ʒ/** measure, vision, garage, beige, usual
- **/h/** hat, who · **/tʃ/** church, watch, nature, question · **/dʒ/** judge, gem, soldier, gradual
- **/m/** man · **/n/** no, knife · **/ŋ/** sing, think, finger
- **/l/** leg · **/r/** red, write · **/j/** yes, use, new (n/j/) · **/w/** wet, one, quick (k/w/)

**Voiced and voiceless pairs** (same mouth position; voiced ones buzz in the throat): p–b, t–d, k–g, f–v, θ–ð, s–z, ʃ–ʒ, tʃ–dʒ.

## Spelling rules and their exceptions
- **th**: /θ/ thin, three, author, birthday, both · /ð/ this, that, father, breathe, smooth, clothes · /t/ Thomas, Thames, thyme
- **ch**: /tʃ/ church, chair, watch · /k/ chemistry, choir, character, stomach, ache, echo, school, chaos · /ʃ/ machine, chef, champagne, chalet, moustache, parachute
- **c**: /k/ before a, o, u (cat, cot, cut) · /s/ before e, i, y (cell, city, cycle)
- **g**: /g/ before a, o, u (game, go, gun) · often /dʒ/ before e, i, y (gem, giant, gym) · but /g/ in get, give, girl, tiger, gear, begin
- **s**: /s/ bus, sit · /z/ is, has, was, rose, busy, music, cousin · /ʃ/ sure, sugar, tension, pressure · /ʒ/ measure, pleasure, usual, vision, Asia
- **ti, ci, si + vowel**: /ʃ/ nation, patient, special, ocean, mission, pension · /ʒ/ vision, decision, occasion, confusion
- **x**: /ks/ box, six, excellent · /gz/ exam, exact, exist, anxiety (/ŋz/) · /z/ xylophone
- **ph**: /f/ phone, photograph, nephew · /v/ Stephen
- **gh**: /f/ laugh, rough, enough, cough, tough · silent in night, though, daughter, weigh, thought · /g/ ghost, ghetto
- **ng**: /ŋ/ sing, singer, long · /ŋg/ finger, longer, hungry, England · n before k is /ŋ/: think, bank, uncle

## The past tense -ed ending
- **/ɪd/** after /t/ or /d/: wanted, needed, started, decided
- **/t/** after other voiceless sounds (p, k, f, s, ʃ, tʃ, θ): stopped, walked, laughed, kissed, washed, watched
- **/d/** after vowels and other voiced sounds: played, robbed, called, lived, cleaned, judged
- Adjectives in -ed often keep /ɪd/: naked, wicked, crooked, rugged, learned (scholarly), beloved, aged (very old)

## The plural / third-person -s ending
- **/ɪz/** after s, z, ʃ, ʒ, tʃ, dʒ: buses, roses, wishes, garages, churches, judges
- **/s/** after other voiceless sounds: cats, books, cups, laughs, months
- **/z/** after vowels and other voiced sounds: dogs, bags, boys, pens, calls

## Silent letters
- **b**: climb, comb, debt, doubt, thumb, bomb, subtle · **c**: muscle, scissors, scene
- **d**: Wednesday, handsome, handkerchief · **g**: sign, design, foreign, gnaw, reign
- **h**: hour, honest, honour, heir, exhaust, vehicle · **k**: know, knife, knee, knock, knowledge
- **l**: calm, palm, half, talk, walk, could, should, salmon · **n**: autumn, column, condemn, hymn
- **p**: psychology, pneumonia, receipt, cupboard · **s**: island, aisle, debris
- **t**: castle, listen, fasten, whistle, Christmas, mortgage, ballet · **w**: write, wrong, answer, sword, two, whole

## Consonant clusters
Two or three consonants together: **spl**ash, **str**ong, **scr**eam, a**sked** /skt/, te**xts** /ksts/, mon**ths** /nθs/, twel**fths**. Say them without adding a vowel: "strong", not "sitrong"; "film", not "filim"; "asked", not "askd" or "aksed".

## Sounds Nigerian speakers often mix up
- /θ/ said as /t/ and /ð/ as /d/: thin ≠ tin, they ≠ day
- /ʃ/ and /tʃ/: share – chair, sheep – cheap, wash – watch
- /v/ said as /f/; /z/ said as /s/ (prize ≠ price)
- /l/ and /r/: light – right, glass – grass
- /p/ and /f/: pan – fan · dropping or adding /h/: hear – ear, hair – air

## How JAMB asks
- "Choose the word that has the **same** consonant sound as the one underlined."
- "Which word has a **different** consonant sound?"
- "Choose the word that contains /ʒ/." Or clusters: "Which word ends with the cluster /kst/?"

## Try these
1. Same sound as **ch** in **ch**emistry: (A) church (B) machine (C) character (D) chair
2. Same sound as **s** in mea**s**ure: (A) pressure (B) vision (C) sure (D) sun
3. Which word has /ð/? (A) thick (B) breathe (C) Thomas (D) breath
4. Which word has the **-ed** said /t/? (A) wanted (B) played (C) laughed (D) needed
5. Which plural ending is said /ɪz/? (A) cats (B) judges (C) dogs (D) books
6. Which word has a silent letter? (A) blink (B) debt (C) belt (D) brand
7. Same sound as **x** in e**x**am: (A) box (B) exist (C) six (D) xylophone
8. Same sound as **g** in **g**em: (A) get (B) give (C) giant (D) girl
9. Same sound as **ti** in na**ti**on: (A) question (B) ocean (C) vision (D) time
10. Which word has /ŋ/ with no /g/ after it? (A) finger (B) singer (C) hungry (D) longer

## Answers
1. **C** character /k/.
2. **B** vision /ʒ/.
3. **B** breathe /ð/. breath has /θ/.
4. **C** laughed /t/ (after voiceless /f/).
5. **B** judges.
6. **B** debt (silent b).
7. **B** exist /gz/.
8. **C** giant /dʒ/.
9. **B** ocean /ʃ/. question has /tʃ/.
10. **B** singer /ŋ/. finger, hungry and longer have /ŋg/.
"""

FULL['Rhymes'] = r"""
## What a rhyme is
**The rule: words rhyme when they sound the same at the end when you say them.** Spelling does not matter: c**ough** – **off**, s**ew** – g**o**, b**ough** – n**ow** rhyme; c**ough** – r**ough** do not. Words that sound exactly alike (right – write) also count.

## The rules
- **Sound, not spelling.** through – shoe – true rhyme; through – rough – though do not.
- Match the **stressed vowel and everything after it**: laughter /ɑːftə/ rhymes with after, not with daughter /ɔːtə/.
- Both the vowel **and** the final consonants must match: cough /ɒf/ rhymes with off, not with cuff /ʌf/ or cog /ɒg/.
- In longer words only the end from the last stressed syllable counts: re**PORT** – sup**PORT** – **SORT**; com**PLAIN** – **TRAIN**.
- Learn the irregular spellings below; JAMB builds most questions from them.

## Spelling families that do NOT all rhyme
- **-ough**: through /uː/ · though /əʊ/ · tough, rough, enough /ʌf/ · cough, trough /ɒf/ · bough, plough /aʊ/ · thought, bought /ɔː/ · thorough /ə/
- **-ear**: hear, fear, near /ɪə/ · bear, wear, pear /eə/ · heard, learn, earth /ɜː/ · heart /ɑː/
- **-ood**: food, mood /uː/ · good, hood, wood /ʊ/ · blood, flood /ʌ/
- **-ove**: love, dove, glove /ʌv/ · move, prove /uːv/ · drove, stove, cove /əʊv/
- **-ead**: bead, plead, read (now) /iːd/ · head, bread, read (past), dead /ed/
- **-ose**: lose, whose /uːz/ · close (shut), rose, chose /əʊz/ · close (near), dose /əʊs/
- **-ow**: cow, now, how /aʊ/ · low, show, grow /əʊ/
- **-ome**: home, dome /əʊm/ · come, some /ʌm/ · whom /uːm/
- **-ost**: most, post, host /əʊst/ · cost, lost /ɒst/
- **-int**: mint, hint /ɪnt/ · pint /aɪnt/
- **-ear / -eer / -ere / -ier**: fear, deer, here, pier all /ɪə/ · there, where, their, chair, prayer all /eə/

## Words that rhyme though spelt differently
- go, sew, though, toe, row, dough, beau · now, bough, cow, plough
- through, true, shoe, do, you, few, queue, view · off, cough, trough
- stuff, rough, tough, enough · weight, gate, great, straight, eight
- said, bed, head, red · says, fez · does, buzz · was, because, Oz
- one, sun, son, won, done · two, too, to, flu · laugh, half, staff, giraffe
- word, bird, heard, herd, third · warm, form, storm, swarm · four, floor, door, saw, more

## Homophones (same sound, different spelling and meaning)
- right – write – rite · their – there – they're · sea – see · knight – night · hour – our
- flour – flower · pair – pear – pare · sole – soul · steal – steel · peace – piece
- principal – principle · stationary – stationery · cereal – serial · aloud – allowed
- course – coarse · weather – whether · waist – waste · plain – plane · whole – hole
- sight – site – cite · by – buy – bye · bare – bear · berth – birth · threw – through
- dew – due · which – witch · story – storey · council – counsel · born – borne
- check – cheque · hair – hare · mail – male · tail – tale · break – brake · meat – meet

## Homographs (same spelling, different sound)
lead (metal /e/) and lead (guide /iː/) · wind (air /ɪ/) and wind (turn /aɪ/) · tear (cry /ɪə/) and tear (rip /eə/) · bow (bend /aʊ/) and bow (ribbon /əʊ/) · live (verb /ɪ/) and live (adjective /aɪ/) · row (line /əʊ/) and row (quarrel /aʊ/). Read the sentence to decide which sound is meant.

## How JAMB asks
- "Choose the word that **rhymes** with cough."
- "Choose the option that rhymes with the word in capitals: SEW."
- Sometimes a word pair is given and you pick the pair that rhymes or does not.
Method: say the given word, isolate the sound from its stressed vowel to the end, then test each option aloud.

## Try these
1. Rhymes with **cough**: (A) tough (B) off (C) through (D) bough
2. Rhymes with **sew**: (A) few (B) now (C) go (D) saw
3. Rhymes with **bough**: (A) cow (B) low (C) rough (D) bought
4. Rhymes with **heard**: (A) beard (B) bird (C) bared (D) hard
5. Rhymes with **love**: (A) move (B) drove (C) glove (D) groove
6. Rhymes with **blood**: (A) mood (B) wood (C) flood (D) food
7. Rhymes with **lose**: (A) close (B) whose (C) dose (D) rose
8. Which word does NOT rhyme with the others? (A) mint (B) hint (C) pint (D) tint
9. Homophone of **coarse**: (A) curse (B) course (C) cause (D) cross
10. Rhymes with **great**: (A) treat (B) threat (C) straight (D) greet

## Answers
1. **B** off /ɒf/.
2. **C** go /əʊ/.
3. **A** cow /aʊ/.
4. **B** bird /ɜːd/.
5. **C** glove /ʌv/.
6. **C** flood /ʌd/.
7. **B** whose /uːz/.
8. **C** pint /aɪnt/. mint, hint and tint end in /ɪnt/: same spelling, different sound.
9. **B** course.
10. **C** straight /eɪt/.
"""

FULL['Word Stress'] = r"""
## What word stress is
In every English word of two or more syllables, one syllable is said **more strongly** than the others: it is louder, longer and higher in pitch. That is the **primary stress**. The other syllables are weaker, and their vowels often shrink to /ə/. JAMB writes the stressed syllable in CAPITALS (phoTOgraphy) or asks which syllable carries the stress.

Stress can change meaning (REcord, a noun, and reCORD, a verb) and wrong stress makes words hard to understand. The rules below are strong tendencies; learn the exceptions too.

## Rule 1: two-syllable nouns and adjectives usually stress the FIRST syllable
TAble, DOCtor, MOther, WAter, HAPpy, CLEver, PREtty, GARden, PENcil, BUSy.
Exceptions to remember: hoTEL, poLICE, maCHINE, guiTAR, ciGAR, aBROAD, aLONE, misTAKE, deSIGN, adVICE, caNAL, laGOON, balLOON.

## Rule 2: two-syllable verbs usually stress the SECOND syllable
beGIN, reLAX, deCIDE, aLLOW, forGET, preFER, obTAIN, deNY, aTTACK.
Exceptions: ANswer, VISit, OFfer, ENter, LISten, HAPpen, TRAvel, PROmise, FOllow, Open.

## Rule 3: noun – verb pairs shift the stress
Noun or adjective on the FIRST syllable, verb on the SECOND:
- REcord / reCORD · PREsent / preSENT · OBject / obJECT · CONduct / conDUCT
- CONtract / conTRACT · CONvert / conVERT · DEsert / deSERT · EXport / exPORT
- IMport / imPORT · INcrease / inCREASE · DEcrease / deCREASE · PERmit / perMIT
- PROtest / proTEST · PROduce / proDUCE · PROgress / proGRESS · REbel / reBEL
- SUBject / subJECT · SUSpect / susPECT · CONflict / conFLICT · CONtest / conTEST
- INsult / inSULT · REfund / reFUND · CONvict / conVICT · PERfect (adj.) / perFECT (verb)
Words that do NOT shift: reGRET, conTROL, rePORT, reSPECT, surPRISE, reQUEST (second in both); PROmise, VISit, TRAvel, ANswer (first in both).

## Rule 4: suffixes that are stressed themselves
-ee (employEE, refuGEE, trainEE, absenTEE) · -eer (engiNEER, volunTEER, pioNEER, caREER) · -ese (ChiNESE, JapaNESE, journaLESE) · -ette (cigaRETTE, kitchenETTE) · -ique (unIQUE, techNIQUE, antIQUE) · -oon (balLOON, carTOON) · -ade (lemoNADE, blockADE).
Careful: comMITtee and COFfee are exceptions.

## Rule 5: suffixes that stress the syllable JUST BEFORE them
- **-tion / -sion**: eduCAtion, inforMAtion, deCIsion, conCLUsion
- **-ic / -ical**: ecoNOmic, sciENtific, eLECtric, poLItical, hisTORical
  (exceptions: ARabic, POlitics, LUnatic, CAtholic, RHEtoric, and the noun aRITHmetic)
- **-ity**: aBIlity, curiOsity, electRIcity, uniVERsity
- **-ian**: muSIcian, liBRArian, poliTIcian, electRIcian
- **-ial / -ual**: esSENtial, ofFIcial, inDIvidual
- **-ious / -eous**: luxUrious, couRAgeous, mySTErious
- **-logy / -graphy / -metry / -nomy**: biOlogy, geOgraphy, phoTOgraphy, geOmetry, eCOnomy
- **-ient / -iency**: suffIcient, efFIciency

## Rule 6: -ate, -ise/-ize, -ify in long words stress the THIRD syllable from the end
CONcentrate, DEMonstrate, comMUnicate, apPREciate, EDucate, CRIticise, REcognise, iDENtify, CLAssify, SPEcify.

## Rule 7: suffixes that do NOT move the stress
-ment, -ness, -ful, -less, -ly, -er, -or, -ing, -ed, -able, -ise: deVELop → deVELopment, HAPpy → HAPpiness, BEAUty → BEAUtiful, COMfort → COMfortable, TEACH → TEACHer.
Prefixes are normally unstressed: unHAPpy, imPOSsible, disLIKE, reWRITE.

## Rule 8: compounds
- Compound nouns stress the first part: BLACKboard, CLASSroom, AIRport, BOOKshop, TOOTHpaste, GREENhouse.
- Compound adjectives stress the second part: bad-TEMpered, old-FASHioned, well-KNOWN.
- Phrasal verbs stress the particle: give UP, turn OFF, put ON. Nouns made from them stress the first part: BREAKdown, TAKEoff, CHECKout.

## Stress moves inside word families
PHOtograph · phoTOgrapher · photoGRAphic
eCOnomy · ecoNOmic · eCOnomist
DEmocrat · deMOcracy · demoCRAtic
POlitics · poLItical · poliTIcian
NAtion · NAtional · natioNAlity
ADmire · adMIRE (verb) → ADmirable (adjective!) · comPARE → COMparable · preFER → PREferable

## Words often mis-stressed (JAMB favourites)
CALendar, CHAracter, COMfortable, deVELopment, enVIronment, hoTEL, poLICE, comMITtee, caTAstrophe, inTERpret, deTERmine, perCENTage, ARchitect, CAtegory, ADjective, VEgetable, TEMperature, adVANtage, maTUrity, sucCESS, aCHIEVEment, eQUIPment, inTEgrity, ofFICial, MIRacle, MAnagement, CONtrary, CEremony, oRIginal, aBANdon.

## How JAMB asks
- "Choose the word that has the **correct stress** (capital letters show the stressed syllable)."
- "Which word is stressed on the **first / second / third** syllable?"
- "Choose the word with a **different stress pattern** from the others."
Method: say the word naturally, clap on the strongest syllable, then check the rules above for traps (noun or verb? which suffix?).

## Try these
1. Stressed on the second syllable: (A) TAble (B) hoTEL (C) WAter (D) PENcil
2. Correct stress for the verb: (A) REcord (B) reCORD (C) RECORD (D) recORD
3. Stressed on the first syllable: (A) employee (B) engineer (C) comfortable (D) Chinese
4. Correct: (A) PHOtography (B) photoGRAphy (C) phoTOgraphy (D) photograPHY
5. Different stress pattern: (A) begin (B) decide (C) answer (D) relax
6. Correct: (A) ecoNOmic (B) eCOnomic (C) Economic (D) economIC
7. Stressed on the third syllable: (A) education (B) electric (C) development (D) beautiful
8. Correct for the noun: (A) preSENT (B) PREsent
9. Different stress pattern: (A) police (B) machine (C) hotel (D) teacher
10. Correct: (A) CHAracter (B) chaRACter (C) charACter (D) characTER

## Answers
1. **B** hoTEL (exception to Rule 1).
2. **B** reCORD (verb).
3. **C** COMfortable. employEE, engiNEER, ChiNESE stress the suffix.
4. **C** phoTOgraphy (stress before -graphy).
5. **C** ANswer; the others stress the second syllable.
6. **A** ecoNOmic (stress before -ic).
7. **A** eduCAtion: e-du-CA-tion.
8. **B** PREsent (noun).
9. **D** TEAcher (first syllable); the others stress the second.
10. **A** CHAracter.
"""

FULL['Emphatic Stress'] = r"""
## What emphatic stress is
In a normal sentence the main stress falls on the **last important (content) word**: "My sister bought a CAR." When the speaker wants to **highlight, contrast or correct** one particular word, that word gets extra stress instead. This is **emphatic (contrastive) stress**. JAMB prints the stressed word in CAPITALS and asks which question the sentence answers, or what the speaker means.

## The key rule
The stressed word is the **new or corrected information**. So the sentence answers a question about **that word and nothing else**.
- Stress on WHO did it → the question asks **Who …?** (or "Did X do it?" with another person)
- Stress on WHAT was done (the verb) → **Did she sell / borrow / rent it?** (a different action)
- Stress on WHAT thing (the object) → **What did she buy?** (or "Did she buy a bus?")
- Stress on WHOSE (my, your, his) → **Whose …?** (or "Did she buy your car?")
- Stress on WHEN → **When …?** · on WHERE → **Where …?** · on HOW MANY → **How many …?**
- Stress on a describing word (red, new, big) → **Which / what kind …?** (or "Did she buy a blue car?")
- Stress on the helping verb or "not" (DID, IS, NOT) → it **contradicts a doubt or denial**: "She DID buy it" answers "She didn't buy it, did she?"

## One sentence, many meanings
Sentence: "Ada bought a red car yesterday."
- **ADA** bought a red car yesterday. → Who bought a red car yesterday? / Did Uche buy a red car yesterday?
- Ada **BOUGHT** a red car yesterday. → Did Ada borrow (or sell) a red car yesterday?
- Ada bought a **RED** car yesterday. → Did Ada buy a blue car yesterday? / What colour of car did Ada buy?
- Ada bought a red **CAR** yesterday. → Did Ada buy a red bus yesterday? / What did Ada buy yesterday?
- Ada bought a red car **YESTERDAY**. → When did Ada buy a red car? / Did Ada buy a red car today?
- Ada **DID** buy a red car yesterday. → Ada didn't buy a red car yesterday, did she?

## How to answer in four steps
1. Find the word in CAPITALS.
2. Ask: what kind of information is it? (person, action, thing, owner, time, place, number, quality)
3. Pick the option that asks for exactly that information, or that wrongly names a **different** person/thing/time in that same position.
4. Check the rest of the option matches the sentence: everything except the stressed part should stay the same.

## Traps
- An option that asks about a **different** word of the sentence ("When …?" for a sentence that stresses the person).
- An option that changes two things at once: the right yes/no question changes **only** the stressed item.
- Do not choose an option just because it repeats many words of the sentence; check which word it questions.
- Pronouns count: "HE told me" answers "Who told you?"; "He told ME" answers "Did he tell your brother?" or "Whom did he tell?"

## The reverse question type
JAMB may give the question and ask which sentence answers it. "Who stole the money?" → choose the sentence where the **subject** is in capitals: "The CLERK stole the money." "Where did you keep the key?" → "I kept the key in the DRAWER."

## Try these
1. "My SISTER bought the car." This answers: (A) What did your sister buy? (B) Who bought the car? (C) Did your sister sell the car? (D) Whose car is it?
2. "My sister BOUGHT the car." (A) Did your sister steal the car? (B) Who bought the car? (C) What did your sister buy? (D) Did your brother buy the car?
3. "The meeting is on FRIDAY." (A) Where is the meeting? (B) Is the party on Friday? (C) Is the meeting on Thursday? (D) What is on Friday?
4. "I left MY book in the class." (A) Did you leave your bag in the class? (B) Did you leave Ada's book in the class? (C) Where did you leave your book? (D) Who left a book in the class?
5. "We have THREE cars." (A) How many cars do you have? (B) What do you have? (C) Who has three cars? (D) Do you have three buses?
6. "She DID pay the fees." (A) Who paid the fees? (B) She didn't pay the fees, did she? (C) What did she pay? (D) When did she pay?
7. Which sentence answers "Where did the boy hide the ball?" (A) The BOY hid the ball under the bed. (B) The boy HID the ball under the bed. (C) The boy hid the BALL under the bed. (D) The boy hid the ball under the BED.
8. "The principal punished the STUDENTS." (A) Did the principal punish the teachers? (B) Who punished the students? (C) Did the principal praise the students? (D) Why did the principal punish them?

## Answers
1. **B** (subject stressed: who?).
2. **A** (verb stressed: a different action).
3. **C** (time stressed: a different day).
4. **B** (owner stressed: whose book?).
5. **A** (number stressed).
6. **B** (DID contradicts a denial).
7. **D** (place: under the BED).
8. **A** (object stressed: a different group of people).
"""

FULL['Basic Grammar'] = r"""
## The eight parts of speech
- **Noun**: names a person, place, thing or idea (Ada, Lagos, chair, honesty).
- **Pronoun**: stands for a noun (he, them, who, myself, this).
- **Verb**: an action or a state (run, is, seem, have).
- **Adjective**: describes a noun (tall, three, Nigerian).
- **Adverb**: describes a verb, adjective or another adverb (quickly, very, often).
- **Preposition**: links a noun to the rest of the sentence (in, on, at, by, with).
- **Conjunction**: joins words or clauses (and, but, because, although, unless).
- **Interjection**: an exclamation (Oh! Alas! Wow!).
The **function** decides the class: "a **fast** car" (adjective), "he runs **fast**" (adverb), "a three-day **fast**" (noun).

## Tenses and when to use them
- **Simple present**: habits and general truths. "Water **boils** at 100°C." "She **goes** to church on Sundays."
- **Present continuous**: happening now or arranged. "They **are writing** now."
- **Present perfect**: past action linked to now, with no finished time: "I **have** just **eaten**." Use with since, for, already, yet, ever, never, just, recently. Never with yesterday, ago, last week, in 2010.
- **Simple past**: finished time. "I **saw** him yesterday / two days ago / in 2015."
- **Past perfect**: the earlier of two past actions. "The train **had left** before we arrived."
- **Future**: will / shall + base verb; be going to; present continuous for plans.

## Patterns JAMB tests again and again
- **It's (high) time** + past tense: "It's time you **went** home."
- **I wish / If only** + past (present meaning): "I wish I **were** rich." + past perfect (past meaning): "I wish I **had known**."
- **If clauses**: If + present, will ("If it rains, we will stay") · If + past, would ("If I **were** you, I would apologise") · If + past perfect, would have ("If he **had worked** hard, he **would have passed**"). Never "would" in the if-clause.
- **Had better / would rather**: "You had better **go**" (base verb) · "I'd rather you **stayed**" (past).
- **used to + base** (past habit): "He used to **smoke**." **be used to + -ing** (accustomed): "He is used to **waking** early."
- **look forward to, object to, with a view to, be committed to, be accustomed to + -ing**: "I look forward to **hearing** from you."
- **Subjunctive** after insist, demand, suggest, recommend, it is important/essential that: base verb for every subject. "The doctor insisted that he **rest**." "It is vital that she **be** present."
- **Reported speech** shifts back a tense: "I am tired" → She said she **was** tired; will → would; can → could; today → that day; tomorrow → the next day.
- **Active and passive**: "The boy broke the glass." → "The glass **was broken** by the boy." Only verbs with an object can be passive.

## Question tags
- Positive statement → negative tag; negative statement → positive tag: "She is here, **isn't she**?" "He can't swim, **can he**?"
- Use the same helping verb; with no helping verb use do/does/did: "You know him, **don't you**?" "They left early, **didn't they**?"
- **I am** → **aren't I**? · **Let's** → **shall we**? · Imperatives → **will you / won't you**?
- **There is** → **isn't there**? · **used to** → **didn't** …? · **had better** → **hadn't** …?
- Everybody, somebody, nobody, everyone → **they**: "Everyone was there, **weren't they**?"
- Negative words (never, hardly, scarcely, seldom, rarely, nobody, nothing, few, little) make the statement negative → **positive tag**: "He hardly eats, **does he**?" "Nobody called, **did they**?"

## Comparison of adjectives
- One syllable: -er, -est (tall, taller, tallest). Most two-syllable and longer words: more, most (more beautiful, most careful). Two syllables ending in -y: happier, happiest.
- Irregular: good–better–best · bad–worse–worst · far–farther/further–farthest/furthest · little–less–least · many/much–more–most.
- Never double: "more better", "most cleverest" are wrong.
- **Absolute** adjectives are not compared: unique, perfect, complete, supreme, round, dead, final ("very unique" is wrong).
- **superior, inferior, senior, junior, prior, preferable** take **to**, not than: "He is senior **to** me." "Tea is preferable **to** coffee."
- "The more you read, **the better** you understand."
- Comparing two: the taller **of the two**; three or more: the tallest of all.

## Pronouns
- After prepositions use object pronouns: "between you and **me**", "for him and **me**", "Let you and **me** go."
- After than/as, the pronoun follows its hidden verb: "He is taller than **I** (am)." "She likes you more than **me**" (more than she likes me).
- **who** (subject) and **whom** (object): "the man **who** came", "the man **whom** we met", "To **whom** did you give it?"
- "One should do **one's** duty." Reflexive pronouns cannot be subjects: "My friend and **I**" not "my friend and myself".
- Possessives have no apostrophe: its, hers, ours, yours, theirs. **it's** = it is.

## Articles: a and an go by SOUND
- **an** before a vowel sound: an hour, an honest man, an MBA, an heir, an umbrella.
- **a** before a consonant sound: a university, a European, a one-way street, a useful book, a unique idea.
- Uncountable nouns take no a/an and no -s: information, advice, furniture, equipment, luggage, baggage, news, evidence, research, machinery, jewellery, stationery, knowledge, scenery, traffic. Say "a piece of advice", "an item of furniture".

## Prepositions and verb patterns (idiomatic usage)
- **No preposition**: discuss the matter (not discuss about), comprise five parts (not comprise of), emphasise a point, request help, enter a room, resemble his father, attack the enemy, approach the gate.
- **With a fixed preposition**: consist **of**, dispose **of**, abide **by**, cope **with**, congratulate **on**, insist **on**, prefer A **to** B, different **from**, married **to**, accused **of**, charged **with**, interested **in**, good **at**, angry **with** a person but **at** a thing, absent **from**, independent **of**, according **to**, in charge **of**, on the radio, in the car, on the bus.

## Common errors (and the correct forms)
- "He is my **senior brother**" → **elder / older brother**. "**Off** the light" → **switch / turn off** the light.
- "I am **coming**" (meaning going and returning) → **I'll be back** / **I'm going**.
- "**Furnitures**, **informations**, **advices**" → furniture, information, advice.
- "She **borrowed** me a pen" → She **lent** me a pen. ("borrow from", "lend to")
- "**Each** of the boys **have**" → **has**. "**One** of my friends **are**" → **is**.
- "He **is** having a car" → He **has** a car (have = own takes no -ing).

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
1. **B** did (It's time + past).
2. **C** were (If I were you).
3. **B** waking (be used to + -ing).
4. **B** shall we (Let's → shall we).
5. **B** does he (hardly makes the statement negative).
6. **B** an (honest begins with a vowel sound).
7. **D** requested more funds (request takes no preposition).
8. **B** to.
9. **C** stay (subjunctive).
10. **B** me (after a preposition).
11. **B** advice (uncountable).
12. **B** seeing (look forward to + -ing).
"""

FULL['Concord'] = r"""
## What concord is
**Concord** (agreement) means the parts of a sentence must match: a **singular subject takes a singular verb**, a **plural subject takes a plural verb**, and a **pronoun must match the noun it stands for** in number and gender. In the present tense a singular third-person subject adds -s to the verb: "The boy **runs**", "The boys **run**".

## Rule 1: find the real subject
Words between the subject and the verb do not change the verb.
- "The box of pencils **is** on the table." (box)
- "One of the boys **has** a car." (one)
- "The quality of the mangoes **was** poor." (quality)
- "The cost of the books **has** gone up." (cost)

## Rule 2: subjects joined by AND are plural
- "Ada and Uche **are** here." "The teacher and the students **were** present."
- But one person or one idea is singular: "The secretary and treasurer **is** absent" (one person holds both posts) and "The secretary and the treasurer **are** absent" (two people). "Bread and butter **is** my breakfast." "Rice and beans **is** my favourite meal."
- **Each / every** before the joined subjects makes it singular: "Every boy and girl **has** a book." "Each teacher and student **was** searched."

## Rule 3: as well as, together with, along with, including, in addition to, accompanied by, like
The verb agrees with the **first** subject; the added part is not counted.
- "The principal, as well as the teachers, **is** here."
- "The teachers, together with the principal, **are** here."
- "The minister, accompanied by his aides, **has** arrived."

## Rule 4: either … or, neither … nor, or, not only … but also
The verb agrees with the subject **nearer to it** (proximity).
- "Neither the teacher nor the students **were** there."
- "Neither the students nor the teacher **was** there."
- "Either you or he **is** to blame." "Not only the boys but also their father **was** arrested."
- **Either** and **neither** alone are singular: "Neither of the answers **is** correct."

## Rule 5: indefinite pronouns
- **Always singular**: everyone, everybody, everything, someone, somebody, anyone, anybody, no one, nobody, nothing, each, either, neither, one, another. "Everybody **has** his or her book." "Each of the girls **was** given a prize."
- **Always plural**: both, few, many, several, others. "Many **were** called but few **were** chosen."
- **Depends on the noun after "of"**: some, all, any, most, more, half, a lot, plenty, none, the rest. "Some of the water **is** dirty." "Some of the books **are** torn." "All the money **was** stolen." "All the students **were** present."
- **None**: traditional formal usage takes a singular verb ("None of them **is** ready"); the plural is also widely accepted. Choose the singular when the option is there.

## Rule 6: collective nouns
- Singular when the group acts as **one unit**: "The committee **has** reached its decision." "The class **is** large."
- Plural when the members act **separately**: "The committee **are** divided in their opinions." "The jury **were** arguing among themselves."
- **Always plural** in form and meaning: police, cattle, people, clergy, vermin, poultry. "The police **are** investigating." "The cattle **are** grazing."
- **Always singular** though they end in -s: news, mathematics, physics, economics (the subject), politics (the subject), measles, mumps, billiards. "The news **is** good." "Mathematics **is** my best subject."
- **Plural nouns with no singular**: scissors, trousers, spectacles, pliers, tongs, goods, thanks, premises, outskirts, proceeds, riches, surroundings, earnings, alms. "My trousers **are** torn." But "A pair of trousers **is** on the bed" (pair).
- **Uncountable** nouns are singular: information, advice, furniture, equipment, luggage. "The furniture **was** expensive."

## Rule 7: a number of / the number of
- "**A number of** students **were** absent." (many students: plural)
- "**The number of** students **is** increasing." (the figure: singular)
- Likewise "a variety of / the variety of", "a majority of" (plural when it means most of the people).

## Rule 8: amounts as one unit are singular
Sums of money, periods of time, distances and weights seen as one amount: "Ten years **is** a long time." "Five thousand naira **is** too much for this." "Two kilometres **is** not far."

## Rule 9: titles and names
A title or name is singular even if it looks plural: "*Things Fall Apart* **is** a novel." "The United States **is** a big country." "The Netherlands **is** in Europe."

## Rule 10: there is / there are and inverted sentences
The verb agrees with the subject that **follows** it.
- "There **are** many reasons." "There **is** a book on the table."
- With a list, the first item decides: "There **is** a pen and two books on the desk."
- "Here **come** the boys." "On the table **were** two books."

## Rule 11: relative clauses (who, which, that)
The verb agrees with the noun the relative pronoun refers to.
- "He is one of the students who **have** passed." (who = students)
- "He is the only one of the students who **has** passed." (who = the only one)
- "It is I who **am** to blame." "It is you who **are** wrong."

## Rule 12: other fixed patterns
- **Many a** + singular noun + singular verb: "Many a student **has** failed this paper."
- **More than one** + singular: "More than one candidate **was** disqualified."
- **The + adjective** for a group is plural: "The rich **are** not always happy." "The young **need** guidance."
- A gerund or infinitive subject is singular: "Swimming in rivers **is** dangerous." "To err **is** human."
- A clause as subject is usually singular: "What we need **is** more books."
- Fractions and percentages follow the noun: "Half of the cake **was** eaten." "Half of the students **were** late." "Forty per cent of the land **is** fertile."

## Rule 13: pronoun – antecedent concord
- The pronoun matches its noun in number and gender: "Each of the girls brought **her** book." "Every student must bring **his or her** card."
- A collective noun acting as one unit takes **it/its**: "The jury gave **its** verdict."
- "**One** must do **one's** best" (not "his best" in formal style).
- Don't switch persons: "If **you** work hard, **you** will pass" (not "one will pass").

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
1. **B** is (the box).
2. **C** were (nearer subject: teachers).
3. **B** has (together with doesn't add).
4. **C** is (singular subject name).
5. **D** were (a number of = many).
6. **B** is (the number of = the figure).
7. **B** has (every … and … is singular).
8. **B** have (who = the boys).
9. **C** are (police is plural).
10. **B** is (one amount).
11. **B** has (many a + singular).
12. **B** its (the jury as one body).
13. **C** was (water is uncountable).
14. **B** is (the first item, a pen, is singular).
15. **C** are (trousers is plural).
"""

# ---------------------------------------------------------------------------
EASY = {}

EASY['Vowels'] = r"""
## In one minute
- A **vowel sound** is a sound you make with your mouth open and nothing blocking the air: "ah", "ee", "oo".
- English has only 5 vowel **letters** (a e i o u) but **20 vowel sounds**.
- JAMB tests the **sound**, not the spelling. So always **say the word out loud** (or in your head).
- The symbols in slashes, like /ɔː/, are just names for sounds. Two dots ( ː ) mean "hold it longer".

### 🧠 Remember it
- **"Eyes lie, ears don't."** Spelling tricks you. Listen instead.
- **"A dozen pure and eight that glide."** 12 pure vowels + 8 gliding vowels (diphthongs) = 20.
- **Two dots = take your time.** /iː/ in "sheep" is long; /ɪ/ in "ship" is short.

## How to answer a JAMB vowel question (3 steps)
1. Say the given word and **hear** the underlined sound.
2. Say each option out loud in your head.
3. Pick the one with the **same** sound (or the different one, if they ask for that). Ignore the spelling.


=== Step: Short vowels ===

## Short vowels (quick sounds)
Every word in each sentence has the **same vowel sound**. Say the sentence out loud; you will hear it.
- **/ɪ/ short "i"**: "**Big Jim is busy in the village with women.**" (busy says "bizzy", women says "wimmin")
- **/e/ short "e"**: "**Ten friends said any bread is ready.**" (said, any, friend, bread all say "e")
- **/æ/ short "a"**: "**A fat cat sat on a black mat.**"
- **/ʌ/ short "u"**: "**My mother's son loves honey and money.**" (the letter o often makes this sound: son, love, come, some, Monday, blood, flood)
- **/ɒ/ short "o"**: "**What a hot pot of coffee! Want a lot?**"
- **/ʊ/ short "oo"**: "**A good cook took a look at the book and stood on one foot.**"
- **/ə/ the lazy "uh"**: the weak sound in **a**bout, teach**er**, doct**or**, sof**a**. It is the commonest sound in English and is never stressed.

=== Step: Long vowels ===

## Long vowels (two dots = hold it longer)
Say each sentence slowly and stretch the vowel.
- **/iː/ long "ee"**: "**Pete sees people eat beans with a key.**"
- **/ɑː/ long "ah"**: "**Father's heart is calm in the dark car park.**" (the l in calm and half is silent)
- **/ɔː/ long "aw"**: "**Four tall daughters bought chalk and walked to the door.**"
- **/uː/ long "oo"**: "**Two blue shoes threw food through the school.**"
- **/ɜː/ "er"**: "**The early bird heard the first word at work.**"


=== Step: Gliding vowels ===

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


=== Step: Spelling traps and mix-ups ===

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

EASY['Consonants'] = r"""
## In one minute
- A **consonant sound** is made by **blocking** the air a little: with your lips (p, b, m), teeth (f, v), or tongue (t, d, s).
- English has **24 consonant sounds**.
- Like vowels, JAMB tests the **sound**, not the letter. The same letters can make different sounds (**ch**urch, **ch**emistry, ma**ch**ine).

### 🧠 Remember it
- **Hand-on-throat test**: say "zzzz" then "ssss". You feel a buzz for **z** (voiced) and nothing for **s** (voiceless). Pairs that differ only by this buzz: p/b, t/d, k/g, f/v, s/z, "th" in thin/this, sh/zh, ch/j.


=== Step: th and the buzz test ===

## th has 2 sounds
- Whisper "th" (no buzz): **th**in, **th**ink, **th**ree, bo**th**, me**th**od.
- Buzzing "th": **th**is, **th**at, **th**e, **th**ey, mo**th**er, brea**th**e.
- 🧠 **"The little pointing words buzz"**: the, this, that, these, those, they, them, there, then all have the buzzing th.
- 🧠 **"Breath is a noun and whispers; breathe is a verb and buzzes."**


=== Step: ch, c and g ===

## ch has 3 sounds
- "ch" as in **ch**urch, **ch**air, wat**ch** (normal English words).
- "k" in science-type words from Greek: **ch**emistry, **ch**oir, **ch**aracter, **ch**aos, s**ch**ool, stoma**ch**, a**ch**e, e**ch**o.
- "sh" in French words: **ch**ef, ma**ch**ine, **ch**ampagne, **ch**alet, mousta**ch**e.
- 🧠 **"The chemistry choir had chaos and a stomach ache"** (all k).
- 🧠 **"The chef in the chalet drank champagne"** (all sh).

## c and g go soft before e, i, y
- **c**: "k" in **c**at, **c**ot, **c**ut · "s" in **c**ell, **c**ity, **c**ycle.
- **g**: "g" in **g**ame, **g**o · "j" in **g**em, **g**iant, **g**ym.
- 🧠 **"E, I, Y make C and G go soft."** Exceptions to learn: **g**et, **g**ive, **g**irl, ti**g**er.


=== Step: s, x, ph and gh ===

## s can sound like 4 things
- "s" in bu**s** · "z" in i**s**, ha**s**, ro**s**e, bu**s**y, mu**s**ic · "sh" in **s**ure, **s**ugar · "zh" in mea**s**ure, plea**s**ure, vi**s**ion, u**s**ual.
- 🧠 **"Treasure, measure, pleasure: the zh treasure box."** Words ending -sure after a vowel and -sion after a vowel have the "zh" sound: vision, decision, occasion.
- "-tion" and "-cian" say "shun": na**tion**, musi**cian**, spe**cial**, o**cean**.

## x, ph, gh
- x: "ks" in bo**x** · "gz" in e**x**am, e**x**act, e**x**ist · "z" in **x**ylophone.
- ph: "f" in **ph**one (but "v" in Ste**ph**en).
- gh: "f" in lau**gh**, rou**gh**, enou**gh**, cou**gh** · silent in ni**gh**t, dau**gh**ter, thou**gh** · "g" in **gh**ost.


=== Step: The -ed and -s endings ===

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


=== Step: Silent letters and clusters ===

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

EASY['Rhymes'] = r"""
## In one minute
- Two words **rhyme** when they **end with the same sound**: c**at** – h**at**, c**ough** – **off**.
- Look at the sound from the **strong vowel to the end**. The first sound can be different.
- JAMB also counts **homophones**: words that sound **exactly the same** but are spelt differently (right – write).
- Spelling is no help here. **Say both words** and listen to the endings.

### 🧠 Remember it
- **"Eyes lie, ears don't."**
- **"Same tail, different head."** Rhyming words share the tail (ending sound); only the head (first sound) changes: **c**ow – **n**ow – **b**ough.

## How to answer
1. Say the given word and cut off its **tail** (the sound from the strong vowel to the end).
2. Say each option and cut off its tail.
3. Pick the matching tail.


=== Step: The -ough family ===

## The famous "-ough" family
Same letters, six different sounds. Learn each with an easy partner:
- thr**ough** rhymes with **too**
- th**ough** rhymes with **go**
- t**ough** and r**ough** rhyme with **stuff**
- c**ough** rhymes with **off**
- b**ough** and pl**ough** rhyme with **cow**
- th**ought** and b**ought** rhyme with **taught**
🧠 Silly sentence to remember them: "**Though** the **tough** man had a **cough**, he walked **through** the farm, under the **bough**, and **thought**."


=== Step: Other tricky families ===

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


=== Step: Homophones ===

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


=== Step: Homographs ===

## Homographs (spelt the same, sound different)
lead (metal) / lead (to guide) · wind (air) / wind (to turn) · tear (from crying) / tear (to rip) · bow (to bend) / bow (a ribbon) · live (I live here) / live (a live show). Read the sentence to know which sound is meant.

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

EASY['Word Stress'] = r"""
## In one minute
- In a word with 2 or more parts (syllables), **one part is said louder and longer**. That part is **stressed**.
- JAMB shows the stressed part in CAPITALS: phoTOgraphy, TAble.
- Wrong stress can change the word: a **RE**cord (a thing) and to re**CORD** (an action).

### 🧠 How to find the stress
- **Call a friend test**: say the word as if calling someone across the road. The part you **shout** is the stressed one: "TA-ble!", "ho-TEL!"
- **Hum it**: "da-DA" (hoTEL) or "DA-da" (TAble).


=== Step: Rules 1 and 2: things in front, actions at the back ===

## Rule 1: two-part THINGS and DESCRIBING words: stress the FRONT
TAble, DOCtor, MOther, WAter, HAPpy, CLEver, PENcil, GARden.

## Rule 2: two-part ACTION words: stress the BACK
beGIN, reLAX, deCIDE, forGET, preFER, alLOW.

### 🧠 Remember rules 1 and 2
**"Nouns in front, verbs at the back."** N comes before V in the alphabet, so **N**ouns are stressed first and **V**erbs last.

Words that break the rule (learn them): hoTEL, poLICE, maCHINE, guiTAR, aBROAD, adVICE, deSIGN (stressed at the back) and ANswer, VISit, OFfer, ENter, LISten, HAPpen, TRAvel, PROmise (stressed at the front).

### 🧠 Remember the rule-breakers
**Things stressed at the BACK (da-DA): one silly story.**

📖 **"The poLICE at the hoTEL found a maCHINE and a guiTAR from aBROAD. Their adVICE? deSIGN a better hiding place."**

Why they break the rule: hotel, police, machine, guitar and advice came to English from French, and French puts the punch at the END. Say them like a proud French waiter: "hoTEL! poLICE!" And words starting with a weak **a-** or **de-** (aBROAD, deSIGN) push the stress to the back, like aLONE and deCIDE.

**Actions stressed at the FRONT (DA-da): one polite host.**

📖 **"When you ENter, LISten. ANswer the door, OFfer tea, and PROmise to VISit when you TRAvel, whatever HAPpens."**

Why they break the rule: the back half is a **lazy ending** you can hardly hear, "uh": -er (ANswer, OFfer, ENter), -en (LISten, HAPpen), -el (TRAvel), -it (VISit), -ise said "-miss" (PROmise). A lazy ending can't carry the stress, so it jumps to the front. The same test works for OPen, FOLlow, BORrow, WONder, GAther.
Careful: if the ending is loud, not lazy, the rule is back: preFER ("FUR"), surPRISE ("PRIZE").


=== Step: Rule 3: one word, two jobs ===

## Rule 3: same word, two jobs: the stress moves
- a **RE**cord / to re**CORD** · a **PRE**sent / to pre**SENT** · an **OB**ject / to ob**JECT**
- an **IN**crease / to in**CREASE** · an **EX**port / to ex**PORT** · a **PRO**test / to pro**TEST**
- a **SUS**pect / to sus**PECT** · a **RE**bel / to re**BEL** · **CON**duct / con**DUCT** · **PER**mit / per**MIT**
🧠 **"I will preSENT you with a PREsent."** The action (preSENT) is stressed at the back; the thing (PREsent) at the front.
These do NOT move: reGRET, conTROL, rePORT, reSPECT, surPRISE (always back) · PROmise, VISit, TRAvel, ANswer (always front).


=== Step: Rules 4 and 5: endings that pull the stress ===

## Rule 4: "show-off" endings take the stress themselves
-ee, -eer, -ese, -ique, -oon, -ade, -ette
🧠 **"The ChiNESE engiNEER gave his employEE lemoNADE, a balLOON and a uNIQUE cigaRETTE."**
(Careful: comMITtee and COFfee are exceptions.)
**Endings beat Rule 1.** A two-syllable noun with a show-off ending is stressed on the ending: caREER, balLOON, carTOON, cigaRETTE. Always check the ending first; use "nouns in front, verbs at the back" only when there is no special ending.

## Rule 5: "pointing" endings stress the part JUST BEFORE them
-tion, -sion, -ic, -ical, -ity, -ian, -ial, -ious, -logy, -graphy
- eduCAtion, deCIsion · ecoNOmic, poLItical · aBIlity, uniVERsity · muSIcian · esSENtial · luxURious · biOlogy, phoTOgraphy
🧠 **"-tion, -ic and -ity point back one step."** The part right before them gets the stress.
(Exceptions: ARabic, POlitics, LUnatic, CAtholic.)


=== Step: Rules 6 and 7: count back, quiet endings ===

## Rule 6: long words ending in -ate, -ise, -ify: count 3 back
CONcentrate, comMUnicate, EDucate, CRIticise, REcognise, iDENtify.
🧠 **"-ate: count 3, 2, 1, and stress."** Start from the end and count back 3 parts.

## Rule 7: "quiet guest" endings don't move anything
-ment, -ness, -ful, -less, -ly, -er, -ing, -able
deVELop → deVELopment · HAPpy → HAPpiness · BEAUty → BEAUtiful · COMfort → COMfortable
🧠 **"Quiet guests don't move the furniture."**


=== Step: Rule 8: joined words and word families ===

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

EASY['Emphatic Stress'] = r"""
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


=== Step: Find the loud word, then swap it ===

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


=== Step: Traps and the reverse question ===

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

EASY['Basic Grammar'] = r"""
## In one minute
- Grammar is the set of rules for putting words together correctly.
- JAMB keeps testing the same patterns. Learn the short sayings below and you will get most of them right.


=== Step: Parts of speech ===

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


=== Step: Tenses ===

## Tenses made simple
- **Simple present**: habits and facts. "She **goes** to church every Sunday." "Water **boils** at 100°C."
- **Present perfect** (have/has + done): something done, time not said, still matters now. "I **have eaten**."
- **Simple past**: a finished time is named. "I **ate** yesterday."
- **Past perfect** (had + done): the **earlier** of two past actions. "The bus **had left** before we arrived."
🧠 **"Yesterday has no have."** Never use have/has with yesterday, ago, last week, in 2010. ("I have seen him yesterday" is wrong; "I saw him yesterday" is right.)
🧠 **"Had = the first of two."**


=== Step: It's time, if I were, and if-sentences ===

## Patterns JAMB loves (part 1)
- **It's time + past**: "It's time you **went** home." 🧠 **"Time is up, so use the past."**
- **If I were**: "If I **were** you, …", "I wish I **were** rich." 🧠 **"In wishes and ifs, I WERE."**
- **The 3 if-sentences** 🧠 **"Real, Dream, Regret"**
  - Real (could happen): If it **rains**, we **will** stay.
  - Dream (unlikely): If I **won**, I **would** buy a car.
  - Regret (too late): If he **had worked**, he **would have passed**.
  - 🧠 **"No 'would' after 'if'."**

=== Step: used to, look forward to and bossy verbs ===

## Patterns JAMB loves (part 2)
- **used to / be used to**: "He **used to smoke**" (a past habit) · "He **is used to waking** early" (he's accustomed). 🧠 **"Be used to + -ing."**
- **look forward to, object to, with a view to + -ing**: "I look forward to **hearing** from you." 🧠 **"Here 'to' is a preposition, so add -ing."**
- **insist / demand / suggest / it is important that + plain verb**: "The doctor insisted that he **rest**." "It is vital that she **be** there." 🧠 **"Bossy verbs take the bare verb."**
- **Reported speech goes one step back**: "I am tired" → she said she **was** tired · will → would · can → could · today → that day.


=== Step: Question tags ===

## Question tags 🧠 "Ping-pong"
- Positive sentence → negative tag; negative sentence → positive tag. "She is here, **isn't she**?" "He can't swim, **can he**?"
- No helping verb? Use do/does/did: "You know him, **don't you**?"
- Special ones: **I am → aren't I?** · **Let's → shall we?** · orders → **will you?** · **There is → isn't there?** · everybody/nobody → **they**.
- 🧠 **"Hidden 'nots'"**: never, hardly, scarcely, seldom, nobody, nothing, few, little already make the sentence negative, so the tag is **positive**: "He hardly eats, **does he**?"


=== Step: Comparing ===

## Comparing
- Short words: -er, -est (tall, taller, tallest). Long words: more, most (more careful).
- 🧠 **"Never both."** "more better" and "most tallest" are wrong.
- good → better → best · bad → worse → worst · little → less → least · many/much → more → most.
- 🧠 **"Perfect can't get more perfect."** Don't compare unique, perfect, complete, round, dead.
- 🧠 **"-IOR words take TO"**: senior, junior, superior, inferior, prior (and preferable) are followed by **to**, not than. "He is senior **to** me."


=== Step: Pronouns, and a or an ===

## Pronouns
- 🧠 **"Cover-up test"**: in "between you and ___" or "for Ada and ___", cover the other person: "for **me**" sounds right, so it's "for Ada and **me**". After a preposition always use me, him, her, us, them.
- "He is taller than **I** (am)." 🧠 **"Finish the sentence in your head."**
- **who** does the action, **whom** receives it. 🧠 **"He = who, him = whom"** (both end with m: hi**m** / who**m**).
- **its** = belonging to it · **it's** = it is. 🧠 **"If you can say 'it is', use it's."**

## a or an? 🧠 "Listen to the first SOUND, not the first letter."
- **an** hour, **an** honest man, **an** MBA (all start with a vowel sound)
- **a** university, **a** European, **a** one-way road (they start with a "y" or "w" sound)


=== Step: Nouns with no -s, verbs with no preposition ===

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

EASY['Concord'] = r"""
## In one minute
- **Concord** means **agreement**: the parts of a sentence must match.
- One person or thing → a **singular** verb. More than one → a **plural** verb.
- In the present tense, a singular verb usually ends in **-s**: "The boy run**s**." "The boy**s** run."

### 🧠 The S see-saw
**"Only one S."** If the noun has the -s (boy**s**), the verb doesn't (run). If the noun has no -s (boy), the verb takes it (run**s**). The S sits on one side of the see-saw, never both.


=== Step: Rule 1: find the real subject ===

## Rule 1: find the real subject 🧠 "Cut the 'of'"
Put the "of …" part in brackets and read the sentence without it.
- "The box (of pencils) **is** on the table." (the box is)
- "One (of the boys) **has** a car." (one has)
- "The quality (of the mangoes) **was** poor."


=== Step: Rules 2 and 3: AND, and tag-alongs ===

## Rule 2: AND makes it plural 🧠 "One plus one is two"
- "Ada **and** Uche **are** here."
- But if both names are **one person or one dish**, it's singular: "The secretary and treasurer **is** absent" (one person doing both jobs). "Rice and beans **is** my favourite food."
- **Each** or **every** in front keeps it singular: "**Every** boy and girl **has** a book." 🧠 **"Every and each count one by one."**

## Rule 3: tag-alongs don't count 🧠 "Tag-alongs don't count"
as well as, together with, along with, including, accompanied by, in addition to
- "The principal, as well as the teachers, **is** here." (the principal is)
- "The minister, together with his aides, **has** arrived."
Think of the tag-along part as being inside brackets.


=== Step: Rules 4 and 5: nearest neighbour and everyone ===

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


=== Step: Rules 6 and 7: group words and a number ===

## Rule 6: group words (collective nouns) 🧠 "Together = is, arguing = are"
- The group acts as **one**: "The committee **has** made its decision."
- The members act **separately**: "The committee **are** divided in their opinions."
- 🧠 **"The Police Chased the People's Cattle"**: police, people and cattle are **always plural**. "The police **are** here."
- 🧠 **"-ics subjects and the news are single."** Mathematics, physics, economics, news and measles take **is**: "Mathematics **is** my best subject."
- 🧠 **"Two legs, two blades, two lenses = plural."** trousers, scissors, spectacles, pliers: "My trousers **are** torn." But "A **pair** of trousers **is** on the bed" (one pair).

## Rule 7: A number / The number 🧠 "A = Are, The = Is"
- "**A** number of students **are** absent." (= many students)
- "**The** number of students **is** rising." (= the figure)


=== Step: Rules 8 to 10: amounts, titles and there is ===

## Rule 8: amounts are one parcel 🧠 "Money, time and distance come in one parcel"
- "Ten years **is** a long time." "Five thousand naira **is** too much." "Two kilometres **is** not far."

## Rule 9: titles and countries are one thing
"*Things Fall Apart* **is** a great novel." "The United States **is** big."

## Rule 10: "There is / there are": look AFTER the verb
- "There **are** many reasons." "There **is** a pen and two books." (the first thing, a pen, decides)
- "Here **come** the boys."


=== Step: Rules 11 to 13: who, many a and pronouns ===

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


# each note = the full notes, then the memory tricks after the TRICKS line
from utils.topic_notes import TRICKS  # noqa: E402

# strong and weak syllables (Word Stress), then real past questions worked
# step by step just before each note's own practice questions
from utils import english_pq as _pq  # noqa: E402
FULL['Word Stress'] = FULL['Word Stress'].replace('\n## Rule 1:', _pq.STRESS_EXTRA.rstrip() + '\n\n## Rule 1:', 1)
EASY['Word Stress'] = EASY['Word Stress'].replace('\n\n=== Step:', '\n' + _pq.STRESS_EXTRA_EASY.rstrip() + '\n\n=== Step:', 1)
FULL.update(_pq.NEW_FULL)
EASY.update(_pq.NEW_EASY)
from utils import english_explain as _ex  # noqa: E402
_f = FULL['Emphatic Stress']                 # the short version: Rule 1 (no CAPITAL word), Rule 2, Rule 3
FULL['Emphatic Stress'] = _ex.EMPHATIC_FULL.strip() + '\n\n' + _f[_f.index('## Try these'):]
EASY['Emphatic Stress'] = _ex.EMPHATIC_EASY
FULL['Word Stress'] = FULL['Word Stress'].replace('\n## Strong and weak syllables', '\n' + _ex.WORD_STRESS_QUICK.strip() + '\n\n## Strong and weak syllables', 1)
for _t, _md in _ex.EXTRA.items():        # every rule explained: before the practice (or the traps) section
    _at = next(h for h in ('\n## Try these', '\n## Traps') if h in FULL[_t])
    FULL[_t] = FULL[_t].replace(_at, '\n' + _md.strip() + '\n' + _at, 1)
for _t, _md in _pq.PQ.items():
    if '\n## Try these' in FULL[_t]:
        FULL[_t] = FULL[_t].replace('\n## Try these', '\n' + _md.strip() + '\n\n## Try these', 1)
    else:
        FULL[_t] = FULL[_t].rstrip() + '\n\n' + _md.strip() + '\n'
SHORTCUTS = _pq.SHORTCUTS

NOTES = {t: FULL[t].strip() + '\n\n' + TRICKS + '\n\n' + EASY[t].strip() for t in FULL}


# ---- Learn in steps: matching past questions to the built-in steps ----------
# Used only while a note still has exactly these steps (a teacher may change
# them) and only for questions neither a teacher nor Claude has matched. Each
# entry: (step number, pattern) tried in order on the question and its options
# (lower case, [u]underline[/u] marks kept). No match: the final mixed step.
def _keys(title):
    from utils.topic_steps import parse
    return [s['key'] for s in (parse(NOTES[title]) or {}).get('steps', [])]


STEP_KEYS = {t: _keys(t) for t in NOTES}

_U = r"(?:\[u\]|<u>)\s*"
_E = r"\s*(?:\[/u\]|</u>)"


def _r(x):
    return re.compile(x, re.I)


def _count(rx, n=2):
    """At least n of the OPTIONS match (the question's own words don't count)."""
    rx = re.compile(rx, re.I)
    return lambda text: sum(1 for o in text.split('||', 1)[-1].split('|') if rx.search(o)) >= n


def _short_words(text):
    """Every option is one plain word of at most two vowel groups (Rules 1-2)."""
    opts = [o.strip() for o in text.split('||', 1)[-1].split('|') if o.strip()]
    if len(opts) < 3:
        return False
    for o in opts:
        w = re.sub(r"\[/?[ub]\]|<[^>]+>", '', o)
        if not re.fullmatch(r"[a-z-]+", w) or len(re.findall(r"[aeiouy]+", w.rstrip('e'))) > 2:
            return False
    return True


_PAIRS = (r"\b(record|present|object|increase|decrease|export|import|protest|suspect|rebel|conduct|permit|"
          r"contract|produce|progress|project|refuse|desert|insult|convict|conflict|contest|subject|transport|"
          r"survey|upset|extract|digest|discount|address|escort|torment|combat|compound|convert|exploit)\b")
_COLLECTIVE = (r"\b(committee|team|jury|family|government|audience|crew|board|congregation|club|police|cattle|"
               r"people|clergy|vermin|mathematics|physics|economics|politics|statistics|news|measles|trousers|"
               r"scissors|spectacles|pliers|shorts|a number of|the number of)\b")

STEP_RULES = {
    'Word Stress': [
        (2, _r(_PAIRS + r"|\bas a (noun|verb)\b")),
        (3, _count(r"[a-z]{3,}(tion|sion|ic|ical|ity|ian|ial|ious|logy|graphy|ee|eer|ese|ique|oon|ade|ette)\b")),
        (4, _count(r"[a-z]{3,}(ate|ise|ize|ify|ment|ness|ful|less|able)\b")),
        (1, _short_words),
    ],
    'Concord': [
        (6, _r(r"\bone of the \w+ (who|which|that)\b|\bmany an?\b|\bmore than one\b|"
               r"\bthe (rich|poor|young|old|wounded|sick)\b|\bthe only one\b")),
        (3, _r(r"\b(neither|either)\b")),
        (2, _r(r"as well as|together with|along with|accompanied by|in addition to|\bincluding\b|"
               r"\b(every|each) \w+ and \w+|^\s*(the )?\w+ and (the )?\w+\s*(_|\.\.)")),
        (4, _r(_COLLECTIVE)),
        (5, _r(r"\b(\d[\d,]*|two|three|four|five|six|seven|eight|nine|ten|twenty|fifty|hundred|thousand|million)"
               r"\s+(\w+\s+)?(years?|naira|kobo|kilometres?|miles?|metres?|hours?|dollars?|minutes?|kilograms?|"
               r"days?|weeks?|months?)\b|\bthere\s+(is|are|was|were|_|\.\.)|\bhere (comes?)\b")),
        (3, _r(r"\b(every(one|body|thing)|some(one|body|thing)|any(one|body|thing)|no ?one|nobody|nothing|"
               r"each|none|some of|all of|most of)\b")),
        (1, _r(r"\bof\b")),
    ],
    'Basic Grammar': [
        (1, _r(r"\b(noun|verb|adjective|adverb|preposition|conjunction|interjection|pronoun|part of speech)\b")),
        (5, _r(r",\s*(_{2,}|\.{3,}|…)\s*\?|question tag")),
        (4, _r(r"\bused to\b|look(ing)? forward to|\bobject(ed)? to\b|with a view to|"
               r"\b(insist|insisted|demand|demanded|suggest|suggested|recommend|important|vital|essential|"
               r"necessary) that\b|\b(said|told|asked) (that|me|him|her|us|them)\b")),
        (3, _r(r"\b(high )?time (you|we|he|she|they|i)\b|\bif (i|he|she|it) (were|was)\b|\bwish\b|"
               r"\bif\b.*\b(would|will|had)\b")),
        (2, _r(r"\b(yesterday|ago|last (week|year|night|month)|by the time|already|since|so far|tomorrow)\b")),
        (8, _r(r"\b(information|advices?|furnitures?|equipments?|luggages?|evidence|researches|knowledge|"
               r"jewel?lery)\b|\b(discuss|enter|request|emphasi[sz]e|comprise|borrow|lend|lent)\w*")),
        (6, _r(r"\bthan\b|\b(senior|junior|superior|inferior|prior|preferable)\b|"
               r"\b(better|best|worse|worst|more|most)\b")),
        (7, _r(r"\bbetween you and\b|\b(whom|who)\b|\b(it's|its)\b|\|\s*an\s*(\||$)")),
    ],
    'Emphatic Stress': [
        (2, _r(r"answers? the question|appropriate (response|answer) to|best answers")),
        (1, _r(r".")),
    ],
    'Vowels': [
        (3, _r(r"/\s*(eɪ|aɪ|ɔɪ|əʊ|aʊ|ɪə|eə|ʊə)\s*/|diphthong|triphthong")),
        (2, _r(r"/\s*(iː|ɑː|ɔː|uː|ɜː|i:|a:|o:|u:|3:)\s*/")),
        (1, _r(r"/\s*(ɪ|e|æ|ʌ|ɒ|ʊ|ə)\s*/")),
    ],
    'Consonants': [
        (5, _r(r"silent|not pronounced|cluster")),
        (4, _r(_U + r"(ed|d|s|es)" + _E + r"(?![a-z])")),
        (1, _r(_U + r"th" + _E + r"|/\s*(θ|ð)\s*/")),
        (2, _r(_U + r"(ch|c|g|gg|k|ck)" + _E + r"|/\s*(tʃ|dʒ|k|g)\s*/")),
        (3, _r(_U + r"(s|ss|x|ph|gh|ti|si|ci|ce|sh|su|z)" + _E + r"|/\s*(ʃ|ʒ|s|z|f)\s*/")),
    ],
    'Rhymes': [
        (1, _r(r"ough")),
        (4, _r(r"homograph")),
        (3, _r(r"homophone|same sound as|sounds? the same|spelt differently|pronounced the same")),
        (2, _r(r"rhym")),
    ],
}
