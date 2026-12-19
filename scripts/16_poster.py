"""A0 posters: the topological map large, with every name written out, the ordinary map,
and the methodology in small print along the bottom.

python scripts/16_poster.py [lang]   ->  poster/poster_<shape>_<lang>.html
Then scripts/16_poster.mjs prints each one to PDF and Inkscape turns the PDF into SVG.
python scripts/16_poster.py site     ->  poster.html, the site's poster page: it builds the
poster of the shape, palette and language in its address, ready to save as PDF.
"""
import html, importlib, json, re, sys

sys.path.insert(0, "scripts")
from idiomas import HTML_LANG, RTL, TEXTOS

P11 = importlib.import_module("11_pagina_unica")
G = P11.G

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
# shape, palette; all A0 portrait (841 x 1189 mm)
OPTIONS = [("diagonais", "modernista"), ("circulo", "papel"), ("mares", "modernista"), ("circulo_mares", "modernista")]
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


PROJS = list(json.load(open("dados/processados/projecoes.json")))


def world(proj="goode"):
    from paises import CONT, HACHURADOS
    r = json.load(open("dados/processados/projecoes.json"))[proj]
    body = [f'<path class="esfera" d="{r["esfera"]}"/>'] + [f'<path class="neutro" d="{d}"/>' for d in r["n"]]
    for c, d in r["p"].items():
        k = G.SLUG[CONT[c]]
        if d:
            body.append(f'<path class="pais {k}" d="{d}"/>' + (f'<path class="hach" d="{d}"/>' if c in HACHURADOS else ""))
        if c in r["d"]:
            body.append(f'<circle class="pais {k}" cx="{r["d"][c][0]}" cy="{r["d"][c][1]}" r="4.2"/>')
    vb = r["vb"]
    if proj == "dymaxion":   # its net has wide empty triangles: frame the land only, so it is not drawn small
        xs, ys = [], []
        for d in [d for d in r["p"].values() if d] + r["n"]:
            for sub in re.findall(r"M[^M]*", d):
                n = [float(v) for v in re.findall(r"-?\d+\.?\d*", sub)]
                x, y = n[0], n[1]; xs.append(x); ys.append(y)
                for dx, dy in zip(n[2::2], n[3::2]):
                    x += dx; y += dy; xs.append(x); ys.append(y)
        xs += [v[0] for v in r["d"].values()]; ys += [v[1] for v in r["d"].values()]
        m = 10
        vb = f"{min(xs) - m:.0f} {min(ys) - m:.0f} {max(xs) - min(xs) + 2 * m:.0f} {max(ys) - min(ys) + 2 * m:.0f}"
    return f'<svg class="mundo" viewBox="{vb}">' + "".join(body) + "</svg>"


def methodology(lang):
    """The methodology article of one language, with its own styles and shared drawings."""
    src = open("metodologia.html", encoding="utf8").read()
    css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    css = "\n".join(l for l in css.split("\n") if "--mar:" not in l)           # colours come from the poster
    css = css.replace(":root:lang(ja)", ":host(:lang(ja))").replace(":root:lang(ar)", ":host(:lang(ar))").replace(":root", ":host")
    defs = re.search(r'<svg aria-hidden="true" style="position:absolute;width:0;height:0">.*?</svg>', src, re.S).group()
    art = re.search(rf'<article lang="[^"]+"[^>]* data-l="{lang}"[^>]*>(.*?)</article>', src, re.S).group(1)
    art = art[art.index("</nav>") + 6:]                                       # the poster has its own title
    art = re.sub(r'<a class="erro".*?</a>', "", art)
    extra = """
.pag{max-width:none;margin:0;padding:0;font:17px/1.45 var(--fonte);color:var(--texto);column-gap:56px;column-rule:1px solid var(--borda)}
.pag>p:first-of-type{font-size:1.1em}
.pag h2{margin:34px 0 12px;padding-top:10px;border-top:3px solid var(--texto);font-size:1.8em;line-height:1.15;break-after:avoid}
.pag h2:first-of-type{margin-top:0}
.pag h3{margin:22px 0 8px;font-size:1.12em;break-after:avoid}
figure,.caso,.conta,.trio,.fora>*,.passos li,.arvore>div,tr,.par,svg,.pontos,.chip,.tracejadas figure{break-inside:avoid}
.casos{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 24px;margin:16px 0}.casos>.caso{margin:0}.caso h3{margin-top:0;font-size:17px}
.trio{gap:14px;margin:16px 0}.fora{grid-template-columns:repeat(3,minmax(0,1fr));gap:18px 20px}
.tracejadas figure{flex-basis:200px}
.rolagem{overflow:visible;margin:16px 0}table{width:100%}a{text-decoration:none}
"""
    return f'<template shadowrootmode="open"><style>{css}{extra}</style>{defs}<div class="pag">{art}</div></template>'


CSS = """@page{size:841mm 1189mm;margin:0}
*{box-sizing:border-box}html,body{margin:0;background:var(--mar)}
:root{--fonte:Arial,Helvetica,"Liberation Sans","Microsoft YaHei","Noto Sans SC",sans-serif;--borda:color-mix(in srgb,var(--texto) 45%,var(--mar))}
:root:lang(ja){--fonte:Arial,Helvetica,"Yu Gothic","Noto Sans JP",sans-serif}
:root:lang(ar){--fonte:"Segoe UI",Tahoma,Arial,"Noto Sans Arabic",sans-serif}
.poster{width:841mm;height:1189mm;overflow:hidden;padding:96px 104px;display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);gap:72px;background:var(--mar);color:var(--texto);font-family:var(--fonte)}
.alto{display:grid;grid-template-columns:2250px minmax(0,1fr);gap:96px;align-items:start}
.topo{display:block;width:100%;height:auto}
.lado h1{font-size:104px;line-height:1.02;margin:0 0 36px;letter-spacing:-1px}
.lado .sub{font-size:42px;line-height:1.3;margin:0 0 56px}
.mundo{display:block;width:100%;height:auto}
.proj{font-size:21px;margin:10px 0 30px;opacity:.85}
.leg{display:flex;flex-wrap:wrap;gap:10px 28px;font-size:27px;margin:0 0 48px}
.leg i{display:inline-block;width:24px;height:24px;margin-right:10px;vertical-align:-3px;border:1px solid var(--linha)}
.leg .tr{width:60px;height:12px;margin-right:10px;overflow:visible;vertical-align:2px}.leg .disputa{stroke:var(--texto);stroke-width:3;stroke-dasharray:9 6}.leg .ponte,.leg .canal{stroke-width:4;stroke-dasharray:.1 8}
.lado p{font-size:26px;line-height:1.4;margin:0 0 22px}
.lado .url{font-size:32px;font-weight:700;margin-top:40px}
.baixo{position:relative;min-height:0;min-width:0;overflow:hidden;border-top:3px solid var(--texto);padding-top:36px}
.baixo>h2{font-size:52px;margin:0 0 26px}
#met{display:block;transform-origin:0 0}
[dir=rtl] #met{transform-origin:100% 0;margin-left:auto}
.topo-p .poster{gap:56px}
.topo-p .alto{grid-template-columns:repeat(3,minmax(0,1fr));column-gap:72px;row-gap:0;align-items:start}
.topo-p .lado{display:contents}
.topo-p .lado h1{grid-column:1/3;grid-row:1;margin:0 0 40px;font-size:120px}
.topo-p .lado .sub{grid-column:3;grid-row:1;align-self:end;margin:0 0 48px;font-size:36px}
.topo-p .topo{grid-column:1/-1;grid-row:2;max-height:2050px;margin:0 0 56px}
.topo-p .mundo{grid-column:1;grid-row:3}.topo-p .proj{grid-column:1;grid-row:4}
.topo-p .leg{grid-column:2;grid-row:3;margin-bottom:28px}.topo-p .regras{grid-column:2;grid-row:4/6}
.topo-p #cred{grid-column:3;grid-row:3}.topo-p .url{grid-column:3;grid-row:4;margin-top:0}
:root:lang(ar) .nomes .agua,:root:lang(ar) .nomes .ilha,:root:lang(ar) .nomes .nomemar{font-style:normal}
.pais{stroke:var(--linha);stroke-linejoin:round;stroke-width:1.3}.lago,.mar{stroke:var(--linha)}
.mar{stroke:color-mix(in srgb,var(--texto) 45%,var(--mar))}.lago{fill:var(--lago);stroke-width:1.3}
.retas .pais,.retas .lago,.retas .mar{stroke-width:2.4;stroke-linejoin:miter}
.asia{fill:var(--asia)}.europa{fill:var(--europa)}.africa{fill:var(--africa)}.americas{fill:var(--americas)}.oceania{fill:var(--oceania)}
.neutro{fill:color-mix(in srgb,var(--texto) 35%,var(--mar))}
.hach{fill:url(#h);stroke:none}#h path{stroke:var(--tinta)}
.mar{stroke-width:2.4;fill:color-mix(in srgb,var(--texto) 11%,var(--mar))}.mar.oceano{fill:color-mix(in srgb,var(--texto) 5%,var(--mar))}.mar[data-m=o_pac]{fill:var(--mar)}
.nomes{font-family:var(--fonte);text-anchor:middle;fill:var(--tinta)}.nomes .agua{fill:var(--texto);font-style:italic}.nomes .ilha{font-style:italic}.faixa{stroke:none}.disputa{fill:none;stroke:var(--linha);stroke-width:1.3;stroke-dasharray:5 4;pointer-events:none}.retas .disputa{stroke-width:2.4;stroke-dasharray:8 6}.canal,.ponte{fill:none;stroke-linecap:round;pointer-events:none}.canal{stroke:#2f6fe4;stroke-width:3;stroke-dasharray:.1 6}.ponte{stroke:color-mix(in srgb,var(--texto) 55%,var(--mar));stroke-width:2.6;stroke-dasharray:.1 6}
.mundo .pais{stroke-width:.5}.mundo circle{stroke-width:.8}
.esfera{fill:color-mix(in srgb,var(--texto) 6%,var(--mar));stroke:var(--linha);stroke-width:.6}
"""

# fit the methodology into the band: the largest scale at which its columns fit
JS = """<script>
function encaixa(){
  const band=document.querySelector('.baixo'),m=document.getElementById('met'),inner=m.shadowRoot.querySelector('.pag');
  // for each number of columns, the largest scale at which the text fits the band; the best of all wins
  const W=band.clientWidth,H=band.clientHeight-band.querySelector('h2').offsetHeight-90;
  const fits=(z,n)=>{inner.style.width=W/z+'px';inner.style.columnCount=n;inner.style.height='auto';inner.style.columnFill='balance';
    return inner.scrollHeight*z<=H&&inner.scrollWidth<=W/z+2};
  let best=[0.2,10];
  for(let n=4;n<=10;n++){
    // columns never narrower than 900px of page: the tables and chip lists need it
    let lo=0.2,hi=Math.min(1.2,W/(n*956));
    if(hi<=lo||!fits(lo,n))continue;
    for(let i=0;i<14;i++){const m=(lo+hi)/2;fits(m,n)?lo=m:hi=m}
    if(lo>best[0])best=[lo,n];
  }
  const [z,n]=best;
  // when the column width, not the height, set the scale, the band has room left: grow the text until it is full
  let lo=17,hi=30;
  for(let i=0;i<10;i++){const f=(lo+hi)/2;inner.style.fontSize=f+'px';fits(z,n)?lo=f:hi=f}
  inner.style.fontSize=lo+'px';fits(z,n);
  const w=W/z;
  m.style.transform='scale('+z+')';m.style.width=w+'px';
  document.body.dataset.escala=z.toFixed(2);document.body.dataset.colunas=n;
}
document.fonts.ready.then(encaixa);
</script>"""


def strokes(t, links=True):
    """Legend of the line styles: dashed disputed borders; dotted links and canals (circle with seas)."""
    item = lambda cls, k: f'<span{" class=" + chr(34) + "lig" + chr(34) if cls != "disputa" else ""}><svg class="tr" viewBox="0 0 60 12" aria-hidden="true"><path class="{cls}" d="M3 6H57"/></svg>{html.escape(t[k])}</span>'
    return item("disputa", "t_disputa") + (item("ponte", "t_ponte") + item("canal", "t_canal") if links else "")


def page(key, pal, lang):
    t = TEXTOS[lang]
    p = PAL[pal]
    root = ":root{" + ";".join(f"--{v}:{p[v]}" for v in P11.COLORS) + "}"
    sub = " ".join(re.split(r"(?<=[.。])\s*", t["intro"])[:2])
    leg = "".join(f'<span><i style="background:var(--{k})"></i>{t[k]}</span>' for k in ("asia", "europa", "africa", "americas", "oceania"))
    leg += f'<span><i style="background:repeating-linear-gradient(45deg,var(--tinta) 0 2px,var(--asia) 2px 7px)"></i>{t["fora"]}</span>'
    leg += f'<span><i style="background:var(--lago)"></i>{t["caspio"]}</span>' + strokes(t, key in P11.SEAS)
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


def label_job(job):
    key, lang = job
    _, _, labs, _ = P11.labels((FORMS[key], lang), part_min=3)
    return key, lang, labs


SITE_CSS = """
@media screen{
 html,body{background:#555}
 .barra{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;padding:10px 16px;background:#222;color:#eee;font:15px/1.4 Arial,Helvetica,sans-serif}
 .barra a{color:#eee}.barra select{font:inherit;padding:5px 8px;border-radius:4px}.barra button{font:inherit;font-weight:700;padding:6px 16px;border:0;border-radius:4px;background:#f2f2f2;color:#111;cursor:pointer}
 .barra .dica{opacity:.8;flex:1 1 320px}
 .folha{margin:16px auto;box-shadow:0 2px 16px #0008;width:fit-content}
}
@media print{.barra{display:none}.folha{zoom:1!important}}
"""

SITE_JS = r"""<script>
const $=s=>document.getElementById(s),raiz=document.documentElement;
const h=decodeURIComponent(location.hash.slice(1)).split('/').map(x=>x==='daltonismo'?'contraste':x);
const forma=h.find(x=>$('t-'+x))||'diagonais',pal=h.find(x=>PALS.includes(x))||'modernista';
const lang=(h.find(x=>x.startsWith('lang=')&&T[x.slice(5)])||'lang=en').slice(5),t=T[lang];
raiz.lang=t.html;raiz.dir=t.rtl?'rtl':'ltr';raiz.classList.add('p-'+pal);
document.title=t.titulo+' — '+t['f_'+forma];
const svg=$('t-'+forma).content.firstElementChild.cloneNode(true);
const esc=s=>s.replace(/&(?!amp;|lt;|gt;)/g,'&amp;');
svg.insertAdjacentHTML('beforeend','<g class="nomes">'+LAB[forma][lang].map(([z,a,x,y,s,k])=>
  '<text'+(k?' class="'+k+'"':'')+' font-size="'+z+'"'+(a?' transform="rotate('+a+' '+x+' '+y[0]+')"':'')+'>'+
  esc(s).split('\n').map((l,i)=>'<tspan x="'+x+'" y="'+(y[1]+i*1.12*z).toFixed(1)+'">'+l+'</tspan>').join('')+'</text>').join('')+'</g>');
$('alto').prepend(svg);
const pj=(h.find(x=>x.startsWith('proj=')&&$('w-'+x.slice(5)))||'proj=goode').slice(5);
$('mundo').replaceWith($('w-'+pj).content.firstElementChild.cloneNode(true));
document.querySelectorAll('[data-t="proj"]').forEach(e=>e.textContent=t.proj[pj]);
for(const k of ['titulo','sub','metodo','regras'])document.querySelectorAll('[data-t="'+k+'"]').forEach(e=>e.textContent=t[k]);
$('ilhas').textContent=SEAS.includes(forma)?t.ilhas_mares:t.ilhas;
$('cred').textContent=forma==='circulo'?t.cred_circulo:t.cred_proprio;
$('leg').innerHTML=t.leg;if(!SEAS.includes(forma))document.querySelectorAll('#leg .lig').forEach(e=>e.remove());
$('pdf').textContent=t.poster_pdf;$('dica').textContent=t.poster_dica;$('volta').textContent=t.voltar;
$('volta').href='mapa_topologico.html#'+[forma,pal,'lang='+lang].join('/');
$('pdf').onclick=()=>print();
// two models: map and title side by side, or title on top with the map across the width
const modelo=h.includes('modelo=topo')?'topo':'lado',sel=$('modelo');
raiz.classList.toggle('topo-p',modelo==='topo');sel.value=modelo;
for(const o of sel.options)o.textContent=t['pm_'+o.value];
sel.onchange=()=>{location.hash=[...h.filter(x=>!x.startsWith('modelo=')),...(sel.value==='topo'?['modelo=topo']:[])].join('/');location.reload()};
const sr=$('met').attachShadow({mode:'open'});
sr.innerHTML=$('m-base').innerHTML+'<div class="pag">'+$('m-'+lang).innerHTML+'</div>';
function cabe(){const f=document.querySelector('.folha');f.style.zoom=Math.min(1,(innerWidth-32)/document.querySelector('.poster').offsetWidth)}
document.fonts.ready.then(()=>{encaixa();cabe()});
addEventListener('resize',cabe);
addEventListener('beforeprint',()=>document.querySelector('.folha').style.zoom=1);addEventListener('afterprint',cabe);
</script>"""


def site():
    """poster.html: one page that builds the A0 poster of any shape, palette and language."""
    import multiprocessing
    from idiomas import IDIOMAS
    keys = [f[0] for f in P11.FORMS]
    lab = {k: {} for k in keys}
    with multiprocessing.Pool(6) as pool:
        for key, lang, labs in pool.imap_unordered(label_job, [(k, l) for k in keys for l in IDIOMAS], chunksize=1):
            lab[key][lang] = labs
            print("rotulos", key, lang)
    tops = ""
    for key in keys:
        vb, body, defs, _ = P11.read(FORMS[key][1])
        body = re.sub(r"<title>[^<]*</title>", "", body)
        cls = "topo" + ("" if key.startswith("circulo") else " retas")
        tops += f'<template id="t-{key}"><svg class="{cls}" viewBox="{vb}">{defs}{body}</svg></template>'
    worlds = "".join(f'<template id="w-{k}">{world(k)}</template>' for k in PROJS)   # the ordinary map, in the projection chosen on the page
    # methodology: shared styles and drawings once, one article per language
    base = methodology("en")
    base = base[base.index(">") + 1:base.index('<div class="pag">')]
    arts = ""
    src = open("metodologia.html", encoding="utf8").read()
    for lang in IDIOMAS:
        art = re.search(rf'<article lang="[^"]+"[^>]* data-l="{lang}"[^>]*>(.*?)</article>', src, re.S).group(1)
        art = re.sub(r'<a class="erro".*?</a>', "", art[art.index("</nav>") + 6:])
        arts += f'<template id="m-{lang}">{art}</template>'
    T = {}
    for lang in IDIOMAS:
        t = TEXTOS[lang]
        leg = "".join(f'<span><i style="background:var(--{k})"></i>{html.escape(t[k])}</span>' for k in ("asia", "europa", "africa", "americas", "oceania"))
        leg += f'<span><i style="background:repeating-linear-gradient(45deg,var(--tinta) 0 2px,var(--asia) 2px 7px)"></i>{html.escape(t["fora"])}</span>'
        leg += f'<span><i style="background:var(--lago)"></i>{html.escape(t["caspio"])}</span>' + strokes(t)
        T[lang] = dict(html=HTML_LANG.get(lang, lang), rtl=lang in RTL, titulo=t["titulo"], sub=" ".join(re.split(r"(?<=[.。])\s*", t["intro"])[:2]),
                       proj={k: t["pj_" + k] + ": " + t["pn_" + k] for k in PROJS}, metodo=t["metodo"], regras=t["regras"], ilhas=t["ilhas"],
                       ilhas_mares=t["ilhas_mares"], cred_circulo=t["cred_circulo"], cred_proprio=t["cred_proprio"], leg=leg,
                       poster_pdf=t["poster_pdf"], poster_dica=t["poster_dica"], pm_lado=t["pm_lado"], pm_topo=t["pm_topo"], voltar=t["voltar"], **{"f_" + k: t["f_" + k] for k in keys})
    pals = ":root{" + ";".join(f"--{v}:{PAL['modernista'][v]}" for v in P11.COLORS) + "}"
    pals += "".join(f".p-{n}{{" + ";".join(f"--{v}:{p[v]}" for v in P11.COLORS) + "}" for n, p in PAL.items())
    data = "<script>const T=%s,LAB=%s,PALS=%s,SEAS=%s;</script>" % tuple(
        json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in (T, lab, list(PAL), list(P11.SEAS)))
    out = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Poster</title>
<style>{pals}{CSS}{SITE_CSS}</style></head><body>
<div class="barra"><a id="volta" href="mapa_topologico.html"></a><select id="modelo"><option value="lado"></option><option value="topo"></option></select><button id="pdf" type="button"></button><span class="dica" id="dica"></span></div>
<div class="folha"><div class="poster">
<div class="alto" id="alto">
<div class="lado"><h1 data-t="titulo"></h1><p class="sub" data-t="sub"></p>
<div id="mundo"></div><div class="proj" data-t="proj"></div>
<div class="leg" id="leg"></div>
<p class="regras"><span data-t="regras"></span> <span id="ilhas"></span></p><p id="cred"></p>
<p class="url">arthurwelle.github.io/topological_world</p></div></div>
<div class="baixo"><h2 data-t="metodo"></h2><div id="met"></div></div>
</div></div>
{tops}{worlds}<template id="m-base">{base}</template>{arts}
{data}{JS}{SITE_JS}</body></html>"""
    open("poster.html", "w", encoding="utf8").write(out)
    print("poster.html", len(out.encode()) // 1024, "KB")


if __name__ == "__main__" and LANG == "site":
    site()
elif __name__ == "__main__":
    import os
    os.makedirs("poster", exist_ok=True)
    for key, pal in OPTIONS:
        out = f"poster/poster_{key}_{LANG}.html"
        open(out, "w", encoding="utf8").write(page(key, pal, LANG))
        print(out)
