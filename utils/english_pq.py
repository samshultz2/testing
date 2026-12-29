"""Additions to the ready-made Use of English notes (utils.english_notes):

- STRESS_EXTRA: strong and weak syllables, stress patterns written as O/o
  boxes, and the strong and weak forms of small words, put into the Word
  Stress notes after "What word stress is";
- PQ: real past questions from the bank worked step by step, put into each
  note before "Try these" (options are shuffled in the app, so answers are
  given in words, never by letter);
- SHORTCUTS: each note's quick routes and the same questions answered in
  seconds, shown in the Shortcuts tab (they live here in the code, so a
  teacher's own edits to a note never hide them).
"""

STRESS_EXTRA = r"""
## Strong and weak syllables
Every syllable in a word is either **strong** (stressed) or **weak** (unstressed).
- A **strong** syllable is **louder, longer and higher**, and its vowel keeps its full sound: the /eɪ/ in eduCAtion, the /ɒ/ in phoTOgraphy.
- A **weak** syllable is **quick and quiet**, and its vowel shrinks to a short, lazy sound: usually the **schwa /ə/** ("uh"), sometimes /ɪ/ or /ʊ/, or no vowel at all (a **syllabic consonant**: bottle /ˈbɒtl/, button /ˈbʌtn/).
- A word has **one main strong syllable**. Long words may also have a lighter second beat (**secondary stress**): ˌeduˈcation, ˌunderˈstand, ˌexamiˈnation. Dictionaries put **ˈ** before the main stress and **ˌ** before the secondary one.

| Word | Strong (S) and weak (w) | Sounds | Pattern |
|---|---|---|---|
| about | w-S: a-BOUT | /əˈbaʊt/ | oO |
| doctor | S-w: DOC-tor | /ˈdɒktə/ | Oo |
| banana | w-S-w: ba-NA-na | /bəˈnɑːnə/ | oOo |
| tomorrow | w-S-w: to-MOR-row | /təˈmɒrəʊ/ | oOo |
| Canada | S-w-w: CA-na-da | /ˈkænədə/ | Ooo |
| photograph | S-w-w: PHO-to-graph | /ˈfəʊtəɡrɑːf/ | Ooo |
| photographer | w-S-w-w: pho-TO-gra-pher | /fəˈtɒɡrəfə/ | oOoo |
| photographic | w-w-S-w: pho-to-GRA-phic | /ˌfəʊtəˈɡræfɪk/ | ooOo |
| education | w-w-S-w: e-du-CA-tion | /ˌedʒuˈkeɪʃn/ | ooOo |

Look at the **o** of photo-: strong /əʊ/ in PHOtograph, weak /ə/ in phoTOgrapher. The **same letter** changes its sound when its syllable goes from strong to weak, and this is how stress links to the vowel questions.

### 🧠 Remember
- 🧠 **Remember:** "**Strong is Loud and Long; weak is Quick and Quiet.**"
- 🧠 **Remember:** "**Schwa is the lazy 'uh' of a weak syllable**": a-BOUT, SO-fa, MO-ther, DOC-tor, CO-lour, SU-gar.

## Stress patterns as boxes (O = strong, o = weak)
Write a big **O** for the strong syllable and a small **o** for each weak one. Words with the **same boxes** have the same stress pattern; in "different stress pattern" questions the word with the odd boxes is the answer.
- **Oo:** TAble, DOCtor, MOney, REAson, RAdar, MEMber, BAsic, CREdit, PURpose, INjure, STUdent, REfuse (noun)
- **oO:** reLAX, beLIEVE, deCLARE, enJOY, hoTEL, exTRUDE, conCERN, reGAIN, caDET, deTER, conFESS, couTURE, gainSAY
- **Ooo:** ELegant, BEAUtiful, EXercise, ELephant, HARmony, QUALity, CANdidate, PRImary, PERtinent, PENitence
- **oOo:** eNIGma, reMEMber, perCENtage, aGREEment, disCOMfort, agGRESsive, disCOVer, deVELop
- **ooO:** enterTAIN, recomMEND, underSTAND, guaranTEE, volunTEER, employEE
- **oOoo:** phoTOgrapher, eCOnomy, aBILity, geOgraphy

### 🧠 Remember
- 🧠 **Remember:** "**Draw the boxes, spot the odd box.**" Count syllables first, then mark the big O.

## Strong and weak forms of small words
In a sentence, the small grammar words (a, an, the, and, but, of, to, for, at, from, can, was, were, have, has, them, us, some, than, that) are normally said in their **weak form**, with /ə/. The **content words** (nouns, main verbs, adjectives, adverbs) keep their strong syllables, so the sentence has a beat: "I CAN go to SCHOOL" sounds like "I kən GO tə SCHOOL".

| Word | Strong form | Weak form | Example (weak) |
|---|---|---|---|
| and | /ænd/ | /ən/, /n/ | bread and butter /bred n ˈbʌtə/ |
| can | /kæn/ | /kən/ | I can go /aɪ kən ˈɡəʊ/ |
| to | /tuː/ | /tə/ | go to school /ɡəʊ tə ˈskuːl/ |
| for | /fɔː/ | /fə/ | wait for me /ˈweɪt fə mi/ |
| of | /ɒv/ | /əv/ | a cup of tea /ə ˈkʌp əv ˈtiː/ |
| at | /æt/ | /ət/ | look at it /ˈlʊk ət ɪt/ |
| from | /frɒm/ | /frəm/ | a letter from Ada /frəm/ |
| was | /wɒz/ | /wəz/ | he was late /hi wəz ˈleɪt/ |
| them | /ðem/ | /ðəm/ | tell them /ˈtel ðəm/ |
| a / the | /eɪ/ / /ðiː/ | /ə/ / /ðə/ | a book, the book |

The **strong form** comes back when the small word is:
1. at the **end** of a sentence: "Where are you FROM?" /frɒm/; "Yes, I CAN." /kæn/;
2. **emphasised or contrasted**: "I CAN do it"; "to AND from";
3. **quoted**: "the word 'and'".
Negatives (can't, don't, isn't) are never weak.

### 🧠 Remember
- 🧠 **Remember:** "**Little words lie low; they stand up only at the end or when stressed.**"
- 🧠 **Remember:** emphatic stress puts a small word back into its **strong** form: "It's FOR you" /fɔː/.
"""

STRESS_EXTRA_EASY = r"""
### Strong and weak beats
- Every part of a word is **strong** (big, loud, long) or **weak** (small, quick, with a lazy "uh" sound).
- Draw it: **O** = strong, **o** = weak. TAble = **Oo**, hoTEL = **oO**, baNAna = **oOo**, BEAUtiful = **Ooo**.
- Small words in a sentence (and, to, of, for, can, was) are said **weak**: "bread 'n' butter", "a cup 'ə' tea". They turn strong at the end of a sentence or when stressed.
- 🧠 **Remember:** "**Strong is Loud and Long; weak is Quick and Quiet.**"
"""

PQ = {}
SHORTCUTS = {}

PQ['Word Stress'] = r"""
## Past questions, step by step
- JAMB 2026: Identify the word with a different stress pattern: table, relax, doctor, money.
  - **Step 1:** mark strong (O) and weak (o): TA-ble **Oo**, DOC-tor **Oo**, MO-ney **Oo**.
  - **Step 2:** re-LAX **oO** (a two-syllable verb, Rule 2).
  - **Answer:** **relax**.
- JAMB 2026: Different stress pattern: elegant, beautiful, entertain, exercise.
  - **Step 1:** EL-e-gant, BEAU-ti-ful, EX-er-cise are all **Ooo**.
  - **Step 2:** en-ter-TAIN is **ooO** (strong at the end).
  - **Answer:** **entertain**.
- WAEC 2025: Different stress pattern: maintenance, primary, enigma, candidate.
  - **Step 1:** MAIN-te-nance, PRI-ma-ry, CAN-di-date are strong at the front.
  - **Step 2:** e-NIG-ma is **oOo**: weak /ɪ/, strong /ɪɡ/, weak /ə/.
  - **Answer:** **enigma**.
- WAEC 2025: Different stress pattern: caution, mountain, creature, extrude.
  - **Step 1:** CAU-tion, MOUN-tain, CREA-ture are **Oo** (nouns).
  - **Step 2:** ex-TRUDE is a verb: **oO**.
  - **Answer:** **extrude**.
- WAEC 2025: Different stress pattern: declare, annoy, radar, believe.
  - **Step 1:** de-CLARE, an-NOY, be-LIEVE are verbs: **oO**.
  - **Step 2:** RA-dar is a noun: **Oo**.
  - **Answer:** **radar**.
- WAEC 2025: Different stress pattern: discover, pertinent, retrospect, penitence.
  - **Step 1:** PER-ti-nent, RET-ro-spect, PEN-i-tence: **Ooo**.
  - **Step 2:** dis-COV-er: the prefix dis- is weak, so **oOo**.
  - **Answer:** **discover**.
- WAEC 2025: Correct stress for "horizontal".
  - **Step 1:** four syllables: ho-ri-zon-tal.
  - **Step 2:** the strong one is the third: ho-ri-ZON-tal (the noun HOrizon moves its stress when -al is added).
  - **Answer:** **hor-i-ZON-tal**.
- WAEC 2024: Different stress pattern: couture, cowshed, forest, gadget.
  - **Step 1:** COW-shed (a compound noun), FOR-est, GAD-get: **Oo**.
  - **Step 2:** cou-TURE is French and keeps its stress at the end: **oO**.
  - **Answer:** **couture**.
- WAEC 2024: Different stress pattern: remember, harmony, percentage, agreement.
  - **Step 1:** re-MEM-ber, per-CEN-tage, a-GREE-ment are **oOo**.
  - **Step 2:** HAR-mo-ny is **Ooo**.
  - **Answer:** **harmony**.
- WAEC 2024: Different stress pattern: blossom, faucet, gainsay, bosom.
  - **Step 1:** BLOS-som, FAU-cet, BO-som are **Oo**.
  - **Step 2:** gain-SAY is a verb: **oO**.
  - **Answer:** **gainsay**.
- JAMB 2023: Same stress pattern as "student": propose, superb, refuse (noun), rebel (verb).
  - **Step 1:** STU-dent is **Oo**.
  - **Step 2:** pro-POSE, su-PERB and re-BEL (verb) are **oO**.
  - **Step 3:** RE-fuse (noun, rubbish) is **Oo** (Rule 3: noun on the first syllable).
  - **Answer:** **refuse (noun)**.
- JAMB 2022: Different stress pattern: embrace, suspect (verb), member, project (verb).
  - **Step 1:** em-BRACE, sus-PECT, pro-JECT: verbs, **oO**.
  - **Step 2:** MEM-ber: noun, **Oo**.
  - **Answer:** **member**.
- WAEC 2022: Different stress pattern: discomfort, aggressive, quality, depended.
  - **Step 1:** dis-COM-fort, ag-GRES-sive, de-PEN-ded: **oOo**.
  - **Step 2:** QUAL-i-ty: **Ooo**.
  - **Answer:** **quality**.
- WAEC 2021: Different stress pattern: innate, insane, injure, remind.
  - **Step 1:** in-NATE, in-SANE, re-MIND: **oO**.
  - **Step 2:** IN-jure: **Oo** (the in- here is part of the word, not a weak prefix).
  - **Answer:** **injure**.
"""

SHORTCUTS['Word Stress'] = r"""
## ⚡ Stress in seconds
- **Draw the boxes**: O = strong, o = weak. The word whose boxes differ is the "different pattern" answer.
- Two syllables: **noun or adjective → Oo** (TAble, RAdar); **verb → oO** (reLAX, deCLARE).
- Same spelling, two jobs: **REfuse** (noun) / **reFUSE** (verb); **PROject** / **proJECT**.
- Strong endings: -ee, -eer, -ese, -ique, -oon, -ette (employEE, couTURE-type French words stay at the back).
- Strong **just before** -tion, -ic, -ity, -ian, -ial, -ious, -logy, -graphy: eduCAtion, ecoNOmic, horiZONtal.
- Weak syllables have /ə/: a-BOUT, ba-NA-na. Small words (and, to, of, can) are weak inside a sentence and strong at the end.
- **-age never takes the stress**: VILlage, MESsage, and in British English GARage, MASsage too.
- **-ine said "een" is stressed** (magaZINE, maCHINE); **-ine said "in" is not** (MEDicine, FEMinine).
- **Heavy middle** (a long vowel, or two consonants after a short one, in the second-last syllable) takes the stress: a-GEN-da, e-NIG-ma. **Light middle** (short vowel + one consonant) passes it back: CA-na-da, HAR-mo-ny.
- Trick words: GOVernment, COMfortable, INteresting, adVERtisement, CHARacter, la-BOR-a-to-ry.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2026: table, relax, doctor, money → only verb → **relax**.
- ⚡ JAMB 2026: elegant, beautiful, entertain, exercise → only one strong at the end → **entertain**.
- ⚡ WAEC 2025: maintenance, primary, enigma, candidate → **enigma** (oOo).
- ⚡ WAEC 2025: caution, mountain, creature, extrude → verb → **extrude**.
- ⚡ WAEC 2025: declare, annoy, radar, believe → noun → **radar**.
- ⚡ WAEC 2025: discover, pertinent, retrospect, penitence → weak prefix → **discover**.
- ⚡ WAEC 2025: horizontal → **hor-i-ZON-tal**.
- ⚡ WAEC 2024: couture, cowshed, forest, gadget → French ending → **couture**.
- ⚡ WAEC 2024: remember, harmony, percentage, agreement → **harmony** (Ooo).
- ⚡ JAMB 2023: like "student" → **refuse (noun)**.
- ⚡ WAEC 2021: innate, insane, injure, remind → **injure**.
"""

PQ['Emphatic Stress'] = r"""
## Past questions, step by step
- JAMB 2026: The researcher ENTIRELY rejected the misleading conclusion.
  - **Step 1:** the stressed word is ENTIRELY: the speaker is correcting **how much** was rejected.
  - **Step 2:** the question must suggest a different amount and keep everything else.
  - **Step 3:** "completely", "fully", "wholly" mean the same as entirely, so they correct nothing.
  - **Answer:** **Did the researcher partly reject the misleading conclusion?**
- JAMB 2026: The witness PRECISELY described the sequence of events.
  - **Step 1:** PRECISELY is stressed: the point is **how** it was described.
  - **Step 2:** "accurately" and "exactly" agree with precisely; only the opposite needs correcting.
  - **Answer:** **Did the witness vaguely describe the sequence of events?**
- JAMB 2026: I will be at the meeting SOON.
  - **Step 1:** SOON is stressed: the time is being corrected.
  - **Step 2:** change only the time; "the shop" and "come to" change other words.
  - **Answer:** **Will I be at the meeting now?**
- JAMB 2024: His reign was noted for PEACE.
  - **Step 1:** PEACE is stressed: the speaker corrects **what** the reign was noted for.
  - **Answer:** **Was his reign noted for wealth?**
- WAEC 2024: The United States will host the next FIFA football competition.
  - **Step 1:** FIFA is stressed: the organiser is being corrected.
  - **Answer:** **Will the United States host the next CAF football competition?**
- JAMB 2001: YOUR sister should come with us tomorrow.
  - **Step 1:** YOUR is stressed: whose sister is being corrected.
  - **Step 2:** keep "sister"; change only the owner.
  - **Answer:** **Should my sister come with us tomorrow?**
"""

SHORTCUTS['Emphatic Stress'] = r"""
## ⚡ Emphatic stress in seconds
- The CAPITAL word is the **correction**. Pick the question that gets **only that word wrong** and keeps the rest.
- Stressed person → a different person; stressed verb → a different action; stressed time or place → a different time or place.
- A word that means the **same** as the stressed word (entirely = completely) corrects nothing: reject it.
- "Who …?" or "What …?" questions fit only when the stressed word is new information (TOOK OFF → "What did Lambusa do?").

## ⚡ Real past questions in seconds
- ⚡ JAMB 2026: ENTIRELY rejected → **partly**.
- ⚡ JAMB 2026: PRECISELY described → **vaguely**.
- ⚡ JAMB 2026: at the meeting SOON → **now**.
- ⚡ JAMB 2024: noted for PEACE → **wealth**.
- ⚡ WAEC 2024: next FIFA competition → **CAF**.
- ⚡ JAMB 2001: YOUR sister → **my sister**.
"""

PQ['Vowels'] = r"""
## Past questions, step by step
- WAEC 2025: Same vowel as the "o" in **money**: port, son, coney, bottle.
  - **Step 1:** money is /ˈmʌni/: the o is the short /ʌ/ of "cup".
  - **Step 2:** port /ɔː/, coney /əʊ/, bottle /ɒ/; son /sʌn/.
  - **Answer:** **son**.
- WAEC 2025: Same vowel as the "u" in **put**: fool, school, wool, cool.
  - **Step 1:** put is /pʊt/, the short /ʊ/ of "foot".
  - **Step 2:** fool, school, cool have the long /uː/.
  - **Answer:** **wool**.
- WAEC 2025: Same vowel as the "our" in **pour**: hour, how, favour, ore.
  - **Step 1:** pour is /pɔː/.
  - **Step 2:** hour /aʊə/, how /aʊ/, favour /ə/ (weak); ore /ɔː/.
  - **Answer:** **ore**.
- WAEC 2025: Same vowel as the "er" in **fern**: heart, merge, eureka, beryl.
  - **Step 1:** fern is /fɜːn/.
  - **Step 2:** heart /ɑː/; merge /mɜːdʒ/.
  - **Answer:** **merge**.
- WAEC 2025: Same vowel as the "e" in **crest**: goitre, breakfast, firm, wheat.
  - **Step 1:** crest has /e/ (as in "bed").
  - **Step 2:** the "ea" in breakfast is also /e/ (/ˈbrekfəst/).
  - **Answer:** **breakfast**.
- WAEC 2023: Same vowel as the "ure" in **pure**: favour, fur, furore, schwa.
  - **Step 1:** pure is /pjʊə/: the diphthong /ʊə/.
  - **Step 2:** furore /fjʊəˈrɔːri/ has the same /ʊə/; fur has /ɜː/.
  - **Answer:** **furore**.
"""

SHORTCUTS['Vowels'] = r"""
## ⚡ Vowels in seconds
- Say the **sound**, not the spelling: the "o" in money = the "u" in cup = /ʌ/; the "ea" in breakfast = /e/.
- Short /ʊ/: put, wool, good, foot. Long /uː/: fool, move, cruise.
- /ɜː/: fern, merge, firm, word, journey. /ɔː/: pour, ore, door, caught.
- In **weak** syllables most vowels become /ə/: the o in gorilla, the our in favour.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2025: m**o**ney → **son**.
- ⚡ WAEC 2025: p**u**t → **wool**.
- ⚡ WAEC 2025: p**our** → **ore**.
- ⚡ WAEC 2025: f**er**n → **merge**; f**a**te → **weight**; t**ie** → **bile**.
- ⚡ WAEC 2025: cr**e**st → **breakfast**; sh**ea**th → **beach**; th**ere** → **their**.
- ⚡ WAEC 2023: p**ure** → **furore**.
"""

PQ['Consonants'] = r"""
## Past questions, step by step
- WAEC 2025: Same consonant sound as the "ss" in **fissure**: erase, vision, unsure, feature.
  - **Step 1:** fissure is /ˈfɪʃə/: ss = /ʃ/.
  - **Step 2:** erase /z/, vision /ʒ/, feature /tʃ/; unsure /ʌnˈʃʊə/.
  - **Answer:** **unsure**.
- WAEC 2025: Same consonant sound as the "ch" in **orchid**: sceptre, skewer, sham, chagrin.
  - **Step 1:** orchid has ch = /k/.
  - **Step 2:** sceptre's sc = /s/, sham /ʃ/, chagrin /ʃ/; skewer starts with /sk/.
  - **Answer:** **skewer**.
- WAEC 2025: Same consonant sound as the "t" in **picture**: passion, castor, nation, lurch.
  - **Step 1:** picture is /ˈpɪktʃə/: t = /tʃ/.
  - **Answer:** **lurch** (/lɜːtʃ/).
- WAEC 2025: Same sound as the "b" in **laboratory**: thumb, subtle, debtor, dabble.
  - **Step 1:** the b is sounded /b/.
  - **Step 2:** thumb, subtle and debtor have a **silent** b.
  - **Answer:** **dabble**.
- WAEC 2025: Same sound as the "x" in **text**: kissed, west, fixed, risked.
  - **Step 1:** x = /ks/.
  - **Answer:** **fixed** (/fɪkst/).
- WAEC 2023: Same sound as the "th" in **then**: thaw, smooth, den, wealthy.
  - **Step 1:** then has the voiced /ð/.
  - **Step 2:** thaw and wealthy have voiceless /θ/.
  - **Answer:** **smooth**.
"""

SHORTCUTS['Consonants'] = r"""
## ⚡ Consonants in seconds
- **ch** has three sounds: /tʃ/ church, /k/ orchid, chemist, /ʃ/ chagrin, machine.
- **th**: voiced /ð/ then, smooth, father; voiceless /θ/ thaw, wealthy, thin.
- **Silent letters** never match a sounded one: b in thumb, debt, subtle; l in half, could, yolk; g in sign; h in honour.
- **ss / s / t / x**: fissure /ʃ/, vision /ʒ/, picture /tʃ/, visit /z/, text /ks/.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2025: fi**ss**ure → **unsure**.
- ⚡ WAEC 2025: or**ch**id → **skewer**; pic**t**ure → **lurch**.
- ⚡ WAEC 2025: la**b**oratory → **dabble**; **l**eft → **bulk**; **h**ack → **behaviour**.
- ⚡ WAEC 2025: te**x**t → **fixed**; vi**s**it → **easy**.
- ⚡ WAEC 2025: /dʒ/ → **suggest**.
- ⚡ WAEC 2023: **th**en → **smooth**; si**gn** → **fawn**.
"""

PQ['Rhymes'] = r"""
## Past questions, step by step
- WAEC 2025: Rhymes with **tie**: hay, high, claim, dim.
  - **Step 1:** tie is /taɪ/: the rhyme part is /aɪ/.
  - **Step 2:** high is /haɪ/.
  - **Answer:** **high**.
- WAEC 2025: Rhymes with **tern**: born, earn, fan, birth.
  - **Step 1:** tern is /tɜːn/: rhyme part /ɜːn/.
  - **Step 2:** birth has /ɜːθ/ (wrong ending); earn /ɜːn/.
  - **Answer:** **earn**.
- WAEC 2025: Rhymes with **fear**: wore, there, deer, care.
  - **Step 1:** fear is /fɪə/.
  - **Step 2:** there and care are /eə/; deer is /dɪə/.
  - **Answer:** **deer**.
- WAEC 2025: Rhymes with **mother**: other, smoothen, smoulder, murder.
  - **Step 1:** mother is /ˈmʌðə/: from the strong vowel, /ʌðə/.
  - **Answer:** **other** (/ˈʌðə/).
"""

SHORTCUTS['Rhymes'] = r"""
## ⚡ Rhymes in seconds
- Rhyme = same sound **from the strong vowel to the end**. The first consonant does not matter.
- Spelling lies: tie – high – buy; fear – deer – here; tern – earn – fern.
- Two-syllable words: match the strong syllable and the weak one after it: MOther – Other; QUICKen – CHICKen.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2025: tie → **high**.
- ⚡ WAEC 2025: tern → **earn**.
- ⚡ WAEC 2025: fear → **deer**.
- ⚡ WAEC 2025: mother → **other**.
- ⚡ WAEC 1991: quicken → **chicken**.
"""

PQ['Basic Grammar'] = r"""
## Past questions, step by step
- WAEC 2025: The principal corrected no one else but ______.
  - **Step 1:** "but" here means "except", a preposition.
  - **Step 2:** a pronoun after a preposition takes the object form.
  - **Answer:** **me**.
- WAEC 2025: John should be through with his work, ______?
  - **Step 1:** the statement is positive with the helper "should".
  - **Step 2:** a positive statement takes a negative tag with the same helper and pronoun.
  - **Answer:** **shouldn't he**.
- WAEC 2025: The couple ______ their first child when I entered college.
  - **Step 1:** "when I entered college" is a past point.
  - **Step 2:** something not yet done **before** a past point takes the past perfect.
  - **Answer:** **hadn't had**.
- WAEC 2025: Professor John leads the ______ committee to review the new book.
  - **Step 1:** a number joined to a noun before another noun is a compound adjective.
  - **Step 2:** the noun in a compound adjective stays singular, with no 's.
  - **Answer:** **fifty-man**.
- WAEC 2025: The footballers have been practising ______.
  - **Step 1:** order of adverbials: **manner, place, time**.
  - **Answer:** **hard in the stadium all morning**.
- JAMB 2024: My uncle is not sure ____ the strange guests were.
  - **Step 1:** the gap is the complement of "were" in an embedded question about people.
  - **Step 2:** after "be", the subject form is used.
  - **Answer:** **who**.
- JAMB 2026: The manager would rather that his secretary ____ the confidential documents immediately.
  - **Step 1:** "would rather (that)" + a new subject takes the past form for a present or future wish.
  - **Answer:** **destroyed**.
"""

SHORTCUTS['Basic Grammar'] = r"""
## ⚡ Grammar in seconds
- After a preposition (but = except, between, for, with) → **me, him, her, us, them**.
- Tag questions: positive → negative tag, same helper: should → shouldn't he; is → isn't it; has → hasn't she.
- Earlier past before a past point → **had + past participle**.
- Number + noun before a noun → singular: a **fifty-man** committee, a **ten-year-old** boy.
- Adverb order: **Manner, Place, Time** ("Men Play Tennis"): hard in the stadium all morning.
- would rather + subject + **past** form: I'd rather you **went**.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2025: no one else but ___ → **me**.
- ⚡ WAEC 2025: should be through, ___? → **shouldn't he**.
- ⚡ WAEC 2025: ___ their first child when I entered college → **hadn't had**.
- ⚡ WAEC 2025: the ___ committee → **fifty-man**.
- ⚡ WAEC 2025: practising ___ → **hard in the stadium all morning**.
- ⚡ WAEC 2025: charged ___ murder → **charged with**; to ___ the inferno → **put out**.
- ⚡ JAMB 2024: not sure ___ the guests were → **who**.
- ⚡ JAMB 2026: would rather that his secretary ___ → **destroyed**.
"""

PQ['Concord'] = r"""
## Past questions, step by step
- JAMB 2006: The police claim that a number of stolen cars ______ recovered.
  - **Step 1:** "a number of" means "many", so the subject is plural.
  - **Step 2:** plural subject → plural verb; the passive needs "been", not "being".
  - **Answer:** **have been**.
  - **Watch out:** "**the** number of" is singular: "The number of stolen cars **has** risen."
- JAMB 1994: A range of options ______ available to the political parties during the recently concluded elections.
  - **Step 1:** the head of the subject is "range" (singular); "of options" only describes it.
  - **Step 2:** "recently concluded" points to the past.
  - **Answer:** **was made**.
"""

SHORTCUTS['Concord'] = r"""
## ⚡ Concord in seconds
- Find the **head noun** and ignore the "of …" phrase: a range of options **was**; the box of pens **is**.
- **A** number of = plural (**are**); **the** number of = singular (**is**).
- Each, every, either, neither, everyone, nobody → singular.
- as well as, together with, along with → follow the **first** subject: The teacher, as well as the pupils, **is** here.
- Either … or / neither … nor → the verb agrees with the **nearer** subject.
- News, mathematics, physics → singular; police, cattle, people, scissors, trousers → plural.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2006: a number of stolen cars ___ recovered → **have been**.
- ⚡ JAMB 1994: a range of options ___ available → **was made**.
"""


# ---------------------------------------------------------------------------
# Three new notes: Sentence Interpretation, Synonyms, Antonyms.
NEW_FULL = {}
NEW_EASY = {}

NEW_FULL['Sentence Interpretation'] = r"""
## What the question tests
You are given a sentence (often with an idiom or a tricky structure) and asked what it **means**. The right option says the same thing in plain words; the wrong ones add, exaggerate or reverse something.

## Never-fail method: Read, Rephrase, Remove
1. **Read** the whole sentence and spot the key part (an idiom, a condition, a negative word, a comparison).
2. **Rephrase** it in your own plain words before you look at the options.
3. **Remove** options that say more than the sentence (too strong), less, or the opposite.
- 🧠 **Remember:** "**Same meaning, no extras.**"

## Idioms that come up again and again
- keep one's nose clean: stay out of trouble · jump the gun: start too soon · under a cloud: under suspicion · cut the ground from under someone's feet: ruin their plans · a good head on one's shoulders: sensible · cock one's ears: listen with rapt attention
- bury the hatchet: make peace · let the cat out of the bag: reveal a secret · spill the beans: tell a secret · burn the candle at both ends: overwork · a wet blanket: a person who spoils fun · get cold feet: become afraid to act
- take the bull by the horns: face a problem boldly · beat about the bush: avoid the point · a storm in a teacup: a big fuss over a small matter · bite the bullet: accept something painful · by the skin of one's teeth: only just
- at sixes and sevens: confused, disorganised · a white elephant: costly and useless · the last straw: the final problem that makes one give up · face the music: accept punishment · kick the bucket: die
- a red-letter day: a special, happy day · in the same boat: in the same difficulty · turn over a new leaf: change for the better · throw in the towel: give up · sit on the fence: refuse to take sides
- hit the nail on the head: say exactly the right thing · a dark horse: a person with hidden ability · cry wolf: raise a false alarm · blow one's own trumpet: boast · the black sheep: the family member who brings shame
- foot the bill: pay · call it a day: stop work · pass the buck: shift blame · on cloud nine: very happy · see eye to eye: agree · a bed of roses: an easy life · eat humble pie: admit one was wrong · bear the brunt: suffer the worst part
- 🧠 **Remember:** idioms are **pictures**. See the picture, then ask what it means for people: a gun jumped before the shot → started **too soon**.

## Traps
- **The literal trap:** "cock their ears" is not about ears hurting; it means listening closely.
- **The exaggeration trap:** "surpassed in numerical strength" means **fewer in number**, not "much weaker": number means count, not power.
- **The half-meaning trap:** "a good head on her shoulders" means **sensible**, not just "thinks fast" or "well-behaved".
"""

NEW_EASY['Sentence Interpretation'] = r"""
## In one minute
- Say the sentence in your **own plain words** first, then find the option that says exactly that.
- Throw away options that add something, go too far, or say the opposite.

=== Step: Hidden meanings in the grammar ===

## Grammar that hides a NO
- "**Had I known …**", "**If he had studied …**", "**He could have passed**" → it did **not** happen.
- "**Too tired to walk**" → cannot walk. "**Anything but rich**" → poor. "**Little did he know**" → he did not know.
- "**No sooner … than**", "**hardly … when**" → straight after.

### 🧠 Remember
- "**Had means it didn't.**"
- "**Few is a frown, a few is a smile.**"

=== Step: Idioms are pictures ===

## Picture the idiom
- jump the gun → a runner goes before the shot → **too soon**.
- under a cloud → in shadow → **under suspicion**.
- keep your nose clean → don't get dirty → **stay out of trouble**.
- a good head on her shoulders → **sensible**.
- cock your ears → like a dog listening → **rapt attention**.

### 🧠 Remember
- "**See the picture, then say what it means for people.**"
"""

NEW_FULL['Synonyms'] = r"""
## What the question tests
Choose the option **nearest in meaning** to the underlined word **as it is used in the sentence**. The meaning in the sentence beats the dictionary's first meaning.

## Never-fail method: Charge, Swap, Check
1. **Charge:** is the underlined word **positive (+)** or **negative (−)** in this sentence? Cross out options with the wrong charge.
2. **Swap:** put each remaining option into the sentence in place of the underlined word. The sentence must keep its meaning.
3. **Check:** same part of speech and same form (a verb for a verb, past for past, plural for plural).
- 🧠 **Remember:** "**Charge, Swap, Check.**"

## Roots that unlock hard words
- **bene-/ben-** good (benefit, benevolent) · **mal-** bad (malice, malnourished) · **mis-** wrong (misguided)
- **ante-** before (antenatal) · **post-** after (postpone) · **pre-** before (predict) · **circum-** around (circumvent)
- **contra-/anti-** against (contradict, antidote) · **omni-** all (omnipotent) · **magn-** great (magnify) · **-cide** kill (pesticide)
- **phil-** love (philanthropist) · **mono-** one · **bi-** two · **poly-** many · **chron-** time (chronic) · **graph-** write
- **aud-** hear (audible) · **vid-/vis-** see (visible) · **spec-** look (spectator) · **dict-** say (predict) · **loqu-** talk (eloquent)
- **port-** carry · **ject-** throw (reject) · **rupt-** break (erupt) · **cred-** believe (credible) · **voc-** call (vocal)
- **ver-** truth (verify) · **mort-** death (mortal) · **viv-/vit-** life (vivid, vital) · **ambi-** both (ambiguous) · **hyper-** over · **hypo-** under
- 🧠 **Remember:** "**Break the word into its parts and the meaning falls out.**"

## Look-alike words examiners use as traps
- **ingenious** (clever) vs **ingenuous** (innocent, naive). 🧠 "**ingeNIOUS has a geNIUS; ingenUOUS is Unsuspecting.**"
- **eminent** (famous) vs **imminent** (about to happen). 🧠 "**EMinent = Excellent; IMminent = IMmediate.**"
- **complement** (completes) vs **compliment** (praise). 🧠 "**ComplEment complEtes; complIment: I like you.**"
- **stationary** (not moving) vs **stationery** (paper, pens). 🧠 "**stationAry = At rest; stationEry = Envelopes.**"
- **principal** (head, main) vs **principle** (rule). 🧠 "**The principAL is your PAL; a principLE is a ruLE.**"
- **credible** (believable) vs **credulous** (believes too easily). **elicit** (draw out) vs **illicit** (illegal: 🧠 "**ILLicit is ILLegal**").
- **continual** (again and again) vs **continuous** (without a break). **economic** (of the economy) vs **economical** (saving money).
- **disinterested** (fair, unbiased) vs **uninterested** (bored). **prescribe** (order) vs **proscribe** (ban). **imply** (hint) vs **infer** (conclude).

## Traps
- An option that is related but **not the same** (escalated → "rose" is too narrow; the demonstration **developed** into a riot).
- An option of the wrong **degree**: "dislike" is not "hate".
- A look-alike word: ingenuous is not ingenious.
"""

NEW_EASY['Synonyms'] = r"""
## In one minute
- Find the word that means the **same as the underlined word in this sentence**.
- Put each option into the sentence: the right one keeps the meaning.

=== Step: Charge, Swap, Check ===

## Three quick moves
1. **Charge:** good word or bad word here? Cross out the wrong kind.
2. **Swap:** read the sentence with each option.
3. **Check:** same kind of word and same form.

### 🧠 Remember
- "**Charge, Swap, Check.**"

=== Step: Look-alike traps ===

## Words that look alike but are not
- ingeNIOUS = clever (has a geNIUS); ingenUOUS = innocent.
- EMinent = Excellent (famous); IMminent = IMmediate (about to happen).
- stationAry = At rest; stationEry = Envelopes and paper.
- principAL = your PAL (head); principLE = a ruLE.

### 🧠 Remember
- "**Break the word into parts: bene = good, mal = bad, pre = before, post = after.**"
"""

NEW_FULL['Antonyms'] = r"""
## What the question tests
Choose the option **most nearly opposite** in meaning to the underlined word **as used in the sentence**. Often the option must also **fit a gap** in the same sentence.

## Never-fail method: Mean, Flip, Fit
1. **Mean:** say what the underlined word means here.
2. **Flip:** think of its opposite **before** you read the options.
3. **Fit:** the opposite must fit the sentence and be the same kind of word.
- 🧠 **Remember:** "**Mean, Flip, Fit.**"
- 🧠 **Remember:** "**The synonym is the bait.**" There is almost always an option that means the **same** (indigenes for natives, naive for ingenuous). It is the trap, never the answer.

## Opposites made with prefixes
- un- (unhappy), dis- (dishonest), non- (non-violent), mis- (misuse)
- in- (incomplete), and its spelling twins: **il-** before l (illegal, illogical), **ir-** before r (irregular, irrelevant), **im-** before b, m, p (imbalance, immature, impossible).
- 🧠 **Remember:** "**L takes IL, R takes IR, and B, M, P take IM.**"
- Swapping prefixes: ascend – descend, include – exclude, import – export, benevolent – malevolent, optimist – pessimist, increase – decrease.

## Opposite pairs that keep coming back
- acquitted / discharged – convicted / remanded · condone – condemn · commend – condemn · permit – forbid
- frugal – extravagant · verbose – concise · timid – bold · transparent – opaque · obscure – prominent
- ephemeral / transient – permanent · scarce – abundant · amateur / novice – professional / expert
- deliberate – accidental · gregarious – reclusive · lethargic – energetic · meticulous – careless
- augment – diminish · candid – evasive · docile – unruly · enthusiastic – apathetic · hostile – friendly
- zenith – nadir · wax – wane · fundamental – advanced · natives – foreigners · ingenuous (naive) – artful, clever
- 🧠 **Remember:** learn opposites in **pairs**, never one word alone.

## Traps
- **The synonym bait** (see above).
- **Wrong kind of word:** an adjective cannot answer for a verb.
- **A gap that must make sense:** "The driver was discharged while the car owner was ___ for fraud": the opposite of discharged that fits "for fraud" is **remanded**.
"""

NEW_EASY['Antonyms'] = r"""
## In one minute
- Find the word that means the **opposite** of the underlined word in this sentence.
- Think of the opposite **before** reading the options.

=== Step: Mean, Flip, Fit ===

## Three quick moves
1. **Mean:** what does the word mean here?
2. **Flip:** what is its opposite?
3. **Fit:** does that opposite fit the sentence?

### 🧠 Remember
- "**The synonym is the bait.**" One option always means the same: never pick it.

=== Step: Opposites made with prefixes ===

## Prefixes that make opposites
- un-, dis-, non-, mis-, in-; **il-** before l (illegal), **ir-** before r (irregular), **im-** before b, m, p (impossible).
- Swap prefixes: ascend – descend, include – exclude, benevolent – malevolent.

### 🧠 Remember
- "**L takes IL, R takes IR, and B, M, P take IM.**"
- Learn opposites in pairs: condone – condemn, frugal – extravagant, zenith – nadir.
"""

PQ['Sentence Interpretation'] = r"""
## Past questions, step by step
- WAEC 2025: Mother always tells me to keep my nose clean.
  - **Step 1:** picture it: a clean nose has not been poked into dirt.
  - **Step 2:** for people: keep away from wrongdoing.
  - **Answer:** **she tells me to stay out of trouble**.
- WAEC 2025: One of the athletes was disqualified because she jumped the gun.
  - **Step 1:** a runner who moves before the starting gun.
  - **Step 2:** "without permission" and "hurriedly" are not the point; the timing is.
  - **Answer:** **she started too soon**.
- WAEC 2025: The accountant has been under a cloud since the fraud scandal.
  - **Step 1:** a cloud brings shadow: people doubt him.
  - **Answer:** **the accountant is under suspicion**.
- WAEC 2025: You can see clearly that we are surpassed in numerical strength.
  - **Step 1:** "numerical strength" is about **number**.
  - **Step 2:** "surpassed" = the others have more.
  - **Answer:** **we are fewer than they are** ("much weaker" goes beyond the sentence).
- WAEC 2025: Revealing that information will cut the ground from under my feet.
  - **Step 1:** take away the ground you stand on → you fall.
  - **Answer:** **it will ruin my plans**.
- WAEC 2025: She has a good head on her shoulders.
  - **Answer:** **she is sensible**.
- WAEC 2025: The students cocked their ears at the principal's speech.
  - **Answer:** **they listened with rapt attention**.
"""

SHORTCUTS['Sentence Interpretation'] = r"""
## ⚡ Interpretation in seconds
- Rephrase in plain words first; pick the option that says **exactly that**, no more.
- Had / if … had / could have → it did **not** happen. Too … to → cannot. Anything but → not at all.
- Idioms are pictures: see it, then say what it means for people.
- Numbers mean **count**, not power; "a good head" means **sensible**.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2025: keep my nose clean → **stay out of trouble**.
- ⚡ WAEC 2025: jumped the gun → **started too soon**.
- ⚡ WAEC 2025: under a cloud → **under suspicion**.
- ⚡ WAEC 2025: surpassed in numerical strength → **fewer than they are**.
- ⚡ WAEC 2025: cut the ground from under my feet → **ruin my plans**.
- ⚡ WAEC 2025: a good head on her shoulders → **sensible**; cocked their ears → **rapt attention**.
"""

PQ['Synonyms'] = r"""
## Past questions, step by step
- WAEC 2009: What was meant to be a peaceful demonstration escalated into a riot.
  - **Step 1:** charge: negative (peaceful became violent).
  - **Step 2:** swap: "developed into a riot" keeps the meaning; "rose into a riot" and "elevated into a riot" do not read well.
  - **Answer:** **developed**.
- WAEC 2018: He was such a brilliant footballer!
  - **Step 1:** charge: positive, about a footballer's play.
  - **Step 2:** "intelligent" is about the mind and "dazzling" about looks; for a footballer, brilliant means very good at the game.
  - **Answer:** **a skilful** footballer.
"""

SHORTCUTS['Synonyms'] = r"""
## ⚡ Synonyms in seconds
- **Charge, Swap, Check**: right charge (+ or −), reads well in the sentence, same kind of word.
- Meaning in the sentence beats the dictionary's first meaning.
- Look-alikes: ingeNIOUS = clever, ingenUOUS = naive; EMinent = famous, IMminent = about to happen.

## ⚡ Real past questions in seconds
- ⚡ WAEC 2009: escalated into a riot → **developed**.
- ⚡ WAEC 2018: a brilliant footballer → **a skilful** one.
"""

PQ['Antonyms'] = r"""
## Past questions, step by step
- JAMB 2025: The natives were allowed to stay.
  - **Step 1:** mean: natives = people born in the place.
  - **Step 2:** flip: people from another country.
  - **Step 3:** "indigenes" means the same: the bait.
  - **Answer:** **foreigners**.
- JAMB 2018: The driver was discharged while the car owner was ___ for fraud.
  - **Step 1:** discharged = set free.
  - **Step 2:** the opposite that fits "for fraud": kept in custody.
  - **Answer:** **remanded**.
- WAEC 2018: After grasping the fundamental aspects of his job, Kwesi had to cope with more ___ procedures.
  - **Step 1:** fundamental = basic.
  - **Step 2:** the opposite of basic that fits "procedures".
  - **Answer:** **advanced**.
- JAMB 2010: Her ingenuous smile drew our attention.
  - **Step 1:** ingenuous = innocent, naive (not ingenious!).
  - **Step 2:** "naive" is the bait; the opposite is knowing, artful.
  - **Answer:** **clever**.
"""

SHORTCUTS['Antonyms'] = r"""
## ⚡ Antonyms in seconds
- **Mean, Flip, Fit**: know the meaning, think of the opposite first, check it fits.
- The option that means the **same** is the bait.
- il- before l, ir- before r, im- before b/m/p.

## ⚡ Real past questions in seconds
- ⚡ JAMB 2025: natives → **foreigners** (indigenes is the bait).
- ⚡ JAMB 2018: discharged … ___ for fraud → **remanded**.
- ⚡ WAEC 2018: fundamental → **advanced**.
- ⚡ JAMB 2010: ingenuous → **clever** (naive is the bait).
"""
