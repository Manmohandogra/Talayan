#!/usr/bin/env python3
"""PRAHAR — Times of the Day. Concert poster, 1080x1350.

Palette is Valentine-adjacent without being a red poster: deep plum ground,
blush and rose, warm gold. The band behind the players runs dawn -> night
across the width, which is the "times of the day" the title names.
"""
import base64, pathlib, struct, subprocess

HERE = pathlib.Path(__file__).parent
SHELL = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
W, HT = 1080, 1350

b64 = lambda p: base64.b64encode((HERE / p).read_bytes()).decode()
FR, P3, P5, P6, P7 = (b64(f) for f in
                      ("fr900.woff2", "pop300.woff2", "pop500.woff2", "pop600.woff2", "pop700.woff2"))

PLUM, PLUM2 = "#2B0B2E", "#180619"
CREAM = "#FFF1F3"
GOLD = "#E8B65A"
ROSE = "#E8738A"
BLUSH = "#F3B9C6"

BAND_TOP, BAND_H = 300, 650          # the photographic band
INFO_TOP = BAND_TOP + BAND_H         # 950


def png_size(p):
    return struct.unpack(">II", (HERE / p).read_bytes()[16:24])


# Voice and melody first, then piano, then tabla. `head` is where the face sits
# across the cutout, `cx` where it should land; figures are sized by HEIGHT so
# the four differently-framed photographs read at one scale. Names are pinned to
# the same cx rather than to equal columns, so each sits under its own player.
ART = [
    dict(f="shayan.png",       n="Shayan",   i="Voice",  fh=498, head=0.46, cx=172),
    dict(f="etienne_face.png", n="Etienne",  i="Sitar",  fh=528, head=0.52, cx=420),
    dict(f="kevin.png",        n="Kevin",    i="Piano",  fh=452, head=0.56, cx=676),
    dict(f="manmohan_C.png",   n="Manmohan", i="Tabla",  fh=476, head=0.44, cx=902),
]
for a in ART:
    iw, ih = png_size(a["f"])
    a["w"] = round(a["fh"] * iw / ih)
    a["left"] = round(a["cx"] - a["head"] * a["w"])

CSS = f"""
@font-face{{font-family:'Fr';font-weight:100 900;src:url(data:font/woff2;base64,{FR}) format('woff2');}}
@font-face{{font-family:'Pop';font-weight:300;src:url(data:font/woff2;base64,{P3}) format('woff2');}}
@font-face{{font-family:'Pop';font-weight:500;src:url(data:font/woff2;base64,{P5}) format('woff2');}}
@font-face{{font-family:'Pop';font-weight:600;src:url(data:font/woff2;base64,{P6}) format('woff2');}}
@font-face{{font-family:'Pop';font-weight:700;src:url(data:font/woff2;base64,{P7}) format('woff2');}}
*{{margin:0;padding:0;box-sizing:border-box;}}
html,body{{width:{W}px;height:{HT}px;}}
body{{position:relative;overflow:hidden;background:{PLUM2};color:{CREAM};
  font-family:'Pop',system-ui,sans-serif;}}
.fr{{font-family:'Fr',Georgia,serif;font-variation-settings:'opsz' 144;}}

.field{{position:absolute;inset:0;
  background:radial-gradient(130% 70% at 50% 0%,#4A1236 0%,{PLUM} 46%,{PLUM2} 100%);}}

/* ---------- masthead ---------- */
.top{{position:absolute;left:62px;right:62px;top:54px;text-align:center;z-index:6;}}
.pres{{font-size:12.5px;font-weight:600;letter-spacing:.42em;text-indent:.42em;
  text-transform:uppercase;color:{BLUSH};opacity:.9;}}
.mast{{font-weight:900;font-size:142px;line-height:.9;letter-spacing:.012em;margin-top:12px;
  color:{CREAM};}}
.sub{{font-family:'Fr',Georgia,serif;font-variation-settings:'opsz' 144;font-weight:400;
  font-style:italic;font-size:35px;line-height:1.1;margin-top:6px;color:{BLUSH};}}
.orn{{display:flex;align-items:center;justify-content:center;gap:16px;margin-top:16px;color:{GOLD};}}
.orn i{{display:block;height:1px;width:92px;background:linear-gradient(90deg,transparent,{GOLD});}}
.orn i.r{{background:linear-gradient(90deg,{GOLD},transparent);}}
.orn b{{font-size:13px;font-weight:400;}}

/* ---------- the day band ---------- */
.band{{position:absolute;left:0;right:0;top:{BAND_TOP}px;height:{BAND_H}px;overflow:hidden;z-index:2;}}
/* dawn on the left, through midday gold, into night on the right */
.daylight{{position:absolute;inset:0;opacity:.5;
  background:linear-gradient(90deg,
    rgba(243,185,198,.50) 0%, rgba(232,182,90,.42) 33%,
    rgba(232,115,138,.40) 64%, rgba(43,11,46,.10) 100%);}}
/* the prahar dial: eight divisions of the day, drawn faintly behind the players */
/* the prahar dial: the day's divisions, as a faint halo behind the players.
   Concentric only — conic spokes read as stray straight lines across faces. */
.dial{{position:absolute;left:50%;top:-230px;width:900px;height:900px;transform:translateX(-50%);
  border-radius:50%;opacity:.13;
  background:repeating-radial-gradient(circle,transparent 0 96px,{BLUSH} 96px 97px);
  -webkit-mask:radial-gradient(circle,#000 52%,transparent 74%);
          mask:radial-gradient(circle,#000 52%,transparent 74%);}}
.who{{position:absolute;bottom:122px;}}
.who img{{display:block;width:100%;height:100%;}}
/* floor so the cutouts settle into the band rather than being pasted on it */
.floor{{position:absolute;left:0;right:0;bottom:0;height:300px;z-index:5;
  background:linear-gradient(180deg,transparent,rgba(24,6,25,.72) 56%,{PLUM2});}}

/* ---------- names ---------- */
.cast{{position:absolute;left:0;right:0;top:{BAND_TOP + BAND_H - 124}px;height:112px;z-index:7;}}
.nm{{position:absolute;bottom:0;width:250px;transform:translateX(-50%);text-align:center;}}
.nm .n{{font-weight:900;font-size:33px;line-height:1.04;color:{CREAM};}}
.nm .tick{{width:18px;height:2px;background:{GOLD};margin:9px auto 0;opacity:.8;}}
.nm .i{{margin-top:8px;font-size:10.5px;font-weight:600;letter-spacing:.28em;text-indent:.28em;
  text-transform:uppercase;color:{BLUSH};}}

/* ---------- details ---------- */
.info{{position:absolute;left:0;right:0;top:{INFO_TOP}px;bottom:0;z-index:8;
  padding:30px 62px 44px;display:flex;flex-direction:column;align-items:center;text-align:center;}}
.hr{{width:100%;height:2px;background:linear-gradient(90deg,transparent,{GOLD} 18%,{ROSE} 82%,transparent);}}
.dow{{margin-top:24px;font-size:15px;font-weight:700;letter-spacing:.40em;text-indent:.40em;
  text-transform:uppercase;color:{GOLD};}}
.date{{font-weight:900;font-size:104px;line-height:.96;letter-spacing:-.008em;margin-top:6px;
  white-space:nowrap;color:{CREAM};}}
.yr{{font-weight:900;font-size:40px;line-height:1;letter-spacing:.10em;margin-top:2px;color:{BLUSH};}}
.meta{{margin-top:24px;display:flex;align-items:stretch;gap:0;width:100%;}}
.meta>div{{flex:1 1 0;padding:0 16px;}}
.meta>div+div{{border-left:1px solid rgba(232,182,90,.34);}}
.meta .k{{font-size:10.5px;font-weight:600;letter-spacing:.30em;text-indent:.30em;
  text-transform:uppercase;color:{GOLD};}}
.meta .v{{font-weight:900;font-size:30px;line-height:1.12;margin-top:8px;color:{CREAM};}}
.meta .v small{{display:block;font-family:'Pop';font-weight:500;font-size:15px;letter-spacing:.02em;
  color:rgba(255,241,243,.78);margin-top:5px;}}

.grain{{position:absolute;inset:0;width:100%;height:100%;z-index:20;opacity:.10;
  mix-blend-mode:multiply;pointer-events:none;}}
"""

FIGURES = "".join(
    f'<div class="who" style="width:{a["w"]}px;height:{a["fh"]}px;left:{a["left"]}px;">'
    f'<img src="data:image/png;base64,{b64(a["f"])}" alt=""></div>' for a in ART)

NAMES = "".join(
    f'<div class="nm" style="left:{a["cx"]}px;"><div class="n fr">{a["n"]}</div>'
    f'<div class="tick"></div><div class="i">{a["i"]}</div></div>' for a in ART)

HTML = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><style>{CSS}</style></head>
<body>
<div class="field"></div>

<div class="top">
  <div class="pres">An evening of raga and rhythm</div>
  <div class="mast fr">PRAHAR</div>
  <div class="sub">Times of the Day</div>
  <div class="orn"><i></i><b>&#10022;</b><i class="r"></i></div>
</div>

<div class="band">
  <div class="daylight"></div>
  <div class="dial"></div>
  {FIGURES}
  <div class="floor"></div>
</div>
<div class="cast">{NAMES}</div>

<div class="info">
  <div class="hr"></div>
  <div class="dow">Saturday</div>
  <div class="date fr">20 FEBRUARY</div>
  <div class="yr fr">2027</div>
  <div class="meta">
    <div><div class="k">Venue</div><div class="v fr">Omnom</div></div>
    <div><div class="k">Doors</div><div class="v fr">7:00pm</div></div>
  </div>
</div>

<svg class="grain"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.85"
 numOctaves="4"/></filter><rect width="100%" height="100%" filter="url(#g)"/></svg>
</body></html>"""

if __name__ == "__main__":
    hp = HERE / "_prahar.html"
    hp.write_text(HTML)
    subprocess.run([SHELL, "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    "--force-device-scale-factor=1", f"--window-size={W},{HT}",
                    "--virtual-time-budget=14000",
                    f"--screenshot={HERE / 'prahar.png'}", f"file://{hp}"],
                   capture_output=True)
    hp.unlink()
    print("rendered prahar.png")
