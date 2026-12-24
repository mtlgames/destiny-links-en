"""Writes gfx/menus.tsv. Run from the repo root.

Labels that are their own object lying over a frame ("sil" below) cannot use a rectangle of the cell: where the
object is see-through the tool addresses the frame's tile. Their rows are one-pixel-high runs in the tile sheet."""
import sys; sys.path.insert(0, 'tools')
import numpy as np
import gfxtext as g

ps = g.Packs(g.disk)
rows, sils = [], []
M = 'menu/'


def r(pics, cells, x, y, w, h, back, style, last):
    rows.append((pics, str(cells), x, y, w, h, back, style, last))


def clear(pics, x, y, w, h, back):
    r(pics, 0, x, y, w, h, back, 'menus_tab', 'c')


def sil(pic, cells, x, y, w, h, tries):
    """A label object lying over a frame, drawn inside the part x y w h. tries: (style, text), best first."""
    sils.append((pic, str(cells), x, y, w, h, tries))


r('interface/interfacefrienddisp:FRIENDDATAWIN.NCER', 0, 12, 5, 200, 13, 'right', 'menus_friend',
  "l+0,-1 A friend's report has arrived")
# the other pictures that really show these tiles
r('interface/interfacefrienddisp:BUTTON_A.NCER', '0,4', '-', '-', '-', '-', 'shared', '-', '-')

t = M + 'charamake:TITLEWIN_B.NCER'
r(t, 0, 110, 12, 142, 19, 'right', 'menus_title', 'r Choose a Character')
r(t, 1, 80, 12, 116, 19, 'right', 'menus_title', 'r Choose Colors')
r(t, 2, 68, 12, 88, 19, 'right', 'menus_title', 'r Enter a Name')
r(t, 3, 40, 12, 116, 19, 'right', 'menus_title', 'r Confirm Settings')

for c, name in enumerate('Captain Explorer Soldier Boy Blacksmith Doctor Chemist Musician'.split()):
    r(M + 'charamake:VISUALLIST_A.NCER', c, 6, 1, 108, 30, 0,
      'menus_plate_n' if name == 'Blacksmith' else 'menus_plate', 'c+4,0 ' + name)

keys = ' '.join(f'{M}keyboard:KEYBRD{k}.NCGR' for k in (10, 15, 20, 25, 30, 35, 40))
r(keys, 0, 3, 7, 44, 9, 8, 'menus_tabw', 'c Hiragana')  # at 88 % the H reads as an N
clear(keys, 8, 16, 1, 1, 8)
clear(keys, 9, 16, 42, 2, 8)
r(keys, 0, 52, 7, 42, 9, 8, 'menus_tab', 'c-1,-1 Katakana')
clear(keys, 51, 7, 1, 9, 8)
clear(keys, 51, 16, 5, 2, 8)
clear(keys, 72, 16, 22, 2, 8)
r(keys, 0, 99, 7, 43, 9, 8, 'menus_tab', 'c-1,-1 Letters')
clear(keys, 97, 16, 22, 2, 8)
clear(keys, 136, 16, 11, 2, 8)
r(keys, 0, 149, 7, 38, 9, 8, 'menus_tab', 'c Symbols')
clear(keys, 147, 16, 36, 2, 8)
clear(keys, 147, 7, 2, 9, 8)
clear(keys, 212, 16, 24, 2, 8)  # the tabs of the other pages end in these tiles
r(M + 'keyboard:KEYBOARD.NSCR', 0, '-', '-', '-', '-', 'shared', '-', '-')
r(M + 'keyboard:KEYBRDCUS.NCER', '0,1,2,3,5,6,7,8', '-', '-', '-', '-', 'shared', '-', '-')

for p in ('menu1status', 'menu2warehouse'):
    r(f'{M}{p}:HAVEDATAWIN.NCER', 0, 4, 3, 34, 15, 'right', 'menus_frame', 'l Owned')
    r(f'{M}{p}:HAVEDATAWIN.NCER', 0, 69, 3, 36, 15, 'right', 'menus_frame', 'l Money')

p = M + 'menu1status:PARAMWIN.NCER'
r(p, 0, 32, 26, 40, 15, 'right', 'menus_frame', 'l Attack')
r(p, 1, 32, 26, 50, 15, 'right', 'menus_frame', 'l Defense')

sil(M + 'menu3quest:STEPWIN.NCER', '*', 22, 5, 44, 16, [('menus_step1', 'Step'), ('menus_step1', 'STEP'), ('menus_stepm', 'STEP')])
r(M + 'menu4monster:KILLNUMWIN.NCER', 0, 14, 2, 56, 15, 'right', 'menus_frame', 'l Defeated')

p = M + 'menu4monster:MATELISTWIN.NCER'
# A label object has its own palette row: a frame index copied into it shows pale in the game, so these are sils too.
sil(p, '0,1', 8, 3, 64, 13, [('menus_frame1', 'Item Drops')])
sil(p, 1, 120, 4, 64, 16, [(f, 'Hard Mode') for f in ('menus_frame1', 'menus_hard10', 'menus_hard9')]
    + [('menus_frame1', 'Hard'), ('menus_hard10', 'Hard')])

p = M + 'menu4monster:PARAMWIN.NCER'
sil(p, 0, 7, 10, 57, 15, [('menus_frame', 'Attack')])  # "Attack Type" is 3 px too wide for the label object
sil(p, 0, 7, 58, 57, 15, [('menus_frame', 'Weakness')])

p = M + 'menu5achieve:ACHIEVETITLEWIN.NCER'
r(p, 5, 154, 25, 42, 14, 'right', 'menus_point', 'c Points')
r(p, 4, '-', '-', '-', '-', 'shared', '-', '-')

p = M + 'menu5achieve:PLAYERLISTWIN.NCER'
sil(p, 2, 0, 2, 40, 16, [('menus_list', 'You')])
sil(p, 2, 0, 47, 52, 16, [('menus_list', 'Friends')])

r(M + 'menu5achieve:SCOREWIN.NCER', 0, 24, 2, 88, 15, 0, 'menus_score', 'r Total Points')
r(M + 'menuitemparam:EQUIPDATAWIN.NCER', 0, 11, 1, 103, 12, 'right', 'menus_frame9', 'l+0,1 Current Equipment')
r(M + 'menuitemparam:HAVEMATEWIN.NCER', 0, 27, 72, 33, 14, 'row', 'menus_frameb', 'r Owned')
sil(M + 'menuitemparam:TEXTWIN.NCER', 14, 6, 3, 106, 17, [('menus_kills', 'Monsters Defeated')])


a = M + 'menuitemparam:ACCYWIN.NCER'
r(a, '0,1,2,3,4,5,6,7,8,9,11,14,17', 20, 2, 46, 13, 'right', 'menus_switch', 'c Switch')
r(a, '12,15,18', 31, 2, 46, 13, 'right', 'menus_switch', 'c Switch')


# empty text canvases, shown by the tool with the wrong tiles (ACCYWIN's): not drawn, only declared
r(M + 'menuitemparam:FONTAREA1_B.NSCR ' + M + 'menuitemparam:FONTAREA2_B.NSCR', 0, '-', '-', '-', '-', 'shared', '-', '-')
r(M + 'menuitemparam:ICONAREA_B.NCER', '0,6,8,9,10', '-', '-', '-', '-', 'shared', '-', '-')


# ---- the overlaid labels ----
def cells_of(pic, cells):
    cl = ps.layout(pic)[2]
    wanted = range(len(cl)) if cells == '*' else map(int, cells.split(','))
    return [(c, cl[c][0]) for c in wanted if c < len(cl) and cl[c] is not None]


def top(pic, c):
    """Sheet pixel of the topmost object at each pixel of cell c, see-through or not."""
    pack, sheet, _ = ps.layout(pic)
    keep = pack.first[sheet]
    pack.first[sheet] = np.ones_like(keep)
    pos = ps.layout(pic)[2][c][0]
    pack.first[sheet] = keep
    return pos


parts = {}
for pics, cells, x, y, w, h, back, *_ in rows:
    for pic in pics.split():
        for c, pos in cells_of(pic, cells):
            whole = (0, 0, pos.shape[1], pos.shape[0])
            parts.setdefault((pic, c), []).append(whole if back == 'shared' else (x, y, w, h))
for pic, cells, x, y, w, h, *_ in sils:
    for c, _ in cells_of(pic, cells):
        parts.setdefault((pic, c), []).append((x, y, w, h))


# cell 0 of the player list lays cell 2's two label objects over its frame
parts.setdefault((M + 'menu5achieve:PLAYERLISTWIN.NCER', 0), []).append((0, 0, 256, 80))


def siblings(pic):
    pack, sheet, _ = ps.layout(pic)
    for nm, f in pack.files.items():
        if f[:4] in (b'RECN', b'RCSN') and pack.sheet_of(nm) == sheet and nm != 'ACHIEVETITLEWIN.NCER':
            name = f'{pack.name}:{nm}'
            for c, lay in enumerate(ps.layout(name)[2]):
                if lay is not None:
                    yield name, c, lay[0]


def shown_elsewhere(pic):
    """Sheet pixels the picture's siblings use outside every label part."""
    bad = set()
    for name, c, pos in siblings(pic):
        for out in (pos.copy(), top(name, c).copy()):
            for x, y, w, h in parts.get((name, c), []):
                out[y:y + h, x:x + w] = -1
            bad.update(out[out >= 0].tolist())
    return list(bad)


def bar(pic, c, own_px, y, x):
    """0 where another object lies under the plate, else the frame pixel left of the plate."""
    pack, sheet, _ = ps.layout(pic)
    keep = pack.first[sheet]
    gone = keep.copy()
    gone[own_px] = 0
    pack.first[sheet] = gone
    beneath = g.pixels(gone, ps.layout(pic)[2][c][0])[y, x]
    pack.first[sheet] = keep
    return 0 if beneath > 0 else max(int(g.pixels(keep, ps.layout(pic)[2][c][0])[y, 5]), 0)


done = {}  # sheet picture -> {(x, y): index}
kept = []
for pic, cells, x, y, w, h, tries in sils:
    pack, sheet, cl = ps.layout(pic)
    c = cells_of(pic, cells)[0][0]
    at = top(pic, c)[y:y + h, x:x + w]
    own = (at >= 0) & ~np.isin(at, shown_elsewhere(pic))
    best = None
    for n, (style, text) in enumerate(tries):
        fill = g.styles()[style][3][0]
        for dy in range(-5, 6):
            for dx in range(-2, 12):
                ink, big = g.lettering(text, style, w, h, f'l{dx:+d},{dy}')
                if big:
                    continue
                lost = (ink >= 0) & ~own
                key = (int((lost & (ink == fill)).sum()), n, int(lost.sum()), abs(dx) + abs(dy))
                if best is None or key < best[0]:
                    best = (key, ink, dx, dy, style, text)
    key, ink, dx, dy, style, text = best
    print(f'{pic} {cells} {text} {style}: lost letter/all pixels {key[0]}/{key[2]} at {dx},{dy}')
    name = f'{pack.name}:{sheet}'
    spos = ps.layout(name)[2][0][0]
    where = {int(p): (xx, yy) for (yy, xx), p in np.ndenumerate(spos) if p >= 0}
    changed = set()
    for (yy, xx), p in np.ndenumerate(at):
        v = max(int(ink[yy, xx]), 0)
        if ink[yy, xx] < 0 and 'TEXTWIN' in pic and own[yy, xx]:
            v = bar(pic, c, at[own], y + yy, x + xx)
        if own[yy, xx] and pack.first[sheet][p] != v:
            done.setdefault(name, {})[where[int(p)]] = v
            changed.add(int(p))
    for pname, cc, pos in siblings(pic):
        hit = np.argwhere(np.isin(pos, list(changed)))
        if len(hit):
            (y0, x0), (y1, x1) = hit.min(0), hit.max(0)
            kept.append((pname, str(cc), int(x0), int(y0), int(x1 - x0 + 1), int(y1 - y0 + 1), 'keep', 'menus_tab', 'c'))

for name, pix in done.items():
    rows.append(f'# overlaid labels, in the tile sheet')
    todo_px = sorted(pix, key=lambda k: (k[1], k[0]))
    while todo_px:
        x, y = todo_px.pop(0)
        w = 1
        while todo_px and todo_px[0] == (x + w, y) and pix[todo_px[0]] == pix[x, y]:
            todo_px.pop(0)
            w += 1
        rows.append((name, '0', x, y, w, 1, pix[x, y], 'menus_tab', 'c'))
rows.append('# what those tiles show (changes nothing, declares where the change is expected)')
rows.extend(kept)

head = """# Group menus. Generated by gfx/menus_gen.py (run from the repo root): edit that.
# Textless rows: keyboard tabs clear around the holes in the tab bottoms; labels that lie over a frame are runs in
# their tile sheet (a rectangle of the cell would write into the frame's shared tiles). draw's preview lays the
# objects out from the OLD tiles, so it shows those labels clipped: gfx/menus_true.py shows them as composed.
"""
body = ''.join((v if isinstance(v, str) else '\t'.join(map(str, v))) + '\n' for v in rows)
open('gfx/menus.tsv', 'w', encoding='utf-8', newline='\n').write(head + body)
