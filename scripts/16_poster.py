"""A0 posters: the topological map large, with every name written out, the ordinary map,
and the methodology in small print along the bottom.

python scripts/16_poster.py [lang]   ->  poster/poster_<shape>_<lang>.html
Then scripts/16_poster.mjs prints each one to PDF and Inkscape turns the PDF into SVG.
"""
import html, importlib, json, re, sys

sys.path.insert(0, "scripts")
from idiomas import HTML_LANG, TEXTOS

P11 = importlib.import_module("11_pagina_unica")
G = P11.G

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
# shape, palette; all A0 portrait (841 x 1189 mm)
OPTIONS = [("diagonais", "modernista"), ("circulo", "papel"), ("mares", "modernista")]
FORMS = {f[0]: f for f in P11.FORMS}
PAL = json.load(open("scripts/paletas.json", encoding="utf8"))


def labels(key, lang):
    """The page's names, but detached parts keep their name down to a much smaller size:
    on paper a name 3 units tall can still be read up close."""
    _, _, labs, _ = P11.labels((FORMS[key], lang), part_min=3)
    out = []
    for z, a, x, y, s, *k in labs:
        tr = f' transform="rotate({a} {x} {y[0]})"' if a else ""
        sp = "".join(f'<tspan x="{x}" y="{y[1] + i * 1.12 * z:.1f}">{l}</tspan>' for i, l in enumerate(s.split("\n")))
        out.append(f'<text{f" class={chr(34)}{k[0]}{chr(34)}" if k else ""} font-size="{z}"{tr}>{sp}</text>')
    return "".join(out)


def topo(key, lang):
    vb, body, defs, _ = P11.read(FORMS[key][1])
    body = re.sub(r"<title>[^<]*</title>", "", body)
    cls = "topo" + ("" if key.startswith("circulo") else " retas")
    return f'<svg class="{cls}" viewBox="{vb}">{defs}{body}<g class="nomes">{labels(key, lang)}</g></svg>'


def world():
    from paises import CONT, HACHURADOS
    r = json.load(open("dados/processados/projecoes.json"))["goode"]
    body = [f'<path class="esfera" d="{r["esfera"]}"/>'] + [f'<path class="neutro" d="{d}"/>' for d in r["n"]]
    for c, d in r["p"].items():
        k = G.SLUG[CONT[c]]
        if d:
            body.append(f'<path class="pais {k}" d="{d}"/>' + (f'<path class="hach" d="{d}"/>' if c in HACHURADOS else ""))
        if c in r["d"]:
            body.append(f'<circle class="pais {k}" cx="{r["d"][c][0]}" cy="{r["d"][c][1]}" r="4.2"/>')
    return f'<svg class="mundo" viewBox="{r["vb"]}">' + "".join(body) + "</svg>"


def methodology(lang):
    """The methodology article of one language, with its own styles and shared drawings."""
    src = open("metodologia.html", encoding="utf8").read()
    css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    css = "\n".join(l for l in css.split("\n") if "--mar:" not in l)           # colours come from the poster
    css = css.replace(":root:lang(ja)", ":host(:lang(ja))").replace(":root", ":host")
    defs = re.search(r'<svg aria-hidden="true" style="position:absolute;width:0;height:0">.*?</svg>', src, re.S).group()
    art = re.search(rf'<article lang="[^"]+" data-l="{lang}"[^>]*>(.*?)</article>', src, re.S).group(1)
    art = art[art.index("</nav>") + 6:]                                       # the poster has its own title
    art = re.sub(r'<a class="erro".*?</a>', "", art)
    extra = """
.pag{max-width:none;margin:0;padding:0;font:17px/1.45 var(--fonte);color:var(--texto);column-gap:64px;column-rule:1px solid var(--borda)}
.pag h2{margin:0 0 8px;font-size:30px;break-after:avoid}.pag h2:not(:first-child){margin-top:40px}
.pag h3{break-after:avoid}
figure,.caso,.conta,.trio,.fora>*,.passos li,.arvore>div,tr,.par,svg,.pontos,.chip{break-inside:avoid}
.casos{display:block}.casos>.caso{margin-bottom:28px}
.rolagem{overflow:visible}a{text-decoration:none}
"""
    return f'<template shadowrootmode="open"><style>{css}{extra}</style>{defs}<div class="pag">{art}</div></template>'


CSS = """@page{size:841mm 1189mm;margin:0}
*{box-sizing:border-box}html,body{margin:0;background:var(--mar)}
:root{--fonte:Arial,Helvetica,"Liberation Sans","Microsoft YaHei","Noto Sans SC",sans-serif;--borda:color-mix(in srgb,var(--texto) 45%,var(--mar))}
:root:lang(ja){--fonte:Arial,Helvetica,"Yu Gothic","Noto Sans JP",sans-serif}
.poster{width:841mm;height:1189mm;overflow:hidden;padding:96px 104px;display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);gap:72px;background:var(--mar);color:var(--texto);font-family:var(--fonte)}
.alto{display:grid;grid-template-columns:2250px minmax(0,1fr);gap:96px;align-items:start}
.topo{display:block;width:100%;height:auto}
.lado h1{font-size:104px;line-height:1.02;margin:0 0 36px;letter-spacing:-1px}
.lado .sub{font-size:42px;line-height:1.3;margin:0 0 56px}
.mundo{display:block;width:100%;height:auto}
.proj{font-size:21px;margin:10px 0 30px;opacity:.85}
.leg{display:flex;flex-wrap:wrap;gap:10px 28px;font-size:27px;margin:0 0 48px}
.leg i{display:inline-block;width:24px;height:24px;margin-right:10px;vertical-align:-3px;border:1px solid var(--linha)}
.lado p{font-size:26px;line-height:1.4;margin:0 0 22px}
.lado .url{font-size:32px;font-weight:700;margin-top:40px}
.baixo{position:relative;min-height:0;min-width:0;overflow:hidden;border-top:3px solid var(--texto);padding-top:36px}
.baixo>h2{font-size:52px;margin:0 0 26px}
#met{display:block;transform-origin:0 0}
.pais{stroke:var(--linha);stroke-linejoin:round;stroke-width:1.3}.lago,.mar{stroke:var(--linha)}.lago{fill:var(--lago);stroke-width:1.3}
.retas .pais,.retas .lago,.retas .mar{stroke-width:2.4;stroke-linejoin:miter}
.asia{fill:var(--asia)}.europa{fill:var(--europa)}.africa{fill:var(--africa)}.americas{fill:var(--americas)}.oceania{fill:var(--oceania)}
.neutro{fill:color-mix(in srgb,var(--texto) 35%,var(--mar))}
.hach{fill:url(#h);stroke:none}#h path{stroke:var(--tinta)}
.mar{stroke-width:2.4;fill:color-mix(in srgb,var(--texto) 11%,var(--mar))}.mar.oceano{fill:var(--mar)}
.nomes{font-family:var(--fonte);text-anchor:middle;fill:var(--tinta)}.nomes .agua{fill:var(--texto);font-style:italic}.nomes .ilha{font-style:italic}
.mundo .pais{stroke-width:.5}.mundo circle{stroke-width:.8}
.esfera{fill:color-mix(in srgb,var(--texto) 6%,var(--mar));stroke:var(--linha);stroke-width:.6}
"""

# fit the methodology into the band: the largest scale at which its columns fit
JS = """<script>
function encaixa(){
  const band=document.querySelector('.baixo'),m=document.getElementById('met'),inner=m.shadowRoot.querySelector('.pag');
  const W=band.clientWidth,H=band.clientHeight-band.querySelector('h2').offsetHeight-60,COL=980,GAP=64;
  let best=null;
  for(let z=0.9;z>=0.3;z-=0.01){
    const w=W/z,n=Math.max(1,Math.floor((w+GAP)/(COL+GAP)));
    inner.style.width=w+'px';inner.style.columnCount=n;inner.style.height='auto';inner.style.columnFill='balance';
    if(inner.scrollHeight*z<=H&&inner.scrollWidth<=w+2){best=[z,n];break}
  }
  const [z,n]=best||[0.3,8];
  const w=W/z;inner.style.width=w+'px';inner.style.columnCount=n;
  m.style.transform='scale('+z+')';m.style.width=w+'px';
  document.body.dataset.escala=z.toFixed(2);document.body.dataset.colunas=n;
}
document.fonts.ready.then(encaixa);
</script>"""


def page(key, pal, lang):
    t = TEXTOS[lang]
    p = PAL[pal]
    root = ":root{" + ";".join(f"--{v}:{p[v]}" for v in P11.COLORS) + "}"
    sub = " ".join(re.split(r"(?<=[.。])\s*", t["intro"])[:2])
    leg = "".join(f'<span><i style="background:var(--{k})"></i>{t[k]}</span>' for k in ("asia", "europa", "africa", "americas", "oceania"))
    leg += f'<span><i style="background:repeating-linear-gradient(45deg,var(--tinta) 0 2px,var(--asia) 2px 7px)"></i>{t["fora"]}</span>'
    leg += f'<span><i style="background:var(--lago)"></i>{t["caspio"]}</span>'
    ilhas = t["ilhas_mares" if key in P11.SEAS else "ilhas"]
    cred = t["cred_circulo" if key == "circulo" else "cred_proprio"]
    return f"""<!DOCTYPE html>
<html lang="{HTML_LANG.get(lang, lang)}"><head><meta charset="utf-8"><title>{html.escape(t["titulo"])} — {html.escape(t["f_" + key])}</title>
<style>{root}{CSS}</style></head><body>
<div class="poster">
<div class="alto">{topo(key, lang)}
<div class="lado"><h1>{html.escape(t["titulo"])}</h1><p class="sub">{html.escape(sub)}</p>
{world()}<div class="proj">{html.escape(t["pj_goode"] + ": " + t["pn_goode"])}</div>
<div class="leg">{leg}</div>
<p>{html.escape(t["regras"])} {html.escape(ilhas)}</p><p>{html.escape(cred)}</p>
<p class="url">arthurwelle.github.io/topological_world</p></div></div>
<div class="baixo"><h2>{html.escape(t["metodo"])}</h2><div id="met">{methodology(lang)}</div></div>
</div>{JS}</body></html>"""


if __name__ == "__main__":
    import os
    os.makedirs("poster", exist_ok=True)
    for key, pal in OPTIONS:
        out = f"poster/poster_{key}_{LANG}.html"
        open(out, "w", encoding="utf8").write(page(key, pal, LANG))
        print(out)
