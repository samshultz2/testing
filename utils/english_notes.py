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

VERSION = '1'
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
        have = {t for (t,) in TopicNote.query.with_entities(TopicNote.topic).filter_by(subject_id=subject_id).all()}
        for title, body in NOTES.items():
            if title not in have:
                db.session.add(TopicNote(subject_id=subject_id, topic=title, body=body.strip() + '\n',
                                         status='published', source='staff', question_count=0))
        done = [x for x in (SchoolSettings.get(SETTING, '') or '').split(',') if x] + [key]
        SchoolSettings.set(SETTING, ','.join(done), 'string', 'Ready-made English notes installed')
        db.session.commit()
    except Exception:
        db.session.rollback()
        _done.discard(subject_id)


# ---------------------------------------------------------------------------
NOTES = {}

NOTES['Vowels'] = r"""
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

NOTES['Consonants'] = r"""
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

NOTES['Rhymes'] = r"""
## What a rhyme is
Two words **rhyme** when they sound the same from their **last stressed vowel to the end**: c**ough** – **off**, s**ew** – g**o**, b**ough** – n**ow**. The sound before that vowel may differ. JAMB's rhymes also include **homophones**: words that sound exactly alike but differ in spelling and meaning (right – write).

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

NOTES['Word Stress'] = r"""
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
-ee (employEE, refuGEE, trainEE, absenTEE) · -eer (engiNEER, volunTEER, pioNEER, careER) · -ese (ChiNESE, JapaNESE, journaLESE) · -ette (cigaRETTE, kitchenETTE) · -ique (unIQUE, techNIQUE, antIQUE) · -oon (balLOON, carTOON) · -ade (lemoNADE, blockADE).
Careful: comMITtee and COFfee are exceptions.

## Rule 5: suffixes that stress the syllable JUST BEFORE them
- **-tion / -sion**: eduCAtion, inforMAtion, deCIsion, conCLUsion
- **-ic / -ical**: ecoNOmic, sciENtific, eLECtric, poLItical, hisTORical
  (exceptions: ARabic, POlitics, LUnatic, CAtholic, RHEtoric, ARithmetic as a noun)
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

NOTES['Emphatic Stress'] = r"""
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

NOTES['Basic Grammar'] = r"""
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

NOTES['Concord'] = r"""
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
