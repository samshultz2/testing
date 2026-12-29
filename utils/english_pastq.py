"""Past questions for the ready-made English notes, with every option shown.

Each question lists its options; every wrong one says why it is wrong and
the right one says why it is right. Option letters are never given (the
options are shuffled when students practise).
"""

# note title -> [(exam and year, question, first step, [(option, right?, reason), ...]), ...]
import re

_Q = {}

_Q['Word Stress'] = [
    ('JAMB 2026', 'Identify the word with a different stress pattern: table, relax, doctor, money.',
     'Two syllables each: nouns stress the front, verbs the back. Draw the boxes.',
     [('table', False, 'a noun: TA-ble, Oo'),
      ('relax', True, 'the only verb: re-LAX, oO (the last syllable has two consonant sounds, k + s)'),
      ('doctor', False, 'a noun: DOC-tor, Oo'),
      ('money', False, 'a noun: MO-ney, Oo')]),
    ('JAMB 2026', 'Identify the word with a different stress pattern: elegant, beautiful, entertain, exercise.',
     'Three syllables each. Find where the big O falls.',
     [('elegant', False, 'EL-e-gant, Ooo'),
      ('beautiful', False, 'BEAU-ti-ful, Ooo'),
      ('entertain', True, 'en-ter-TAIN, ooO: a verb whose strong last syllable (long "ay") takes the stress'),
      ('exercise', False, 'EX-er-cise, Ooo (-ise counts back three)')]),
    ('WAEC 2025', 'Identify the word with a different stress pattern: maintenance, primary, enigma, candidate.',
     'Use the heavy or light middle: look at the second-last syllable.',
     [('maintenance', False, '"te" is light, so the stress goes back: MAIN-te-nance, Ooo'),
      ('primary', False, '"ma" is light: PRI-ma-ry, Ooo'),
      ('enigma', True, '"nig" has g + m after its vowel, so it is heavy and keeps the stress: e-NIG-ma, oOo'),
      ('candidate', False, '"di" is light: CAN-di-date, Ooo')]),
    ('WAEC 2025', 'Identify the word with a different stress pattern: caution, mountain, creature, extrude.',
     'Two syllables each: nouns front, verbs back.',
     [('caution', False, 'a noun: CAU-tion, Oo'),
      ('mountain', False, 'a noun: MOUN-tain, Oo'),
      ('creature', False, 'a noun: CREA-ture, Oo'),
      ('extrude', True, 'the only verb: ex-TRUDE, oO (long "oo" in the last syllable)')]),
    ('WAEC 2025', 'Identify the word with a different stress pattern: declare, annoy, radar, believe.',
     'Two syllables each: nouns front, verbs back.',
     [('declare', False, 'a verb: de-CLARE, oO'),
      ('annoy', False, 'a verb: an-NOY, oO'),
      ('radar', True, 'the only noun: RA-dar, Oo'),
      ('believe', False, 'a verb: be-LIEVE, oO')]),
    ('WAEC 2025', 'Identify the word with a different stress pattern: discover, pertinent, retrospect, penitence.',
     'Three syllables each. Is the first syllable a weak prefix?',
     [('discover', True, 'dis- is a weak prefix and the verb stresses its root: dis-COV-er, oOo'),
      ('pertinent', False, 'PER-ti-nent, Ooo ("ti" is light)'),
      ('retrospect', False, 'RET-ro-spect, Ooo'),
      ('penitence', False, 'PEN-i-tence, Ooo ("i" is light)')]),
    ('WAEC 2025', 'Choose the correct stress for "horizontal".',
     'The -al ending does not move the stress; look at the syllable before -al.',
     [('hor-i-ZON-tal', True, '"zon" has n + t after its vowel (a heavy middle), so it takes the stress'),
      ('hor-I-zon-tal', False, 'that is the stress of ho-RI-zon, not of horizontal'),
      ('HOR-i-zon-tal', False, 'the front is too far back: the heavy "zon" holds the stress'),
      ('hor-i-zon-TAL', False, '-al is a lazy ending and is never stressed')]),
    ('WAEC 2024', 'Identify the word with a different stress pattern: couture, cowshed, forest, gadget.',
     'Look for a French ending.',
     [('couture', True, 'French ending, stressed at the back: cou-TURE, oO'),
      ('cowshed', False, 'a compound noun, front stress: COW-shed, Oo'),
      ('forest', False, 'a noun: FOR-est, Oo'),
      ('gadget', False, 'a noun: GAD-get, Oo')]),
    ('WAEC 2024', 'Identify the word with a different stress pattern: remember, harmony, percentage, agreement.',
     'Use the heavy or light middle.',
     [('remember', False, '"mem" has m + b after it, heavy: re-MEM-ber, oOo'),
      ('harmony', True, '"mo" is light, so the stress goes back: HAR-mo-ny, Ooo'),
      ('percentage', False, '"cen" has n + t, heavy: per-CEN-tage, oOo (-age is never stressed)'),
      ('agreement', False, '"gree" is a long vowel, heavy: a-GREE-ment, oOo')]),
    ('WAEC 2024', 'Identify the word with a different stress pattern: blossom, faucet, gainsay, bosom.',
     'Two syllables each: nouns front, verbs back.',
     [('blossom', False, 'BLOS-som, Oo'),
      ('faucet', False, 'a noun: FAU-cet, Oo'),
      ('gainsay', True, 'a verb (to deny): gain-SAY, oO'),
      ('bosom', False, 'a noun: BO-som, Oo')]),
    ('JAMB 2023', 'Choose the word with the same stress pattern as "student": propose, superb, refuse (noun), rebel (verb).',
     'STU-dent is Oo. Find the other Oo.',
     [('propose', False, 'a verb: pro-POSE, oO'),
      ('superb', False, 'su-PERB, oO (strong "ur" sound at the end)'),
      ('refuse (noun)', True, 'the noun (rubbish) stresses the front: REF-use, Oo, like STU-dent'),
      ('rebel (verb)', False, 'the verb stresses the back: re-BEL, oO')]),
    ('JAMB 2022', 'Choose the word with a different stress pattern: embrace, suspect (verb), member, project (verb).',
     'Two syllables each: nouns front, verbs back.',
     [('embrace', False, 'a verb: em-BRACE, oO'),
      ('suspect (verb)', False, 'verb: sus-PECT, oO'),
      ('member', True, 'the only noun: MEM-ber, Oo'),
      ('project (verb)', False, 'verb: pro-JECT, oO')]),
    ('WAEC 2022', 'Identify the word with a different stress pattern: discomfort, aggressive, quality, depended.',
     'Three syllables each. Do they start with a weak prefix?',
     [('discomfort', False, 'weak dis-: dis-COM-fort, oOo'),
      ('aggressive', False, 'prefix double gg, so the stress jumps past it: ag-GRES-sive, oOo'),
      ('quality', True, 'no prefix, "li" is light: QUAL-i-ty, Ooo'),
      ('depended', False, 'weak de-, and -ed does not move the stress: de-PEND-ed, oOo')]),
    ('WAEC 2021', 'Identify the word with a different stress pattern: innate, insane, injure, remind.',
     'Two syllables each. Which one is stressed at the front?',
     [('innate', False, 'in-NATE, oO (long "ay" at the end)'),
      ('insane', False, 'in-SANE, oO'),
      ('injure', True, 'a verb with a weak "-jure" tail, so the stress goes to the front: IN-jure, Oo'),
      ('remind', False, 're-MIND, oO')]),
]

_Q['Emphatic Stress'] = [
    ('JAMB 2026', 'The researcher ENTIRELY rejected the misleading conclusion.',
     'Golden rule: cross out every option that still has ENTIRELY or a word meaning the same.',
     [('Did the researcher completely reject the misleading conclusion?', False, '"completely" means the same as ENTIRELY: crossed out'),
      ('Did the researcher partly reject the misleading conclusion?', True, 'ENTIRELY is gone (replaced by its opposite, partly) and every other word is kept'),
      ('Did the researcher fully dismiss the inaccurate conclusion?', False, '"fully" means the same as ENTIRELY, and two other words changed'),
      ('Did the researcher wholly oppose the misleading conclusion?', False, '"wholly" means the same as ENTIRELY')]),
    ('JAMB 2026', 'The witness PRECISELY described the sequence of events.',
     'Golden rule: cross out every option that still has PRECISELY or a word meaning the same.',
     [('Did the witness accurately describe the sequence of events?', False, '"accurately" means the same as PRECISELY'),
      ('Did the witness clearly explain the order of events?', False, 'changes "describe" and "sequence" too: other words must stay the same'),
      ('Did the witness vaguely describe the sequence of events?', True, 'PRECISELY is replaced by its opposite and nothing else changes'),
      ('Did the witness exactly recount the order of events?', False, '"exactly" means the same as PRECISELY')]),
    ('JAMB 2026', 'I will be at the meeting SOON.',
     'Golden rule: cross out every option that still has SOON.',
     [('Will I be at the shop soon?', False, 'still has SOON'),
      ('Will I come to the meeting soon?', False, 'still has SOON'),
      ('Will I be in the meeting soon?', False, 'still has SOON'),
      ('Will I be at the meeting now?', True, 'the only one without SOON, and every other word is kept')]),
    ('JAMB 2024', 'His reign was noted for PEACE.',
     'Golden rule: cross out every option that still has PEACE.',
     [('Was his reign noted for wealth?', True, 'the only one without PEACE; every other word is kept'),
      ('Whose house is noted for peace?', False, 'still has PEACE'),
      ('Was his reign examined for peace?', False, 'still has PEACE'),
      ('Whose reign is noted for peace?', False, 'still has PEACE')]),
    ('WAEC 2024', 'The United States will host the next FIFA football competition.',
     'Golden rule: cross out every option that still has FIFA.',
     [('Will the United States host the next CAF football competition?', True, 'the only one without FIFA; every other word is kept'),
      ('Will Nigeria host the next FIFA football competition?', False, 'still has FIFA'),
      ('Will the United States fund the next FIFA football competition?', False, 'still has FIFA'),
      ('Will the United States host the next FIFA basketball competition?', False, 'still has FIFA')]),
    ('JAMB 2001', 'YOUR sister should come with us tomorrow.',
     'Golden rule: cross out every option that still has YOUR. Then keep the one that changes nothing else.',
     [('Should your brother come with us tomorrow?', False, 'still has YOUR'),
      ('Should our brother come with us tomorrow?', False, 'changes "sister" to "brother" as well: two changes'),
      ('Should Ado come with us tomorrow?', False, 'drops "sister" too: it corrects the person, not the owner'),
      ('Should my sister come with us tomorrow?', True, 'only YOUR is swapped (for "my"); "sister" stays')]),    ('JAMB 2025', 'A HAWKER showed him the way to the park.',
     'Rule 1: cross out every option that still has HAWKER.',
     [('Did a hawker show him the way to the street?', False, 'still has HAWKER'),
      ('Did a trader show him the way to the park?', True, 'HAWKER is swapped for trader; "him" and "the park" are kept'),
      ('Did the hawker show her the way to the park?', False, 'still has HAWKER'),
      ('Did the hawker show him the way to the park?', False, 'still has HAWKER')]),
    ('JAMB 2023', 'Spain won their last friendly FOOTBALL match.',
     'Rule 1: cross out every option that still has FOOTBALL.',
     [('Who won their last friendly football match?', False, 'still has FOOTBALL'),
      ('Did Spain win their last competitive football match', False, 'still has FOOTBALL'),
      ('Did Spain lose their last competitive football match', False, 'still has FOOTBALL'),
      ('Did Spain win their last friendly basketball match?', True, 'FOOTBALL is swapped for basketball; everything else is kept')]),
    ('JAMB 2023', 'Lambusa TOOK OFF the wig.',
     'Rule 1: cross out every option that still has TOOK OFF in any form (take off).',
     [('what did Lambusa do?', True, 'the only one without TOOK OFF: it asks what the action was'),
      ('Who took off the wig?', False, 'still has took off'),
      ('Did Lambusa take off a wig?', False, 'still has take off'),
      ('Did Lambusa take off a ring?', False, 'still has take off')]),
    ('JAMB 2022', 'She WORKS at the hospital.',
     'Rule 1: cross out every option that still has WORKS in any form (work).',
     [('Who works at the hospital?', False, 'still has works'),
      ('Where does she work?', False, 'still has work'),
      ('Does she work at the hospital?', False, 'still has work'),
      ('What does she do at the hospital?', True, 'the only one without WORKS: it asks what her action is')]),
    ('JAMB 2019', 'The traditional chief NARRATED the story to the children.',
     'Rule 1: cross out every option with NARRATED; then Rule 2: keep the one that copies the other words.',
     [('the children heard the story from the traditional chief', False, 'a statement, not a question, and it changes the whole sentence'),
      ('who narrated the story to the children?', False, 'still has NARRATED'),
      ('the children could not listen to the story by the traditional chief', False, 'a statement that changes the whole sentence'),
      ('did the chief hide the story from the children?', True, 'only the action changes (hide instead of narrated); chief, story and children are kept')]),
    ('JAMB 2017', 'My boss has an amiable DISPOSITION.',
     'Rule 1: cross out every option that still has DISPOSITION.',
     [('Does your boss have an amiable disposition?', False, 'still has DISPOSITION'),
      ('Does my boss have an unfriendly disposition?', False, 'still has DISPOSITION'),
      ('Does my colleague have an amiable disposition?', False, 'still has DISPOSITION'),
      ('Does my boss have an amiable complexion?', True, 'DISPOSITION is swapped for complexion; everything else is kept')]),
    ('JAMB 2016', 'The car CRUSHED him.',
     'Rule 1: cross out every option that still has CRUSHED in any form (crush).',
     [('Who did the car crush?', False, 'still has crush'),
      ('Did a car crush him?', False, 'still has crush'),
      ('What crushed him?', False, 'still has crushed'),
      ('Did the car injure him?', True, 'only the action changes (injure instead of crushed)')]),
    ('JAMB 2010', 'My bag is made of LEATHER.',
     'Rule 1: cross out every option that still has LEATHER.',
     [('Whose bag is made of leather?', False, 'still has LEATHER'),
      ('Is my bag made of polythene?', True, 'LEATHER is swapped for polythene; everything else is kept'),
      ("Abu's bag made of leather?", False, 'still has LEATHER'),
      ('Is my bag made of leather?', False, 'still has LEATHER')]),
    ('JAMB 2009', 'The girl DANCED in the village square.',
     'Rule 1: cross out every option that still has DANCED in any form (dance).',
     [('Who danced in the village square?', False, 'still has danced'),
      ('Is this the village square where the girl dance?', False, 'still has dance'),
      ('Did the girl dance in the village square?', False, 'still has dance'),
      ('Did the girl sing in the village square?', True, 'only the action changes (sing instead of danced)')]),
    ('JAMB 2003', 'The President SPOKE to the press.',
     'Rule 1: cross out every option that still has SPOKE in any form (speak).',
     [('Did the president write to the press?', True, 'only the action changes (write instead of spoke)'),
      ('Did the President speak to the press ?', False, 'still has speak'),
      ('Who spoke to the press?', False, 'still has spoke'),
      ('Are these the pressmen that the President spoke to?', False, 'still has spoke')]),
    ('JAMB 2002', 'He travelled ONLY 20 kilometres before his car stopped.',
     'Rule 1 and Rule 3: ONLY is a word of degree, so the answer has the opposite amount.',
     [('Did he travel only 20 kilometres after his car stopped?', False, 'still has ONLY'),
      ('Did he travel exactly 20 kilometres before his car stopped?', False, '"exactly" is close to ONLY: it corrects nothing'),
      ('Did you walk only 20 kilometres before the vehicle stopped?', False, 'still has ONLY'),
      ('Did he travel more than 20 kilometres before his car stopped?', True, 'the opposite amount, and every other word is kept')]),
    ('JAMB 1999', "The accused hasn't even been TRIED yet.",
     'Rule 1: cross out the option with TRIED. The speaker corrects someone who went past the trial.',
     [('Was the accused sentenced to life imprisonment?', True, 'sentencing comes after a trial, so "he hasn\'t even been TRIED yet" corrects it'),
      ('Has the suspect been apprehended?', False, 'arrest comes before a trial: no correction needed'),
      ("Why hasn't the accused been tried yet?", False, 'still has TRIED'),
      ('Was the accused handed over to the police?', False, 'also before a trial: no correction needed')]),
    ('JAMB 2026', 'The committee RARELY accepts proposals without careful scrutiny.',
     'Rule 1 and Rule 3: RARELY is a word of degree, so the answer has the opposite (usually).',
     [('Does the committee seldom approve proposals without careful examination?', False, '"seldom" means the same as RARELY'),
      ('Does the committee frequently reject proposals after careful scrutiny?', False, 'changes three things: frequently, reject and after'),
      ('Does the committee occasionally accepts proposals without any review?', False, '"occasionally" is close to RARELY, and the grammar is wrong (does … accepts)'),
      ('Does the committee usually approve proposals without careful scrutiny?', True, 'the opposite of RARELY, with the rest kept')]),
]

_Q['Vowels'] = [
    ('WAEC 2025', 'Choose the word with the same vowel sound as the "o" in money.',
     'Say "money": the o is /ʌ/, as in cup.',
     [('port', False, '/ɔː/, as in door'),
      ('son', True, '/ʌ/: o that says "uh", like money, mother, love'),
      ('coney', False, '/əʊ/, as in go'),
      ('bottle', False, '/ɒ/, as in hot')]),
    ('WAEC 2025', 'Choose the word with the same vowel sound as the "u" in put.',
     'The u in put is short /ʊ/, as in book.',
     [('fool', False, 'long /uː/'),
      ('school', False, 'long /uː/'),
      ('wool', True, 'short /ʊ/, one of the "good woman … wool" words'),
      ('cool', False, 'long /uː/')]),
    ('WAEC 2025', 'Choose the word with the same vowel sound as the "our" in pour.',
     'Pour has /ɔː/, as in door.',
     [('hour', False, '/aʊə/, as in flower'),
      ('how', False, '/aʊ/, as in cow'),
      ('favour', False, 'the -our is weak /ə/'),
      ('ore', True, '/ɔː/, the same sound as pour and four')]),
    ('WAEC 2025', 'Choose the word with the same vowel sound as the "er" in fern.',
     'Fern has /ɜː/, as in bird.',
     [('heart', False, '/ɑː/, as in car'),
      ('merge', True, 'er says /ɜː/, like her and fern'),
      ('eureka', False, 'the e here is /iː/ (eu-REE-ka)'),
      ('beryl', False, 'short /e/, as in bed')]),
    ('WAEC 2025', 'Choose the word with the same vowel sound as the "e" in crest.',
     'Crest has short /e/, as in bed.',
     [('goitre', False, '/ɔɪ/, as in boy'),
      ('breakfast', True, 'ea says short /e/, like bread and head'),
      ('firm', False, '/ɜː/, as in bird'),
      ('wheat', False, 'long /iː/')]),
    ('WAEC 2023', 'Choose the word with the same vowel sound as the "ure" in pure.',
     'Pure has the glide /ʊə/.',
     [('favour', False, 'weak /ə/'),
      ('fur', False, '/ɜː/, as in bird'),
      ('furore', True, 'fu- says /fjʊə/, the same glide as pure'),
      ('schwa', False, '/ɑː/, as in car')]),
]

_Q['Consonants'] = [
    ('WAEC 2025', 'Choose the word with the same consonant sound as the "ss" in fissure.',
     'Fissure: ss before -ure says /ʃ/ ("sh").',
     [('erase', False, 'the s is /z/'),
      ('vision', False, '/ʒ/: a vowel before -sion buzzes'),
      ('unsure', True, 's in sure says /ʃ/, like fissure and pressure'),
      ('feature', False, 't before -ure says /tʃ/')]),
    ('WAEC 2025', 'Choose the word with the same consonant sound as the "ch" in orchid.',
     'Orchid is a Greek word: ch says /k/.',
     [('sceptre', False, 'sc before e says /s/'),
      ('skewer', True, 'sk says /k/, the same as the ch in orchid'),
      ('sham', False, '/ʃ/'),
      ('chagrin', False, 'a French word: ch says /ʃ/')]),
    ('WAEC 2025', 'Choose the word with the same consonant sound as the "t" in picture.',
     'Picture: t before -ure says /tʃ/ ("ch").',
     [('passion', False, '/ʃ/'),
      ('castor', False, 'plain /t/'),
      ('nation', False, 't before -ion says /ʃ/'),
      ('lurch', True, 'ch at the end says /tʃ/, the same as the t in picture')]),
    ('WAEC 2025', 'Choose the word with the same consonant sound as the "b" in laboratory.',
     'The b in laboratory is heard: /b/. Look for a b that is not silent.',
     [('thumb', False, 'silent b after m'),
      ('subtle', False, 'silent b before t'),
      ('debtor', False, 'silent b before t'),
      ('dabble', True, 'the only word whose b is heard')]),
    ('WAEC 2025', 'Choose the word with the same consonant sounds as the "xt" in text.',
     'x is two sounds, so text ends /kst/.',
     [('kissed', False, '-ed after s says /t/, so it ends /st/: no k'),
      ('west', False, 'ends /st/: no k'),
      ('fixed', True, 'x = /ks/ and -ed = /t/, so it ends /kst/ like text'),
      ('risked', False, 'ends /skt/: the order is different')]),
    ('WAEC 2023', 'Choose the word with the same consonant sound as the "th" in then.',
     'Then is a small word: th buzzes /ð/.',
     [('thaw', False, 'th hisses /θ/'),
      ('smooth', True, 'th buzzes /ð/, like then and father'),
      ('den', False, 'plain /d/: not a th sound'),
      ('wealthy', False, 'th hisses /θ/')]),
]

_Q['Rhymes'] = [
    ('WAEC 2025', 'Choose the word that rhymes with **tie**.',
     'Rhyming words sound the same at the end when you say them. Say **tie** and listen to its ending.',
     [('hay', False, '**hay** does not sound like tie at the end'),
      ('high', True, '**high** sounds the same as tie at the end (the gh is silent)'),
      ('claim', False, '**claim** does not sound like tie at the end'),
      ('dim', False, '**dim** does not sound like tie at the end')]),
    ('WAEC 2025', 'Choose the word that rhymes with **tern**.',
     'Rhyming words sound the same at the end when you say them. Say **tern** and listen to its ending.',
     [('born', False, '**born** does not sound like tern at the end'),
      ('earn', True, '**earn** sounds the same as tern at the end'),
      ('fan', False, '**fan** does not sound like tern at the end'),
      ('birth', False, '**birth** does not sound like tern at the end (it ends in th, not n)')]),
    ('WAEC 2025', 'Choose the word that rhymes with **fear**.',
     'Rhyming words sound the same at the end when you say them. Say **fear** and listen to its ending.',
     [('wore', False, '**wore** does not sound like fear at the end'),
      ('there', False, '**there** does not sound like fear at the end'),
      ('deer', True, '**deer** sounds the same as fear at the end'),
      ('care', False, '**care** does not sound like fear at the end')]),
    ('WAEC 2025', 'Choose the word that rhymes with **mother**.',
     'Rhyming words sound the same at the end when you say them. Say **mother** and listen to its ending.',
     [('other', True, '**other** sounds the same as mother at the end'),
      ('smoothen', False, '**smoothen** does not sound like mother at the end'),
      ('smoulder', False, '**smoulder** does not sound like mother at the end'),
      ('murder', False, '**murder** does not sound like mother at the end')]),
]

_Q['Basic Grammar'] = [
    ('WAEC 2025', 'The principal corrected no one else but ______.',
     '"But" here means "except", a preposition, so it takes the object form.',
     [('She', False, 'subject form'),
      ('Me', True, 'object form after a preposition'),
      ('Myself', False, '-self words are only used when the subject does the action to itself'),
      ('I', False, 'subject form')]),
    ('WAEC 2025', 'John should be through with his work, ______?',
     'Mirror the helper (should), flip the sign (positive → negative).',
     [("shouldn't he", True, 'same helper, negative, and "he" for John'),
      ("can't he", False, 'wrong helper'),
      ("isn't it", False, 'wrong helper and wrong pronoun'),
      ("didn't he", False, 'wrong helper')]),
    ('WAEC 2025', 'The couple ______ their first child when I entered college.',
     'Two past actions: the earlier one takes had + past participle.',
     [("haven't had", False, 'present perfect cannot sit with the past "entered"'),
      ("hadn't had", True, 'past perfect: the earlier past, before I entered college'),
      ("hasn't had", False, 'present perfect, and singular'),
      ('were not having', False, '"have a child" is not used in the continuous here')]),
    ('WAEC 2025', 'Professor John is the leader of the ______ committee to review the new book.',
     'Number + noun before another noun: the noun stays singular, with no apostrophe.',
     [('fifty-man', True, 'singular "man" before the noun committee'),
      ('fifty-men', False, 'plural "men" is wrong before a noun'),
      ("fifty-men's", False, 'plural with an apostrophe: wrong twice'),
      ("fifty-man's", False, 'no apostrophe is needed: the committee is not owned by the man')]),
    ('WAEC 2025', 'The footballers have been practising ______.',
     'Adverb order: Manner, Place, Time ("Men Play Tennis").',
     [('hard in the stadium all morning', True, 'manner (hard), place (in the stadium), time (all morning)'),
      ('all morning hard in the stadium', False, 'time first: wrong order'),
      ('all morning in the stadium hard', False, 'time first, manner last'),
      ('in the stadium hard all morning', False, 'place before manner')]),
    ('JAMB 2024', 'My uncle is not sure ____ the strange guests were.',
     'The guests are people, and the gap follows "were" ("the guests were who?").',
     [('which', False, 'used for things or a choice from a set'),
      ('who', True, 'people, as the complement of "were"'),
      ('whom', False, 'object form; after "were" the subject form is used'),
      ('what', False, 'used for things or jobs, not for identifying the people')]),
    ('JAMB 2026', 'The manager would rather that his secretary ____ the confidential documents immediately.',
     '"Would rather" + another person takes the past form ("go back in time").',
     [('destroys', False, 'present'),
      ('destroyed', True, 'past form after "would rather that…"'),
      ('destroy', False, 'base form'),
      ('has destroyed', False, 'present perfect')]),
]

_Q['Concord'] = [
    ('JAMB 2006', 'The police claim that a number of stolen cars ______ recovered.',
     '"A number of" means many, so the verb is plural.',
     [('have been', True, 'plural, and "been" for the passive'),
      ('has been', False, 'singular: that would be "the number of"'),
      ('has being', False, 'singular, and "being" is the wrong form'),
      ('have being', False, '"being" is the wrong form after have')]),
    ('JAMB 1994', 'A range of options ______ available to the political parties during the recently concluded elections.',
     'Cover "of options": the subject is "a range", singular. "Recently concluded" puts it in the past.',
     [('were made', False, 'plural'),
      ('is made', False, 'present: the elections are over'),
      ('are made', False, 'plural and present'),
      ('was made', True, 'singular and past')]),
]

_Q['Sentence Interpretation'] = [
    ('WAEC 2025', 'Mother always tells me to keep my nose clean. This means that she tells me to …',
     'Picture it: a clean nose has not been poked into dirt.',
     [('be focused', False, 'about attention, not about trouble'),
      ('stay healthy', False, 'the literal trap: the idiom is not about health'),
      ('stay out of trouble', True, 'keep away from wrongdoing'),
      ('do what pleases me', False, 'the opposite of the advice')]),
    ('WAEC 2025', 'One of the athletes was disqualified because she jumped the gun. This means that she started …',
     'Picture a runner moving before the starting gun.',
     [('hurriedly', False, 'about speed, not timing'),
      ('without permission', False, 'close, but the point is the timing'),
      ('too soon', True, 'before the signal'),
      ('on time', False, 'the opposite')]),
    ('WAEC 2025', 'The accountant has been under a cloud since the fraud scandal. This means that the accountant is …',
     'A cloud casts a shadow: people doubt him.',
     [('unhappy', False, 'a feeling, not what people think of him'),
      ('worried', False, 'a feeling'),
      ('under suspicion', True, 'people suspect him of the fraud'),
      ('under supervision', False, 'being watched at work is not the meaning')]),
    ('WAEC 2025', 'You can see clearly that we are surpassed in numerical strength. This means that we are …',
     '"Numerical strength" means number. "Surpassed" means the others have more.',
     [('much weaker than they', False, 'goes beyond the sentence: number is not power'),
      ('by far stronger than they', False, 'the opposite, and about power'),
      ('fewer than they are', True, 'they have more people than we do'),
      ('more than they are', False, 'the opposite')]),
    ('WAEC 2025', 'Revealing that information will cut the ground from under my feet. This means that it will …',
     'Take away the ground you stand on and you fall.',
     [('expose my plans', False, 'revealing is the cause, not the result'),
      ('ruin my plans', True, 'it destroys my position'),
      ('support my plans', False, 'the opposite'),
      ('promote my plans', False, 'the opposite')]),
    ('WAEC 2025', 'Your daughter will do very well in school. She has a good head on her shoulders. This means that she …',
     'A "good head" is a good mind: good sense.',
     [('is very beautiful', False, 'the literal trap: not about looks'),
      ('is well-behaved and diligent', False, 'about conduct, not sense'),
      ('is sensible', True, 'she has good judgement'),
      ('thinks fast', False, 'only part of it: speed is not the point')]),
    ('WAEC 2025', "The students cocked their ears at the principal's speech. This means that they listened with …",
     'Picture a dog raising its ears to listen closely.',
     [('no understanding', False, 'the idiom is about attention'),
      ('no interest', False, 'the opposite'),
      ('little interest', False, 'the opposite'),
      ('rapt attention', True, 'they listened very closely')]),
]

_Q['Synonyms'] = [
    ('WAEC 2009', 'Within a short time, what was meant to be a peaceful demonstration escalated into a riot.',
     'Swap each option into "… ___ into a riot": the peaceful event turned into something worse.',
     [('rose', False, '"rose into a riot" does not read well; rose is only about going up'),
      ('elevated', False, 'means raised up, used for things and positions'),
      ('expanded', False, 'grew bigger in size, not turned into something else'),
      ('developed', True, '"developed into a riot" keeps the meaning')]),
    ('WAEC 2018', 'He was such a brilliant footballer!',
     'Charge: positive, about how well he plays football.',
     [('an inspired', False, 'means moved by a sudden good idea'),
      ('an intelligent', False, 'about the mind, not playing skill'),
      ('a dazzling', False, 'about a bright, showy look'),
      ('a skilful', True, 'very good at the game, which is what brilliant means for a footballer')]),
]

_Q['Antonyms'] = [
    ('JAMB 2025', 'The natives were allowed to stay.',
     'Natives are people born in the place. The opposite: people from another country.',
     [('immigrants', False, 'people who have come to live there: close, but foreigners is the direct opposite'),
      ('foreigners', True, 'people from another country'),
      ('indigenes', False, 'means the same as natives: the bait'),
      ('visitors', False, 'people on a short stay: about time, not origin')]),
    ('JAMB 2018', 'The driver was discharged while the car owner was ___ for fraud.',
     'Discharged means set free by the court. The opposite must fit "for fraud".',
     [('remanded', True, 'sent back into custody to await trial: the court opposite of discharged'),
      ('detained', False, 'held, but not the court term that pairs with "discharged … for fraud"'),
      ('acquitted', False, 'means the same as discharged: the bait'),
      ('sued', False, 'a civil case, not the opposite of being set free')]),
    ('WAEC 2018', 'After grasping the fundamental aspects of his job, Kwesi had to cope with more ___ procedures.',
     'Fundamental means basic. The sentence moves from basic to harder.',
     [('advanced', True, 'the opposite of basic, and it fits "more … procedures"'),
      ('academic', False, 'about schooling, not level'),
      ('subsidiary', False, 'means less important; the sentence is about basic versus harder'),
      ('secondary', False, 'also means less important')]),
    ('JAMB 2010', 'Her ingenuous smile drew our attention.',
     'Ingenuous means innocent, naive (not ingenious). The opposite: knowing, artful.',
     [('witty', False, 'funny, not the opposite of innocent'),
      ('naive', False, 'means the same as ingenuous: the bait'),
      ('clever', True, 'knowing and artful: the opposite of naive'),
      ('arrogant', False, 'proud: the opposite of humble, not of naive')]),
]


def _caps(q):
    """The capitalised (stressed) word(s) of an emphatic stress sentence."""
    import re as _re
    return [w for w in _re.findall(r"\b[A-Z][A-Z']+\b", q)]


def _emphatic(items):
    """Short Step 1 (the capital word must not be in the answer) and plain option reasons."""
    out = []
    for exam, q, step, opts in items:
        w = ' '.join(_caps(q)) or 'the word in capitals'
        lead = ('In the question, **%s** is in capitals, so the correct option should not contain %s '
                'or any word that means the same as %s.' % (w, w, w))
        if 'Rule 3' in step:
            extra = step.split(': ', 1)[1]
        elif 'then Rule 2' in step:
            extra = 'Then pick the one that keeps all the other words.'
        elif '. ' in step:
            extra = step.split('. ', 1)[1]
        else:
            extra = ''
        new = []
        for text, ok, why in opts:
            why = why.replace(': crossed out', '')
            if why.startswith('still has'):
                why = 'This option ' + why
            elif why.startswith('the only'):
                why = 'This is ' + why
            else:
                why = 'In this option, ' + why
            new.append((text, ok, why))
        out.append((exam, q, (lead + ' ' + extra).strip(), new))
    return out


def _md(items):
    out = ['## Past questions, step by step']
    for n, (exam, q, step, opts) in enumerate(items, 1):
        letters = 'ABCDE'[:len(opts)]
        out.append('%d. %s: %s' % (n, exam, q))
        for L, (text, ok, why) in zip(letters, opts):
            out.append('   - **%s.** %s' % (L, text))
        out.append('   - **Solution**')
        if isinstance(step, (list, tuple)):         # several worked steps (bank explanation)
            for k, st in enumerate(step, 1):
                out.append('   - **Step %d:** %s' % (k, st))
        else:
            out.append('   - **Step 1:** %s' % step)
            out.append('   - **Step 2:** check each option.')
            for L, (text, ok, why) in zip(letters, opts):
                why = why.strip().rstrip('.')
                why = why[:1].upper() + why[1:]
                out.append('      - **%s.** %s, so %s is %s.' % (L, why, L, 'correct' if ok else 'wrong'))
        L, ans = next((L, t) for L, (t, ok, _) in zip(letters, opts) if ok)
        out.append('   - **Answer:** **%s.** %s' % (L, ans))
    return '\n'.join(out) + '\n'


_ORD = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth']
_BOX = re.compile(r'(?:,\s*|\s*\(|\b)[oO]{2,6}\b\)?:?')
_FORM = re.compile(r"\b[A-Za-z]+(?:-[A-Za-z]+)+\b")


def _stressed(form):
    """'Re-QUIRE' -> ('re-QUIRE', 2); None when no one syllable is in capitals."""
    segs = form.split('-')
    up = [i for i, x in enumerate(segs) if x.isupper() and (len(x) > 1 or i > 0)]
    if not up and segs[0].isupper() and all(x.islower() for x in segs[1:]):
        up = [0]
    if len(up) != 1:
        return None
    i = up[0]
    return '-'.join(x.upper() if k == i else x.lower() for k, x in enumerate(segs)), i + 1


def _caps_part(opt):
    """The capitalised syllable of an option such as 'ser-en-DIP-i-ty' or 'meloDRAmatic'."""
    if '-' in opt:
        r = _stressed(opt)
        return r and r[0].split('-')[r[1] - 1]
    m = re.findall(r'[A-Z]{2,}', opt)
    return m[0] if len(m) == 1 else None


def _short_stress(items):
    """Word Stress past questions in a few words: where each option's strong syllable is."""
    out = []
    for exam, q, step, opts in items:
        q = re.sub(r',\s*[oO]{2,6}\)', ')', q)
        step = (step if isinstance(step, str) else ' '.join(step))
        step = re.sub(r'\s*Draw the boxes\.?', '', step).replace('Find where the big O falls.', 'Say each word and find its strong syllable.')
        step = _BOX.sub('', step).strip() or 'Say each word and find its strong syllable.'
        forms = all(_caps_part(t) for t, _, _ in opts)
        new = []
        for text, ok, why in opts:
            if forms:
                c = _caps_part(text)
                why = 'in **%s** the stress is on %s%s' % (text, c, ', as Step 1 says' if ok else '')
            else:
                m = next((r for r in (_stressed(f) for f in _FORM.findall(why)) if r), None)
                word = re.sub(r'\[/?u\]', '', text)
                if m:
                    why = '**%s** (%s) is stressed on the %s syllable%s' % (
                        word, m[0], _ORD[min(m[1], 6) - 1], ': the odd one out' if ok and 'different stress' in q else '')
                else:
                    why = '**%s**: %s' % (word, _BOX.sub('', why).strip(' :,'))
            new.append((text, ok, why))
        out.append((exam, q, step, new))
    return out


def _pq_all():
    return {t: _md(_emphatic(items) if t == 'Emphatic Stress' else _short_stress(items) if t == 'Word Stress' else items)
            for t, items in _Q.items()}


PQ = _pq_all()


# ---- Word Stress: the rest of the bank's past questions (repeats left out) ----
# (exam and year, what is asked, first step, the answer, [(option, stressed form and boxes, why), ...])
_DIFF = 'Identify the word with a different stress pattern'
_FIRST = 'Choose the word with the stress on the first syllable'
_WS_MORE = [
    ('WAEC 2025', _DIFF, 'Two syllables each: nouns front, verbs back.', 'reason',
     [('belief', 'be-LIEF, oO', 'weak prefix be-'), ('enjoy', 'en-JOY, oO', 'a verb'), ('refer', 're-FER, oO', 'a verb with a strong "ur" ending'),
      ('reason', 'REA-son, Oo', 'the only noun stressed at the front')]),
    ('WAEC 2024', _DIFF, 'Two syllables each. Look for a French word.', 'hotel',
     [('galley', 'GAL-ley, Oo', 'a noun'), ('hamlet', 'HAM-let, Oo', 'a noun'), ('hotel', 'ho-TEL, oO', 'a French noun keeps its end stress'),
      ('madam', 'MAD-am, Oo', 'a noun')]),
    ('WAEC 2024', _DIFF, 'Three syllables each. Check the heavy or light middle.', 'elephant',
     [('elephant', 'EL-e-phant, Ooo', 'the middle "e" is light, so the stress goes back to the front'),
      ('ectopic', 'ec-TOP-ic, oOo', '-ic pulls the stress to the syllable before it'),
      ('ensemble', 'en-SEM-ble, oOo', 'heavy middle (m + b)'), ('enrolment', 'en-ROL-ment, oOo', 'follows the verb en-ROL; -ment does not move it')]),
    ('JAMB 2022', _DIFF, 'Two syllables each: nouns and adjectives front, verbs back.', 'basic',
     [('project (verb)', 'pro-JECT, oO', 'a verb'), ('basic', 'BA-sic, Oo', 'the only adjective, stressed at the front'),
      ('suspect (verb)', 'sus-PECT, oO', 'a verb'), ('neglect', 'ne-GLECT, oO', 'a verb (and the noun keeps the same stress)')]),
    ('WAEC 2022', _DIFF, 'Two syllables each: nouns front, verbs back.', 'concern',
     [('public', 'PUB-lic, Oo', 'front stress'), ('concern', 'con-CERN, oO', 'weak prefix con-, stressed at the back'),
      ('centre', 'CEN-tre, Oo', 'a noun'), ('people', 'PEO-ple, Oo', 'a noun')]),
    ('WAEC 2022', _DIFF, 'Two syllables each: nouns front, verbs back.', 'regain',
     [('standard', 'STAN-dard, Oo', 'a noun'), ('beauty', 'BEAU-ty, Oo', 'a noun'), ('statement', 'STATE-ment, Oo', 'a noun'),
      ('regain', 're-GAIN, oO', 'the only verb')]),
    ('WAEC 2022', _DIFF, 'Two syllables each: nouns and adjectives front, verbs back.', 'confess',
     [('confess', 'con-FESS, oO', 'the only verb'), ('festive', 'FES-tive, Oo', 'an adjective'), ('justice', 'JUS-tice, Oo', 'a noun'),
      ('haughty', 'HAUGH-ty, Oo', 'an adjective')]),
    ('WAEC 2022', _DIFF, 'Look for a French ending.', 'cadet',
     [('foster', 'FOS-ter, Oo', 'front stress'), ('manner', 'MAN-ner, Oo', 'a noun'), ('cadet', 'ca-DET, oO', 'a French noun, stressed at the back'),
      ('guardian', 'GUAR-di-an, Ooo', 'stressed at the front like the others')]),
    ('WAEC 2021', _DIFF, 'Two syllables each: nouns front, verbs back.', 'purpose',
     [('reduce', 're-DUCE, oO', 'a verb'), ('prolong', 'pro-LONG, oO', 'a verb'), ('remove', 're-MOVE, oO', 'a verb'),
      ('purpose', 'PUR-pose, Oo', 'the only noun')]),
    ('WAEC 2021', _DIFF, 'Two syllables each: nouns front, verbs back.', 'credit',
     [('neglect', 'ne-GLECT, oO', 'a verb'), ('direct', 'di-RECT, oO', 'two consonants at the end make it strong'),
      ('respond', 're-SPOND, oO', 'a verb'), ('credit', 'CRED-it, Oo', 'the weak -it tail sends the stress to the front')]),
    ('WAEC 2021', _DIFF, 'Two syllables each: nouns front, verbs back.', 'deter',
     [('deter', 'de-TER, oO', 'the only verb: strong "ur" ending'), ('sailor', 'SAI-lor, Oo', 'a noun'), ('tailor', 'TAI-lor, Oo', 'a noun'),
      ('yoga', 'YO-ga, Oo', 'a noun')]),
    ('WAEC 2021', _DIFF, 'Is the first syllable a weak prefix?', 'challenger',
     [('challenger', 'CHAL-len-ger, Ooo', 'follows CHAL-lenge; -er does not move the stress'),
      ('solicit', 'so-LIC-it, oOo', 'second-syllable stress'), ('umbrella', 'um-BREL-la, oOo', 'heavy middle (double l)'),
      ('apprentice', 'ap-PREN-tice, oOo', 'prefix double pp, then the root')]),
    ('JAMB 2020', _DIFF, 'Find where the big O falls.', 'devastate',
     [('apparent', 'ap-PAR-ent, oOo', 'second syllable'), ('attractive', 'at-TRAC-tive, oOo', 'second syllable'),
      ('devastate', 'DEV-as-tate, Ooo', '-ate counts back three, to the front'), ('infections', 'in-FEC-tions, oOo', '-tion pulls the stress before it')]),
    ('JAMB 2020', _DIFF, 'Look for a French ending.', 'physique',
     [('physique', 'phy-SIQUE, oO', '-ique takes the stress'), ('menace', 'MEN-ace, Oo', 'front stress'), ('challenge', 'CHAL-lenge, Oo', 'front stress'),
      ('reckless', 'RECK-less, Oo', '-less does not move the stress')]),
    ('WAEC 2020', _DIFF, 'Which word starts with a strong syllable?', 'legal',
     [('undo', 'un-DO, oO', 'a verb'), ('ado', 'a-DO, oO', 'weak a-'), ('unless', 'un-LESS, oO', 'back stress'),
      ('legal', 'LE-gal, Oo', 'the only one stressed at the front')]),
    ('WAEC 2020', _DIFF, 'Two syllables each: nouns front, verbs back.', 'despite',
     [('despite', 'de-SPITE, oO', 'weak de-, stressed at the back'), ('petrol', 'PET-rol, Oo', 'a noun'), ('wardrobe', 'WARD-robe, Oo', 'a compound noun'),
      ('vomit', 'VOM-it, Oo', 'the weak -it tail keeps it at the front')]),
    ('WAEC 2020', _DIFF, 'Look for a French ending.', 'cigar',
     [('typist', 'TY-pist, Oo', 'a noun'), ('orphan', 'OR-phan, Oo', 'a noun'), ('mattress', 'MAT-tress, Oo', 'a noun'),
      ('cigar', 'ci-GAR, oO', 'stressed at the back')]),
    ('WAEC 2020', _DIFF, 'Is the first syllable a weak prefix?', 'colleague',
     [('colleague', 'COL-league, Oo', 'the only one stressed at the front'), ('acute', 'a-CUTE, oO', 'weak a-'),
      ('extent', 'ex-TENT, oO', 'weak ex-'), ('success', 'suc-CESS, oO', 'weak suc-')]),
    ('WAEC 2020', _DIFF, 'Find where the big O falls.', 'continue',
     [('formative', 'FOR-ma-tive, Ooo', 'front'), ('character', 'CHAR-ac-ter, Ooo', 'front (a rule-breaker)'),
      ('designate', 'DES-ig-nate, Ooo', '-ate counts back three'), ('continue', 'con-TIN-ue, oOo', 'a verb: weak con-, stress on the root')]),
    ('JAMB 2019', _DIFF, 'Find where the big O falls.', 'calender',
     [('calender (calendar)', 'CAL-en-dar, Ooo', 'the only one stressed on the first syllable'), ('aloud', 'a-LOUD, oO', 'second syllable'),
      ('mechanic', 'me-CHAN-ic, oOo', '-ic pulls the stress'), ('convivial', 'con-VIV-i-al, oOoo', '-ial pulls the stress')]),
    ('JAMB 2019', _DIFF, 'Is the first syllable a weak prefix?', 'agitate',
     [('enlighten', 'en-LIGHT-en, oOo', 'second syllable'), ('unwanted', 'un-WANT-ed, oOo', 'second syllable'),
      ('agitate', 'AG-i-tate, Ooo', '-ate counts back three, to the front'), ('informal', 'in-FOR-mal, oOo', 'second syllable')]),
    ('JAMB 2019', _DIFF, 'Find where the big O falls.', 'incinerator',
     [('incinerator', 'in-CIN-er-a-tor, oOooo', 'the only one stressed on the second syllable'), ('indicate', 'IN-di-cate, Ooo', '-ate counts back three'),
      ('increase', 'IN-crease (noun), Oo', 'front stress as a noun'), ('euphemism', 'EU-phe-mism, Ooo', 'front')]),
    ('WAEC 2019', _DIFF, 'Two syllables each: nouns front, verbs back.', 'allow',
     [('cleric', 'CLER-ic, Oo', 'front'), ('allow', 'al-LOW, oO', 'the only verb'), ('classic', 'CLAS-sic, Oo', 'front'),
      ('partridge', 'PAR-tridge, Oo', 'a noun')]),
    ('WAEC 2019', _DIFF, 'Find where the big O falls.', 'repellent',
     [('repellent', 're-PEL-lent, oOo', 'double l guards the strong vowel'), ('publicly', 'PUB-lic-ly, Ooo', 'follows PUB-lic'),
      ('particle', 'PAR-ti-cle, Ooo', 'front'), ('primary', 'PRI-ma-ry, Ooo', 'light middle')]),
    ('WAEC 2019', _DIFF, 'Find where the big O falls.', 'convalesce',
     [('prevalent', 'PREV-a-lent, Ooo', 'front'), ('convalesce', 'con-va-LESCE, ooO', 'a French-style -esce ending takes the stress'),
      ('circumstance', 'CIR-cum-stance, Ooo', 'front'), ('relegate', 'REL-e-gate, Ooo', '-ate counts back three')]),
    ('WAEC 2019', _DIFF, 'Find where the big O falls.', 'sinister',
     [('sinister', 'SIN-is-ter, Ooo', 'the only one stressed at the front'), ('religion', 're-LI-gion, oOo', 'second syllable'),
      ('efficient', 'ef-FI-cient, oOo', 'prefix double ff, then the root'), ('encourage', 'en-COUR-age, oOo', 'weak en-; -age is never stressed')]),
    ('WAEC 2019', _DIFF, 'Which one is stressed at the front?', 'vehicle',
     [('suggest', 'sug-GEST, oO', 'a verb'), ('obey', 'o-BEY, oO', 'a verb'), ('denounce', 'de-NOUNCE, oO', 'a verb'),
      ('vehicle', 'VE-hi-cle, Ooo', 'a noun stressed at the front')]),
    ('JAMB 2018', _DIFF, 'Find where the big O falls. (JAMB 2006 asked the same.)', 'registration',
     [('ability', 'a-BIL-i-ty, oOoo', '-ity pulls the stress'), ('registration', 'reg-is-TRA-tion, ooOo', '-tion pulls the stress to the third syllable'),
      ('quadruplicate', 'quad-RU-pli-cate, oOoo', '-ate counts back three'), ('revivalist', 're-VI-val-ist, oOoo', 'follows re-VIVE')]),
    ('JAMB 2018', _DIFF, 'Find where the big O falls. (JAMB 2006 asked the same.)', 'represent',
     [('competent', 'COM-pe-tent, Ooo', 'front'), ('represent', 'rep-re-SENT, ooO', 'a verb: the strong last syllable takes the stress'),
      ('syllabus', 'SYL-la-bus, Ooo', 'front'), ('quality', 'QUAL-i-ty, Ooo', 'front')]),
    ('WAEC 2018', _DIFF, 'Is the first syllable a weak prefix?', 'amplify',
     [('attention', 'at-TEN-tion, oOo', '-tion pulls the stress'), ('amplify', 'AM-pli-fy, Ooo', '-ify counts back three, to the front'),
      ('alluring', 'al-LUR-ing, oOo', 'follows al-LURE'), ('important', 'im-POR-tant, oOo', 'heavy middle (r + t)')]),
    ('WAEC 2018', _DIFF, 'Two syllables or more: nouns front, verbs back.', 'interest',
     [('interest', 'IN-ter-est, Ooo', 'the only one stressed at the front'), ('revenge', 're-VENGE, oO', 'weak re-'),
      ('profess', 'pro-FESS, oO', 'a verb'), ('support', 'sup-PORT, oO', 'prefix double pp')]),
    ('WAEC 2018', _DIFF, 'Two syllables each: nouns front, verbs back.', 'concept',
     [('concept', 'CON-cept, Oo', 'the only noun'), ('control', 'con-TROL, oO', 'stays at the back as a noun or verb'),
      ('confess', 'con-FESS, oO', 'a verb'), ('confuse', 'con-FUSE, oO', 'a verb')]),
    ('WAEC 2018', _DIFF, 'Check the endings.', 'motionless',
     [('decision', 'de-CI-sion, oOo', '-sion pulls the stress'), ('incursion', 'in-CUR-sion, oOo', '-sion pulls the stress'),
      ('mutation', 'mu-TA-tion, oOo', '-tion pulls the stress'), ('motionless', 'MO-tion-less, Ooo', 'follows MO-tion; -less does not move it')]),
    ('WAEC 2018', _DIFF, 'Look for a French ending.', 'cartoon',
     [('cargo', 'CAR-go, Oo', 'a noun'), ('cater', 'CA-ter, Oo', 'the weak -er tail keeps it at the front'), ('cover', 'COV-er, Oo', 'weak -er tail'),
      ('cartoon', 'car-TOON, oO', '-oon takes the stress')]),
    ('WAEC 2017', _DIFF, 'Two syllables each: nouns front, verbs back.', 'courage',
     [('create', 'cre-ATE, oO', 'a two-syllable -ate verb, stressed at the back'), ('donate', 'do-NATE, oO', 'the same'),
      ('cement', 'ce-MENT, oO', 'back stress'), ('courage', 'COUR-age, Oo', 'a noun; -age is never stressed')]),
    ('WAEC 2017', _DIFF, 'Two syllables each: nouns front, verbs back.', 'harvest',
     [('defer', 'de-FER, oO', 'strong "ur" ending'), ('harvest', 'HAR-vest, Oo', 'the only one stressed at the front'),
      ('success', 'suc-CESS, oO', 'weak prefix'), ('extent', 'ex-TENT, oO', 'weak prefix')]),
    ('WAEC 2017', _DIFF, 'Two syllables each: nouns front, verbs back.', 'wardrobe',
     [('wardrobe', 'WARD-robe, Oo', 'a compound noun, stressed at the front'), ('prefer', 'pre-FER, oO', 'strong "ur" ending'),
      ('despite', 'de-SPITE, oO', 'weak de-'), ('review', 're-VIEW, oO', 'weak re-')]),
    ('WAEC 2014', _DIFF, 'Two syllables each: nouns front, verbs back.', 'elope',
     [('gobble', 'GOB-ble, Oo', 'the weak -le tail keeps it at the front'), ('failure', 'FAIL-ure, Oo', '-ure is weak'),
      ('goodness', 'GOOD-ness, Oo', '-ness does not move it'), ('elope', 'e-LOPE, oO', 'the only one stressed at the back')]),
    ('WAEC 2014', _DIFF, 'Look for a French ending.', 'career',
     [('ceiling', 'CEIL-ing, Oo', 'front'), ('yoghurt', 'YOG-hurt, Oo', 'front'), ('vanquish', 'VAN-quish, Oo', 'the weak -ish tail'),
      ('career', 'ca-REER, oO', '-eer takes the stress')]),
    ('WAEC 2014', _DIFF, 'Find where the big O falls.', 'catharsis',
     [('lexical', 'LEX-i-cal, Ooo', 'front'), ('interview', 'IN-ter-view, Ooo', 'front'), ('cardigan', 'CAR-di-gan, Ooo', 'light middle'),
      ('catharsis', 'ca-THAR-sis, oOo', 'heavy middle (r + s)')]),
    ('WAEC 2014', _DIFF, 'Find where the big O falls.', 'elevate',
     [('voracious', 'vo-RA-cious, oOo', '-ious pulls the stress'), ('congenial', 'con-GE-ni-al, oOoo', '-ial pulls the stress'),
      ('intestate', 'in-TES-tate, oOo', 'second syllable'), ('elevate', 'EL-e-vate, Ooo', '-ate counts back three, to the front')]),
    ('JAMB 2012', _FIRST, 'Look for the one that starts with a big O.', 'madam',
     [('madam', 'MAD-am, Oo', 'front stress'), ('eighteen', 'eigh-TEEN, oO', '-teen numbers stress the end'),
      ('invent', 'in-VENT, oO', 'a verb'), ('command', 'com-MAND, oO', 'back stress')]),
    ('JAMB 2012', _FIRST, 'Look for the one that starts with a big O.', 'mother',
     [('nineteen', 'nine-TEEN, oO', '-teen numbers stress the end'), ('mother', 'MOTH-er, Oo', 'front stress'),
      ('estate', 'es-TATE, oO', 'back stress'), ('announce', 'an-NOUNCE, oO', 'a verb')]),
    ('JAMB 2012', _FIRST, 'Noun front, verb back. (JAMB 2002 asked the same.)', 'export (noun)',
     [('commute', 'com-MUTE, oO', 'a verb'), ('import (verb)', 'im-PORT, oO', 'the verb is back-stressed'),
      ('intend', 'in-TEND, oO', 'a verb'), ('export (noun)', 'EX-port, Oo', 'the noun is front-stressed')]),
    ('JAMB 2008', _DIFF, 'Two syllables each: nouns front, verbs back.', 'bottom',
     [('distress', 'dis-TRESS, oO', 'weak dis-'), ('control', 'con-TROL, oO', 'back stress'), ('bottom', 'BOT-tom, Oo', 'the only one stressed at the front'),
      ('report', 're-PORT, oO', 'back stress as a noun or verb')]),
    ('JAMB 2008', _DIFF, 'Find where the big O falls.', 'revolution',
     [('original', 'o-RIG-i-nal, oOoo', 'second syllable'), ('deplorable', 'de-PLOR-a-ble, oOoo', 'follows de-PLORE'),
      ('ability', 'a-BIL-i-ty, oOoo', '-ity pulls the stress'), ('revolution', 'rev-o-LU-tion, ooOo', '-tion pulls the stress to the third syllable')]),
    ('JAMB 2008', _DIFF, 'Two syllables each: nouns front, verbs back.', 'exit',
     [('release', 're-LEASE, oO', 'weak re-'), ('exit', 'EX-it, Oo', 'the only one stressed at the front'),
      ('exchange', 'ex-CHANGE, oO', 'weak ex-'), ('explode', 'ex-PLODE, oO', 'a verb')]),
    ('JAMB 2008', _FIRST, 'Look for the one that starts with a big O.', 'bachelor',
     [('bachelor', 'BACH-e-lor, Ooo', 'front stress'), ('forget', 'for-GET, oO', 'a verb'), ('cement', 'ce-MENT, oO', 'back stress'),
      ('ago', 'a-GO, oO', 'weak a-')]),
    ('JAMB 2008', _FIRST, 'Look for the one that starts with a big O.', 'immunize',
     [('librarian', 'li-BRAR-i-an, oOoo', '-ian pulls the stress'), ('immunize', 'IM-mu-nize, Ooo', '-ize counts back three, to the front'),
      ('militia', 'mi-LI-tia, oOo', 'second syllable'), ('continuous', 'con-TIN-u-ous, oOoo', 'second syllable')]),
    ('JAMB 2008', _FIRST, 'Look for the one that starts with a big O.', 'literate',
     [('July', 'Ju-LY, oO', 'the month is back-stressed'), ('literate', 'LIT-er-ate, Ooo', 'front stress (-ate is weak here)'),
      ('august', 'au-GUST, oO', 'the adjective (grand); the month August is front-stressed'), ('oesophagus', 'oe-SOPH-a-gus, oOoo', 'second syllable')]),
    ('JAMB 2008', 'Choose the correct stress for "melodramatic" (stressed syllable in capitals).', '-ic pulls the stress to the syllable before it.',
     'melodraMAtic',
     [('MELodramatic', 'the first syllable', 'too far from -ic'), ('meLOdramatic', 'the second syllable', 'too far from -ic'),
      ('meloDRAmatic', 'the third syllable', 'that is the stress of DRA-ma, not of the -ic word'),
      ('melodraMAtic', 'mel-o-dra-MAT-ic', 'the syllable just before -ic')]),
    ('JAMB 2007', _FIRST, 'Look for the one that starts with a big O.', 'integral',
     [('intact', 'in-TACT, oO', 'back stress'), ('integral', 'IN-te-gral, Ooo', 'front stress'),
      ('negotiate', 'ne-GO-ti-ate, oOoo', 'second syllable'), ('about', 'a-BOUT, oO', 'weak a-')]),
    ('JAMB 2007', _FIRST, 'Look for the one that starts with a big O.', 'calendar',
     [('conduce', 'con-DUCE, oO', 'a verb'), ('renewal', 're-NEW-al, oOo', 'follows re-NEW'), ('calendar', 'CAL-en-dar, Ooo', 'front stress (a rule-breaker)'),
      ('reproduce', 're-pro-DUCE, ooO', 'the strong last syllable takes the stress')]),
    ('JAMB 2007', _FIRST, 'Look for the one that starts with a big O.', 'taxi',
     [('understand', 'un-der-STAND, ooO', 'end stress'), ('address', 'ad-DRESS, oO', 'British stress, noun and verb'),
      ('afternoon', 'af-ter-NOON, ooO', 'end stress'), ('taxi', 'TAX-i, Oo', 'front stress')]),
    ('JAMB 2007', _DIFF, 'Find where the big O falls.', 'superior',
     [('superior', 'su-PE-ri-or, oOoo', 'the only one stressed on the second syllable'), ('surcharge', 'SUR-charge, Oo', 'a noun'),
      ('slaughter', 'SLAUGH-ter, Oo', 'front'), ('Superman', 'SU-per-man, Ooo', 'front')]),
    ('JAMB 2007', _DIFF, 'Check the endings.', 'agriculture',
     [('education', 'ed-u-CA-tion, ooOo', '-tion pulls the stress'), ('individual', 'in-di-VID-u-al, ooOoo', '-ual pulls the stress'),
      ('agriculture', 'AG-ri-cul-ture, Oooo', 'the only one stressed at the front'), ('Cinderella', 'Cin-de-REL-la, ooOo', 'double l guards the strong vowel')]),
    ('JAMB 2007', _DIFF, 'Check the endings.', 'expedite',
     [('cigarette', 'cig-a-RETTE, ooO', '-ette takes the stress'), ('European', 'Eu-ro-PE-an, ooOo', 'stress on the third syllable'),
      ('entertain', 'en-ter-TAIN, ooO', 'end stress'), ('expedite', 'EX-pe-dite, Ooo', 'the only one stressed at the front')]),
    ('JAMB 2005', _DIFF, 'Find where the big O falls.', 'criticism',
     [('interpreter', 'in-TER-pre-ter, oOoo', 'second syllable'), ('impossible', 'im-POS-si-ble, oOoo', 'second syllable'),
      ('remarkable', 're-MARK-a-ble, oOoo', 'follows re-MARK'), ('criticism', 'CRIT-i-cism, Oooo', 'the only one stressed at the front')]),
    ('JAMB 2005', _DIFF, 'Two syllables each: nouns front, verbs back.', 'knowledge',
     [('impound', 'im-POUND, oO', 'a verb'), ('subject (verb)', 'sub-JECT, oO', 'the verb is back-stressed'),
      ('canoe', 'ca-NOE, oO', 'back stress'), ('knowledge', 'KNOW-ledge, Oo', 'the only one stressed at the front')]),
    ('JAMB 2004', _DIFF, 'Which one is stressed at the back?', 'result',
     [('rarity', 'RAR-i-ty, Ooo', 'front'), ('famous', 'FA-mous, Oo', 'front'), ('result', 're-SULT, oO', 'weak re-, back stress'),
      ('taxi', 'TAX-i, Oo', 'front')]),
    ('JAMB 2004', _FIRST, 'Look for the one that starts with a big O.', 'criticism',
     [('circulation', 'cir-cu-LA-tion, ooOo', '-tion pulls the stress'), ('eleven', 'e-LEV-en, oOo', 'second syllable'),
      ('impossible', 'im-POS-si-ble, oOoo', 'second syllable'), ('criticism', 'CRIT-i-cism, Oooo', 'front stress')]),
    ('JAMB 2004', _FIRST, 'Look for the one that starts with a big O.', 'bachelor',
     [('bachelor', 'BACH-e-lor, Ooo', 'front stress'), ('condemn', 'con-DEMN, oO', 'a verb'), ('afternoon', 'af-ter-NOON, ooO', 'end stress'),
      ('intact', 'in-TACT, oO', 'back stress')]),
    ('WAEC 2004', _DIFF, 'Check the endings.', 'orients',
     [('economic', 'ec-o-NOM-ic, ooOo', '-ic pulls the stress'), ('orients', 'O-ri-ents, Ooo', 'the only one stressed at the front'),
      ('orthopaedic', 'or-tho-PAE-dic, ooOo', '-ic pulls the stress'), ('photographic', 'pho-to-GRAPH-ic, ooOo', '-ic pulls the stress')]),
    ('JAMB 2002', _DIFF, 'Is the first syllable a weak prefix?', 'madam',
     [('convenient', 'con-VEN-i-ent, oOoo', 'second syllable'), ('madam', 'MAD-am, Oo', 'the only one stressed at the front'),
      ('embarrass', 'em-BAR-rass, oOo', 'double r guards the strong vowel'), ('contribute', 'con-TRIB-ute, oOo', 'second syllable')]),
    ('JAMB 2002', _DIFF, 'Two syllables or more: which one is stressed at the back?', 'success',
     [('success', 'suc-CESS, oO', 'the only one stressed at the back'), ('suffer', 'SUF-fer, Oo', 'the weak -er tail'),
      ('blackboard', 'BLACK-board, Oo', 'a compound noun'), ('calendar', 'CAL-en-dar, Ooo', 'front')]),
    ('JAMB 2002', _FIRST, 'Noun or verb?', 'comment',
     [('dismiss', 'dis-MISS, oO', 'a verb'), ('comment', 'COM-ment, Oo', 'front stress as a noun or verb'),
      ('intact', 'in-TACT, oO', 'back stress'), ('confuse', 'con-FUSE, oO', 'a verb')]),
    ('JAMB 2001', _FIRST, 'Look for the one that starts with a big O.', 'salon',
     [('resist', 're-SIST, oO', 'a verb'), ('salon', 'SA-lon, Oo', 'front stress in British English'),
      ('confirm', 'con-FIRM, oO', 'a verb'), ('intact', 'in-TACT, oO', 'back stress')]),
    ('JAMB 2001', _FIRST, 'Look for the one that starts with a big O.', 'competent',
     [('competent', 'COM-pe-tent, Ooo', 'front stress'), ('misread', 'mis-READ, oO', 'weak mis-'),
      ('resign', 're-SIGN, oO', 'a verb'), ('compel', 'com-PEL, oO', 'a verb')]),
    ('JAMB 2001', _DIFF, 'Two syllables each: which is stressed at the back?', 'July',
     [('classroom', 'CLASS-room, Oo', 'a compound noun'), ('programme', 'PRO-gramme, Oo', 'front'), ('July', 'Ju-LY, oO', 'the month is back-stressed'),
      ('brother', 'BROTH-er, Oo', 'front')]),
    ('JAMB 2001', _DIFF, 'Check the endings.', 'administrative',
     [('temperamental', 'tem-per-a-MEN-tal, oooOo', 'the stress is near the end'), ('administrative', 'ad-MIN-is-tra-tive, oOooo', 'the only one stressed on the second syllable'),
      ('circulation', 'cir-cu-LA-tion, ooOo', '-tion pulls the stress'), ('consideration', 'con-sid-er-A-tion, oooOo', '-tion pulls the stress')]),
    ('JAMB 2000', _DIFF, 'Find where the big O falls.', 'accelerate',
     [('integral', 'IN-te-gral, Ooo', 'front'), ('intimate', 'IN-ti-mate, Ooo', 'front'), ('discourse', 'DIS-course, Oo', 'a noun, front'),
      ('accelerate', 'ac-CEL-er-ate, oOoo', '-ate counts back three, to the second syllable')]),
    ('JAMB 1999', _DIFF, 'Check the endings.', 'Actualization',
     [('interlocutor', 'in-ter-LOC-u-tor, ooOoo', 'third syllable'), ('Opportunity', 'op-por-TU-ni-ty, ooOoo', '-ity pulls the stress'),
      ('Ambiguity', 'am-bi-GU-i-ty, ooOoo', '-ity pulls the stress'), ('Actualization', 'ac-tu-al-i-ZA-tion, ooooOo', '-tion pulls the stress to the fifth syllable')]),
]


def _ws_items(rows):
    out = []
    for exam, ask, step, ans, opts in rows:
        out.append((exam, ask + ': ' + ', '.join(o for o, _, _ in opts) + '.', step,
                    [(o, o == ans or o.startswith(ans + ' '), '%s: %s' % (form, why)) for o, form, why in opts]))
    return out


# "Choose the correct stress" questions: (exam, the right form, which syllables the four
# options stress, the rule that finds it). Built into options by _cap_items().
_WS_CAPS = [
    ('JAMB 2026', 'ser-en-DIP-i-ty', '0124', '-ity pulls the stress to the syllable just before it.'),
    ('JAMB 2025', 'SIM-i-lar-ly', '0123', 'Base word first: SIM-i-lar keeps its stress, and -ly never moves it.'),
    ('JAMB 2025', 'con-va-LES-cent', '0123', '-escent words stress -ES-, like ad-o-LES-cent.'),
    ('JAMB 2025', 'gram-MAR-i-an', '0123', '-ian pulls the stress to the syllable just before it.'),
    ('JAMB 2025', 'hos-pi-TAL-i-ty', '0123', '-ity pulls the stress to the syllable just before it.'),
    ('WAEC 2025', 'CU-mu-la-tive', '0123', 'Base word first: CU-mu-late, and -ative does not move the stress.'),
    ('WAEC 2025', 'con-ces-sion-AIRE', '0123', 'French -aire takes the stress itself, like mil-lion-AIRE.'),
    ('WAEC 2025', 'ap-a-THET-ic', '0123', '-ic pulls the stress to the syllable just before it.'),
    ('JAMB 2024', 'pro-duc-TIV-i-ty', '0123', '-ity pulls the stress to the syllable just before it.'),
    ('JAMB 2024', 'im-MU-ni-ty', '0123', '-ity pulls the stress to the syllable just before it.'),
    ('JAMB 2024', 'ra-di-o-AC-tive', '0134', 'The main stress follows AC-tive; ra-di-o- only adds weak syllables in front.'),
    ('JAMB 2024', 'em-BOD-i-ment', '0123', 'Base word first: em-BOD-y; em- is a weak prefix and -ment never moves the stress.'),
    ('JAMB 2024', 'dec-la-MA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('JAMB 2024', 'ded-i-CA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('JAMB 2024', 'in-FOR-ma-tive', '0123', 'Base word first: in-FORM; in- is weak and -ative does not move the stress.'),
    ('WAEC 2024', 'le-GU-mi-nous', '0123', '-inous counts back: the stress sits just before -i-nous.'),
    ('WAEC 2024', 'man-i-FES-to', '0123', 'A heavy middle (s + t) holds the stress.'),
    ('WAEC 2024', 'col-lo-CA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('WAEC 2024', 'de-PEN-da-ble', '0123', 'Base word first: de-PEND; -able never takes the stress.'),
    ('JAMB 2023', 'FLU-en-cy', '012', 'Base word first: FLU-ent; -cy never takes the stress.'),
    ('JAMB 2023', 'CAT-e-go-ry', '0123', 'Four-syllable -ory nouns usually stress the front: CAT-e-go-ry, TER-ri-to-ry.'),
    ('JAMB 2023', 'PRES-i-den-cy', '0123', 'Base word first: PRES-i-dent; -cy never takes the stress.'),
    ('JAMB 2021', 'bi-OG-ra-phy', '0123', '-graphy pulls the stress to the syllable just before it.'),
    ('JAMB 2021', 'suc-CESS-ful', '012', 'suc- is a weak prefix and -ful never takes the stress.'),
    ('JAMB 2021', 'de-MOC-ra-cy', '0123', '-cracy, like -graphy, pulls the stress to the syllable just before it.'),
    ('JAMB 2021', 'con-VEN-tion-al', '0123', 'Base word first: con-VEN-tion; -al does not move it here.'),
    ('WAEC 2021', 'AC-cu-ra-cy', '0123', 'Base word first: AC-cu-rate; -cy never takes the stress.'),
    ('WAEC 2021', 'con-se-QUEN-tial', '0123', '-tial pulls the stress to the syllable just before it.'),
    ('WAEC 2021', 'in-SEN-si-tive', '0123', 'Base word first: SEN-si-tive; in- is a weak prefix.'),
    ('WAEC 2021', 'bru-TAL-i-ty', '0123', '-ity pulls the stress to the syllable just before it.'),
    ('JAMB 2020', 'CAL-cu-la-tor', '0123', 'Base word first: CAL-cu-late; -or never takes the stress.'),
    ('JAMB 2020', 'ex-PEN-di-ture', '0123', 'Base word first: ex-PEND; ex- is a weak prefix.'),
    ('WAEC 2020', 'MEL-an-chol-y', '0123', 'A trick word with front stress: learn it as MEL-an-chol-y.'),
    ('WAEC 2020', 'in-flam-MA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('WAEC 2020', 'cal-cu-LA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('WAEC 2019', 'con-sti-TU-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('WAEC 2019', 'ex-TRAV-a-gant', '0123', 'ex- is a weak prefix; the stress falls on -TRAV-.'),
    ('WAEC 2019', 'in-TER-ro-gate', '0123', '-ate counts back three syllables: in-TER-ro-gate.'),
    ('WAEC 2019', 'cat-a-STROPH-ic', '0123', '-ic pulls the stress to the syllable just before it.'),
    ('WAEC 2019', 'pop-u-LA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('WAEC 2018', 'in-stal-LA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('WAEC 2018', 'un-WIL-ling-ness', '0123', 'Base word first: WIL-ling; un- and -ness are weak.'),
    ('WAEC 2018', 'ma-NIP-u-late', '0123', '-ate counts back three syllables: ma-NIP-u-late.'),
    ('JAMB 2017', 'PAL-a-ta-ble', '0123', 'Base word first: PAL-ate; -able never takes the stress.'),
    ('JAMB 2017', 'de-part-MEN-tal', '0123', 'Adding -al moves the stress: de-PART-ment becomes de-part-MEN-tal.'),
    ('WAEC 2017', 'in-sti-TU-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('WAEC 2017', 'in-DOC-tri-nate', '0123', '-ate counts back three syllables: in-DOC-tri-nate.'),
    ('JAMB 2016', 'in-of-FEN-sive', '0123', 'Base word first: of-FEN-sive; in- is a weak prefix.'),
    ('JAMB 2016', 'ob-li-GA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('JAMB 2014', 'val-e-DIC-to-ry', '0123', 'A heavy syllable (c + t) before -tory holds the stress.'),
    ('JAMB 2014', 'con-grat-u-LA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('JAMB 2014', 'con-SPIR-a-cy', '0123', 'Base word first: con-SPIRE; -acy does not move it.'),
    ('WAEC 2014', 'con-GLOM-er-ate', '0123', '-ate counts back three syllables: con-GLOM-er-ate.'),
    ('WAEC 2014', 'de-FEN-si-ble', '0123', 'Base word first: de-FEND; -ible never takes the stress.'),
    ('WAEC 2014', 'su-per-STI-tious', '0123', '-ious pulls the stress to the syllable just before it.'),
    ('WAEC 2014', 'bi-LAT-er-al', '0123', 'Base word first: LAT-er-al, with bi- added in front.'),
    ('WAEC 2014', 'GEN-er-al-ly', '0123', 'Base word first: GEN-er-al; -ly never moves the stress.'),
    ('JAMB 2012', 'de-mar-CA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('JAMB 2011', 'ter-mi-NA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('JAMB 2011', 'MED-i-ta-tive', '0123', 'Base word first: MED-i-tate; -ive does not move the stress.'),
    ('JAMB 2011', 'sug-GES-ti-ble', '0123', 'Base word first: sug-GEST; -ible never takes the stress.'),
    ('JAMB 2010', 'po-LIT-i-cal', '0123', '-ical pulls the stress to the syllable just before it.'),
    ('JAMB 2010', 'sat-is-FAC-to-ry', '0123', 'A heavy syllable (c + t) before -tory holds the stress.'),
    ('JAMB 2010', 'cap-TIV-i-ty', '0123', '-ity pulls the stress to the syllable just before it.'),
    ('JAMB 2009', 'cer-e-MO-ni-ous-ly', '0123', '-ious pulls the stress to the syllable just before it; -ly does not move it.'),
    ('JAMB 2009', 'un-der-STAND-a-ble', '0123', 'Base word first: un-der-STAND; -able never takes the stress.'),
    ('JAMB 2009', 'MAN-age-ment', '012', 'Base word first: MAN-age; -age and -ment never take the stress.'),
    ('JAMB 2008', 'xen-o-PHO-bi-a', '0123', '-ia pulls the stress to the syllable just before it.'),
    ('JAMB 2008', 'pho-TOG-ra-phy', '0123', '-graphy pulls the stress to the syllable just before it.'),
    ('JAMB 2007', 'as-so-ci-A-tion', '0134', '-tion pulls the stress to the syllable just before it: here that is the -a-.'),
    ('JAMB 2007', 'CAP-i-tal-ism', '0123', 'Base word first: CAP-i-tal; -ism never takes the stress.'),
    ('JAMB 2007', 'ad-VER-tise-ment', '0123', 'British stress is ad-VER-tise-ment (American English says AD-ver-tise-ment).'),
    ('JAMB 2006', 'ge-ne-AL-o-gy', '0123', '-logy pulls the stress to the syllable just before it.'),
    ('JAMB 2006', 'ca-THOL-i-cism', '0123', '-icism moves the stress one syllable on: CATH-o-lic becomes ca-THOL-i-cism.'),
    ('JAMB 2005', 'su-BUR-ban-ite', '0123', 'Base word first: su-BUR-ban; -ite never takes the stress.'),
    ('JAMB 2005', 'de-part-MEN-tal-ize', '0123', 'Base word first: de-part-MEN-tal; -ize does not move it.'),
    ('JAMB 2004', 'ex-POS-tu-late', '0123', '-ate counts back three syllables: ex-POS-tu-late.'),
    ('JAMB 2004', 'suf-FI-cien-cy', '0123', 'Base word first: suf-FI-cient; -cy never takes the stress.'),
    ('WAEC 1991', 'ec-o-NOM-ics', '0123', '-ic(s) pulls the stress to the syllable just before it.'),
    ('WAEC 1991', 'pho-TOG-ra-pher', '0123', 'Base word first: pho-TOG-ra-phy; -er never takes the stress.'),
    ('WAEC 2025', 'ef-FEM-i-nate', '0123', '-ate counts back three syllables: ef-FEM-i-nate.'),
    ('WAEC 2020', 'o-ver-WHELM-ing', '0123', 'Base word first: o-ver-WHELM; -ing never takes the stress.'),
    ('WAEC 2018', 'CIR-cum-stan-ces', '0123', 'Base word first: CIR-cum-stance; the plural ending never takes the stress.'),
    ('WAEC 2018', 'a-POL-o-gize', '0123', '-ise/-ize counts back three syllables: a-POL-o-gize.'),
    ('JAMB 2017', 'ju-DI-cia-ry', '0123', 'The stress sits just before -cia-ry, as in ju-DI-cial.'),
    ('WAEC 2017', 'cir-cum-STAN-tial', '0123', '-tial pulls the stress to the syllable just before it.'),
    ('JAMB 2016', 'dis-a-GREE-ment', '0123', 'Base word first: a-GREE; dis- is weak and -ment never moves the stress.'),
    ('JAMB 2015', 'ed-u-CA-tion', '0123', '-tion pulls the stress to the syllable just before it.'),
    ('JAMB 2005', 'ju-ris-PRU-dence', '0123', 'Base word first: PRU-dence; ju-ris- only adds weak syllables in front.'),
]

_SAME = 'Choose the word with the same stress pattern as'
_WS_MORE2 = [
    ('JAMB 2026', 'Which of these words is stressed on the second syllable', 'Two-syllable verbs stress the back; nouns stress the front.', 'require',
     [('require', 're-QUIRE, oO', 'a verb after the weak prefix re-'), ('table', 'TA-ble, Oo', 'a noun, front stress'),
      ('document', 'DOC-u-ment, Ooo', 'front stress'), ('window', 'WIN-dow, Oo', 'a noun, front stress')]),
    ('JAMB 2026', 'Which of these words has its main stress on the third syllable', 'Look for an ending that pulls the stress: -tion.', 'satisfaction',
     [('politics', 'POL-i-tics, Ooo', 'front stress (only po-LIT-i-cal moves it)'), ('excellent', 'EX-cel-lent, Ooo', 'front stress'),
      ('interesting', 'IN-ter-est-ing, Oooo', 'front stress'), ('satisfaction', 'sat-is-FAC-tion, ooOo', '-tion pulls the stress to the third syllable')]),
    ('JAMB 2026', _FIRST, 'Check the endings: -ic pulls the stress; -eer takes it.', 'citizen',
     [('citizen', 'CIT-i-zen, Ooo', 'no pulling ending, so the front keeps the stress'), ('economic', 'ec-o-NOM-ic, ooOo', '-ic pulls the stress'),
      ('engineer', 'en-gi-NEER, ooO', '-eer takes the stress'), ('volunteer', 'vol-un-TEER, ooO', '-eer takes the stress')]),
    ('JAMB 2026', _FIRST, 'One family, different endings: the stress moves with the ending.', 'photograph',
     [('photograph', 'PHO-to-graph, Ooo', 'the base word: front stress'), ('photographic', 'pho-to-GRAPH-ic, ooOo', '-ic pulls the stress'),
      ('photographer', 'pho-TOG-ra-pher, oOoo', 'like pho-TOG-ra-phy'), ('geography', 'ge-OG-ra-phy, oOoo', '-graphy pulls the stress')]),
    ('JAMB 2023', 'Identify the option with a different stress pattern', 'Three of them start with a weak prefix.', 'reservoir',
     [('reservoir', 'RES-er-voir, Ooo', 'the only one with front stress'), ('contribute', 'con-TRIB-ute, oOo', 'the usual British stress'),
      ('importance', 'im-POR-tance, oOo', 'weak im-'), ('deposit', 'de-POS-it, oOo', 'weak de-')]),
    ('JAMB 2022', 'Identify the word that has the stress on the first syllable', 'Two syllables each: find the plain English noun.', 'table',
     [('hotel', 'ho-TEL, oO', 'a French word keeps its end stress'), ('esteem', 'es-TEEM, oO', 'the long "ee" at the end holds the stress'),
      ('police', 'po-LICE, oO', 'a French word keeps its end stress'), ('table', 'TA-ble, Oo', 'a plain noun, front stress')]),
    ('JAMB 2020', _DIFF, 'Three verbs start with com-, a weak prefix; find the noun.', 'column',
     [('commit', 'com-MIT, oO', 'a verb'), ('compare', 'com-PARE, oO', 'a verb'), ('complete', 'com-PLETE, oO', 'weak com-'),
      ('column', 'COL-umn, Oo', 'the only noun, front stress')]),
    ('WAEC 2017', _DIFF, 'Three of them start with a weak prefix.', 'interesting',
     [('conducive', 'con-DU-cive, oOo', 'weak con-'), ('impressive', 'im-PRES-sive, oOo', 'weak im-'), ('committee', 'com-MIT-tee, oOo', 'weak com-'),
      ('interesting', 'IN-ter-est-ing, Oooo', 'the only one with front stress')]),
    ('WAEC 2017', _DIFF, 'Three of them start with a weak prefix.', 'implement',
     [('important', 'im-POR-tant, oOo', 'weak im-'), ('rehearsal', 're-HEAR-sal, oOo', 'weak re-'),
      ('implement', 'IM-ple-ment, Ooo', 'the only one with front stress (the noun and the verb both start with IM-)'),
      ('condition', 'con-DI-tion, oOo', '-tion pulls the stress')]),
    ('WAEC 2014', _DIFF, 'Two syllables each. Look out for the trick spelling.', 'colonel',
     [('colonel', 'COL-onel, Oo', 'said "KER-nel": front stress'), ('routine', 'rou-TINE, oO', 'a French word keeps its end stress'),
      ('connive', 'con-NIVE, oO', 'a verb'), ('balloon', 'bal-LOON, oO', '-oon takes the stress')]),
    ('JAMB 2006', _SAME + ' apparent (ap-PAR-ent, oOo)', 'Find another oOo word.', 'arrested',
     [('arrested', 'ar-REST-ed, oOo', 'the same: the verb ar-REST plus -ed'), ('telephone', 'TEL-e-phone, Ooo', 'front stress'),
      ('paragraph', 'PAR-a-graph, Ooo', 'front stress'), ('appetite', 'AP-pe-tite, Ooo', 'front stress')]),
    ('JAMB 2006', _SAME + ' dovetail (DOVE-tail, Oo)', 'Find the other two-syllable word stressed at the front.', 'jargon',
     [('proviso', 'pro-VI-so, oOo', 'three syllables'), ('simplicity', 'sim-PLIC-i-ty, oOoo', '-ity pulls the stress'),
      ('jargon', 'JAR-gon, Oo', 'the same: a noun with front stress'), ('psychiatry', 'psy-CHI-a-try, oOoo', 'second-syllable stress')]),
    ('JAMB 2006', 'Choose the option that has stress on the first syllable', 'The noun of a noun-verb pair stresses the front.', 'insult (noun)',
     [('insult (noun)', 'IN-sult, Oo', 'a noun: front stress'), ('prepare', 'pre-PARE, oO', 'a verb'), ('provoke', 'pro-VOKE, oO', 'a verb'),
      ('pronounce', 'pro-NOUNCE, oO', 'a verb')]),
    ('JAMB 2006', 'Choose the option that has the stress on the first syllable', 'Verbs stress the back; find the noun.', 'madam',
     [('frequent (verb)', 'fre-QUENT, oO', 'the verb stresses the back'), ('mature', 'ma-TURE, oO', 'the long ending holds the stress'),
      ('madam', 'MAD-am, Oo', 'a noun: front stress'), ('convict (verb)', 'con-VICT, oO', 'the verb stresses the back')]),
    ('JAMB 2005', _SAME + ' refuse (noun: REF-use, Oo)', 'Find the other noun stressed at the front.', 'phantom',
     [('reform', 're-FORM, oO', 'weak re-'), ('intact', 'in-TACT, oO', 'weak in-'), ('obscure', 'ob-SCURE, oO', 'the long ending holds the stress'),
      ('phantom', 'PHAN-tom, Oo', 'the same: a noun with front stress')]),
    ('JAMB 2005', _SAME + ' downtrodden (DOWN-trod-den, Ooo)', 'Find the other Ooo word.', 'functional',
     [('downgrading', 'down-GRAD-ing, oOo', 'follows down-GRADE'), ('prescribing', 'pre-SCRIB-ing, oOo', 'weak pre-'),
      ('functional', 'FUNC-tion-al, Ooo', 'the same: follows FUNC-tion'), ('internal', 'in-TER-nal, oOo', 'weak in-')]),
    ('JAMB 2000', _SAME + ' enormous (e-NOR-mous, oOo)', 'Find the other oOo word.', 'solution',
     [('interest', 'IN-ter-est, Ooo', 'front stress'), ('solution', 'so-LU-tion, oOo', 'the same: -tion pulls the stress to the middle'),
      ('stupidly', 'STU-pid-ly, Ooo', 'front stress'), ('character', 'CHAR-ac-ter, Ooo', 'front stress')]),
    ('JAMB 2000', _SAME + ' honour (HON-our, Oo)', 'Find the other two-syllable word stressed at the front.', 'human',
     [('hotel', 'ho-TEL, oO', 'a French word keeps its end stress'), ('hyena', 'hy-E-na, oOo', 'three syllables'),
      ('human', 'HU-man, Oo', 'the same'), ('humane', 'hu-MANE, oO', 'the adjective with the long ending stresses the back')]),
    ('JAMB 2000', _SAME + ' quality (QUAL-i-ty, Ooo)', 'Find the other Ooo word.', 'bachelor',
     [('guarantee', 'guar-an-TEE, ooO', '-ee takes the stress'), ('accepted', 'ac-CEPT-ed, oOo', 'weak ac-'),
      ('bachelor', 'BACH-e-lor, Ooo', 'the same'), ('related', 're-LAT-ed, oOo', 'weak re-')]),
    ('JAMB 2000', _SAME + ' education (ed-u-CA-tion, ooOo)', 'Find the other ooOo word: an ending that pulls the stress to the third syllable.', 'economics',
     [('duplicity', 'du-PLIC-i-ty, oOoo', '-ity pulls the stress to the second'), ('economics', 'ec-o-NOM-ics, ooOo', 'the same: -ic pulls the stress'),
      ('elaborate', 'e-LAB-o-rate, oOoo', 'second-syllable stress'), ('conjectural', 'con-JEC-tur-al, oOoo', 'follows con-JEC-ture')]),
    ('JAMB 2000', 'Identify the word that has the stress on the second syllable', 'Find the two-syllable verb.', 'result',
     [('reproduce', 're-pro-DUCE, ooO', 'third-syllable stress'), ('always', 'AL-ways, Oo', 'front stress'),
      ('result', 're-SULT, oO', 'weak re-, stress on the second'), ('understand', 'un-der-STAND, ooO', 'third-syllable stress')]),
]


def _cap_items(rows):
    out = []
    for exam, form, pos, rule in rows:
        syl = form.split('-')
        ok = [n for n, x in enumerate(syl) if x.isupper()][0]
        opts = []
        for k in map(int, pos):
            f = '-'.join(x.upper() if n == k else x.lower() for n, x in enumerate(syl))
            box = ''.join('O' if n == k else 'o' for n in range(len(syl)))
            if k == ok:
                why = '%s: the main stress falls here.' % box
            elif k == len(syl) - 1:
                why = '%s: the ending -%s does not take the main stress.' % (box, syl[k].lower())
            else:
                why = '%s: the main stress is not on %s.' % (box, syl[k].upper())
            opts.append((f, k == ok, why))
        out.append((exam, 'Choose the correct stress for **%s**.' % ''.join(syl).lower(), rule, opts))
    return out


_Q['Word Stress'] = sorted(_Q['Word Stress'] + _ws_items(_WS_MORE) + _ws_items(_WS_MORE2) + _cap_items(_WS_CAPS),
                           key=lambda x: -int(x[0].split()[1]))
# ---- Vowels, Consonants, Rhymes: every past question in the bank ----------------
_AS_IN = {'iː': 'see', 'ɪ': 'sit', 'i': 'happy', 'e': 'bed', 'æ': 'cat', 'ʌ': 'cup', 'ɑː': 'car', 'ɒ': 'hot',
          'ɔː': 'law', 'ʊ': 'book', 'uː': 'food', 'ɜː': 'bird', 'ə': 'about', 'eɪ': 'day', 'aɪ': 'my',
          'ɔɪ': 'boy', 'aʊ': 'now', 'əʊ': 'go', 'ɪə': 'ear', 'eə': 'air', 'ʊə': 'tour', 'aʊə': 'flower',
          'aɪə': 'fire', 'p': 'pen', 'b': 'bat', 't': 'top', 'd': 'dog', 'k': 'kit', 'g': 'go', 'f': 'fan',
          'v': 'van', 'θ': 'thin', 'ð': 'this', 's': 'sun', 'z': 'zoo', 'ʃ': 'shoe', 'ʒ': 'measure',
          'tʃ': 'chin', 'dʒ': 'jam', 'h': 'hat', 'm': 'man', 'n': 'no', 'ŋ': 'sing', 'l': 'leg', 'r': 'red',
          'w': 'wet', 'j': 'yes', 'x': 'Scottish loch'}


def _like(c):
    """A plain hint for a sound: "the oo in food" style, by an example word."""
    if c == 'ph':
        return 'p and h said separately (up-hill)'
    if c == 's-k':
        return 's and k in separate syllables'
    return 'the sound in **%s**' % _AS_IN[c] if c in _AS_IN else '/%s/' % c


def _snd(c):
    if c == 'ph':
        return '/p/ + /h/'
    if c == 's-k':
        return '/s/ and /k/ in separate syllables'
    return '/%s/%s' % (c, ' (as in %s)' % _AS_IN[c] if c in _AS_IN else '')


def _sound_items(rows, title):
    kind = {'Vowels': 'vowel', 'Consonants': 'consonant'}.get(title)
    out = []
    for exam, sec, given, t, opts, cs, note in rows:
        if sec != title:
            continue
        odd = t.startswith('=')
        t = t.lstrip('=')
        tip = (' Watch out: %s.' % note.rstrip('.')) if note else ''
        if sec == 'Rhymes':
            if odd:
                q = 'Choose the word that does not rhyme with the others.'
                step = 'Rhyming words sound the same at the end when you say them. Find the one whose ending sounds different.'
            else:
                q = 'Choose the word that rhymes with **%s**.' % given
                step = 'Rhyming words sound the same at the end when you say them. Say **%s** and listen to its ending.' % given
            tip = (' Watch out: %s.' % note.rstrip('.')) if note else ''
        elif odd:
            q = 'Choose the word with a different %s sound from the others.' % kind
            step = 'Say all four words. Three share one sound; find the one that is different. Ignore the spelling.'
        elif given:
            q = 'Choose the word with the same %s sound as the underlined letter(s) in **%s**.' % (kind, given)
            step = ('Say **%s**: the underlined part sounds like %s. Find the option with the same sound. '
                    'Ignore the spelling.' % (given, _like(t)))
        else:
            q = 'Choose the word that contains the %s sound **/%s/**.' % (kind, t)
            step = '/%s/ is the sound in **%s**. Find the option with that sound. Ignore the spelling.' % (t, _AS_IN.get(t, t))
        items = []
        for o, c in zip(opts, cs):
            star = c.endswith('*')
            c = c.rstrip('*')
            if sec == 'Rhymes':
                if c == '-':
                    ok, why = False, 'is not a real word'
                elif odd:
                    ok = c != t
                    why = 'sounds different at the end' if ok else 'sounds like the others at the end'
                elif star:
                    ok, why = False, 'looks close, but see the Watch out in Step 1'
                else:
                    ok = c == t
                    why = ('sounds the same as %s at the end' % given) if ok else ('does not sound like %s at the end' % given)
            else:
                if odd:
                    ok = c != t
                    why = ('has a different sound (%s)' % _like(c)) if ok else 'has the same sound as the others'
                else:
                    ok = c == t
                    if c == '0':
                        why = 'the letter there is silent'
                    elif ok:
                        why = 'has the same sound'
                    else:
                        plain = re.sub(r'\[/?u\]', '', o).strip().lower()
                        why = 'has a different sound' + ('' if _AS_IN.get(c) == plain else ' (%s)' % _like(c))
            items.append((o, ok, '**%s** %s' % (re.sub(r'\[/?u\]', '', o), why)))
        out.append((exam, q, step + tip, items))
    return out


from utils.english_sounds_pq import ROWS as _SOUND_ROWS  # noqa: E402
for _t in ('Vowels', 'Consonants', 'Rhymes'):
    _Q[_t] = sorted(_Q[_t] + _sound_items(_SOUND_ROWS, _t), key=lambda x: -int(x[0].split()[1]))
from utils.english_bank_pq import ROWS as _BANK_ROWS  # noqa: E402
for _exam, _t, _q, _opts, _ok, _steps in _BANK_ROWS:
    _Q[_t].append((_exam, _q, list(_steps), [(o, n == _ok, '') for n, o in enumerate(_opts)]))
for _t in ('Concord', 'Basic Grammar', 'Synonyms', 'Antonyms', 'Sentence Interpretation'):
    _Q[_t] = sorted(_Q[_t], key=lambda x: -int(x[0].split()[1]))
PQ = _pq_all()
