# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 come from the owner's standing answers for unattended runs (2026-12-24), not from a question about this game.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-24 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order, given name first |
| D2 | 2026-12-24 | Romanization source for names | official, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. None of the first two found for this game |
| D3 | 2026-12-24 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-24 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first |
| D5 | 2026-12-24 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); the logo is already in English |
| D6 | 2026-12-24 | Specs and plans | need approval, pre-approved | Pre-approved; every checkpoint too. Never create a GitHub release or change the repo's visibility |
| D7 | 2026-12-24 | Saves the user already has | - | None; reach scenes with the debug tool |
| D8 | 2026-12-24 | Review agent | - | `claude:claude-opus-5-6:high` through the skill's `review_agent.py` |
| D9 | 2026-12-24 | Tiny Japanese lines on the old map behind the title screen (`menu/titlea`, `menu/titleb`) | redraw, keep | Keep (agent's call, open to the owner): letters about 5 px high, blurred into the parchment, that a Japanese player can't read either. They are texture, not text |
| D10 | 2026-12-24 | Name keyboard | as in the original, English first | Opens on Letters instead of Hiragana (agent's call); Latin letters in names use the narrow glyphs. All four tabs stay. The codes saved are the original's |
| D11 | 2026-12-24 | Wording in graphics that has little room | - | Agent's calls: 攻撃属性 in the Monster Guide is "Attack" (above "Weakness"; "Attack Type" is 3 px too wide); わりびき is "Sale" everywhere ("Discount" does not fit the crew's tag); shop signs use the script's names, since "One-Handed Shop Clerk" would read as a clerk with one hand |
| D12 | 2026-12-25 | Publish v1.0 | - | Yes, after the user's own play session (no reports): repo made public, GitHub release v1.0. Lifts D6's release and visibility limit for v1.0 only |
