#!/usr/bin/env python3
"""PRAHAR — Times of the Day. 1080x1350, second design.

Two things drive it. Shayan is the soloist, so he is the only figure at full
size, lit by a dawn glow; the other three accompany and are billed as such, in
gold-ringed medallions beneath. And the colour is a deep wine night rather than
the mid-tone mauve of the first attempt — the romance comes from the warmth of
the glow against a genuinely dark ground, not from washing everything pink.
"""
import base64, pathlib, struct, subprocess

HERE = pathlib.Path(__file__).parent
SHELL = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
W, HT = 1080, 1350

b64 = lambda p: base64.b64encode((HERE / p).read_bytes()).decode()
FR, P3, P5, P6, P7 = (b64(f) for f in
                      ("fr900.woff2", "pop300.woff2", "pop500.woff2", "pop600.woff2", "pop700.woff2"))

NIGHT, NIGHT2 = "#1A0510", "#0C0208"     # deep wine night, properly dark
EMBER = "#F0A54A"                         # dawn
ROSE = "#E05A7A"                          # the February note, used sparingly
BLUSH = "#F6C9D2"
GOLD = "#D9A648"
CREAM = "#FFF4E8"


def png_size(p):
    return struct.unpack(">II", (HERE / p).read_bytes()[16:24])


# Shayan alone at full size. The accompanists sit in medallions: `hx`/`hy` are
# where the face sits in each cutout, so the crop centres on it.
SOLO = dict(f="shayan.png", fh=524, head=0.46, cx=540)
SOLO["w"] = round(SOLO["fh"] * png_size(SOLO["f"])[0] / png_size(SOLO["f"])[1])
SOLO["left"] = round(SOLO["cx"] - SOLO["head"] * SOLO["w"])

# hx/hy: where the face sits in each cutout. hf: how tall the head is as a
# fraction of the cutout, which differs a lot between these three and decides
# how far each has to be scaled up to fill its medallion.
TRIO = [
    dict(f="etienne_face.png", n="Etienne Bartholomew", i="Sitar",  hx=0.41, hy=0.145, hf=0.17),
    dict(f="manmohan_C.png",   n="Manmohan Dogra",      i="Tabla",  hx=0.46, hy=0.215, hf=0.17),
    dict(f="kevin.png",        n="Kevin",               i="Piano",  hx=0.37, hy=0.150, hf=0.23),
]
DISC = 134                      # medallion diameter
for a in TRIO:
    iw, ih = png_size(a["f"])
    h = round(DISC * 0.58 / a["hf"])       # head fills ~58% of the disc
    a["ih"] = h
    a["iw"] = round(h * iw / ih)
    a["ox"] = round(DISC / 2 - a["hx"] * a["iw"])
    a["oy"] = round(DISC / 2 - a["hy"] * h)

CSS = f"""
@font-face{{font-family:'Fr';font-weight:100 900;src:url(data:font/woff2;base64,{FR}) format('woff2');}}
@font-face{{font-family:'Pop';font-weight:300;src:url(data:font/woff2;base64,{P3}) format('woff2');}}
@font-face{{font-family:'Pop';font-weight:500;src:url(data:font/woff2;base64,{P5}) format('woff2');}}
@font-face{{font-family:'Pop';font-weight:600;src:url(data:font/woff2;base64,{P6}) format('woff2');}}
@font-face{{font-family:'Pop';font-weight:700;src:url(data:font/woff2;base64,{P7}) format('woff2');}}
*{{margin:0;padding:0;box-sizing:border-box;}}
html,body{{width:{W}px;height:{HT}px;}}
body{{position:relative;overflow:hidden;background:{NIGHT2};color:{CREAM};
  font-family:'Pop',system-ui,sans-serif;}}
.fr{{font-family:'Fr',Georgia,serif;font-variation-settings:'opsz' 144;}}

.field{{position:absolute;inset:0;background:
  radial-gradient(76% 42% at 50% 46%, rgba(240,165,74,.34) 0%, rgba(224,90,122,.20) 38%,
                  rgba(26,5,16,0) 72%),
  linear-gradient(176deg,{NIGHT} 0%,{NIGHT2} 58%,#160410 100%);}}
/* the sun of the hour, rising behind the singer */
.sun{{position:absolute;left:50%;top:286px;width:560px;height:560px;transform:translateX(-50%);
  border-radius:50%;z-index:1;
  background:radial-gradient(circle,{EMBER} 0%,rgba(224,90,122,.55) 42%,rgba(26,5,16,0) 70%);
  opacity:.55;filter:blur(2px);}}
/* the eight prahars, as a ring of ticks around the sun */
.dial{{position:absolute;left:50%;top:248px;width:636px;height:636px;transform:translateX(-50%);
  border-radius:50%;z-index:1;opacity:.5;
  border:1px solid rgba(217,166,72,.42);}}
.dial::before{{content:'';position:absolute;inset:36px;border-radius:50%;
  border:1px solid rgba(217,166,72,.22);}}
.tick{{position:absolute;left:50%;top:0;width:1px;height:16px;background:{GOLD};
  transform-origin:50% 318px;opacity:.85;}}

/* ---------- masthead ---------- */
.top{{position:absolute;left:60px;right:60px;top:52px;text-align:center;z-index:6;}}
.eyebrow{{font-size:11.5px;font-weight:600;letter-spacing:.46em;text-indent:.46em;
  text-transform:uppercase;color:{GOLD};}}
.mast{{font-weight:900;font-size:132px;line-height:.9;letter-spacing:.02em;margin-top:14px;
  color:{CREAM};}}
.sub{{font-family:'Fr',Georgia,serif;font-variation-settings:'opsz' 144;font-weight:400;
  font-style:italic;font-size:31px;margin-top:2px;color:{BLUSH};}}

/* ---------- the soloist ---------- */
.solo{{position:absolute;z-index:3;}}
.solo img{{display:block;width:100%;height:100%;}}
.soloname{{position:absolute;left:0;right:0;top:770px;z-index:6;text-align:center;}}
.soloname .n{{font-weight:900;font-size:80px;line-height:.98;color:{CREAM};}}
.soloname .r{{margin-top:10px;font-size:12.5px;font-weight:600;letter-spacing:.42em;
  text-indent:.42em;text-transform:uppercase;color:{EMBER};}}
.fade{{position:absolute;left:0;right:0;top:604px;height:228px;z-index:4;
  background:linear-gradient(180deg,rgba(12,2,8,0) 0%,rgba(12,2,8,.80) 62%,{NIGHT2} 100%);}}

/* ---------- accompanists ---------- */
.withrule{{position:absolute;left:0;right:0;top:902px;z-index:6;display:flex;align-items:center;
  justify-content:center;gap:18px;padding:0 120px;}}
.withrule i{{flex:1 1 0;height:1px;background:linear-gradient(90deg,transparent,rgba(217,166,72,.6));}}
.withrule i.r{{background:linear-gradient(90deg,rgba(217,166,72,.6),transparent);}}
.withrule b{{font-family:'Fr',Georgia,serif;font-variation-settings:'opsz' 144;font-weight:400;
  font-style:italic;font-size:23px;color:{BLUSH};flex:0 0 auto;}}
.trio{{position:absolute;left:0;right:0;top:944px;z-index:6;display:flex;justify-content:center;
  gap:44px;}}
.one{{width:212px;text-align:center;}}
.disc{{width:{DISC}px;height:{DISC}px;margin:0 auto;border-radius:50%;position:relative;
  overflow:hidden;border:2px solid rgba(217,166,72,.75);
  background:radial-gradient(circle at 50% 30%,rgba(224,90,122,.30),rgba(12,2,8,.85));}}
.disc img{{position:absolute;display:block;}}
.one .n{{margin-top:13px;font-weight:900;font-size:18px;line-height:1.14;color:{CREAM};
  white-space:nowrap;}}
.one .i{{margin-top:6px;font-size:9.5px;font-weight:600;letter-spacing:.26em;text-indent:.26em;
  text-transform:uppercase;color:{GOLD};}}

/* ---------- details ---------- */
.info{{position:absolute;left:0;right:0;bottom:0;height:178px;z-index:7;
  background:linear-gradient(180deg,rgba(12,2,8,0),{NIGHT2} 26%);
  display:flex;flex-direction:column;align-items:center;justify-content:flex-end;
  padding:0 60px 34px;}}
.dateline{{display:flex;align-items:baseline;justify-content:center;gap:16px;}}
.dateline .d{{font-weight:900;font-size:70px;line-height:1;color:{CREAM};}}
.dateline .y{{font-weight:900;font-size:34px;line-height:1;color:{ROSE};}}
.dow{{font-size:11.5px;font-weight:600;letter-spacing:.44em;text-indent:.44em;
  text-transform:uppercase;color:{GOLD};margin-bottom:9px;}}
.venue{{margin-top:14px;font-size:19px;font-weight:600;letter-spacing:.07em;color:{CREAM};}}
.venue span{{color:{EMBER};}}

.grain{{position:absolute;inset:0;width:100%;height:100%;z-index:20;opacity:.09;
  mix-blend-mode:multiply;pointer-events:none;}}
"""

TICKS = "".join(f'<div class="tick" style="transform:rotate({i*45}deg);"></div>' for i in range(8))

MEDALS = "".join(
    f'<div class="one"><div class="disc">'
    f'<img src="data:image/png;base64,{b64(a["f"])}" '
    f'style="width:{a["iw"]}px;height:{a["ih"]}px;left:{a["ox"]}px;top:{a["oy"]}px;"></div>'
    f'<div class="n fr">{a["n"]}</div><div class="i">{a["i"]}</div></div>' for a in TRIO)

HTML = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><style>{CSS}</style></head>
<body>
<div class="field"></div>
<div class="sun"></div>
<div class="dial">{TICKS}</div>

<div class="top">
  <div class="eyebrow">An evening of raga and rhythm</div>
  <div class="mast fr">PRAHAR</div>
  <div class="sub">Times of the Day</div>
</div>

<div class="solo" style="width:{SOLO['w']}px;height:{SOLO['fh']}px;left:{SOLO['left']}px;top:284px;">
  <img src="data:image/png;base64,{b64(SOLO['f'])}" alt="">
</div>
<div class="fade"></div>

<div class="soloname">
  <div class="n fr">Shayan</div>
  <div class="r">Vocal</div>
</div>

<div class="withrule"><i></i><b>with</b><i class="r"></i></div>
<div class="trio">{MEDALS}</div>

<div class="info">
  <div class="dow">Saturday</div>
  <div class="dateline"><span class="d fr">20 February</span><span class="y fr">2027</span></div>
  <div class="venue">Omnom &nbsp;<span>&middot;</span>&nbsp; Doors <span>7:00pm</span></div>
</div>

<svg class="grain"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.85"
 numOctaves="4"/></filter><rect width="100%" height="100%" filter="url(#g)"/></svg>
</body></html>"""

if __name__ == "__main__":
    hp = HERE / "_prahar2.html"
    hp.write_text(HTML)
    subprocess.run([SHELL, "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    "--force-device-scale-factor=1", f"--window-size={W},{HT}",
                    "--virtual-time-budget=14000",
                    f"--screenshot={HERE / 'prahar2.png'}", f"file://{hp}"],
                   capture_output=True)
    hp.unlink()
    print("rendered prahar2.png")
