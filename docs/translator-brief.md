# Translator brief - Destiny Links (Nintendo DS, 2009)

You translate part of the Japanese script of Destiny Links into English for a fan patch. It is a warm, funny action RPG: a
silent mercenary (the player, girl or boy) helps the odd peoples of the clockwork islands of Amazia.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents. Do not edit anything but your own `.out.tsv` files.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - character voices and example pairs. Match these voices.
2. `docs/synopsis.md` - plot and late reveals (never give one away early), then in the `docs/story/partN.md` it names for
   your quests: the plot lines, characters and traps that concern your batches. Its name spellings are proposals.
3. `build/terms_<batch>.txt` - binding names and terms for each batch (rulings and reasons: `glossary.md`).

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker or note<TAB>form<TAB>limit<TAB>Japanese`. ` / ` = line break, `{page}` = page break. Forms: TALK (speaker's
line), SELECT (what the player says or asks to open the TALK line right after it), QUESTSTEP (goal in the quest list), the
rest are menus, items and letters. A text that occurs several times is listed once.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--` (plus ♪ and ★ where the
Japanese has them, and full-width ＜ ＞, never ASCII `<` `>` or backslash other than `\n`).
- Write plain sentences: **the build wraps lines by itself**. Do not copy the ` / ` breaks. Write `\n` only where a break
  must fall: a title or list row on its own line, a letter's layout, "Found: ..." rows.
- TALK: keep a `{page}` where the Japanese page break is a beat (a pause, a turn, a punchline). A page that needs more
  than three lines is split by the build at a sentence end. Aim at about 120 letters a page. Two short pages may be joined
  if no beat is lost.
- Every other form has a hard limit of lines (column 4) and one page unless the Japanese has more.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
One line: `python -X utf8 tools/batches.py fit "text" --id 0430` shows how the build breaks it, and every check.
If the glossary check fires on a line where the Japanese word means something else, word the line so that it passes; if that
would make it wrong, report it as UNSURE.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Keep the speaker audible (style reference). Register markers must turn into English devices, not vanish. A line any
  speaker could have said is a mistake.
- Natural spoken English with contractions. No calques ("It can't be helped", "as expected of", "I'll do my best!" by
  reflex). "……" alone stays "...".
- Honorifics stay, hyphenated, where the Japanese has them: {FA80}さん -> {FA80}-san, マルテンくん -> Marten-kun,
  パーリエ先生 -> Pearlie-sensei, ルカンさま -> Lukan-sama ("Lukan the Great" when he says it of himself). フラダル卿 ->
  Lord Fladal. 村長 -> Mayor, 長老 -> Elder. Never add one the Japanese does not have.
- The player: no he/she, boy, girl, lad. NPCs of known sex: see the glossary.
- Placeholders: copy every {FAxx}. {FA80} is the player's name; no a/an right before it, no "s" glued on but `'s` is fine.
- Never abbreviate a name or term to fit. If a line can't fit without losing meaning, keep the meaning and report `LONG: id`.
- Money: "360 rend". Full-width digits and letters become ASCII. Buttons: A Button, B Button, L Button, START, SELECT.

## Fixed wording
| JP | EN |
|---|---|
| クエストが追加されました！ | New quest added! |
| クエストクリア！ / ほうしゅう：３６０レンド | Quest clear! / Reward: 360 rend |
| アメイジア調査団より (sender) | Amazia Survey Team; フラダルより -> "Lord Fladal, Head of the Amazia Survey Team" as space allows |
| 入手情報：レイオンの森　採掘 / モンスター / 他 / 素材合成 | Found: Leion Forest, digging / monsters / and elsewhere / Found: Synthesis |
| 斬 / 打 / 突 / 燃焼 / 冷却 / 電気 属性 | Slash / Strike / Pierce / Fire / Cold / Volt (attack) |
| ヤケド / トウケツ / シビレ / ネムリ | Burn / Freeze / Shock / Sleep (トウケツ発生りつ：★★ -> Freeze chance: ★★) |
| 性能：★ / リチャージ / いりょく / 攻撃力 / 防御力 | Effect: ★ / recharge / power / attack / defense |
| 片手武器 / 両手武器 / 銃器 / 化学書 / 医学書 / 楽器 | one-handed weapon / two-handed weapon / gun / chemistry book / medical book / instrument |
| 装備 / 素材 / 素材合成 / 倉庫 / 港へもどる | equipment / material / synthesis / storage / Return to Port |
| 探検記録 / 探検記録ポイント / モンスターずかん | exploration record / exploration record points / Monster Guide |
| ＜チャレンジレベル：３＞ / ～...～ (subtitle) | ＜Challenge level: 3＞ / -...- |
| せつめいは　いじょうです | That's all for the explanation. |
| たのまれて / おねがい by an NPC | never "I have a request": "Could you do something for me?", "Do me a favor" |

## Mistakes from earlier reviews
- Hearsay kept: という / らしい / だそうです are "said to", "I hear"; never turn a rumour into a fact.
- Rough or cocky speakers keep their voice in letters, quest texts and one-line bubbles too, not only in long talks
  ("good work, I tell ya!", not "I do good work").
- A pasted-on marker is not a voice: "eh?" or "I say" only where the sentence really invites it.
- A cut-off slip must point the right way ("The ladies will... No, er..."): an English fragment that could be a whole
  word or another joke misfires.
- しょうげき is an impact, not a "shock" (Shock is the ailment シビレ). Skill names used as plain verbs or amounts are
  lower case (10,000 volts; reads an attack).
- Stiff literal goals and choices: write what a player would say ("Collect the item to pass on").
- A line that ends in ♪ or a page that ends mid-sentence in Japanese may be re-cut in English; the {page} beats that
  carry a pause or a punchline stay.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
