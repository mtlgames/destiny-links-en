# Reading notes, part 1 (quests q001-q040)

q001-q032 = Leion Island (レイオン島) requests, q033-q040 = Monimon Island (モニモン島) requests. Quest numbers are NOT story order (q012 pays off in q005; q020 -> q021 -> q008). "Inferred" marks anything the text does not state.

## 0. How a quest file is built
- EVENTBAR x4 on accepting: "quest added" + title / salutation / short letter / signature. Then "quest clear" + title + reward (ほうしゅう). The letter is written in the asker's own voice. The title inside the bars must equal QUESTTITLE.
- Salutation is characterisation: `{FA80}さんへ` (Cordiel, Parlier), `{FA80}へ` (most), `{FA80}～♪` (Mimet; `{FA80}～！` in q022).
- Fixed signatures: アメイジア調査団　コーディエルより; アメイジア調査団長　フラダルより; アメイジア調査団　パーリエより; シェフ！　のミメットより (she insists on "Chef!"); 動物大すき♪　ルチルより; 早く大人になりたいマルテンより; 村長チェメントより; 造船係員より; モームの[name]より (Permon signs モームのペルモンなの, Elwelmon モームのエルウェルモンだ, Anselmon モームのアンセルモンですの～).
- The same SELECT line is often put to several NPCs: keep it identical across them.
- The last QUESTSTEP of each quest is a past-tense summary, sometimes a joke (2100, 2959).

## 1. Plot

**Leion, main thread**
- **q007 はじめてのクエスト！** First quest: get Lord Fladal's signature on the ship papers for the shipyard clerk, then hear the "important talk" from the exploration-record clerk. Gag: the clerk says "the old lady over there" (145D); if the player goes to Elba instead, she is mortally offended (27E8).
- **q001 スコップの作り方** Cordiel has the player get bone scraps and a hide scrap from field rats and make a shovel.
- **q002 素材を掘り当てろ** Dig up one stone lump, the "final test". Cordiel gushes about one-handed weapons and catches herself (116A). Fladal was once shredded by rats for lack of a stone ring (1172).
- **q003 ナゾのかいぶつ！** Something ship-sized with a "red head, greenish body" gnaws wood. Linea saw it, Rutile works out it is an insect. Side talk: Fladal's "Special Mission" (とくべつにんむ) is withheld until the islanders trust the player.
- **q004 きょだいモンスターをたおせ！** The Special Mission: the insect attacked a survey party, the player kills it (ジュエルカミキリ). Fladal then introduces Chermon, a Moum boy whose boat broke, and asks the player to take him home to Monimon and look at the "ハツジョー" (1262). 1630 "もうひとりもな" (one more person waiting) = Chermon.
- **q017 こわし屋フラダル！** Fladal broke the precious clockwork part he meant to send home to win extra budget; get another from the giant monster.
- **q026 鉄を手に入れろ！** The expedition has secretly run out of true iron (真鉄). He expects the advanced south to have it lying about; it does not. It must be synthesised: 10 iron shards = 1, so 80 shards = 8.
- **q027 調査隊を　すくいだせ！** A survey party vanishes in the Monimon cave after ignoring Moum warnings about the Crab. Arun has already carried them to the village when the player arrives; Shumermon nurses them and hands over their report. The final step reads "探し出し（てもらっ）た" (found them, or rather had them found).
- **q028 ナゾのお宝地図！？** That injured party's "treasure map" is a Fafne sea chart of the Leion-Monimon-Psychron route, already known. Chain: Chimento -> Arun -> Zecca, who reads the script.
- **q032 友情マックス！** Reward for doing every Leion request. Passwords 「心の友よ！」 (to Parlier) then 「友情マックス！」 (to Fladal). Fladal's gift: "...Money!!"

**Leion, Mimet's food quests**
- **q016 パンを作ろう！** She wants bread; ムギギムギ is a bitter weed that works once leached. "どく見…　じゃなくて" (poison-tas... I mean, first sample, 1AC6).
- **q010 ガール・ミーツ・ミート！** Meat for a pie. Rutile recommends field rat, to the player's horror; Mimet is delighted.
- **q012 あまいフルーツ！** Two "fruits" (underground coconuts) for a secret "we" are making. Payoff: the cake in q005, and again the ice cream in q023.
- **q005 ケーキをとどけよう** She has a cream cake and needs a girl with a birthday soon, without asking directly. Chimento remembers it is Parlier (same day as his mother). Parlier cries; her thank-you letter in huge letters says "Thank you / I love you all!" (1DA2).
- **q022 氷を取ってこよう！** Urgent ice from the north, reason withheld ("that child", 1DD4).
- **q023 アイスのお礼** Payoff of q011/q012/q022: the ice cream was for a feverish little girl, Celis, on a passing ship. Her shaky letter thanks "the ice cream person"; Mimet says the thanks belong to the player. Sincere ending.
- **q024 エスカルゴを手に入れろ！** She wants snails; Ipo gives a dried Ice Snail, really an old rain charm. Mimet ate insects as a child and compares flavours (1E15).
- **q014 アオジル飲みたい！** Fladal wants a health drink of ground leaves; Linea picks アンコウバナ (not poisonous, very bitter). Both drink it: his voice breaks, the player weeps.
- **q029 ラ・カリー！** Fladal wants "curry", which nobody here knows. Shumermon gives Spice Powder and warns not to sniff it; the warning comes too late (2024).
- **q030 カリーのおかわり！** Mimet offers a hotter batch; Fladal, who had bragged, begs off (yellow-green sweat, smells like a sick grasshopper). Marten thinks her red eyes mean sorrow (2029, 2034).

**Leion, Fladal's false teeth: q020 -> q021 -> q008**
- **q020 ワイルドなキバ** Dentures from 5 broken fangs, to be a チョイワル charmer. **q021 メタルなキバ** Those made him drool; now copper shards. **q008 エコロなキバ** Those were too heavy; now wood, "natural". In q020/q021 his safe is empty, so Cordiel pays and wonders what the fangs/ore are for (2166, 2169: he says it is a secret). In 1BD6 the safe is full again. The three titles are one pattern: "Fladal's Wild / Metal / Eco Fangs!".

**Leion, others**
- **q009 ナゾの小動物をすくえ！** Rutile sends the player to save a small animal from a dragonoboar herd. It was their own piglet, playing; now it smells of humans and she must raise it, with growing panic (1EF4). **q011 ミルクを探せ！** Milk for the "stripy" piglet.
- **q006 スパイを調べろ！** Chimento asks who the spy is. Fladal, who has much to hide, decides to "消す" (erase) things. Everybody's evidence points to Chimento himself (idle, middle-aged, mayor without a village). He panics that he will be killed; Fladal meant documents, among which he found Chimento's prank card "I know your secret!" in his own handwriting. Punishment: back to being a mercenary.
- **q013 銀のスズを探せ！** Parlier lost her father's silver bell on a forbidden trip to Monimon. Shumermon has it and reveals she flattened a mob of monsters; she denies it, flustered.
- **q015 ヘタレな新人探検家** Rookie Osumil runs off after Marten mocks her. Chimento covers with 7 rat tails; Parlier saw through it, and Osumil had been hiding behind the hut next to Parlier all along (206C).
- **q018 ゆくえふめいの男** Marten wants the name of the quiet young tailor who made his hat and never came back: Arun. Cordiel asks the player to tell him only the name. **Arun is alive on Monimon** (q027, q034, q037).
- **q019 まぼろしのドラゴン** Chimento (a known liar) and Parlier saw a dragon; the answer is to use an informant once the ship is big enough. **q031 ふたたび　まぼろしのドラゴン** Mal tells the legend: to whoever beats the strongest creatures of Amazia, a dragon appears as "the last swordsman". Rutile loses interest because it has human form. Looks like the set-up for a late boss (inferred): keep 2061 precise.
- **q025 びよーんモンキーを探せ！** The "boing monkey" is really ゼンブナガザル; it does not stretch, it is just always long.

**Monimon**
- **q033 コウモリたいじなの** Shumermon lets the player win the villagers' trust: 3 bat fangs. Chermon mentions "a little secret" the Moum are unsure about (23EC): that is Arun (inferred from q034).
- **q034 だっそうようへいなの！** Permon asks "hypothetically" whether Leion hates people who ran away. Nobody does; Fladal guesses the truth and sends word that the man may do as he likes, and they are always waiting (1AFE).
- **q037 けしてしまいたいの** Emotional peak. Permon wants herbs for a medicine to "erase Arun". Shumermon fears poison. In fact Arun asked for it himself, to lose his memories and become a Moum. The recipe is only a bitter tea, and Permon swapped even that for ordinary tea. Her letter lists everything Arun ever told her about: "all Arun's precious things / things that must not be erased". Arun realises she only wanted him to stop looking back.
- **q035 ふうしゃを　なおそう！** The windmill stops; 5 ボカボカの木 from Stenon, far south, so a long-running quest. Near-miss: the player can bring ポカポカの木 (279C).
- **q036 大船に乗った気で！** Elwelmon buys volcano wood at 100 rend each so the player can afford a grade 2 ship: the Moum's disguised thank-you. Everybody congratulates; "you will always be one of the Moum" (2D80).
- **q038 トツゲキ！あさごはんなの** Anselmon and Mimet swap breakfasts through the player, each sizing up an unseen rival. Moum breakfast is five kinds of dumpling.
- **q039 しあわせになりたいの** Liermon wants "Something Seeds" whose flower brings happiness, then sees they fell from a Stonesou plant monster and will only grow another. The Moum's top answer to "what is happiness?" is "tasty dumplings".
- **q040 ふるえるハツジョーなの** The great clockwork trembled and stopped. The Moum fear it; Arun advises not to look too pleased about it.

## 2. Characters

**Leion**
- **コーディエル** Woman (0469 "あの人も女の子のひとり"). Fladal's right hand; keeps the roster and the money. わたし, always です/ます, `{FA80}さん`, others さん, マルテンくん, フラダル卿 (also "あの人"). Kind, efficient, calmly frightening: "この島では / 生きていけないと思います" (115F). Mad about one-handed weapons.
- **フラダル卿** Old man, head of the survey team; beard and perm ("あのヒゲパーマ", 27E4), false teeth. わし, キミ, name bare, staff くん (リネア, ミメット bare). 〜じゃ, 〜とる, 〜わい, 〜かね, 〜くれたまえ. Vain, broke, shady, warm underneath. "……キミだけが　たよりなんじゃ！" (1264).
- **ちびっこマルテン** Small boy. ぼく, soft 〜だよ/〜かな; name bare, コーディエルさん, チェメント村長/村長, ミメット bare. Lonely since Arun left. "……たぶん　こどもだからだね" (1D51).
- **料理研究家のミメット** Young woman, "Chef!", Linea's elder sister (1C00 姉). わたし; アンタ, name bare, あなた when buttering up; フラダルおじさん. Bossy 〜のよ/〜わ/〜でしょ, "よろしくね！". Good heart (q005, q023). "…なんで　イヤそうなのよ / しつれいしちゃうわね！" (1AC6).
- **素材研究家のリネア** Younger sister. わたし, polite, precise, apologises for 姉; ミメット when not family-modest. Has nibbled every plant here. "あまりオススメは　しませんけど" (1C0D).
- **動物ずきのルチル** Young woman; loves animals, hates insects (27CF). わたし, casual 〜わ/〜のよ/〜の！; name bare, あなた. Impulsive, scatterbrained: "だいじょうぶ　ダイジョーブ！ / まかせといて！" (1EF4).
- **チェメント村長** Man, middle-aged, "mayor" of a village that does not exist (0526, 2D97). おれ, おまえ, 〜だぞ/〜だよな/〜か. Ex-mercenary who quit in tears after a rat bite (1301); braggart ("70,000 monsters", 1D70); bad liar, kind (q015). "ガーッつって　ブワーッてな" (1D5A).
- **パーリエ先生** Woman (0516; 1ADA おんなのヒト). Gentle, always smiling. わたし (わたくし when formal, 2051), です/ます, `{FA80}さん`. 先生: the text never says of what; doctor or teacher, so check her other scenes. Secretly a monstrously strong ex-mercenary who, when flustered, slips into ッ and katakana: "そんなヤバンなこと / するわけないじゃないデスかッ！" (1AEC, shortened).
- **エルバ** Woman, not old, touchy about it (27E8). Office/ship staff who scolds Fladal (132B). わたし, polite, `{FA80}さん`. "こ・ん・ど・こ・そ…！".
- **造船係員** Man, rough: おれ, 〜ねえ, 〜ぜ, 〜てくれよ.
- **探検記録係員** Old woman (ばあさん). あたし, あんた, 〜だよ, 〜しとくれ, 〜さ.
- **オシュミル** Rookie explorer, girl (1CF0 女の子); never speaks here.
- **セリス** Little girl, letter only: "おいし　アいすクリーム　ありがと" (1DE3); child spelling, letters mixed up.
- **テフロ** Man at the east harbour (145D), mentioned only.

**Moum of Monimon** (names end in -モン). Written almost wholly in hiragana, with katakana for simple nouns and foreign ideas; no kanji except item names. Simple, honest, unhurried English, not baby talk.
- **実直なシュメールモン** Male (ぼく, inferred). Village problem-solver, healer, mechanic. Name bare, あのヒト. 〜だよ, 〜かな, 〜ね？. "{FA80}に / ケガしてほしいヒトなんか / だれも　いないんだからね？" (1AD3).
- **内気なペルモン** Others call her ペルモンちゃん; sex not stated in this part, she reads as a small girl. Refers to herself as ペルモン; nearly every sentence ends in 〜なの/〜の; pauses. Lives by the clockwork with Arun. "レイオンのひとなんか　だいッキライなの！" (2189). Third person + "なの" is her marker: find one English device (third-person self and short sentences) and keep it.
- **ちびっこチェルモン** Boy (1262 かれ). ぼく, eager: "すご～い　コウモリやっつけたんだ？" (1ADC).
- **ヒゲのエルウェルモン** Man, bearded, elder-like. おれ, おまえ, 〜のだ, 〜だぞ, 〜くれよ. Handles trade.
- **しっかりカレルモン** Woman's speech (わたし, 〜わよ, 〜わねえ). Sensible, seasick.
- **ちゃっかりリエルモン** Woman's speech (わたし, 〜わ, ♪), あなた. Lets others do the work: "わたしが / やるワケじゃないんだけどね♪" (2173).
- **おっとりアンセルモン** Woman (1B4C わたしたち　モームのじょせいは). わたし/わたくし, `{FA80}さん`, drawn-out 〜ですの～, 〜ですか～？, 〜くださいな～. Dreamy lady with sharp insight (2176).
- **まいごのアルン** Young man, human, ex-tailor of Leion, registered as a mercenary. ぼく, normal kanji, quiet 〜だよ/〜かな, name bare. Lives with the Moum, wants to be one. "……ぼくは　バカだ" (295B).

**Psychron (Steller people)**
- **リーダーのイポ** おれ, おれたち; pompous "リーダーとして", 〜のだ, 〜ではないか; generous, dim (1DC7).
- **小りこうなクー** Woman's speech (〜かしら, 〜わ). Sends you to Ipo.
- **きどり屋デファン** Blunt 〜んけど, 〜だ？; "イポにきけ　イポに".
- **のほほんゼッカ** A human-sounding traveller from "a southern island" staying on Psychron; キミら, 〜だよ, laid back. NOT Fafne: he calls them "ぶあいそうなヤツら" (2043). Sex not shown.

**South**
- **穴掘りメインゼル** Digger in the desert. Rustic 〜だよ, 〜だな, 〜だか？, だども, せんだども, おめさん. "クズ鉄でよければ　そのへんに / ゴロゴロしとるだよ" (1E48). Give a light country voice, no real-world accent spelling.
- **図書館長のマル** Fafne librarian. おれ, おまえ, よそ者; curt, contemptuous, then gives the data sheet out of respect for learning (1E3F).
- **ふてくされのシュタプ** Fafne; polite 〜ですね, sulky.
- **ふきげん長老のビン** Fafne elder. "……しらん" (20E2).

## 3. Terms

**Name sources (inferred from sound, not stated)**
- The Leion staff look like minerals and steel phases: チェメント cementite, パーリエ pearlite, マルテン martensite, コーディエル cordierite, ルチル rutile, ミメット mimetite, エルバ elbaite, リネア linnaeite, アルン alunite, オシュミル osumilite, テフロ tephroite. Proposed: **Chemento, Parlier, Marten, Cordiel, Rutile, Mimet, Elba, Linea, Arun, Osumil, Tephro**. ルチル may be softened to "Rutil". No source found for フラダル; keep Lord Fladal.
- Moum: **Shumermon, Permon, Chermon, Elwelmon, Karelmon, Liermon, Anselmon**. All end in -mon like the island Monimon; keep it.
- Steller: French animal words: ルートル loutre (otter), クリニエ crinière (mane), フルル fourrure (fur), クー queue (tail), デファン d'éléphant? Proposed **Ipo, Queue or Koo, Defan**.
- ゼッカ Italian zecca (tick), like the insect names elsewhere in names.json: **Zecca**.

**Peoples**
- **モーム人 / モーム**: "先住民", very friendly (1262). No looks given in this part. They like warmth, dumplings, dislike strong smells and spice, fear machines. Proposed **Moum** (sing. and pl.); check part 2-4 for looks.
- **ステラー (族)**: natives of icy Psychron. Almost surely Georg **Steller** (Steller's sea lion / sea cow), given the sea-mammal names. Write **Steller**, not "Stellar".
- **ファフネ人**: forest people on Hesychon, own script, a library, unfriendly, proud. Proposed **Fafne** (from Fafnir? inferred). No looks here.
- モスマン and プランタ do not appear in part 1. Meinzel's people is not named.

**Places**: 開拓キャンプ (Pioneer Camp); レイオンの森 (Leion Forest, west); モームの村; モニモンどうくつ (Monimon Cave, where the clockwork stands); 大発条 (Great Clockwork); 本国 / 王国 (the home country / the Kingdom).

**Organisation**: アメイジア調査団 (Amazia Survey Team), full name 王国開拓局アメイジア調査団 (Royal Pioneer Bureau, Amazia Survey Team). 調査隊 is a different, smaller thing: a survey *party* sent out by it. 傭兵 mercenary (the player's job, registration only, no punishment for leaving, 1B03). 装備開発部 / 素材採掘部: joke departments (Equipment Development / Materials Mining; 2058 admits the first is her hobby). 情報屋 informant, who finds rare monsters for money. 素材合成屋 material synthesist. 探検記録 / 探検記録ポイント exploration record / points (achievements).

**Clockwork**: 発条 normally reads ぜんまい/ばね; the Moum say it by ear, ハツジョー, and Fladal guesses it is 発条, "the dream mainspring (夢のゼンマイ) that turns forever" (1262). English needs a visibly naive Moum spelling of the chosen word, e.g. "Klokwurk" vs "clockwork", used in every Moum line, in the title of q040 and in SELECT lines that echo it. Moum also say チョーサタイ (調査隊, "Survay Party"), ヨウヘイ, コウエキ.

**Currency**: レンド, no source found; proposed **rend** (lower case, no plural).

**Monsters and items**
| JP | what | proposed |
|---|---|---|
| ソウゲンネズミ | grey rabbit-like field rat, bites | Meadow Rat |
| グラスネズミート | pun ネズミ + ミート | Grass Ratmeat |
| 草ネズミのシッポ | its tail | Grass Rat Tail |
| ドラゴノボア | boar with dragon traits; striped young | Dragonoboar |
| ドラゴノタスク / ドラゴノミルク | tusk / milk | Dragonotusk / Dragonomilk |
| ジュエルカミキリ | giant longhorn beetle | Jewel Longhorn |
| アイススネイル; スネイルのヒモノ | ice snail; dried one | Ice Snail; Dried Snail |
| ストーンソウ | plant monster (ソウ = 草) | Stoneweed |
| なにかのタネ | "seed of something", joke in 1B5C | Something Seed |
| ゼンブナガザル | full name テナガアシナガドウナガシッポナガザル | All-Long Monkey |
| 骨クズ, 皮のきれはし, 石くれ, おれたキバ | starter materials | Bone Scrap, Hide Scrap, Stone Lump, Broken Fang |
| どうのはへん | **copper** shard | Copper Shard |
| 鉄のはへん, 真鉄 | iron shard, refined iron | Iron Shard, True Iron |
| 発条の部品 | clockwork part | Clockwork Part |
| ポカポカの木 / ボカボカの木 | see Traps | Toasty Wood / Roasty Wood |
| カザンボク | 火山 + 木, holds heat | Volcano Wood |
| ムギギムギ | wheat-like weed, sound joke on ムギ | Wheaty-Wheat |
| アンコウバナ | anglerfish flower | Anglerbloom |
| カンミグサ / ヒカリバナ | sweet-sap herb / glowing flower | Sweetgrass / Glowbloom |
| ムカシワスレ | medicine name, "forget the past" | Bygone-Be-Gone |
| ヤシの実 | grows under sand, tastes of peach | Coconut |
| スパイスパウダー, レイオンハーブ, ケイブメープル | | Spice Powder, Leion Herb, Cave Maple |
| ちりょう薬１５ | healing item, number is part of the name | Healing Potion 15 |

Check all item names against the item table before fixing them.

## 4. Traps

1. **ポカポカの木 vs ボカボカの木**: one dot mark apart, two different items. q008 wants ポカポカ (Leion), q035 wants ボカボカ (Stenon). 279C is built on the near-miss ("おしい！"), so the English names must also look nearly alike.
2. **消す** has two meanings and both quests need the ambiguity. q006: Fladal's "消そうじゃないか" (1247) must sound like murder yet mean destroying papers (1257). q037: "erase / get rid of Arun" (1B3F, 1B45, 2187). "Erase" or "get rid of" can carry both; "kill" or "delete" spoils it.
3. **Spoilers**: q018 must leave Arun's fate open (Cordiel thinks he is probably dead). q022 must not say who the ice is for. q012 must keep "we" vague. q034: Permon's "た…　たとえば　なの！" (1AFA) must be a transparent lie. 1ADA must set up Parlier's strength, which 1301 also mentions.
4. **どう** in hiragana is 銅, copper (どうのはへん, どうはヤワくてな in 1E4A). **カラい** = spicy, but **カラ** in 1BD1 = empty (the safe).
5. **1C9E** Fladal's throat gives out: "げんごうに / いいんだが" = 健康にいいんだが, "ぢ…　実に", "よぐ　わがらん". Garble the English the same way. The last lines describe the player's crying face.
6. **Rhymes**: 1BCA モテモテのチョイワル vs ヨダレ　モレモレの / ちょいアタマワル (cool rogue / drooling fool). q010 title puns "girl meets meat". 214D 友情ナックス is the player's deliberate wrong password; Marten answers "Close!". 1FC6 心の友よ is a well-known Doraemon (Gian) phrase; Cordiel blames Fladal's taste (2056).
7. **1E35 / 1E3D** The monkey's name is テナガ + アシナガ + ドウナガ + シッポナガ + ザル (long arms, legs, body, tail); テナガザル alone is a gibbon. Translate it as one absurd compound. Rutile says "ずっと長いのね": it does not stretch.
8. **295B Permon's letter**: Moum handwriting with random katakana. It lists Arun's memories (kingdom, big ship, mercenary, hat, tailor, vest, gloves) and then what he loves. The hat links to Marten's hat in q018. Keep the list concrete, childlike in spelling, and readable. She writes his name "あルん".
9. **2189** Permon believes nobody searched for Arun; Cordiel says they did, several times (1D4C). Both are meant.
10. **Who is meant**: 0530 "これ" = Parlier's letter to Mimet. 1262 "あの子" = Chermon. 1DD4 "あの子" = Celis, not a sister. 2564 "あの子/リネア" = Mimet's sister. 1AFE "その傭兵本人" = Arun, unnamed. 27CB: Mimet is pleased *for* the player.
11. **女の子** in q005 is generous: Mimet counts Cordiel, and Parlier is an adult. "girl" is fine; do not turn Parlier into a child.
12. **145D ばあさん** is the record clerk; **27E8 Elba** quotes it as "おばあさん". Same English word in both.
13. **村長** jokes (0526 "……村　ないけど", 2D97) need "mayor" or "village chief" + "there is no village": choose one title that allows it; "Mayor" is shortest.
14. **Repeated gags to phrase alike**: ナゾのアワ (mystery froth, 1C9E and 2032); ニガエグい (1CB4, 2564); "ビミョーな顔" of the silent player (1C06, 1E0D, 2054); "ラ・" titles (1C08 ラ・アオジル, ラ・カリー); ナチュラル/ワイルド/クールにゲット in the q020/q021/q008 letters.
15. **Player**: silent, sex unknown. NPCs describe faces and reactions ("なんで　ボロボロ / ないとるんじゃ"); avoid he/she for the player.
16. **1175** has a Japanese typo ("いるというという話"); ignore it.
17. **1B5E** "ずいぶん　まるっこいのね" (Moum happiness is very *round*) is the punchline: dumplings are round.
18. **1AFA, 1B01, 2A0F and similar** may be read by the player in any order; keep each reply self-contained.
