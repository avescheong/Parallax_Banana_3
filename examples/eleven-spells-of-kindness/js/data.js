// Hero Kai · Pythonia v5.5 Modular — Assets Manifest, 13 Chapters & i18n Data
const ASSETS = {"c00_day": "assets/c00_day.webp", "c00_dusk": "assets/c00_dusk.webp", "c00_mid": "assets/c00_mid.webp", "c00_hero": "assets/c00_hero.webp", "c00_fg": "assets/c00_fg.webp", "m_c00_day": "assets/m_c00_day.webp", "m_c00_dusk": "assets/m_c00_dusk.webp", "m_c00_hero": "assets/m_c00_hero.webp", "m_c00_fg": "assets/m_c00_fg.webp", "c01_day": "assets/c01_day.webp", "c01_dusk": "assets/c01_dusk.webp", "c01_mid": "assets/c01_mid.webp", "c01_hero": "assets/c01_hero.webp", "c01_fg": "assets/c01_fg.webp", "m_c01_day": "assets/m_c01_day.webp", "m_c01_dusk": "assets/m_c01_dusk.webp", "m_c01_hero": "assets/m_c01_hero.webp", "m_c01_fg": "assets/m_c01_fg.webp", "c02_day": "assets/c02_day.webp", "c02_dusk": "assets/c02_dusk.webp", "c02_mid": "assets/c02_mid.webp", "c02_hero": "assets/c02_hero.webp", "c02_fg": "assets/c02_fg.webp", "m_c02_day": "assets/m_c02_day.webp", "m_c02_dusk": "assets/m_c02_dusk.webp", "m_c02_hero": "assets/m_c02_hero.webp", "m_c02_fg": "assets/m_c02_fg.webp", "c03_day": "assets/c03_day.webp", "c03_hero": "assets/c03_hero.webp", "c03_fg": "assets/c03_fg.webp", "m_c03_day": "assets/m_c03_day.webp", "m_c03_hero": "assets/m_c03_hero.webp", "m_c03_fg": "assets/m_c03_fg.webp", "c04_day": "assets/c04_day.webp", "c04_dusk": "assets/c04_dusk.webp", "c04_mid": "assets/c04_mid.webp", "c04_hero": "assets/c04_hero.webp", "c04_fg": "assets/c04_fg.webp", "c05_day": "assets/c05_day.webp", "c05_dusk": "assets/c05_dusk.webp", "c05_mid": "assets/c05_mid.webp", "c05_hero": "assets/c05_hero.webp", "c05_fg": "assets/c05_fg.webp", "c06_day": "assets/c06_day.webp", "c06_dusk": "assets/c06_dusk.webp", "c06_mid": "assets/c06_mid.webp", "c06_hero": "assets/c06_hero.webp", "c06_fg": "assets/c06_fg.webp", "c07_day": "assets/c07_day.webp", "c07_dusk": "assets/c07_dusk.webp", "c07_mid": "assets/c07_mid.webp", "c07_hero": "assets/c07_hero.webp", "c07_fg": "assets/c07_fg.webp", "c08_day": "assets/c08_day.webp", "c08_hero": "assets/c08_hero.webp", "c08_fg": "assets/c08_fg.webp", "m_c08_day": "assets/m_c08_day.webp", "m_c08_hero": "assets/m_c08_hero.webp", "m_c08_fg": "assets/m_c08_fg.webp", "c09_day": "assets/c09_day.webp", "c09_dusk": "assets/c09_dusk.webp", "c09_mid": "assets/c09_mid.webp", "c09_hero": "assets/c09_hero.webp", "c09_fg": "assets/c09_fg.webp", "c10_day": "assets/c10_day.webp", "c10_dusk": "assets/c10_dusk.webp", "c10_mid": "assets/c10_mid.webp", "c10_hero": "assets/c10_hero.webp", "c10_fg": "assets/c10_fg.webp", "c11_day": "assets/c11_day.webp", "c11_dusk": "assets/c11_dusk.webp", "c11_mid": "assets/c11_mid.webp", "c11_hero": "assets/c11_hero.webp", "c11_fg": "assets/c11_fg.webp", "c12_day": "assets/c12_day.webp", "c12_dusk": "assets/c12_dusk.webp", "c12_hero": "assets/c12_hero.webp", "c12_fg": "assets/c12_fg.webp", "m_c12_day": "assets/m_c12_day.webp", "m_c12_dusk": "assets/m_c12_dusk.webp", "m_c12_hero": "assets/m_c12_hero.webp", "m_c12_fg": "assets/m_c12_fg.webp"};

// =========================================================
// COMPLETE 13-CHAPTER SAGA DATA (EN + ZH_TW)
// =========================================================
const CHAPTERS = [
  {
    idx: 0, code: '00', biome: 'meadow', burst: '#f3c86a',
    en: { short: '00 · Prologue', kicker: 'Chapter 00 · Morning → Twilight', title: 'Enter Pythonia', sub: 'Hero Kai, String, and the Data-Type Spirits step across the ancient ridge as daylight dissolves into twilight fireflies.', badge: 'PROLOGUE · SPELL 01 VOICE', cardH: 'The Call of Eleven Ancient Spells', cardP: 'Edit the message below and cast VOICE to greet the Kingdom of Pythonia.', atmo: 'Day → Dusk Relight' },
    zh: { short: '00 · 序章', kicker: '第 00 章 · 晨曦 → 暮色', title: '踏入 Pythonia', sub: '勇者凱、夥伴小絲與資料型態精靈跨越古老石拱，讓晨光化為暮色螢火。', badge: '序章 · 第一咒 VOICE 召喚', cardH: '十一道遠古咒語的呼喚', cardP: '修改下方訊息並點擊「施法」，向 Pythonia 王國發出問候。', atmo: '晨曦 → 暮色重打光' },
    spell: 'print("Hello, Kingdom of Pythonia!")',
    d: { a: 'c00_day', b: 'c00_dusk', mid: 'c00_mid', hero: 'c00_hero', fg: 'c00_fg' },
    m: { a: 'm_c00_day', b: 'm_c00_dusk', mid: null, hero: 'm_c00_hero', fg: 'm_c00_fg' }
  },
  {
    idx: 1, code: '01', biome: 'village', burst: '#fbbf24',
    en: { short: '01 · Silent Village', kicker: 'Chapter 01 · Silent Village', title: 'Voice of Kindness', sub: 'In the hushed village square, Barnaby the Baker and the Little Girl await a warm voice to break the Bug King’s silence.', badge: 'CHAPTER 01 · PRINT VOICE', cardH: 'Restoring Speech to the Village', cardP: 'Cast print() with a kind greeting to wake the Silent Village bakery.', atmo: 'Village Dawn → Lanterns' },
    zh: { short: '01 · 寂靜村莊', kicker: '第 01 章 · 寂靜村莊', title: '善意之聲', sub: '在沉寂的村莊廣場中，麵包師巴納比與小女孩正等待溫暖的聲音打破蟲王的沉默詛咒。', badge: '第 01 章 · PRINT 語音咒', cardH: '喚醒寂靜村莊的聲音', cardP: '施展 print() 說出溫暖的問候，讓烘焙坊重新充滿生氣。', atmo: '村莊晨光 → 燈籠夜色' },
    spell: 'print("Fresh bread for everyone!")',
    d: { a: 'c01_day', b: 'c01_dusk', mid: 'c01_mid', hero: 'c01_hero', fg: 'c01_fg' },
    m: { a: 'm_c01_day', b: 'm_c01_dusk', mid: null, hero: 'm_c01_hero', fg: 'm_c01_fg' }
  },
  {
    idx: 2, code: '02', biome: 'forest', burst: '#34d399',
    en: { short: '02 · Loom Forest', kicker: 'Chapter 02 · Loom Forest', title: 'Threads of Memory', sub: 'Grandma Looma weaves emerald cloaks with her wooden shuttle, teaching Kai how variables store names and stories.', badge: 'CHAPTER 02 · SPELL 02 BIND', cardH: 'Binding Values with Variables', cardP: 'Assign a name to hero_cloak and cast BIND to weave your variable.', atmo: 'Sunlit Loom → Firefly Dusk' },
    zh: { short: '02 · 織布森林', kicker: '第 02 章 · 織布森林', title: '記憶之線', sub: '織布奶奶露瑪手持木梭編織翡翠披風，教導凱如何用變數保存名字與故事。', badge: '第 02 章 · 第二咒 BIND 綁定', cardH: '以變數封存珍貴數值', cardP: '為 hero_cloak 指定名稱並施展 BIND 綁定你的魔法變數。', atmo: '森林晨光 → 螢火暮色' },
    spell: 'hero_cloak = "Emerald_Weave"',
    d: { a: 'c02_day', b: 'c02_dusk', mid: 'c02_mid', hero: 'c02_hero', fg: 'c02_fg' },
    m: { a: 'm_c02_day', b: 'm_c02_dusk', mid: null, hero: 'm_c02_hero', fg: 'm_c02_fg' }
  },
  {
    idx: 3, code: '03', biome: 'forge', burst: '#ff9f43',
    en: { short: '03 · Iron Outpost', kicker: 'Chapter 03 · Iron Outpost', title: 'Forge the Blade', sub: 'At the mountain anvil, Hero Kai and the horned-helmet Iron Outpost Blacksmith weld shattered steel halves with + FUSE.', badge: 'CHAPTER 03 · SPELL 03 FUSE', cardH: 'String Concatenation at the Anvil', cardP: 'Edit either word below and cast + FUSE to forge your own radiant blade.', atmo: 'Hearth Furnace Glow' },
    zh: { short: '03 · 鋼鐵前哨站', kicker: '第 03 章 · 鋼鐵前哨站', title: '鑄造神兵', sub: '在山谷鐵砧旁，勇者凱與角盔鐵匠以 + FUSE 融合咒語，將斷裂的鋼鐵重鑄為光輝神劍。', badge: '第 03 章 · 第三咒 FUSE 融合', cardH: '鐵砧上的字串串接魔法', cardP: '修改下方任意文字並點擊「施法」，親手在鐵匠鋪鍛造神兵。', atmo: '熔爐火光強度' },
    spell: 'blade = "Iron" + "Sword"',
    d: { a: 'c03_day', b: null, mid: null, hero: 'c03_hero', fg: 'c03_fg' },
    m: { a: 'm_c03_day', b: null, mid: null, hero: 'm_c03_hero', fg: 'm_c03_fg' }
  },
  {
    idx: 4, code: '04', biome: 'mist', burst: '#67e8f9',
    en: { short: '04 · Whispering Forest', kicker: 'Chapter 04 · Whispering Forest', title: 'Listen to the Mist', sub: 'The spectral Forest Spirit floats barefoot among mossy lanterns, asking Kai to listen with input() before answering.', badge: 'CHAPTER 04 · SPELL 04 LISTEN', cardH: 'Interactive Input in the Woods', cardP: 'Type any traveler name inside input() and cast LISTEN to part the mist.', atmo: 'Morning Mist → Spirit Glow' },
    zh: { short: '04 · 低語森林', kicker: '第 04 章 · 低語森林', title: '傾聽迷霧', sub: '森林精靈赤足漂浮在苔蘚提燈之間，引導凱以 input() 傾聽萬物的心聲。', badge: '第 04 章 · 第四咒 LISTEN 傾聽', cardH: '在幽林中傾聽互動輸入', cardP: '在下方輸入旅人名稱並施展 LISTEN，撥開低語森林的迷霧。', atmo: '晨霧微光 → 精靈幽光' },
    spell: 'traveler = input("Hero Kai")',
    d: { a: 'c04_day', b: 'c04_dusk', mid: 'c04_mid', hero: 'c04_hero', fg: 'c04_fg' },
    m: { a: 'c04_day', b: 'c04_dusk', mid: 'c04_mid', hero: 'c04_hero', fg: 'c04_fg' }
  },
  {
    idx: 5, code: '05', biome: 'river', burst: '#38bdf8',
    en: { short: '05 · Cursed Riverbank', kicker: 'Chapter 05 · Cursed Riverbank', title: 'Bridge of Numbers', sub: 'Swirling waters block the crossing until Kai balances stepping stones using Python arithmetic and clean integer division.', badge: 'CHAPTER 05 · SPELL 05 COUNT', cardH: 'Arithmetic Stepping Stones', cardP: 'Adjust the numbers and cast COUNT to calculate the safe bridge span.', atmo: 'Daylight River → Moonlit Current' },
    zh: { short: '05 · 詛咒河岸', kicker: '第 05 章 · 詛咒河岸', title: '數字之橋', sub: '洶湧的詛咒之河阻斷去路，直到凱運用 Python 算術與整數除法校準渡河石橋。', badge: '第 05 章 · 第五咒 COUNT 運算', cardH: '以算術校準渡河踏石', cardP: '調整下方數字並施展 COUNT，計算出穩固的石橋跨距。', atmo: '白晝河岸 → 月夜水流' },
    spell: 'stones = 12; bridges = 3; span = stones // bridges',
    d: { a: 'c05_day', b: 'c05_dusk', mid: 'c05_mid', hero: 'c05_hero', fg: 'c05_fg' },
    m: { a: 'c05_day', b: 'c05_dusk', mid: 'c05_mid', hero: 'c05_hero', fg: 'c05_fg' }
  },
  {
    idx: 6, code: '06', biome: 'cavern', burst: '#f59e0b',
    en: { short: '06 · Cave of Three Chests', kicker: 'Chapter 06 · Cave of Three Chests', title: 'The Wizard’s Vault', sub: 'Beside the Great Wizard’s starry indigo cloak, Kai unlocks three glowing treasure chests using ordered Python lists.', badge: 'CHAPTER 06 · SPELL 06 GATHER', cardH: 'Summing Treasures in a List', cardP: 'Change the gem counts in the list and cast GATHER to total the vault.', atmo: 'Torchlight → Arcane Indigo' },
    zh: { short: '06 · 三寶箱洞窟', kicker: '第 06 章 · 三寶箱洞窟', title: '大法師秘庫', sub: '在身披星空靛藍長袍的大法師身旁，凱運用 Python 串列開啟三座發光寶箱。', badge: '第 06 章 · 第六咒 GATHER 匯聚', cardH: '以串列統整寶庫能量', cardP: '修改串列中的寶石數量並施展 GATHER，計算寶庫總能量。', atmo: '洞窟火光 → 星辰秘光' },
    spell: 'chests = [10, 20, 30]; total = sum(chests)',
    d: { a: 'c06_day', b: 'c06_dusk', mid: 'c06_mid', hero: 'c06_hero', fg: 'c06_fg' },
    m: { a: 'c06_day', b: 'c06_dusk', mid: 'c06_mid', hero: 'c06_hero', fg: 'c06_fg' }
  },
  {
    idx: 7, code: '07', biome: 'library', burst: '#c084fc',
    en: { short: '07 · Dragon’s Library', kicker: 'Chapter 07 · Sleeping Dragon’s Library', title: 'Quill of Echoes', sub: 'Under the quiet gaze of the Ghost Librarian and a slumbering ruby dragon, Kai multiplies scroll energy without waking the hall.', badge: 'CHAPTER 07 · SPELL 07 ECHO', cardH: 'Multiplying Ancient Scroll Power', cardP: 'Edit scrolls or multiplier and cast ECHO inside the silent library.', atmo: 'Amber Stacks → Midnight Quill' },
    zh: { short: '07 · 睡龍圖書館', kicker: '第 07 章 · 睡龍圖書館', title: '迴響羽毛筆', sub: '在幽靈圖書館員與沉睡紅龍的靜謐注視下，凱悄悄倍增古捲能量而不驚醒整座書庫。', badge: '第 07 章 · 第七咒 ECHO 倍增', cardH: '靜謐書庫的倍增計算', cardP: '修改捲軸數或倍率並施展 ECHO，在圖書館中凝聚能量。', atmo: '琥珀書架 → 午夜幽光' },
    spell: 'scrolls = 11; power = scrolls * 10',
    d: { a: 'c07_day', b: 'c07_dusk', mid: 'c07_mid', hero: 'c07_hero', fg: 'c07_fg' },
    m: { a: 'c07_day', b: 'c07_dusk', mid: 'c07_mid', hero: 'c07_hero', fg: 'c07_fg' }
  },
  {
    idx: 8, code: '08', biome: 'crystal', burst: '#56ccf2',
    en: { short: '08 · Crystal Sanctuary', kicker: 'Chapter 08 · Crystal Sanctuary', title: 'Four Data Shapes', sub: 'String’s glowing teal collar unlocks telepathic speech while the int Golem, float Droplet, and bool Truth Gem awaken in harmony.', badge: 'CHAPTER 08 · SPELL 08 SHAPESHIFT', cardH: 'Awakening str, int, float & bool', cardP: 'Cast SHAPESHIFT to inspect all four core Python data spirits in real time.', atmo: 'Crystal Bioluminescence' },
    zh: { short: '08 · 水晶聖殿', kicker: '第 08 章 · 水晶聖殿', title: '四大資料型態', sub: '小絲的青藍水晶項圈喚醒心電感應，與整數石像、浮點水滴及布林真理寶石共鳴甦醒。', badge: '第 08 章 · 第八咒 SHAPESHIFT', cardH: '喚醒 str、int、float 與 bool', cardP: '點擊施法即時感應四大 Python 核心資料精靈的共鳴。', atmo: '水晶生物螢光強度' },
    spell: 'type("String"), type(20), type(3.5), type(True)',
    d: { a: 'c08_day', b: null, mid: null, hero: 'c08_hero', fg: 'c08_fg' },
    m: { a: 'm_c08_day', b: null, mid: null, hero: 'm_c08_hero', fg: 'm_c08_fg' }
  },
  {
    idx: 9, code: '09', biome: 'forge', burst: '#fb923c',
    en: { short: '09 · Grimsby’s Forge', kicker: 'Chapter 09 · Master Grimsby’s Forge', title: 'Rhythm of the Loop', sub: 'Hatless Master Grimsby lowers his brass goggles, tempering enchanted alloy through the steady rhythm of a Python for-loop.', badge: 'CHAPTER 09 · SPELL 09 LOOP', cardH: 'Repeating Strikes with range()', cardP: 'Change the range() repeat count (e.g. 3 or 5) and cast LOOP at the forge.', atmo: 'Amber Furnace → Molten Dusk' },
    zh: { short: '09 · 格林斯比工坊', kicker: '第 09 章 · 格林斯比大師鍛造坊', title: '迴圈的節奏', sub: '戴著黃銅護目鏡的格林斯比大師揮動鍛鎚，教導凱用 Python for 迴圈千錘百鍊。', badge: '第 09 章 · 第九咒 LOOP 迴圈', cardH: '以 range() 掌控鍛造節奏', cardP: '修改 range() 次數（例如 3 或 5）並施展 LOOP 啟動鍛鎚迴圈。', atmo: '熔爐金光 → 熾紅暮色' },
    spell: 'for i in range(4): strike("Temper!")',
    d: { a: 'c09_day', b: 'c09_dusk', mid: 'c09_mid', hero: 'c09_hero', fg: 'c09_fg' },
    m: { a: 'c09_day', b: 'c09_dusk', mid: 'c09_mid', hero: 'c09_hero', fg: 'c09_fg' }
  },
  {
    idx: 10, code: '10', biome: 'illusion', burst: '#a78bfa',
    en: { short: '10 · Twin Illusion Paths', kicker: 'Chapter 10 · Twin Illusion Paths', title: 'Eye of Equality', sub: 'Two shimmering roads mirror each other in twilight—Kai casts == SIGHT to reveal which trail carries truth.', badge: 'CHAPTER 10 · SPELL 10 SIGHT', cardH: 'Testing Truth with ==', cardP: 'Compare both sides below and cast SIGHT to expose the illusion.', atmo: 'Sunlit Fork → Twilight Mirage' },
    zh: { short: '10 · 雙生幻影之路', kicker: '第 10 章 · 雙生幻影之路', title: '真理之眼', sub: '兩條閃耀岔路彼此映照——勇者凱施展 == SIGHT 洞察咒語，識破幻象找出真路。', badge: '第 10 章 · 第十咒 SIGHT 洞察', cardH: '以 == 檢驗真實路徑', cardP: '比對下方左右兩側字串並施展 SIGHT，立即揭開幻影真相。', atmo: '岔路白晝 → 幻影暮色' },
    spell: '"Truth" == "Truth"',
    d: { a: 'c10_day', b: 'c10_dusk', mid: 'c10_mid', hero: 'c10_hero', fg: 'c10_fg' },
    m: { a: 'c10_day', b: 'c10_dusk', mid: 'c10_mid', hero: 'c10_hero', fg: 'c10_fg' }
  },
  {
    idx: 11, code: '11', biome: 'crossroads', burst: '#fbbf24',
    en: { short: '11 · Final Crossroads', kicker: 'Chapter 11 · The Final Crossroads', title: 'Lantern of Choice', sub: 'At the stone crossroads, the Hooded Signpost-Keeper raises an amber lantern as Kai combines kindness and courage with Boolean logic.', badge: 'CHAPTER 11 · BOOLEAN GATE', cardH: 'Unlocking the Citadel Gate', cardP: 'Toggle True / False below and cast to test the crossroads gate.', atmo: 'Amber Crossroads → Starlit Gate' },
    zh: { short: '11 · 終焉十字路口', kicker: '第 11 章 · 終焉十字路口', title: '抉擇之燈', sub: '在古老石柱路口，兜帽守路人高舉琥珀提燈，見證凱以布林邏輯結合善意與勇氣。', badge: '第 11 章 · 布林邏輯之門', cardH: '開啟通往堡壘的條件之門', cardP: '切換下方 True / False 並施法，測試十字路口之門是否開啟。', atmo: '琥珀路口 → 星夜古門' },
    spell: 'kindness = True; courage = True; kindness and courage',
    d: { a: 'c11_day', b: 'c11_dusk', mid: 'c11_mid', hero: 'c11_hero', fg: 'c11_fg' },
    m: { a: 'c11_day', b: 'c11_dusk', mid: 'c11_mid', hero: 'c11_hero', fg: 'c11_fg' }
  },
  {
    idx: 12, code: '12', biome: 'citadel', burst: '#fde047',
    en: { short: '12 · Citadel → Dawn', kicker: 'Chapter 12 · Obsidian → Dawn', title: 'Shatter the Curse', sub: 'Kai and String confront the 6-limbed Bug King in the Citadel of Core—until all Eleven Spells awaken the Baby Praying Mantis Spell Guardian.', kickerDawn: 'Chapter 12 · Dawn Restoration', titleDawn: 'Dawn of Pythonia', subDawn: 'Golden sunlight floods the Citadel as the Baby Praying Mantis Spell Guardian restores harmony across the kingdom.', badge: 'CHAPTER 12 · SPELL 11 FATE', cardH: 'From Obsidian Shadow to Golden Dawn', cardP: 'Change power (e.g. 250 vs 360) and cast FATE to test the Dawn threshold.', atmo: 'Obsidian → Dawn Relight' },
    zh: { short: '12 · 核心堡壘 → 黎明', kicker: '第 12 章 · 黑曜暗影 → 黎明', title: '破除詛咒', sub: '勇者凱與小絲在核心堡壘直面六足蟲王——直到十一道咒語喚醒幼年螳螂咒語守護者。', kickerDawn: '第 12 章 · 黎明復甦', titleDawn: 'Pythonia 黎明', subDawn: '金色晨光灑滿核心堡壘，幼年螳螂咒語守護者讓王國重回翡翠般的生機與和諧。', badge: '第 12 章 · 第十一咒 FATE 命運', cardH: '從黑曜暗影迎向金色黎明', cardP: '更改能量數值（例如 250 或 360）並施法，測試核心堡壘復甦門檻。', atmo: '黑曜 → 黎明重打光' },
    spell: 'power = 360; restore() if power > 300 else retry()',
    d: { a: 'c12_day', b: 'c12_dusk', mid: null, hero: 'c12_hero', fg: 'c12_fg' },
    m: { a: 'm_c12_day', b: 'm_c12_dusk', mid: null, hero: 'm_c12_hero', fg: 'm_c12_fg' }
  }
];

const UI_I18N = {
  en: {
    nav_studio: '3D Studio', nav_atlas: '82 Layers', nav_cta: 'Storybook ↗',
    audio_off: 'Sound', audio_on: 'Biome', gyro_off: 'Tilt', gyro_on: 'Tilt On', gyro_demo: 'Tilt Sim', gyro_denied: 'Blocked', gyro_prompt: '🧭 2.5D Tilt', gyro_enable: 'Enable', phone_badge: '9:16 Mobile Preview',
    scroll_cue: 'Scroll ↓', cast_btn: '▶ Cast', lb_close: 'Close ✕',
    drag_hint: 'Drag stage to orbit 3D stack',
    st_eyebrow: 'Act 02 · 13-Chapter Dual-Aspect Architecture Inspector',
    st_heading: 'Complete 13-Chapter 3D Exploded Layer Studio',
    st_lead: 'Inspect all 13 Pythonia chapters in 16:9 Widescreen Desktop or 9:16 Vertical Mobile—explode the Z-axis stack, drag to orbit in 3D, scrub Day→Dusk relights, and toggle RGBA cutouts.',
    st_ar_16: '16:9 Desktop', st_ar_9: '9:16 Mobile',
    btn_explode: 'Explode 3D Stack', btn_collapse: 'Collapse to 2D', btn_reset: 'Reset View',
    lbl_depth: 'Parallax Camera Scrub',
    tog_bg: 'Z=1 · Background & Relight', tog_typo: 'Z=2 · Depth-Interleaved Headline',
    tog_mid: 'Z=3 · Midground Plane', tog_hero: 'Z=4 · Hero 4.0H Transparent Cutout', tog_fg: 'Z=5 · Foreground Edge Frame',
    at_eyebrow: 'Act 03 · Complete 13-Chapter Zero-Drift Vault',
    at_heading: '82 Verified Layers (60 Desktop + 22 Portrait) & Live Portals',
    at_lead: 'Click any layer below to inspect it at full resolution over an alpha checkerboard. Every single transparent plane across all 13 chapters passed automated RGBA alpha auditing.',
    flt_all: 'All 82 Layers', flt_16: '16:9 Desktop (60)', flt_9: '9:16 Portrait (22)',
    p1_kicker: 'LIVE PORTAL · 01', p1_title: 'Interactive Storybook', p1_desc: "Read Hero Kai's complete illustrated journey across the Kingdom of Pythonia with all Eleven Ancient Spells.", p1_cta: 'Launch kaipy.netlify.app ↗',
    p2_kicker: 'LIVE PORTAL · 02', p2_title: 'Pythonia Coding Hub', p2_desc: 'Practice live Python spells, interactive challenges, and companion quests in the browser coding studio.', p2_cta: 'Open Coding Hub ↗',
    p3_kicker: 'LIVE PORTAL · 03', p3_title: 'Bilingual Manga Comic', p3_desc: 'Explore the full-color EN / ZH_TW manga chapters anchored to the same Normal 4.0H visual bible.', p3_cta: 'Read Manga Comic ↗',
    footer_txt: 'Hero Kai · Scrolls of Pythonia — Complete 13-Chapter Dual-Aspect Bilingual Showcase v5.5 (3D Tilt, Spotlight & Gyro) · 82 Zero-Drift Normal 4.0H Layers'
  },
  zh: {
    nav_studio: '3D 工作室', nav_atlas: '82 圖層', nav_cta: '故事書 ↗',
    audio_off: '音效', audio_on: '環境音', gyro_off: '體感', gyro_on: '體感開', gyro_demo: '體感模擬', gyro_denied: '未授權', gyro_prompt: '🧭 2.5D 體感視差', gyro_enable: '啟用', phone_badge: '9:16 手機直式預覽',
    scroll_cue: '向下捲動 ↓', cast_btn: '▶ 施法', lb_close: '關閉 ✕',
    drag_hint: '拖曳舞台自由旋轉 3D 圖層',
    st_eyebrow: '第二幕 · 全 13 章雙比例互動 3D 圖層檢視器',
    st_heading: '全 13 章 3D 爆炸圖層工作室',
    st_lead: '完整檢視 Pythonia 全 13 章的 16:9 桌面寬螢幕與 9:16 手機直式構圖——展開 Z 軸立體堆疊、拖曳旋轉 3D 視角、滑動日夜重打光並開關透明圖層。',
    st_ar_16: '16:9 桌面版', st_ar_9: '9:16 手機版',
    btn_explode: '展開 3D 圖層', btn_collapse: '收合為 2D', btn_reset: '重設視角',
    lbl_depth: '視差鏡頭橫移',
    tog_bg: 'Z=1 · 遠景背景與重打光', tog_typo: 'Z=2 · 景深交錯標題層',
    tog_mid: 'Z=3 · 中景景深層', tog_hero: 'Z=4 · 勇者凱 4.0H 透明角色層', tog_fg: 'Z=5 · 前景邊框遮罩層',
    at_eyebrow: '第三幕 · 全 13 章零漂移雙比例資產庫',
    at_heading: '82 張品管圖層（60 桌面 + 22 直式）與線上入口',
    at_lead: '點擊任一張圖層即可在透明棋盤格上放大檢視。全部 13 章節的透明圖層皆通過 RGBA 透明度自動品管。',
    flt_all: '全部 82 圖層', flt_16: '16:9 桌面 (60)', flt_9: '9:16 直式 (22)',
    p1_kicker: '線上入口 · 01', p1_title: '互動故事書', p1_desc: '完整閱讀勇者凱在 Pythonia 王國的插畫冒險與十一道遠古咒語。', p1_cta: '前往 kaipy.netlify.app ↗',
    p2_kicker: '線上入口 · 02', p2_title: 'Pythonia 程式工坊', p2_desc: '在瀏覽器互動教室中親手練習 Python 咒語、關卡挑戰與夥伴任務。', p2_cta: '開啟程式工坊 ↗',
    p3_kicker: '線上入口 · 03', p3_title: '雙語全彩漫畫', p3_desc: '探索遵循相同 Normal 4.0H 視覺聖經打造的英／繁中雙語漫畫章節。', p3_cta: '閱讀雙語漫畫 ↗',
    footer_txt: '勇者凱 · Pythonia 捲軸 — 全 13 章雙比例雙語展示 v5.5（3D 傾斜、聚光與陀螺儀）· 82 張零漂移 Normal 4.0H 圖層'
  }
};
