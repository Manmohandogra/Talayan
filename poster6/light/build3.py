#!/usr/bin/env python3
"""PRAHAR — three light designs to choose between.

Not three colourways of one layout: the three are built differently.
  bloom   — blush and gold, centred like an invitation, rose petals
  garland — ivory with a marigold-and-rose arch over the players
  festival— cream with flat colour blocks, modern and graphic

Shared across all three: Shayan centre and a little larger, the other three at
one scale around him, each turned inward (Kevin faces right so he stands left;
Manmohan and Etienne face left so they stand right). Display face is Rozha One,
which carries Devanagari as well as Latin, so the title can appear in both.
"""
import base64, pathlib, random, struct, subprocess, sys

HERE = pathlib.Path(__file__).parent
SHELL = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
W, HT = 1080, 1350

b64 = lambda p: base64.b64encode((HERE / p).read_bytes()).decode()
F = {k: b64(f) for k, f in (
    ("roz", "rozha400.woff2"), ("rozd", "rozha400-dev.woff2"),
    ("mk3", "mukta300.woff2"), ("mk5", "mukta500.woff2"), ("mk7", "mukta700.woff2"),
    ("kh6", "khand600.woff2"), ("kh7", "khand700.woff2"))}


def png_size(p):
    return struct.unpack(">II", (HERE / p).read_bytes()[16:24])


BASE = 428          # every player at one height
LEAD = 470          # except Shayan, a little larger
ROW = [
    dict(f="n_kevin.png",    n="Kevin",    i="Piano", cx=172, fh=410),
    dict(f="n_shayan.png",   n="Shayan",   i="Vocal", cx=432, fh=LEAD),
    dict(f="n_manmohan.png", n="Manmohan", i="Tabla", cx=714, fh=BASE),
    dict(f="n_etienne.png",  n="Etienne",  i="Sitar", cx=948, fh=BASE),
]
for a in ROW:
    iw, ih = png_size(a["f"])
    a["w"] = round(a["fh"] * iw / ih)
    a["left"] = round(a["cx"] - a["w"] / 2)
    a["b64"] = b64(a["f"])


def petals(n, seed, cols, floor=HT, big=1.0):
    """Scattered flower petals, as rotated ellipses."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = rng.uniform(-40, W + 40), rng.uniform(-30, floor)
        rx = rng.uniform(9, 22) * big
        ry = rx * rng.uniform(0.44, 0.66)
        rot = rng.uniform(0, 360)
        c = rng.choice(cols)
        op = rng.uniform(0.22, 0.72)
        out.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" '
                   f'fill="{c}" opacity="{op:.2f}" transform="rotate({rot:.0f} {x:.0f} {y:.0f})"/>')
    return "".join(out)


FONTS = f"""
@font-face{{font-family:'Rozha';src:url(data:font/woff2;base64,{F['roz']}) format('woff2');}}
@font-face{{font-family:'RozhaD';src:url(data:font/woff2;base64,{F['rozd']}) format('woff2');}}
@font-face{{font-family:'Mk';font-weight:300;src:url(data:font/woff2;base64,{F['mk3']}) format('woff2');}}
@font-face{{font-family:'Mk';font-weight:500;src:url(data:font/woff2;base64,{F['mk5']}) format('woff2');}}
@font-face{{font-family:'Mk';font-weight:700;src:url(data:font/woff2;base64,{F['mk7']}) format('woff2');}}
@font-face{{font-family:'Kh';font-weight:600;src:url(data:font/woff2;base64,{F['kh6']}) format('woff2');}}
@font-face{{font-family:'Kh';font-weight:700;src:url(data:font/woff2;base64,{F['kh7']}) format('woff2');}}
*{{margin:0;padding:0;box-sizing:border-box;}}
html,body{{width:{W}px;height:{HT}px;}}
body{{position:relative;overflow:hidden;font-family:'Mk',system-ui,sans-serif;}}
.rz{{font-family:'Rozha','RozhaD',Georgia,serif;font-weight:400;}}
.dv{{font-family:'RozhaD','Rozha',serif;font-weight:400;}}
.kh{{font-family:'Kh','Mk',sans-serif;}}
.who{{position:absolute;}} .who img{{display:block;width:100%;height:100%;}}
.pet{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}}
"""


def figures(baseline):
    return "".join(
        f'<div class="who" style="width:{a["w"]}px;height:{a["fh"]}px;left:{a["left"]}px;'
        f'top:{baseline - a["fh"]}px;z-index:{4 if a["n"]=="Shayan" else 3};">'
        f'<img src="data:image/png;base64,{a["b64"]}"></div>' for a in ROW)


def namerow(top, col, sub, size=30):
    out = []
    for a in ROW:
        out.append(
            f'<div style="position:absolute;left:{a["cx"]}px;top:{top}px;width:250px;'
            f'transform:translateX(-50%);text-align:center;z-index:7;">'
            f'<div class="rz" style="font-size:{size}px;line-height:1.02;color:{col};">{a["n"]}</div>'
            f'<div class="kh" style="font-weight:600;font-size:13px;letter-spacing:.24em;'
            f'text-indent:.24em;text-transform:uppercase;color:{sub};margin-top:5px;">{a["i"]}</div>'
            f'</div>')
    return "".join(out)


def render(html, out):
    hp = HERE / f"_{out}.html"
    hp.write_text(html)
    subprocess.run([SHELL, "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    "--force-device-scale-factor=1", f"--window-size={W},{HT}",
                    "--virtual-time-budget=16000",
                    f"--screenshot={HERE / (out + '.png')}", f"file://{hp}"], capture_output=True)
    hp.unlink()
    print("rendered", out + ".png")


# ══════════════════════════════════════════════════════════ A — BLOOM
def bloom():
    INK, ROSE, GOLD, DEEP = "#5A1230", "#D2537A", "#C08A2E", "#7A1A3C"
    css = FONTS + f"""
body{{background:
  radial-gradient(120% 70% at 50% 0%, #FFF6F2 0%, #FDE7EC 42%, #F8D3DE 100%);}}
.frame{{position:absolute;inset:26px;border:2px solid rgba(192,138,46,.55);}}
.frame::after{{content:'';position:absolute;inset:8px;border:1px solid rgba(192,138,46,.30);}}
.hdr{{position:absolute;left:70px;right:70px;top:66px;text-align:center;z-index:8;}}
.dev{{font-size:52px;line-height:1;color:{ROSE};opacity:.95;}}
.mast{{font-size:132px;line-height:.94;letter-spacing:.03em;color:{DEEP};margin-top:2px;}}
.tod{{font-size:46px;line-height:1.1;color:{INK};margin-top:4px;}}
.rule{{display:flex;align-items:center;justify-content:center;gap:14px;margin-top:14px;color:{GOLD};}}
.rule i{{display:block;height:1px;width:150px;background:{GOLD};opacity:.7;}}
.rule b{{font-size:15px;}}
.floor{{position:absolute;left:0;right:0;top:700px;height:260px;z-index:2;
  background:radial-gradient(70% 100% at 50% 100%, rgba(210,83,122,.16), transparent 70%);}}
.info{{position:absolute;left:62px;right:62px;bottom:60px;z-index:8;text-align:center;}}
.dow{{font-weight:700;font-size:15px;letter-spacing:.42em;text-indent:.42em;text-transform:uppercase;
  color:{GOLD};}}
.date{{font-size:98px;line-height:.96;color:{DEEP};margin-top:4px;white-space:nowrap;}}
.vrule{{height:2px;background:linear-gradient(90deg,transparent,{GOLD},transparent);margin:18px 0 16px;}}
.ven{{font-size:40px;line-height:1.1;color:{INK};}}
.doors{{font-weight:500;font-size:22px;letter-spacing:.04em;color:{DEEP};margin-top:6px;}}
.doors b{{font-weight:700;color:{ROSE};}}
"""
    body = f"""
<svg class="pet" style="z-index:1;">{petals(46, 7, ['#E98BA6', '#F2B9C6', '#D2537A', '#F3CE8A'])}</svg>
<div class="frame"></div>
<div class="hdr">
  <div class="dev dv">प्रहर</div>
  <div class="mast rz">PRAHAR</div>
  <div class="tod rz">Times of the Day</div>
  <div class="rule"><i></i><b>&#10022;</b><i></i></div>
</div>
<div class="floor"></div>
{figures(892)}
<svg class="pet" style="z-index:6;">{petals(10, 21, ['#E98BA6', '#F3CE8A'], floor=980, big=1.25)}</svg>
{namerow(902, DEEP, GOLD)}
<div class="info">
  <div class="dow">Saturday</div>
  <div class="date rz">20 February 2027</div>
  <div class="vrule"></div>
  <div class="ven rz">Omnom</div>
  <div class="doors">Doors <b>7:00pm</b></div>
</div>"""
    render(f"<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{css}</style></head>"
           f"<body>{body}</body></html>", "prahar-bloom")


# ══════════════════════════════════════════════════════════ B — GARLAND
def garland():
    IVORY, MARI, MAG, LEAF, INK = "#FFF8EC", "#F0A32A", "#C9346B", "#2F7D6A", "#4A2314"
    rng = random.Random(5)
    beads = []
    for i in range(78):                      # a marigold garland following the arch
        t = i / 77
        import math
        ang = math.pi * (1 - t)
        cx = 540 + 470 * math.cos(ang)
        cy = 468 - 330 * math.sin(ang)
        r = rng.uniform(13, 21)
        c = rng.choice([MARI, "#F7C45A", MAG, "#E4663F"])
        beads.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{c}" opacity="{rng.uniform(.75,1):.2f}"/>')
    css = FONTS + f"""
body{{background:linear-gradient(180deg,{IVORY} 0%,#FFF1DC 58%,#FDE6D2 100%);}}
.hdr{{position:absolute;left:0;right:0;top:150px;text-align:center;z-index:8;}}
.dev{{font-size:44px;line-height:1;color:{MAG};}}
.mast{{font-size:124px;line-height:.94;letter-spacing:.02em;color:{INK};margin-top:0;}}
.tod{{font-size:44px;line-height:1.08;color:{MARI};margin-top:2px;}}
.tag{{display:inline-block;margin-top:16px;font-weight:700;font-size:13px;letter-spacing:.32em;
  text-indent:.32em;text-transform:uppercase;color:{IVORY};background:{LEAF};
  padding:8px 20px;border-radius:999px;}}
.stage{{position:absolute;left:0;right:0;top:688px;height:230px;z-index:2;
  background:radial-gradient(64% 100% at 50% 100%,rgba(240,163,42,.26),transparent 72%);}}
.info{{position:absolute;left:0;right:0;bottom:0;height:316px;z-index:8;
  background:linear-gradient(180deg,rgba(253,230,210,0),#FBDFC4 40%,#F7D2B2 100%);
  display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 60px;}}
.dateband{{background:{MAG};color:#FFF3E2;padding:12px 34px;border-radius:999px;
  font-weight:700;font-size:15px;letter-spacing:.34em;text-indent:.34em;text-transform:uppercase;}}
.date{{font-size:92px;line-height:1;color:{INK};margin-top:14px;white-space:nowrap;}}
.ven{{font-size:38px;line-height:1.1;color:{LEAF};margin-top:10px;}}
.doors{{font-weight:500;font-size:21px;color:{INK};margin-top:4px;}}
.doors b{{font-weight:700;color:{MAG};}}
"""
    body = f"""
<svg class="pet" style="z-index:1;">{petals(34, 11, ['#F7C45A', '#F0A32A', '#E8A0B6'])}</svg>
<svg class="pet" style="z-index:3;">{''.join(beads)}</svg>
<div class="hdr">
  <div class="dev dv">प्रहर</div>
  <div class="mast rz">PRAHAR</div>
  <div class="tod rz">Times of the Day</div>
  <div><span class="tag kh">An evening of raga &amp; rhythm</span></div>
</div>
<div class="stage"></div>
{figures(900)}
{namerow(906, INK, LEAF)}
<div class="info">
  <div class="dateband kh">Saturday</div>
  <div class="date rz">20 February 2027</div>
  <div class="ven rz">Omnom</div>
  <div class="doors">Doors <b>7:00pm</b></div>
</div>"""
    render(f"<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{css}</style></head>"
           f"<body>{body}</body></html>", "prahar-garland")


# ══════════════════════════════════════════════════════════ C — FESTIVAL
def festival():
    CREAM, CORAL, TEAL, MARI, PLUM = "#FFF4E4", "#F2635A", "#1F7E78", "#F3A932", "#3D1430"
    css = FONTS + f"""
body{{background:{CREAM};}}
.blockA{{position:absolute;left:0;right:0;top:0;height:300px;background:{CORAL};}}
.blockA::after{{content:'';position:absolute;left:0;right:0;bottom:-54px;height:54px;
  background:{CORAL};clip-path:polygon(0 0,100% 0,100% 40%,0 100%);}}
.dot{{position:absolute;right:-110px;top:-150px;width:460px;height:460px;border-radius:50%;
  background:{MARI};opacity:.55;}}
.hdr{{position:absolute;left:66px;top:52px;z-index:8;}}
.dev{{font-size:40px;line-height:1;color:#FFE2C6;}}
.mast{{font-size:122px;line-height:.9;letter-spacing:.01em;color:{CREAM};margin-top:-4px;}}
.tod{{font-size:46px;line-height:1.04;color:#FFD9A8;margin-top:2px;}}
.band{{position:absolute;left:0;right:0;top:600px;height:312px;background:{TEAL};z-index:1;}}
.band::before{{content:'';position:absolute;left:0;right:0;top:-46px;height:46px;background:{TEAL};
  clip-path:polygon(0 100%,100% 0,100% 100%);}}
.info{{position:absolute;left:0;right:0;bottom:0;height:438px;z-index:8;padding:30px 66px 44px;
  display:flex;flex-direction:column;justify-content:flex-end;}}
.kick{{font-weight:700;font-size:14px;letter-spacing:.36em;text-indent:.36em;text-transform:uppercase;
  color:{CORAL};}}
.date{{font-size:104px;line-height:.94;color:{PLUM};margin-top:6px;}}
.meta{{display:flex;gap:0;margin-top:26px;border-top:3px solid {PLUM};padding-top:20px;}}
.meta>div{{flex:1 1 0;}}
.meta>div+div{{border-left:2px solid rgba(61,20,48,.22);padding-left:26px;}}
.meta .k{{font-weight:700;font-size:12px;letter-spacing:.28em;text-indent:.28em;text-transform:uppercase;
  color:{TEAL};}}
.meta .v{{font-size:40px;line-height:1.04;color:{PLUM};margin-top:4px;}}
"""
    body = f"""
<div class="blockA"><div class="dot"></div></div>
<svg class="pet" style="z-index:2;">{petals(40, 3, ['#F2635A', '#F3A932', '#1F7E78', '#E88BA0'])}</svg>
<div class="hdr">
  <div class="dev dv">प्रहर</div>
  <div class="mast rz">PRAHAR</div>
  <div class="tod rz">Times of the Day</div>
</div>
<div class="band"></div>
{figures(890)}
{namerow(930, PLUM, TEAL, 29)}
<div class="info">
  <div class="kick kh">Saturday &middot; An evening of raga &amp; rhythm</div>
  <div class="date rz">20 February 2027</div>
  <div class="meta">
    <div><div class="k kh">Venue</div><div class="v rz">Omnom</div></div>
    <div><div class="k kh">Doors</div><div class="v rz">7:00pm</div></div>
  </div>
</div>"""
    render(f"<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{css}</style></head>"
           f"<body>{body}</body></html>", "prahar-festival")


BUILD = {"bloom": bloom, "garland": garland, "festival": festival}
if __name__ == "__main__":
    for k in (sys.argv[1:] or list(BUILD)):
        BUILD[k]()
