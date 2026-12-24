# Playtest findings

Agent playtests on the release candidates. Ticked = fixed, or ruled with the reason. Evidence (shots, states, reports):
`work/playtest/<session>/` (not in git). Coverage and what nobody played: the end of this file.

## Wave 1: rc1 (sha1 202ad115), nine playtesters, 2026-12-24

- [x] text - save message (22DE), found by all who saved (rc1_ch15_16b 0007) - the turning gears cover "power." - fixed: own
  box group SAVING, 174 px, so the build breaks the line before the gears; the width gate now holds it
- [x] wording - name keyboard help (0A70, rc1_ch01 0015) - says tab "Alphanumeric", the tab reads "Letters" - fixed
- [x] wording - event bar (05BC, 05BD, 05BE, rc1_ch01 0068) - "campsite" for the Pioneer Camp - fixed
- [x] wording - choice "First... a ship?" (1325, 1327, 132C, rc1_ch01 0033) - unclear - fixed: "A ship first?"
- [x] wording - Cordiel (206E, rc1_ch01 0079) - plural answer to "What's Amazia?" - fixed
- [x] wording - Cordiel (1162, 212A, rc1_ch01 0119) - "one lot of Bone Scraps" - fixed: "one each of"
- [x] wording - Effimera's choice (2941, rc1_ch13_14a 0040) - asks about her, the answer is about Falena - fixed. The four
  other lines with this Japanese ask the person they are said to and stay
- [x] wording - Falena (0FF1, rc1_ch13_14a 0045) - two ellipses in a row - fixed
- [x] wording - Chermon's topic (1265, rc1_ch05_06b 0015) - "This Monimon Island?" - fixed
- [x] wording - Anselmon (20AD, rc1_ch05_06b 0027) - ", that was made" - fixed
- [x] wording - Ipo (10B3, rc1_ch07_08a 0015) - stacked negatives - fixed
- [x] wording - Lutre about Ipo (2CDD, rc1_ch07_08b 0024) - "short" against "big body" - fixed: "stocky"
- [x] wording - Chemento (2826, rc1_ch02_04 0030, rc1_ch17_21a 0036) - a page ends in mid-sentence - fixed: two sentences
- [x] wording - Elba (12D7, rc1_ch17_21b 0021) - "and only then, you do need it" - fixed
- [x] wording - Message Clerk, caption of Small Talk (graphics, rc1_ch17_21a 0071) - "Message for talks" - fixed: "Message for
  friends who talk to you"
- [x] text - record captions start over the number gear (rc1_ch17_21a 0010) - ruled: the original's own; 118 of its 200
  captions do, 46 of ours
- [x] text - "Where are Bone Scraps?" sits 3 px left of the other choices (115E, rc1_ch01 0082) - ruled: 119 px in a box measured
  at 120, so only the padding before the cursor is missing
- [x] wording - Meadow Rat drops Grass Rat items (rc1_ch01 0101, rc1_ch02_04 0087) - ruled: the Japanese has two names too, and
  Rutile (1BEA) tells the player which animal to hunt
- [x] wording - Scoreboard: "Total Materials" on the button, "Materials Held" in the list (rc1_ch17_21a 0070) - ruled: two different
  labels in the original
- [x] wording - Wireless Station: Y "Delete" opens Delete Friend (rc1_ch17_21a 0067) - ruled: the button holds 52 px, and the page
  it opens says "Delete Friend"
- [x] wording - Piemont: "connect to Wi-Fi Connection", small "wireless play" (2DA3, 2DA1, rc1_ch17_21a 0075, 0077) - ruled: glossary
  terms; Wi-Fi Connection is the name of Nintendo's service
- [x] wording - Pral (2709, rc1_ch09_10a 0002) - comma inside the quotes - ruled: quoted speech, the usual place
- [x] wording - name entry: the cursor moves by full-width cells (rc1_ch01 0018) - ruled: the original's cell grid (D10)

## Wave 2: rc2 (sha1 6b29e272), eleven playtesters, quests open (tools/debug/queststates.py), 2026-12-24

- [x] wording - "Beat the hermit crab!", "Beat the gecko!" (1D2C, 1E07, rc2_ch08 0044) - a report that reads as an order - fixed: "I beat"
- [x] wording - Criniere (1CDA, rc2_ch08 0036) - "they" seemed to be the Klokwurk - fixed
- [x] wording - pages cut in mid-sentence (219A rc2_ch12 0061, 2D29 rc2_ch17 0048) - fixed, with the 15 others the whole script had
- [x] wording - Binn (273F, rc2_ch12 0012) - tense against the answer - fixed
- [x] wording - Permon (1BBB, rc2_ch06/permon 0001) - hard to follow - fixed
- [x] wording - "Cancer Club" (07B7, rc2_ship 0019) - fixed: "Crab Club"
- [x] wording - "Milk Medical", "Skin Medical" (0887, 0893, rc2_ship 0059) - fixed: "Medicine", in all five names of the family
- [x] wording - mercenary moves, "A spark Volt attack" (27B0, rc2_ship_c 0006) - fixed in the nine lines with a bare noun
- [x] wording - "Survey Team got cash?" (2646, rc2_ch17 0034) - fixed
- [x] wording - "How have you been?" gets yes/no answers (2CBA, rc2_nomad 0013; eight people after the ending) - fixed: "Have you been
  well?"
- [x] text - the crew on shore open an empty box (rc2_ch15 0004, rc2_ship 0048) - ruled: made-up friends of the debug start; the original
  does the same from the same start (work/qa/play/jpcrew)
- [x] text - "Great Clockwork secret" touches the list's right frame line (rc2_ch10 0023) - ruled: 120 px in a box measured at 120,
  nothing is cut
- [x] wording - a line that ends on the first word of the next sentence (rc2_ch08 0038) - ruled: how a full line wraps
- [x] wording - "Collar Shop" (rc2_ship 0024) - ruled: くびわ is the game's own word for the whole class, signs and glossary agree,
  and the shop's text explains what the collars do

- [x] staff roll (wave 1): ragged gold edge under the logo, thin black lines over the gears (rc1_ch15_16e 0003) - ruled: the original's. The
  gold is there behind the kana, and the lines are in 62 of 122 frames of the original against 131 of 298 of ours
- [x] wording - Perpetuum "How do you start them?" (1053, rc2_crisalide 0020) - "them" has no referent when the menu opens - fixed:
  "Great Clockwork how-to", as quest 95 already had it, which the four copies in quests 85 and 95 share
- [x] wording - Stobo "Where're Ecumeneans?" (12F4, rc2_crisalide 0015) - fixed: "Where are Ecumeneans?"
- [x] text - Perpetuum's pages cut in mid-sentence (1054, 209D, rc2_crisalide 0022, 0025) - fixed with the other cut pages
- Not reached by any tester: the fight of quest 97 (Chiocciola) and the rewards of quests 79, 80, 92 and 97, which need people on other
  islands. Their lines were all shown in the game's own box (`tools/debug/strings.py all`).
