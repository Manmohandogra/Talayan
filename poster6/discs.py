import sys, struct, pathlib
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).parent
DISC = 134
TRIO = eval(sys.argv[1])
out = Image.new('RGB', (3*(DISC+40), DISC+50), (22, 7, 16))
for i, a in enumerate(TRIO):
    im = Image.open(HERE/a["f"]).convert('RGBA'); im = im.crop(im.getbbox())
    iw, ih = im.size
    h = round(DISC*0.58/a["hf"]); w = round(h*iw/ih)
    im = im.resize((w, h), Image.LANCZOS)
    tile = Image.new('RGBA', (DISC, DISC), (40, 12, 26, 255))
    ox = round(DISC/2 - a["hx"]*w); oy = round(DISC/2 - a["hy"]*h)
    tile.alpha_composite(im, dest=(max(ox,0), max(oy,0)),
                         source=(max(-ox,0), max(-oy,0)))
    mask = Image.new('L', (DISC, DISC), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, DISC-1, DISC-1), fill=255)
    base = Image.new('RGB', (DISC, DISC), (22, 7, 16))
    base.paste(tile.convert('RGB'), (0, 0), mask)
    d = ImageDraw.Draw(base); d.ellipse((0, 0, DISC-1, DISC-1), outline=(217, 166, 72), width=2)
    out.paste(base, (i*(DISC+40)+20, 10))
    ImageDraw.Draw(out).text((i*(DISC+40)+20, DISC+22), a["f"][:16], fill=(230, 200, 140))
out = out.resize((out.width*2, out.height*2), Image.NEAREST)
out.save(HERE/'chk_discs.jpg', quality=92)
print("ok")
