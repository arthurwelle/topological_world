"""A1 posters (laid out at A0 size, printed at 1/√2): the topological map large, with every name written out, the ordinary map,
and below, a short methodology at 9 pt.

python scripts/16_poster.py [lang]   ->  poster/poster_<shape>_<lang>.html
Then scripts/16_poster.mjs prints each one to PDF and Inkscape turns the PDF into SVG.
python scripts/16_poster.py site     ->  poster.html, the site's poster page: it builds the
poster of the shape, palette and language in its address, ready to save as PDF.
"""
import functools, html, importlib, json, re, sys

sys.path.insert(0, "scripts")
from idiomas import HTML_LANG, RTL, TEXTOS

P11 = importlib.import_module("11_pagina_unica")
G = P11.G

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
# shape, palette; all A1 portrait (594 x 841 mm), drawn as A0 (841 x 1189 mm) and zoomed down for print
OPTIONS = [("diagonais", "modernista"), ("circulo", "papel"), ("mares", "modernista"), ("circulo_mares", "modernista")]
FORMS = {f[0]: f for f in P11.FORMS}
PAL = json.load(open("scripts/paletas.json", encoding="utf8"))


def sigla_min(key):
    """Name size, in map units, below which a piece is named by its initials: 6 pt on the A1 sheet,
    with the map about 2370 px tall on the A0-sized page that is printed at 1/sqrt 2."""
    h = float(P11.read(FORMS[key][1])[0].split()[3])
    return 6 / (2370 / h * .70627 * .75)


@functools.lru_cache(None)
def poster_labels(key, lang):
    """The page's names, but detached parts keep their name down to a much smaller size (on paper
    a name 3 units tall can still be read up close), and pieces whose name would come out smaller
    than 6 pt are named by their initials, explained in a note."""
    _, _, labs, _, notes = P11.labels((FORMS[key], lang), part_min=3, sigla_min=sigla_min(key))
    return labs, [f"{s}: {n}" for s, n in sorted(notes.items())]


def notes_html(notes):
    return f'<p class="siglas">{html.escape(" · ".join(notes))}</p>' if notes else ""


def labels(key, lang):
    labs, _ = poster_labels(key, lang)
    out = []
    for z, a, x, y, s, *k in labs:
        tr = f' transform="rotate({a} {x} {y[0]})"' if a else ""
        sp = "".join(f'<tspan x="{x}" y="{y[1] + i * 1.12 * z:.1f}">{l}</tspan>' for i, l in enumerate(s.split("\n")))
        out.append(f'<text{f" class={chr(34)}{k[0]}{chr(34)}" if k and k[0] else ""} font-size="{z}"{tr}>{sp}</text>')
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


def block(art, i):
    """Where the element that opens at i ends, counting nested tags of the same name."""
    tag = re.match(r"<(\w+)", art[i:]).group(1)
    depth = 0
    for m in re.compile(rf"<(/?){tag}\b").finditer(art, i):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return art.index(">", m.end()) + 1


def few_drawings(art, lang):
    """On the poster only two cases keep their pair of drawings, French Guiana and Gaza, and they
    move to the front of their list; every other case and figure keeps its text only."""
    sep = art.index(f'<h2 id="separados-{lang}"')
    pars = [m.start() for m in re.finditer(r'<div class="par">', art)]
    keep = [p for p in pars if p > sep][3:5]
    for p in reversed(pars):
        if p not in keep:
            art = art[:p] + art[block(art, p):]
    # the two kept cases go first in their grid
    sep = art.index(f'<h2 id="separados-{lang}"')
    grid = art.index('<div class="casos">', sep) + len('<div class="casos">')
    cases = []
    i = grid
    while art.startswith('<div class="caso">', i):
        j = block(art, i)
        cases.append(art[i:j])
        i = j
    cases = [c for c in cases if 'class="par"' in c] + [c for c in cases if 'class="par"' not in c]
    art = art[:grid] + "".join(cases) + art[i:]
    # the remaining figures keep only their caption, and the grids of little diagrams only their text
    d = art.index(f'<h2 id="dentro-{lang}"')
    fig = r'<figure>\s*<svg.*?</svg>\s*<figcaption>(.*?)</figcaption>\s*</figure>'
    art = art[:d] + re.sub(fig, r"<p>\1</p>", art[d:], flags=re.S)
    for m in reversed(list(re.finditer(r'<div class="fora">', art))):
        j = block(art, m.start())
        art = art[:m.start()] + re.sub(r"<svg.*?</svg>", "", art[m.start():j], flags=re.S).replace('class="fora"', 'class="fora sem"') + art[j:]
    # a table does not fit a narrow column: each row becomes a paragraph, its cells named by the headings
    colon, stop = ("：", "。") if lang in ("zh", "ja") else (": ", ". ")
    def rows(m):
        heads = re.findall(r'<th scope="col">(.*?)</th>', m.group())
        out = ""
        for tr in re.findall(r"<tr><th scope=\"row\">.*?</tr>", m.group(), re.S):
            name = re.match(r'<tr><th scope="row">(.*?)</th>', tr).group(1)
            cells = re.findall(r"<td>(.*?)</td>", tr, re.S)
            parts = [h + colon + c.rstrip(".。") for h, c in zip(heads[1:], cells)]
            out += f'<p class="linha"><b>{name}</b>{colon}' + stop.join(parts) + "</p>"
        return out
    return re.sub(r'<div class="rolagem"><table.*?</table></div>', rows, art, flags=re.S)


def short(art, lang):
    """The poster keeps the methodology short enough to read on A1: the end of the water section
    (doubly landlocked countries, the seas as pieces) and the sections from the checks to the limits
    stay only on the page."""
    i = art.index(f'<h2 id="agua-{lang}"')
    i = art.index("\n<h3>", i)
    art = art[:i] + art[art.index(f'<h2 id="encostar-{lang}"'):]
    art = art[:art.index(f'<h2 id="conferencia-{lang}"')] + art[art.index(f'<h2 id="fontes-{lang}"'):]
    return few_drawings(art, lang)


def methodology(lang):
    """The methodology article of one language, with its own styles and shared drawings."""
    src = open("metodologia.html", encoding="utf8").read()
    css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    css = "\n".join(l for l in css.split("\n") if "--mar:" not in l)           # colours come from the poster
    css = css.replace(":root:lang(ja)", ":host(:lang(ja))").replace(":root:lang(ar)", ":host(:lang(ar))").replace(":root", ":host")
    defs = re.search(r'<svg aria-hidden="true" style="position:absolute;width:0;height:0">.*?</svg>', src, re.S).group()
    art = re.search(rf'<article lang="[^"]+"[^>]* data-l="{lang}"[^>]*>(.*?)</article>', src, re.S).group(1)
    art = art[art.index("</nav>") + 6:]                                       # the poster has its own title
    art = short(re.sub(r'<a class="erro".*?</a>', "", art), lang)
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
.pag{line-height:1.38;column-gap:44px}.pag h2{margin:26px 0 8px;padding-top:6px;font-size:1.5em}.pag h3{margin:14px 0 4px}
.casos{grid-template-columns:minmax(0,1fr);gap:10px;margin:10px 0}
.caso:not(:has(.par))>h3{display:inline;margin:0}.caso:not(:has(.par))>h3::after{content:" — "}.caso:not(:has(.par))>p{display:inline}.caso:not(:has(.par))>div{margin-top:4px}
.fora.sem{display:block}.fora.sem>div{border:0;padding:0;margin:0 0 6px}.fora.sem p{margin:0}
.linha{margin:0 0 8px}.chip{font-size:.9em}
.caso p,.fora p,.arvore p,.trio p,.trio figcaption,figcaption,.caso h3,.arvore small{font-size:1em}
"""
    return f'<template shadowrootmode="open"><style>{css}{extra}</style>{defs}<div class="pag">{art}</div></template>'


CSS = """@page{size:594mm 841mm;margin:0}
@media print{.poster{zoom:.70627}}
*{box-sizing:border-box}html,body{margin:0;background:var(--mar)}
:root{--fonte:Arial,Helvetica,"Liberation Sans","Microsoft YaHei","Noto Sans SC",sans-serif;--borda:color-mix(in srgb,var(--texto) 45%,var(--mar))}
:root:lang(ja){--fonte:Arial,Helvetica,"Yu Gothic","Noto Sans JP",sans-serif}
:root:lang(ar){--fonte:"Segoe UI",Tahoma,Arial,"Noto Sans Arabic",sans-serif}
.poster{width:841mm;height:1189mm;overflow:hidden;padding:96px 104px;display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr) auto;gap:64px;background:var(--mar);color:var(--texto);font-family:var(--fonte)}
.alto{position:relative;min-height:0}
.topo{display:block;position:absolute}
.canto{position:absolute;top:0;left:0}.canto>.g{margin:0 0 44px}.canto>.g:last-child,.g>:last-child{margin-bottom:0}
.alto h1{font-size:104px;line-height:1.02;margin:0 0 36px;letter-spacing:-1px}
.alto .sub{font-size:40px;line-height:1.3;margin:0}
.mundo{display:block;width:100%;height:auto}
.proj{font-size:21px;margin:10px 0 0;opacity:.85}
.alto .siglas{font-size:21px;line-height:1.35;margin:16px 0 0}
.leg{display:flex;flex-wrap:wrap;gap:10px 28px;font-size:27px;margin:0}
.leg i{display:inline-block;width:24px;height:24px;margin-right:10px;vertical-align:-3px;border:1px solid var(--linha)}
.leg .tr{width:60px;height:12px;margin-right:10px;overflow:visible;vertical-align:2px}.leg .disputa{stroke:var(--texto);stroke-width:3;stroke-dasharray:9 6}.leg .ponte,.leg .canal{stroke-width:4;stroke-dasharray:.1 8}
.alto p{font-size:26px;line-height:1.4;margin:0 0 22px}
.alto .url{font-size:32px;font-weight:700;margin-top:30px}
.baixo{position:relative;min-height:0;min-width:0;overflow:hidden;border-top:3px solid var(--texto);padding-top:36px}
.baixo>h2{font-size:52px;margin:0 0 26px}
#met{display:block;transform-origin:0 0}
[dir=rtl] #met{transform-origin:100% 0;margin-left:auto}
:root:lang(ar) .nomes .agua,:root:lang(ar) .nomes .ilha,:root:lang(ar) .nomes .nomemar{font-style:normal}
.pais{stroke:var(--linha);stroke-linejoin:round;stroke-width:1.3}.lago,.mar{stroke:var(--linha)}
.mar{stroke:color-mix(in srgb,var(--texto) 45%,var(--mar))}.lago{fill:var(--lago);stroke-width:1.3}
.retas .pais,.retas .lago,.retas .mar{stroke-width:2.4;stroke-linejoin:miter}
.asia{fill:var(--asia)}.europa{fill:var(--europa)}.africa{fill:var(--africa)}.americas{fill:var(--americas)}.oceania{fill:var(--oceania)}
.neutro{fill:color-mix(in srgb,var(--texto) 35%,var(--mar))}
.hach{fill:url(#h);stroke:none}#h path{stroke:var(--tinta)}
.mar{stroke-width:2.4;fill:color-mix(in srgb,var(--texto) 11%,var(--mar))}.mar.oceano{fill:color-mix(in srgb,var(--texto) 5%,var(--mar))}.mar[data-m=o_pac]{fill:var(--mar)}
.nomes{font-family:var(--fonte);text-anchor:middle;fill:var(--tinta)}.nomes .agua{fill:var(--texto);font-style:italic}.nomes .ilha{font-style:italic}.nomes .corte{fill:rgb(from var(--linha) calc(255 - r) calc(255 - g) calc(255 - b));stroke:var(--linha);stroke-width:.24em;stroke-linejoin:round;paint-order:stroke}.faixa{stroke:none}.disputa{fill:none;stroke:var(--linha);stroke-width:1.3;stroke-dasharray:5 4;pointer-events:none}.retas .disputa{stroke-width:2.4;stroke-dasharray:8 6}.canal,.ponte{fill:none;stroke-linecap:round;pointer-events:none}.canal{stroke:#2f6fe4;stroke-width:3;stroke-dasharray:.1 6}.ponte{stroke:color-mix(in srgb,var(--texto) 55%,var(--mar));stroke-width:2.6;stroke-dasharray:.1 6}
.mundo .pais{stroke-width:.5}.mundo circle{stroke-width:.8}
.esfera{fill:color-mix(in srgb,var(--texto) 6%,var(--mar));stroke:var(--linha);stroke-width:.6}
"""

CANTOS = "".join(f'<div class="canto" id="c-{k}"></div>' for k in ("tl", "tr", "bl", "br"))

# the methodology first, at a fixed reading size; then the map as large as the rest of the sheet allows
JS = r"""<script>
// 17px at A0 is 12px on the A1 sheet: 9 pt. The band takes the height that text needs in five columns.
function metodo(){
  const band=document.querySelector('.baixo'),m=document.getElementById('met'),inner=m.shadowRoot.querySelector('.pag');
  const W=band.clientWidth;
  m.style.transform='none';m.style.width=W+'px';
  Object.assign(inner.style,{width:W+'px',fontSize:'17px',columnFill:'balance'});
  const need=n=>{inner.style.columnCount=n;let lo=300,hi=6000;
    for(let i=0;i<16;i++){const h=(lo+hi)/2;inner.style.height=h+'px';inner.scrollWidth<=W+2?hi=h:lo=h}return Math.ceil(hi)};
  const n=5,h=need(n);inner.style.columnCount=n;inner.style.height=h+'px';
  const h2=band.querySelector('h2'),cs=getComputedStyle(band);
  band.style.height=(parseFloat(cs.paddingTop)+parseFloat(cs.borderTopWidth)+h2.offsetHeight+parseFloat(getComputedStyle(h2).marginBottom)+h+12)+'px';
  document.body.dataset.escala='1.00';document.body.dataset.colunas=n;
}
// the map as large as it can be, with boxes of text in the corners of the space above the
// methodology; a box may reach into the map's square as long as it does not touch the drawing.
// Every way of sharing the boxes among the corners and every place for the map is tried.
function arruma(){
  const alto=document.querySelector('.alto'),svg=alto.querySelector('.topo'),rtl=getComputedStyle(alto).direction==='rtl';
  const topoM=document.documentElement.classList.contains('topo-p');
  const W=alto.clientWidth,H=alto.clientHeight,gap=56,m=30;
  const C={tl:document.getElementById('c-tl'),tr:document.getElementById('c-tr'),bl:document.getElementById('c-bl'),br:document.getElementById('c-br')};
  const K=['tit','leg','mun','txt','cre'],G=Object.fromEntries(K.map(k=>[k,document.getElementById('g-'+k)]));
  const vb=svg.viewBox.baseVal,asp=vb.width/vb.height;
  // the drawing's outline, row by row: for each of N rows of the viewBox, the leftmost and rightmost
  // point drawn there. Paths are sampled along their length, so a ring counts by its edge, not its box.
  const N=160,rh=vb.height/N,lo=new Float64Array(N).fill(Infinity),hi=new Float64Array(N).fill(-Infinity);
  const mark=(x,y0,y1,x1)=>{for(let r=Math.max(0,Math.floor((y0-vb.y)/rh));r<=Math.min(N-1,Math.floor((y1-vb.y)/rh));r++){
    if(x<lo[r])lo[r]=x;if(x1>hi[r])hi[r]=x1}};
  // element coordinates, with their own and their groups' transforms, into the viewBox's
  const inv=svg.getScreenCTM().inverse();
  for(const e of svg.querySelectorAll('path,text,circle,polygon,polyline,line,rect')){
    if(e.closest('defs,pattern,clipPath,mask'))continue;
    let b;try{b=e.getBBox()}catch(_){continue}
    if(!b.width&&!b.height)continue;
    const M=inv.multiply(e.getScreenCTM()),P=(x,y)=>new DOMPoint(x,y).matrixTransform(M);
    if(e.tagName==='path'&&(b.width>vb.width/8||b.height>vb.height/8)){
      const L=e.getTotalLength(),n=Math.min(600,Math.ceil(L/(rh/2)));
      for(let i=0;i<=n;i++){const q=P(...(p=>[p.x,p.y])(e.getPointAtLength(L*i/n)));mark(q.x,q.y,q.y,q.x)}
    }else{const c=[P(b.x,b.y),P(b.x+b.width,b.y),P(b.x,b.y+b.height),P(b.x+b.width,b.y+b.height)];
      const xs=c.map(q=>q.x),ys=c.map(q=>q.y);mark(Math.min(...xs),Math.min(...ys),Math.max(...ys),Math.max(...xs))}
  }
  // the height of each box at each width, measured once; a corner holds its boxes one above the other
  const wmax=W*.6,step=24,memo={},sep=44;
  const one=(k,w)=>{const key=k+'|'+w;if(key in memo)return memo[key];
    const el=C.tl;el.style.display='';el.style.width=w+'px';el.replaceChildren(G[k]);
    return memo[key]=el.scrollWidth<=w+1?el.offsetHeight:Infinity};
  const size=(list,w)=>list.reduce((t,k)=>t+one(k,w),0)+sep*(list.length-1);
  // every way to share the boxes among the corners: the title first in its corner, at the top
  // (top left with the title on top, top right with the map beside it), the others anywhere
  const tc=topoM?'tl':'tr',ways=[];
  for(let a=0;a<256;a++){const w={tl:[],tr:[],bl:[],br:[]};w[tc].push('tit');
    ['leg','mun','txt','cre'].forEach((k,i)=>w[['tl','tr','bl','br'][(a>>(2*i))&3]].push(k));ways.push(w)}
  // where the map sits in the free space: beside the boxes, or anywhere with the title on top
  const xs=topoM?[0,.5,1]:[0],ys=[0,.5,1];
  const plan=(way,D,ax,ay)=>{
    const mw=D*asp;if(mw>W||D>H)return null;
    const x0=(W-mw)*ax,y0=(H-D)*ay,s=D/vb.height;
    // does a box, with its margin, meet the drawing in any row?
    const hit=(x,y,w,h)=>{const r0=Math.max(0,Math.floor((y-m-y0)/s/rh)),r1=Math.min(N-1,Math.floor((y+h+m-y0)/s/rh));
      const a=(x-m-x0)/s+vb.x,b=(x+w+m-x0)/s+vb.x;
      for(let r=r0;r<=r1;r++)if(lo[r]<=b&&hi[r]>=a)return true;return false};
    const out={};
    for(const k in way){const list=way[k];if(!list.length)continue;let ok=null;
      // the ordinary map is not drawn narrower than 520px; text boxes not narrower than 360px
      const wmin=list.includes('mun')?520:360;
      for(let w=Math.floor(wmax/step)*step;w>=wmin;w-=step){const h=size(list,w);
        const x=k[1]==='l'?0:W-w,y=k[0]==='t'?0:H-h;
        if(h<=H&&!hit(x,y,w,h)){ok=[x,y,w,h];break}}
      if(!ok)return null;out[k]=ok}
    const v=Object.values(out);
    for(let i=0;i<v.length;i++)for(let j=i+1;j<v.length;j++){const a=v[i],b=v[j];
      if(a[0]<b[0]+b[2]+gap&&b[0]<a[0]+a[2]+gap&&a[1]<b[1]+b[3]+gap&&b[1]<a[1]+a[3]+gap)return null}
    return {D,mw,x0,y0,out,way};
  };
  let best=null;
  for(const way of ways)for(const ax of xs)for(const ay of ys){
    if(best&&!plan(way,best.D+2,ax,ay))continue;
    let lo=best?best.D+2:H*.3,hi=Math.min(H,W/asp),b=plan(way,lo,ax,ay);if(!b)continue;
    for(let i=0;i<12;i++){const D=(lo+hi)/2,p=plan(way,D,ax,ay);p?(lo=D,b=p):hi=D}
    best=b}
  if(!best)return;
  for(const k in C){C[k].replaceChildren(...best.way[k].map(g=>G[g]));C[k].style.display=best.way[k].length?'':'none'}
  const fl=(x,w)=>rtl?W-x-w:x;
  Object.assign(svg.style,{left:fl(best.x0,best.mw)+'px',top:best.y0+'px',width:best.mw+'px',height:best.D+'px'});
  for(const k in best.out){const [x,y,w]=best.out[k];Object.assign(C[k].style,{left:fl(x,w)+'px',top:y+'px',width:w+'px'})}
  document.body.dataset.mapa=Math.round(best.D);
}
function encaixa(){metodo();arruma()}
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
<div class="alto">{topo(key, lang)}{CANTOS}
<div class="g" id="g-tit"><h1>{html.escape(t["titulo"])}</h1><p class="sub">{html.escape(sub)}</p></div>
<div class="g" id="g-mun">{world()}<div class="proj">{html.escape(t["pj_goode"] + ": " + t["pn_goode"])}</div></div>
<div class="g" id="g-leg"><div class="leg">{leg}</div>{notes_html(poster_labels(key, lang)[1])}</div>
<div class="g" id="g-txt"><p class="regras">{html.escape(t["regras"])} {html.escape(ilhas)}</p></div>
<div class="g" id="g-cre"><p id="cred">{html.escape(cred)}</p><p class="url">arthurwelle.github.io/<wbr>topological_world</p></div></div>
<div class="baixo"><h2>{html.escape(t["metodo"])}</h2><div id="met">{methodology(lang)}</div></div>
</div>{JS}</body></html>"""


def label_job(job):
    return (*job, *poster_labels(*job))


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
const VELHA={circulo:'circulo_mares',quadrado:'diagonais',losango:'diagonais',retangulo:'diagonais'};   // shapes no longer offered
const forma=h.map(x=>VELHA[x]||x).find(x=>$('t-'+x))||'diagonais',semNomes=h.includes('sem-nomes'),pal=h.find(x=>PALS.includes(x))||'modernista';
const lang=(h.find(x=>x.startsWith('lang=')&&T[x.slice(5)])||'lang=en').slice(5),t=T[lang];
raiz.lang=t.html;raiz.dir=t.rtl?'rtl':'ltr';raiz.classList.add('p-'+pal);
document.title=t.titulo+' — '+t['f_'+forma];
const svg=$('t-'+forma).content.firstElementChild.cloneNode(true);
const esc=s=>s.replace(/&(?!amp;|lt;|gt;)/g,'&amp;');
if(!semNomes)svg.insertAdjacentHTML('beforeend','<g class="nomes">'+LAB[forma][lang].map(([z,a,x,y,s,k])=>
  '<text'+(k?' class="'+k+'"':'')+' font-size="'+z+'"'+(a?' transform="rotate('+a+' '+x+' '+y[0]+')"':'')+'>'+
  esc(s).split('\n').map((l,i)=>'<tspan x="'+x+'" y="'+(y[1]+i*1.12*z).toFixed(1)+'">'+l+'</tspan>').join('')+'</text>').join('')+'</g>');
$('alto').prepend(svg);
const pj=(h.find(x=>x.startsWith('proj=')&&$('w-'+x.slice(5)))||'proj=goode').slice(5);
$('mundo').replaceWith($('w-'+pj).content.firstElementChild.cloneNode(true));
document.querySelectorAll('[data-t="proj"]').forEach(e=>e.textContent=t.proj[pj]);
for(const k of ['titulo','sub','metodo','regras'])document.querySelectorAll('[data-t="'+k+'"]').forEach(e=>e.textContent=t[k]);
$('ilhas').textContent=SEAS.includes(forma)?t.ilhas_mares:t.ilhas;
$('cred').textContent=forma==='circulo'?t.cred_circulo:t.cred_proprio;
$('leg').innerHTML=t.leg;
if(SIG[forma][lang].length&&!semNomes)$('leg').insertAdjacentHTML('afterend','<p class="siglas">'+esc(SIG[forma][lang].join(' · '))+'</p>');if(!SEAS.includes(forma))document.querySelectorAll('#leg .lig').forEach(e=>e.remove());
$('pdf').textContent=t.poster_pdf;$('dica').textContent=t.poster_dica;$('volta').textContent=t.voltar;
$('volta').href='mapa_topologico.html#'+[forma,pal,'lang='+lang,...(semNomes?['sem-nomes']:[])].join('/');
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
    keys = list(P11.SITE)
    lab = {k: {} for k in keys}
    sig = {k: {} for k in keys}
    with multiprocessing.Pool(6) as pool:
        for key, lang, labs, notes in pool.imap_unordered(label_job, [(k, l) for k in keys for l in IDIOMAS], chunksize=1):
            lab[key][lang], sig[key][lang] = [e[:5] + e[5:6] * bool(e[5:6] and e[5]) for e in labs], notes   # without the codes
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
        art = short(re.sub(r'<a class="erro".*?</a>', "", art[art.index("</nav>") + 6:]), lang)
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
    data = "<script>const T=%s,LAB=%s,SIG=%s,PALS=%s,SEAS=%s;</script>" % tuple(
        json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in (T, lab, sig, list(PAL), list(P11.SEAS)))
    out = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Poster</title>
<style>{pals}{CSS}{SITE_CSS}</style></head><body>
<div class="barra"><a id="volta" href="mapa_topologico.html"></a><select id="modelo"><option value="lado"></option><option value="topo"></option></select><button id="pdf" type="button"></button><span class="dica" id="dica"></span></div>
<div class="folha"><div class="poster">
<div class="alto" id="alto">{CANTOS}
<div class="g" id="g-tit"><h1 data-t="titulo"></h1><p class="sub" data-t="sub"></p></div>
<div class="g" id="g-mun"><div id="mundo"></div><div class="proj" data-t="proj"></div></div>
<div class="g" id="g-leg"><div class="leg" id="leg"></div></div>
<div class="g" id="g-txt"><p class="regras"><span data-t="regras"></span> <span id="ilhas"></span></p></div>
<div class="g" id="g-cre"><p id="cred"></p><p class="url">arthurwelle.github.io/<wbr>topological_world</p></div></div>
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
