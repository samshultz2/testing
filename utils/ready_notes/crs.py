"""Ready-made CRS (Christian Religious Studies) notes, by the coded JAMB
syllabus's topics (data/jamb_syllabi/christian_religious_studies.json). Each
topic's notes are written in the crs_*.py modules (N = {topic: body}), checked
against the question bank's real past questions."""
from utils.ready_notes import (crs_epistles, crs_epistles2, crs_epistles3, crs_epistles4, crs_epistles5, crs_gospels,
                               crs_gospels2, crs_ot1, crs_ot2)
from utils.ready_notes.compose import compose

VERSION = '3'

_PARTS = {}
for _m in (crs_ot1, crs_ot2, crs_gospels, crs_gospels2, crs_epistles, crs_epistles2, crs_epistles3,
           crs_epistles4, crs_epistles5):
    _PARTS.update(_m.N)

from utils.ready_notes.compose import add_facts as _add  # noqa: E402
from utils.ready_notes.crs_more import MORE as _MORE  # noqa: E402
from utils.topic_notes import TRICKS as _TRICKS  # noqa: E402
for _part, _adds in _MORE.items():
    if _part in _PARTS:
        _PARTS[_part] = _add(_PARTS[_part], _adds, _TRICKS)

# real past questions, worked step by step (into the notes) and in seconds (Shortcuts tab)
from utils.ready_notes import crs_pq as _pq  # noqa: E402
from utils.ready_notes.compose import add_past_questions as _add_pq, shortcuts_with as _with  # noqa: E402
_add_pq(_PARTS, _pq.PQ, _TRICKS)

_TOPICS = [t for t in _PARTS]
PLAN = {t: [t] for t in _TOPICS}

# words in a school's own (uncoded) topic names that point to each topic
KEYWORDS = {
    'The Sovereignty of God': ['sovereignty of god', 'creation', 'creation story', 'sovereignty', 'themes from the pentateuch',
                               'pentateuch', 'tower of babel', 'plagues of egypt'],
    'The Covenant': ['the covenant', 'covenant', 'covenants', 'noah', 'abraham', 'call of abraham', 'new covenant',
                     'sinai covenant', 'patriarchs'],
    'Leadership Qualities': ['leadership qualities', 'leadership', 'joseph', 'moses', 'joshua', 'judges', 'deborah',
                             'gideon', 'samson', 'leadership and the monarchy', 'leadership the monarchy'],
    'Divine Providence, Guidance and Protection': ['divine providence', 'providence', 'guidance and protection',
                                                   'exodus', 'wilderness', 'red sea'],
    'Parental Responsibility': ['parental responsibility', 'eli and his sons', 'eli', 'samuel and his sons', 'asa'],
    'Obedience and Disobedience': ['obedience and disobedience', 'obedience', 'disobedience', 'the fall', 'saul',
                                   'naaman'],
    "A Man after God's own Heart": ["a man after god's own heart", 'man after gods own heart', 'david',
                                    'david and bathsheba', 'anointing of david'],
    'Decision-Making': ['decision making', 'decision-making', 'solomon', 'wisdom of solomon', 'rehoboam',
                        'division of the kingdom', 'medium of endor', 'monarchy'],
    'Greed and its Effects': ['greed and its effects', 'greed', 'naboth', "naboth's vineyard", 'ahab', 'gehazi'],
    'The Supremacy of God': ['supremacy of god', 'mount carmel', 'elijah', 'elijah and the prophets of baal'],
    'Religious Reforms in Judah': ['religious reforms in judah', 'religious reforms', 'josiah', 'reforms of josiah',
                                   'hezekiah'],
    'Concern for Judah': ['concern for judah', 'nehemiah', 'ezra', 'exile', 'return from exile', 'rebuilding the walls',
                          'the exile', 'themes from the division of the kingdom', 'the prophets'],
    'Faith, Courage and Protection': ['faith courage and protection', 'faith, courage and protection', 'daniel',
                                      'fiery furnace', 'lions den', 'shadrach meshach and abednego'],
    "God's Message to Nineveh": ["god's message to nineveh", 'gods message to nineveh', 'jonah', 'nineveh'],
    'Social Justice, True Religion and Divine Love': ['social justice', 'true religion', 'divine love', 'amos', 'hosea'],
    'Holiness and Divine Call': ['holiness and divine call', 'divine call', 'holiness', 'call of isaiah',
                                 'call of jeremiah', 'call of ezekiel', 'isaiah'],
    'Punishment and Hope': ['punishment and hope', 'punishment', 'hope', 'dry bones', 'individual responsibility',
                            'jeremiah', 'ezekiel'],
    'The Birth and Early Life of Jesus': ['birth and early life of jesus', 'birth of jesus', 'early life of jesus',
                                          'john the baptist', 'nativity', 'infancy narratives',
                                          'the life ministry of jesus', 'life and ministry of jesus'],
    'The Baptism and Temptation of Jesus': ['baptism and temptation of jesus', 'baptism of jesus',
                                            'temptation of jesus', 'temptation', 'baptism'],
    'Discipleship': ['discipleship', 'call of the disciples', 'the twelve', 'cost of discipleship'],
    'Miracles': ['miracles', 'miracles of jesus', 'nature miracles', 'healing miracles'],
    'The Parables': ['the parables', 'parables', 'parables of jesus', 'parables of the kingdom'],
    'Sermon on the Mount': ['sermon on the mount', 'beatitudes', 'lords prayer'],
    'Mission of the Disciples': ['mission of the disciples', 'mission of the twelve', 'mission of the seventy',
                                 'great commission'],
    'The Great Confession': ['great confession', 'peters confession', 'caesarea philippi'],
    'The Transfiguration': ['transfiguration', 'the transfiguration'],
    'The Triumphal Entry and the Cleansing of the Temple': ['triumphal entry', 'cleansing of the temple',
                                                            'palm sunday'],
    'The Last Supper': ['last supper', 'the last supper', 'lords supper', 'holy communion'],
    'The Trials and Death of Jesus': ['trials and death of jesus', 'trial of jesus', 'death of jesus',
                                      'crucifixion', 'passion of jesus', 'gethsemane'],
    'Resurrection, Appearances and Ascension of Jesus': ['resurrection', 'appearances', 'ascension',
                                                         'resurrection of jesus', 'ascension of jesus',
                                                         'themes from the four gospels and the acts of the apostles'],
    "Jesus' Teachings about Himself": ["jesus' teachings about himself", 'jesus teachings about himself',
                                       'i am sayings', 'teachings about himself'],
    'Love': ['love', 'christian love', 'the great commandment'],
    'Fellowship in the Early Church': ['fellowship in the early church', 'fellowship', 'early church',
                                       'the early church', 'ananias and sapphira'],
    'The Holy Spirit and the Mission of the Church': ['holy spirit and the mission of the church', 'holy spirit',
                                                      'pentecost', 'mission of the church', 'acts of the apostles'],
    'Opposition to the Gospel Message': ['opposition to the gospel message', 'opposition to the gospel',
                                         'persecution', 'stephen', 'martyrdom of stephen'],
    'Mission to the Gentiles': ['mission to the gentiles', 'gentiles', 'conversion of saul', 'conversion of paul',
                                'cornelius', 'paul', 'missionary journeys', 'council of jerusalem'],
    'Justification by Faith': ['justification by faith', 'justification', 'faith and works'],
    'The Law and Grace': ['law and grace', 'the law and grace', 'grace'],
    'New Life in Christ': ['new life in christ', 'new life', 'fruit of the spirit'],
    'Christians as Joint Heirs with Christ': ['christians as joint heirs with christ', 'joint heirs', 'heirs',
                                              'adoption'],
    'Humility': ['humility'],
    'Forgiveness': ['forgiveness', 'unforgiving servant', 'unmerciful servant', 'philemon'],
    'Spiritual Gifts': ['spiritual gifts', 'gifts of the spirit', 'gifts of the holy spirit'],
    'Christian Giving': ['christian giving', 'giving', 'tithes and offerings'],
    'Civic Responsibility': ['civic responsibility', 'civic duties', 'obedience to authority', 'christians and the state'],
    'Dignity of Labour': ['dignity of labour', 'dignity of labor', 'labour', 'work'],
    'The Second Coming of Christ': ['second coming of christ', 'second coming', 'parousia', 'end time', 'end times'],
    'Impartiality': ['impartiality', 'partiality', 'favouritism'],
    'Effective Prayer': ['effective prayer', 'prayer'],
    'Corruption': ['corruption', 'love of money', 'bribery', 'greed and corruption'],
    'Sexual Immorality': ['sexual immorality', 'immorality', 'fornication', 'adultery', 'chastity'],
    'Christian Living in the Community': ['christian living in the community', 'christian living',
                                          'themes from selected epistles', 'selected epistles', 'epistles'],
}


def topics():
    from utils.topic_notes import TRICKS
    out = {}
    for name, parts in PLAN.items():
        if all(p in _PARTS for p in parts):
            out[name] = compose([(p, _PARTS[p]) for p in parts], TRICKS)
    return out


# one-clue answers for every topic, shown in their own tab (not saved in the note)
from utils.ready_notes.crs_shortcuts import S as _S  # noqa: E402
SHORTCUTS = _with(_S, _pq.FAST)
