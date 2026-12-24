"""vqa_fast.py: the skill's vqa.py, same arguments, with the EN|JP pairs made by Pillow in parallel (sheet.py takes 4 s each)."""
import os, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

from skill import SCRIPTS

sys.path.append(SCRIPTS)
import vqa  # noqa: E402

GAP = 3


def pair(sheet, jp, tmp):
    ims = [Image.open(p).convert("RGB") for p in (sheet, jp) if p]
    w = sum(i.width for i in ims)
    zoom = min(-(-vqa.MIN_W // w), 4) if w < vqa.MIN_W else 1
    if not jp and zoom == 1:
        return sheet
    page = Image.new("RGB", (w + GAP * (len(ims) - 1), max(i.height for i in ims)), (255, 0, 255))
    x = 0
    for i in ims:
        page.paste(i, (x, 0))
        x += i.width + GAP
    out = os.path.join(tmp, re.sub(r"\W", "_", sheet) + "_review.png")
    page.resize((page.width * zoom, page.height * zoom), Image.NEAREST).save(out)
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    jp = Path(sys.argv[sys.argv.index("--jp") + 1]) if "--jp" in sys.argv else None
    chunks = [a for a in sys.argv[2:] if re.search(r"chunks\w*[/\\].*\.txt$", a)]
    paths = [l.split("\t") for c in chunks for l in Path(c).read_text(encoding="utf-8").splitlines() if "\t" in l]
    with tempfile.TemporaryDirectory() as tmp:
        def one(row):
            twin = jp / f"{row[0]}.png" if jp else None
            return row[1], pair(row[1], str(twin) if twin and twin.exists() else None, tmp)
        with ThreadPoolExecutor(4) as ex:
            made = dict(ex.map(one, paths))
        print(len(made), "images ready", flush=True)
        vqa.prepare = lambda sheet, twin, _: made[sheet]
        sys.exit(vqa.main())
