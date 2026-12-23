"""The redrawn pictures as the console composes them: layout worked out on the NEW tiles (draw's preview uses the old)."""
import sys; sys.path.insert(0, 'tools')
from PIL import Image
import gfxtext as g

ps = g.Packs(g.disk)
print(g.draw(ps, 'menus')[0])
ims = []
for spec, box in (('menu/menu5achieve:PLAYERLISTWIN.NCER#0', (0, 0, 96, 90)), ('menu/menu5achieve:PLAYERLISTWIN.NCER#2', (0, 0, 64, 63)),
                  ('menu/menu3quest:STEPWIN.NCER#0', (0, 0, 96, 40)), ('menu/menu3quest:STEPWIN.NCER#5', (0, 0, 256, 40)),
                  ('menu/menu4monster:MATELISTWIN.NCER#0', (0, 0, 192, 30)), ('menu/menu4monster:MATELISTWIN.NCER#1', (0, 0, 192, 30)),
                  ('menu/menu4monster:PARAMWIN.NCER#0', (0, 0, 96, 90)), ('menu/menuitemparam:TEXTWIN.NCER#14', (0, 0, 256, 40)),
                  ('menu/menuitemparam:EQUIPDATAWIN.NCER#0', (0, 0, 128, 30)), ('menu/menu5achieve:SCOREWIN.NCER#0', (0, 0, 112, 30))):
    pic, _, c = spec.partition('#')
    pack, sheet, _ = ps.layout(pic)
    old = pack.first[sheet]
    pack.first[sheet] = pack.sheets[sheet][0].copy()
    im = Image.fromarray(g.view(ps, pic, int(c))).crop(box)
    pack.first[sheet] = old
    ims.append(im.resize((im.width * 3, im.height * 3), Image.NEAREST))
out = Image.new('RGB', (max(i.width for i in ims), sum(i.height + 4 for i in ims)), (255, 0, 0))
y = 0
for i in ims:
    out.paste(i, (0, y))
    y += i.height + 4
out.save('work/gfx/menus_true.png')
