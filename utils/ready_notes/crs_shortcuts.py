"""CRS shortcuts: the one clue that gives the answer, per topic (shown in the
Shortcuts tab). crs.py adds each topic's "Real past questions in seconds"."""

S = {}


def _s(part, lines):
    S[part] = '## ⚡ One-clue answers\n' + '\n'.join('- ' + x for x in lines) + '\n'


_s('The Sovereignty of God', [
    'Creation in six days: "**Light, Firmament, Land and plants, Lights, Living creatures, Land animals and man**"; God **rested** on the seventh.',
    'Man made in **God\'s image**, given **dominion** over creation.',
    'Potter and clay → **Jeremiah 18**: God shapes nations as He wills.',
    'Tower of Babel → **languages confused**, people scattered.',
    'Any question on "who controls nature and nations" → **God is sovereign**.',
])
_s('The Covenant', [
    'Noah → sign of the **rainbow**; Abraham → sign of **circumcision**; Moses → **Ten Commandments at Sinai**.',
    'Circumcision on the **eighth day** (Isaac).',
    'Covenant sealed with **blood** sprinkled on the people (Exodus 24).',
    'New covenant → written **on the heart** (Jeremiah 31); fulfilled in **Christ\'s blood** (the Last Supper).',
    'Abraham\'s name change: **Abram → Abraham**; Sarai → **Sarah**.',
])
_s('Leadership Qualities', [
    '**Moses** → humility, intercession; father-in-law **Jethro** advised him to **delegate** to judges.',
    '**Joshua** → courage, faithfulness; led Israel into Canaan, Jericho fell.',
    '**Joseph** → wisdom, integrity, forgiveness; carried his bones out of Egypt.',
    '**Gideon** → humility ("my clan is the weakest"), fleece test, **300 men**; period of the **Judges**.',
    '**Deborah** → judge and prophetess; with **Barak** defeated Sisera.',
])
_s('Divine Providence, Guidance and Protection', [
    'God led Israel by **cloud by day, fire by night**.',
    'Food in the wilderness → **manna** in the morning, **quails** in the evening; water from the **rock**.',
    'Red Sea parted; Pharaoh\'s army drowned.',
    'Joseph: "You meant evil against me, but **God meant it for good**."',
    'Jesus\' temptations prepared Him for ministry; He fasted **40 days**.',
])
_s('Parental Responsibility', [
    '**Eli** failed to restrain **Hophni and Phinehas** → sons killed, **ark captured**, Eli fell and died.',
    '**Samuel\'s sons (Joel and Abijah)** took bribes → Israel demanded **a king**.',
    '**David** failed with **Amnon and Absalom**; Absalom rebelled.',
    '**Asa** removed his mother **Maacah** from being queen mother for idolatry.',
    'Lesson → parents must **discipline and teach** their children.',
])
_s('Obedience and Disobedience', [
    'Adam and Eve → ate the **forbidden fruit** → expelled from Eden.',
    'Saul → spared **Agag** and the best animals → rejected: "**to obey is better than sacrifice**".',
    'Israel\'s spies: **10 bad reports**, **Joshua and Caleb** good → 40 years in the wilderness.',
    'Moses struck the rock (instead of speaking) → could not enter Canaan.',
    'Abraham obeyed and offered Isaac → called **friend of God**.',
])
_s("A Man after God's own Heart", [
    'David anointed by **Samuel** at Bethlehem; youngest son of **Jesse**.',
    'Killed **Goliath** with a sling and stone; played the **harp** for Saul.',
    'Spared Saul twice; took the **spear and jar of water**.',
    'Sinned with **Bathsheba**, had **Uriah** killed; rebuked by **Nathan** → repented.',
    '"A man after God\'s own heart" → because he **repented** and trusted God.',
])
_s('Decision-Making', [
    '**Solomon** asked for **wisdom** (an understanding mind) → also given riches and honour.',
    'Solomon built the **temple**; his **many foreign wives** led him into idolatry.',
    '**Rehoboam** rejected the **elders\' advice** at Shechem → kingdom **divided** (Jeroboam ruled the north).',
    'Jeroboam set up **golden calves at Dan and Bethel**.',
    'Lesson → seek God and wise counsel before deciding.',
])
_s('Greed and its Effects', [
    '**Ahab** wanted **Naboth\'s vineyard**; **Jezebel** had Naboth falsely accused and stoned.',
    'Elijah: dogs will lick Ahab\'s blood; **dogs will eat Jezebel**.',
    '**Gehazi** took gifts from Naaman → struck with **leprosy**.',
    '**Achan** took the devoted things at Jericho → Israel lost at **Ai**.',
    'Lesson → covetousness brings **punishment**.',
])
_s('The Supremacy of God', [
    '**Elijah** vs 450 prophets of **Baal** on **Mount Carmel** → **fire** consumed the soaked sacrifice.',
    'Baal worship brought in by **Jezebel**, wife of **Ahab**.',
    '**Obadiah** hid **100 prophets** in caves.',
    'Elijah announced the **drought**; fed by **ravens**, then by the **widow of Zarephath**.',
    'People\'s cry → "**The Lord, He is God**."',
])
_s('Religious Reforms in Judah', [
    '**Josiah** → Book of the Law found by **Hilkiah** during temple repairs; read by **Shaphan**.',
    'Prophetess consulted → **Huldah**.',
    'Josiah renewed the covenant, destroyed idols, kept the **Passover**.',
    '**Hezekiah** → destroyed the **bronze serpent (Nehushtan)**.',
    'Repair workers were trusted → **they dealt honestly**.',
])
_s('Concern for Judah', [
    '**Nehemiah** → cupbearer to **Artaxerxes**; rebuilt Jerusalem\'s **walls in 52 days**.',
    'Opponents → **Sanballat, Tobiah and Geshem**.',
    '**Ezra** → scribe; taught the law; dealt with **foreign marriages**.',
    'Josiah\'s reward → he would **not see the disaster** on Judah.',
    'Exile to Babylon → result of **persistent disobedience**.',
])
_s('Faith, Courage and Protection', [
    '**Shadrach, Meshach and Abednego** refused to worship the golden image → **fiery furnace** under **Nebuchadnezzar**; a fourth figure appeared.',
    '**Daniel** prayed **three times a day** facing Jerusalem → **lions\' den** under **Darius**.',
    'Daniel refused the **king\'s rich food** (ate vegetables).',
    'Lesson → God protects those who stay **faithful**.',
    'Daniel\'s Babylonian name → **Belteshazzar**.',
])
_s("God's Message to Nineveh", [
    '**Jonah** fled from Joppa to **Tarshish**; storm; thrown overboard.',
    'Swallowed by a **great fish**; **three days and three nights**.',
    'Nineveh repented (king, people and animals fasted) → God **spared** the city.',
    'Jonah angry; God taught him with a **plant (gourd)**.',
    'Lesson → God\'s mercy is for **all nations**.',
])
_s('Social Justice, True Religion and Divine Love', [
    '**Amos** → social justice; "**let justice roll down like waters**"; "**cows of Bashan**".',
    'Amos was a **shepherd and dresser of sycamore trees** from **Tekoa**.',
    '**Hosea** → divine love; married **Gomer**, an unfaithful wife; children\'s names showed God\'s judgement.',
    '**Isaiah** → true religion is **defending the oppressed**, not empty sacrifices.',
    'Amos condemned selling the righteous **for silver** and the needy **for a pair of sandals**.',
])
_s('Holiness and Divine Call', [
    '**Isaiah 6** → vision of God; "Holy, holy, holy"; lips touched with a **burning coal**; "**Here am I, send me**".',
    '**Ezekiel** → vision of **wheels and living creatures**; ate a **scroll**; made a **watchman**.',
    '**Jeremiah** → called before birth; "I am only a youth"; God touched his **mouth**.',
    '**Moses** → **burning bush**.',
    'Lesson → God calls and **purifies** those He sends.',
])
_s('Punishment and Hope', [
    '**Ezekiel 18** → "**the soul that sins shall die**": individual responsibility.',
    '**Ezekiel 37** → **valley of dry bones**: hope of Israel\'s restoration.',
    '**Jeremiah 31** → new covenant; hope after exile.',
    'Isaiah → a **remnant** will return.',
    'Hope always depends on **repentance**.',
])
_s('The Birth and Early Life of Jesus', [
    'Annunciation → angel **Gabriel** to **Mary** at **Nazareth**.',
    'Born in **Bethlehem** in the days of **Herod the Great**; census under **Caesar Augustus**.',
    'Shepherds (Luke); **wise men** with gold, frankincense and myrrh (Matthew).',
    'Presented in the temple → **Simeon and Anna**.',
    'At **12** He stayed in the temple: "**my Father\'s house**".',
])
_s('The Baptism and Temptation of Jesus', [
    'Baptised by **John** in the **Jordan**; the Spirit came like a **dove**.',
    'Voice → "**This is my beloved Son, with whom I am well pleased**."',
    '**Matthew only** → John said "I need to be baptised by you".',
    'Temptations: Matthew → bread, **pinnacle**, kingdoms; Luke → bread, **kingdoms**, pinnacle.',
    'Each answer began → "**It is written**"; fasted **40 days**.',
])
_s('Discipleship', [
    'First disciples → **Peter and Andrew**, **James and John** (fishermen); "**fishers of men**".',
    '**Matthew (Levi)** → tax collector.',
    'Cost → **deny yourself, take up your cross**; "let the dead bury their dead".',
    '**Rich young ruler** → sell all and follow → went away sad.',
    'Sons of Zebedee → **James and John** ("Boanerges", sons of thunder).',
])
_s('Miracles', [
    'Groups: **nature** (storm, water into wine, feeding), **healing**, **exorcism**, **raising the dead**.',
    'First in John → **water into wine at Cana**.',
    'In all four gospels → **feeding the 5000** (5 loaves, 2 fish, 12 baskets left).',
    'Raised → **Jairus\' daughter**, **widow of Nain\'s son**, **Lazarus**.',
    'Bethesda → man ill **38 years**; Jericho → **Bartimaeus**.',
])
_s('The Parables', [
    'Only in **Luke** → **Good Samaritan**, **Prodigal Son**, rich fool, lost coin.',
    'Only in **Matthew** → **weeds among the wheat**, **ten virgins**, dragnet, labourers in the vineyard.',
    'Sower → the **word** in different hearts.',
    'Mustard seed → small beginning, **great growth** of the kingdom.',
    'Labourers in the vineyard → God\'s **generosity**.',
])
_s('Sermon on the Mount', [
    'Beatitudes: poor in spirit → **kingdom**; mourn → **comforted**; meek → **inherit the earth**.',
    'Hunger for righteousness → **satisfied**; merciful → **mercy**; pure in heart → **see God**.',
    'Peacemakers → **sons of God**.',
    'Christians are **salt of the earth** and **light of the world**.',
    '**Love your enemies**; give, pray and fast **in secret**.',
])
_s('Mission of the Disciples', [
    'Twelve sent → **two by two**; take only a **staff** (Mark).',
    'Seventy sent → "**lambs among wolves**"; returned with **joy**.',
    '"**The harvest is plentiful, the labourers few**."',
    'Shake off the **dust** from your feet where you are rejected.',
    'Twelve → **Israel**; seventy → **the nations (Gentiles)**.',
])
_s('The Great Confession', [
    'Place → **Caesarea Philippi**.',
    'Question → "**Who do men say that I am?**" → John the Baptist, Elijah, one of the prophets.',
    'Peter → "**You are the Christ, the Son of the living God**."',
    'Jesus → "**On this rock I will build my church**"; keys of the kingdom.',
    'Then → **first prediction of His passion**; told them to **tell no one**.',
])
_s('The Transfiguration', [
    'Witnesses → **Peter, James and John**.',
    'Appeared with Jesus → **Moses (Law)** and **Elijah (Prophets)**.',
    'Peter offered to build **three booths (tents)**.',
    'Voice from the cloud → "**This is my beloved Son; listen to him**."',
    'Came about **six days after** the Great Confession (Mark, Matthew).',
])
_s('The Triumphal Entry and the Cleansing of the Temple', [
    'Recorded in **all four gospels**; fulfils **Zechariah 9:9**.',
    'Rode on a **colt (donkey)**; crowds spread **cloaks and palm branches** → **Palm Sunday**.',
    'Crowd → "**Hosanna to the Son of David**."',
    'Cleansing → drove out **money-changers**: "**a house of prayer**" made "**a den of robbers**".',
    'John places the cleansing at the **start** of the ministry; the others at the **end**.',
])
_s('The Last Supper', [
    'A **Passover** meal in an **upper room**.',
    'Bread → **my body**; cup → **my blood of the new covenant** → the Lord\'s Supper.',
    '**John only** → foot washing.',
    'Foretold → **Judas\' betrayal** and **Peter\'s three denials**.',
    'Then → **Gethsemane**: "not my will but yours".',
])
_s('The Trials and Death of Jesus', [
    'Jewish trial → **Caiaphas** (high priest) and the **council**; charge → **blasphemy**.',
    'Roman trial → **Pilate**; charge → claiming to be **King of the Jews**; answer → "**You have said so**".',
    'Luke only → sent to **Herod Antipas**.',
    'Pilate\'s wife warned him after a **dream**; Pilate washed his hands; **Barabbas** released.',
    'Cross carried by **Simon of Cyrene**; died at **Golgotha**.',
])
_s('Resurrection, Appearances and Ascension of Jesus', [
    'First appearance → **Mary Magdalene** (Mark, John); in Matthew → the **women**.',
    '**Road to Emmaus** → two disciples (one named **Cleopas**).',
    '**Thomas** doubted → "My Lord and my God".',
    'Ascension → **40 days** later, from the **Mount of Olives** near Bethany.',
    'Guards bribed to say → **the disciples stole the body**.',
])
_s("Jesus' Teachings about Himself", [
    'The "I am" sayings are in **John**: bread of life, light of the world, door, **good shepherd**, true vine, way-truth-life.',
    '"**I am the resurrection and the life**" → said to **Martha**.',
    'Title Jesus used most → **Son of Man**.',
    'Sadducees → question about the **wife of seven brothers** (they deny resurrection).',
    'His greatest proof of being God\'s Son → the **resurrection**.',
])
_s('Love', [
    'Greatest commandment → **love God**; second → **love your neighbour as yourself**.',
    '"By this all men will know you are my disciples → **if you love one another**."',
    '**1 Corinthians 13** → love is patient and kind; the greatest of faith, hope and love → **love**.',
    '"**I desire mercy, not sacrifice**" → eating with tax collectors and sinners.',
    '**Zacchaeus** → climbed a **sycamore** tree; restored **fourfold**.',
])
_s('Fellowship in the Early Church', [
    'Believers → had **all things in common**, broke bread, prayed, kept the apostles\' teaching.',
    '**Barnabas** sold his field and gave the money.',
    '**Ananias and Sapphira** lied → **died**.',
    'Hellenists complained about widows → **seven deacons** chosen (Stephen, Philip ...).',
    'Centre of the early Church → **Jerusalem**.',
])
_s('The Holy Spirit and the Mission of the Church', [
    'Pentecost → **50 days** after the Passover; **tongues of fire**, sound of **wind**.',
    'Peter preached → about **3 000** baptised.',
    'Holy Spirit called the **Counsellor / Comforter** → **John\'s gospel**.',
    'First called "**Christians**" → **Antioch**.',
    '**Philip** preached in **Samaria** and baptised the **Ethiopian eunuch**.',
])
_s('Opposition to the Gospel Message', [
    '**Peter and John** arrested for healing the lame man; **Gamaliel** advised leaving them alone.',
    '**Stephen** → first martyr; stoned; **Saul** held the coats.',
    'Paul jailed at **Philippi** after healing a **slave girl**; earthquake; jailer converted.',
    'In Jerusalem the **Pharisees** sided with Paul against the **Sadducees**.',
    'Paul appealed to **Caesar** → **Festus**: "to Caesar you shall go".',
])
_s('Mission to the Gentiles', [
    '**Cornelius** → centurion at **Caesarea**; Peter\'s vision of the **sheet** at **Joppa**.',
    'Cornelius sent → **two servants and a soldier**.',
    'Paul and Barnabas sent out by the church at **Antioch**; first journey via **Cyprus**.',
    'At **Lystra** they were called **Zeus (Barnabas) and Hermes (Paul)**.',
    'Council of Jerusalem → Gentiles need **not be circumcised**.',
])
_s('Justification by Faith', [
    'Justified by **faith in Christ**, not works of the law (Romans, Galatians).',
    'Example → **Abraham** believed God and it was reckoned as righteousness.',
    '"**All have sinned** and fall short of the glory of God."',
    'Justification = the sinner is **declared righteous (guiltless)**.',
    'Peace with God comes **through our Lord Jesus Christ**.',
])
_s('The Law and Grace', [
    'Law → shows **sin**; grace → brings **salvation**.',
    '"**The wages of sin is death; the free gift of God is eternal life**."',
    'Grace reigns through righteousness to **eternal life**.',
    'Where sin increased, **grace abounded** more.',
    'Keeping the law **alone** does not save.',
])
_s('New Life in Christ', [
    'In Christ → **a new creation**; the old has passed away.',
    '**Fruit of the Spirit** → love, joy, peace, patience, kindness, goodness, faithfulness, gentleness, self-control.',
    '**Works of the flesh** → immorality, idolatry, jealousy, anger, drunkenness ...',
    'Put off the **old nature**, put on the **new** (Colossians, Ephesians).',
    'Let the **word of Christ dwell in you richly**.',
])
_s('Christians as Joint Heirs with Christ', [
    'By faith we are **children of God** → **heirs of God, joint heirs with Christ** (Romans 8).',
    'The Spirit makes us cry "**Abba! Father!**"',
    'Galatians → no longer **slaves** under the law, but **sons**.',
    'Benefit → share Christ\'s **glory**; condition → share His **sufferings**.',
    'Adoption came "**when the fullness of time had come**" through Christ.',
])
_s('Humility', [
    'Model of humility → **Jesus Christ** (Philippians 2).',
    'He **emptied Himself**, took the form of a **servant**, obeyed **to death on a cross** → God **exalted** Him.',
    '"**Count others better than yourselves**."',
    'Look to the **interests of others**.',
    '"God opposes the proud, gives grace to the **humble**."',
])
_s('Forgiveness', [
    'Peter: "seven times?" → Jesus: "**seventy times seven**" → no limit.',
    'Unmerciful servant → owed **ten thousand talents**; would not forgive a hundred denarii → **jailed**.',
    'Lord\'s Prayer → forgive us **as we forgive** others.',
    'On the cross → "**Father, forgive them**."',
    'Virtue behind forgiveness → **humility** and love.',
])
_s('Spiritual Gifts', [
    'Gifts are given **by the same Spirit** for the **common good (edification)** of the Church.',
    '1 Corinthians 12 → wisdom, knowledge, faith, healing, miracles, **prophecy**, discernment, **tongues**, interpretation.',
    'Order of ministries → **apostles first**, **tongues last**.',
    'Church as **one body, many members**.',
    '"**Earnestly desire** spiritual gifts, **especially prophecy**" → 1 Corinthians 14.',
])
_s('Christian Giving', [
    '"**God loves a cheerful giver**" → 2 Corinthians 9.',
    'The **Macedonians** gave beyond their means; Paul reminded the **Corinthians**.',
    'Give **liberally** (Romans 12); "he who sows sparingly reaps sparingly".',
    'Jesus → give alms **in secret** (left hand not knowing the right).',
    'The **widow\'s mite** → gave all she had.',
])
_s('Civic Responsibility', [
    '"**Render to Caesar** the things that are Caesar\'s, and to God the things that are God\'s."',
    'Tax question asked by → **Pharisees and Herodians**, to **trap** Him.',
    'Romans 13 → obey authorities, for they are **from God**; to avoid **wrath and for conscience**.',
    'Pay **taxes**, respect and honour to whom they are due.',
    'Peter → **good citizenship**: honour the emperor, live as free people but servants of God.',
])
_s('Dignity of Labour', [
    '"**If any one will not work, let him not eat**" → 2 Thessalonians 3.',
    'Idle **busybodies** → work **quietly** and earn their own living.',
    'Keep away from brothers living in **idleness**.',
    'Paul\'s own example → worked **night and day** (tent-maker) so as not to burden anyone.',
    'Core message → Christians must be **productive**.',
])
_s('The Second Coming of Christ', [
    'Signs → **false prophets**, wars, famines, earthquakes, persecution.',
    'Day and hour → **no one knows**; comes like a **thief in the night**.',
    'Ten virgins → **be ready**.',
    'Thessalonians → the **dead in Christ rise first**.',
    'Peter → heavens pass away, elements **melt with fire**; wait in **holy living**.',
])
_s('Impartiality', [
    'Peter at Cornelius\' house → "**God shows no partiality**."',
    'James → do not give the **rich man** the good seat and tell the **poor man** to stand.',
    'Partiality → makes you **transgressors of the law**.',
    '"**Mercy triumphs over judgement**."',
    'Royal law → **love your neighbour as yourself**.',
])
_s('Effective Prayer', [
    'James → ask **in faith**, without doubting.',
    '"The prayer of a righteous man is **powerful and effective**."',
    'Example → **Elijah** prayed and it did not rain for **3½ years**.',
    'Pray for the sick, **confess sins** to one another.',
    'Intercession → **praying for others**; Lord\'s Prayer → the model prayer.',
])
_s('Christian Living in the Community', [
    'Colossians 3 → wives submit, husbands love; children obey; fathers **do not provoke** children → they become **discouraged**.',
    'Slaves (workers) → work as for the **Lord**.',
    'James → pure religion → visit **orphans and widows**, keep **unstained** from the world.',
    'James\'s theme → **faith without works is dead**.',
    'Among unbelievers → **live peacefully**, be good examples.',
])
_s('Corruption', [
    '"The **love of money** is the root of all evils" → some have **wandered from the faith** (1 Timothy 6).',
    '**Samuel\'s sons** → took **bribes**, perverted justice.',
    '**Gehazi** → covetous → leprosy; **Ahab** → Naboth\'s vineyard.',
    '**Zacchaeus** → restored **fourfold** what he had taken.',
    'John the Baptist to tax collectors → "**collect no more than is appointed**".',
])
_s('Sexual Immorality', [
    '1 Corinthians 5 → a man living with **his father\'s wife** → "**deliver him to Satan**" (put him out).',
    '1 Corinthians 6 → your **body is a temple of the Holy Spirit** → **flee** immorality.',
    'Galatians 5 → immorality is a **work of the flesh**.',
    '1 Thessalonians 4 → God calls us to **holiness**, not uncleanness.',
    'Old Testament example → **David and Bathsheba**, rebuked by **Nathan**.',
])
