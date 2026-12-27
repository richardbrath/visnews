"""Build the site from issues/*.json into docs/.   python3 build.py
   python3 build.py --preview FILE   one self-contained page, for review"""
import base64,html,json,re,sys,datetime
from pathlib import Path
R=Path(__file__).parent;D=R/'docs';BASE='https://richardbrath.github.io/visnews/'
EMBED=1   # issues in the front page; older ones load as the reader scrolls
e=lambda s:html.escape(str(s),quote=True)
SECT=[('nontraditional','Non-traditional'),('research','Research'),('adjacent','Adjacent field'),('data','Data to explore'),('books','Books')]
def day(s): d=datetime.date.fromisoformat(s);return f'{d:%B} {d.day}, {d.year}'
def fig(i,root,big=False):
  if not i: return ''
  wh='' if big else ' width="192" height="192" loading="lazy"'
  return f'<figure><img src="{root}img/{e(i["file"])}"{wh} alt="{e(i["alt"])}"><figcaption>{e(i["credit"])}</figcaption></figure>'
def item(x,root,why='Why care',big=False):
  L=x['links'];by=f'<p class="by">{e(x["byline"])}</p>' if x.get('byline') else ''
  more=L if x.get('adjacent') else L[1:]
  ln='<p class="more">'+' '.join(f'<a href="{e(l["url"])}">{e(l["label"])}</a>' for l in more)+'</p>' if more else ''
  f=fig(x.get('image'),root,big)
  return f'<article class="{"lead" if big else "pic" if f else "nopic"}">{f}<div><h4><a href="{e(L[0]["url"])}">{e(x["title"])}</a></h4>{by}<p>{e(x["what"])}</p><p><b class="why">{why}</b> {e(x["why"])}</p>{ln}</div></article>'
def issue(o,root):
  s=f'<div class="issue" id="i{o["date"]}" data-date="{o["date"]}"><header><h2><a href="{root}issues/{o["date"]}.html">{day(o["date"])}</a></h2><p class="by">{e(o["span"])}</p></header>'
  if o.get('lead'): s+=f'<div data-k="nontraditional">{item(o["lead"],root,big=True)}</div>'
  for k,n in SECT:
    v=o.get(k)
    if not v: continue
    if k=='adjacent': b=item({**v,'adjacent':1},root,'What to borrow')
    elif k=='books':
      b='<ul class="books">'+''.join(f'<li><h4><a href="{e(t["links"][0]["url"])}">{e(t["title"])}</a></h4><p class="by">{e(t["byline"])}</p><p>{e(t["what"])}</p></li>' for t in v)+'</ul>'
      if o.get('book_sources'): b+='<p class="more">Found through: '+' '.join(f'<a href="{e(l["url"])}">{e(l["label"])}</a>' for l in o['book_sources'])+'</p>'
    else: b=''.join(item(x,root) for x in v)
    s+=f'<section data-k="{k}"><h3>{n}</h3><div class="items">{b}</div></section>'
  if o.get('blog'): r=o['blog'];s+=f'<p class="blog" data-k="blog">From Richard’s blog, {e(r["date"])}: <a href="{e(r["url"])}">{e(r["title"])}</a></p>'
  return s+'</div>'
FACES=[('Commissioner','commissioner',800),('Commissioner','commissioner',600),('EB Garamond','eb-garamond',400),('EB Garamond','eb-garamond',600),('Roboto Slab','roboto-slab',300)]
def faces(root):
  r={'latin-ext':'U+0100-02BA,U+1E00-1E9F,U+1EF2-1EFF,U+2C60-2C7F,U+A720-A7FF','latin':'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212'}
  return ''.join(f'@font-face{{font-family:"{n}";font-weight:{w};font-display:swap;src:url({root}fonts/{f}-{s}-{w}-normal.woff2) format("woff2");unicode-range:{u}}}' for n,f,w in FACES for s,u in r.items())
CSS='''*{box-sizing:border-box;min-width:0}html{scroll-padding-top:76px;color-scheme:light}
body{margin:0;background:#fffbeb;color:#2b2a28;font:19px/1.42 "EB Garamond",Garamond,Georgia,serif;overflow-x:clip}
a{color:inherit;text-decoration-color:#86312A;text-decoration-thickness:1.5px;text-underline-offset:3px}a:hover{color:#86312A}:focus-visible{outline:3px solid #86312A;outline-offset:3px}
p,h1,h2,h3,h4,figure{margin:0}h1,h2,h3,h4,button{font-family:Commissioner,"Gill Sans Nova","Gill Sans",sans-serif;color:#263C54;line-height:1.12;text-wrap:balance}
h1,h2,h3{font-weight:800;text-transform:uppercase}h4{font-weight:600;font-variant-caps:small-caps;font-size:27px;line-height:1.08}h4 a{text-decoration-thickness:1px}
.w{max-width:1180px;margin:auto;padding-inline:max(16px,4vw)}.by,figcaption,.top p{font:300 14.5px/1.45 "Roboto Slab",Rockwell,serif;color:#5b6c80}
.who{margin-left:auto;display:flex;flex-wrap:wrap;gap:0 18px}.who a{color:#263C54}.list{padding-left:0;list-style:none;display:grid;gap:20px;max-width:70ch}.about{display:grid;gap:14px;max-width:62ch;padding-block:32px}.top{padding-block:26px 14px;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 20px}h1{font-size:clamp(38px,6vw,60px)}h1 a{text-decoration:none}
nav{position:sticky;top:0;z-index:2;background:#fffbeb;border-block:1px solid #263C54}nav .w{display:flex;gap:4px 22px;overflow-x:auto}
nav button{flex:none;font-size:16px;font-weight:600;min-height:46px;padding:3px 0 0;border:0;border-bottom:3px solid transparent;background:none;cursor:pointer}nav button[aria-pressed=true]{border-color:#EE1C25;font-weight:800}
.issue{padding-block:36px 12px}.issue+.issue{border-top:8px solid #69AE16}.issue>header{padding-bottom:20px}h2{font-size:clamp(27px,3.6vw,38px)}h2 a{text-decoration:none}
section{display:grid;grid-template-columns:180px minmax(0,1fr);gap:16px 32px;padding-block:26px 32px;border-top:1px solid #86312A}h3{font-size:20px}
.items{display:grid;gap:34px}article>div{display:grid;gap:7px;max-width:62ch;align-content:start}.pic{display:grid;grid-template-columns:192px minmax(0,1fr);gap:24px}figure img{display:block}.pic img{width:192px;height:192px;object-fit:cover}figcaption{font-size:13px;padding-top:6px}.pic figcaption{max-width:192px}
.lead{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:32px;padding-bottom:36px}.lead img{width:100%;height:auto;max-height:520px;object-fit:cover;object-position:top}.lead h4{font-size:clamp(32px,4vw,46px);line-height:1}
.why{font:600 17px/1 Commissioner,"Gill Sans",sans-serif;font-variant-caps:small-caps;color:#86312A;margin-right:3px}.more{display:flex;flex-wrap:wrap;gap:2px 20px;font-size:17px}
.books{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,250px),1fr));gap:26px}.books h4{font-size:21px}
.blog{border-top:1px solid #86312A;padding-block:18px}#older{padding:28px 0;text-align:center}footer{border-top:8px solid #263C54;margin-top:28px;padding-block:24px 40px}footer p{max-width:66ch}[hidden]{display:none!important}
@media(max-width:820px){section{grid-template-columns:minmax(0,1fr)}}@media(max-width:620px){.who{margin-left:0;width:100%}.lead{grid-template-columns:minmax(0,1fr);gap:18px}.lead img{max-height:320px}}@media(max-width:480px){.pic{grid-template-columns:minmax(0,1fr);gap:12px}}'''
JS='''{let f='all';const nav=[...document.querySelectorAll('nav button')],main=document.querySelector('main'),old=document.getElementById('older');
const apply=()=>document.querySelectorAll('.issue').forEach(w=>{let n=0;w.querySelectorAll('[data-k]').forEach(s=>{s.hidden=f!=='all'&&s.dataset.k!==f;n+=!s.hidden});w.hidden=!n});
nav.forEach(x=>x.addEventListener('click',()=>{f=x.dataset.f;nav.forEach(y=>y.setAttribute('aria-pressed',y===x));apply();if(main.getBoundingClientRect().top<0)main.scrollIntoView();more()}));
let busy=false;async function more(){const a=old&&old.querySelector('a');if(!a||busy||old.getBoundingClientRect().top>innerHeight+1200)return;busy=true;
try{const r=await fetch(a.href);if(!r.ok)throw 0;const base=r.url,d=new DOMParser().parseFromString(await r.text(),'text/html'),w=d.querySelector('.issue');
w.querySelectorAll('[src]').forEach(n=>n.setAttribute('src',new URL(n.getAttribute('src'),base)));w.querySelectorAll('[href]').forEach(n=>n.setAttribute('href',new URL(n.getAttribute('href'),base)));
old.before(w);apply();const n=d.querySelector('#older a');if(n)a.href=new URL(n.getAttribute('href'),base);else old.remove();busy=false;if(n)more()}catch(e){removeEventListener('scroll',more)}}
if(old){addEventListener('scroll',more,{passive:true});more()}}'''
def page(title,body,root,older=None,desc='A weekly log of novel data visualization, from craft and maps to research, with a reason to care about each.'):
  nav=''.join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if k=="all" else "false"}">{n}</button>' for k,n in [('all','Everything')]+SECT)
  o=f'<p id="older"><a href="{root}issues/{older}.html">Older issues</a></p>' if older else ''
  return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><link rel="alternate" type="application/rss+xml" title="VisNews" href="{root}feed.xml"><style>{faces(root)}{CSS}</style></head><body>
<div class="w top"><h1><a href="{root or './'}">VisNews</a></h1><p>Novel visualization, wherever it turns up</p><p class="who">Edited by <a href="https://richardbrath.wordpress.com">Richard Brath</a> <a href="{root}about.html">About and all issues</a></p></div><nav aria-label="Sections"><div class="w">{nav}</div></nav><main class="w">{body}{o}</main>
<footer><div class="w"><p>Drafted with AI, edited by <a href="https://richardbrath.wordpress.com">Richard Brath</a>. Pictures appear where the licence allows reuse, credited beside each one. <a href="{root}feed.xml">RSS</a></p></div></footer><script>{JS}</script></body></html>'''
def main():
  I=[json.loads(p.read_text()) for p in sorted((R/'issues').glob('*.json'),reverse=True)]
  if '--preview' in sys.argv:
    t=page('VisNews preview',''.join(issue(o,'') for o in I[:4]),'')
    uri=lambda m,b:lambda x:m+base64.b64encode((D/b/x[1]).read_bytes()).decode()
    t=re.sub(r'(?<=src=")img/([^"]+)',uri('data:image/jpeg;base64,','img'),t);t=re.sub(r'(?<=url\()fonts/([^)]+)',uri('data:font/woff2;base64,','fonts'),t)
    t=re.sub(r'<h2><a [^>]*>(.*?)</a>',r'<h2>\1',t).replace('<a href="./">VisNews</a>','VisNews').replace(' <a href="feed.xml">RSS</a>','').replace(' <a href="about.html">About and all issues</a>','')
    t=t.replace('</title>','</title><meta name="claude:search" content="Preview of a weekly log of novel data visualization: non-traditional work, research, an adjacent field, data sites and books. Readers scroll back through issues or filter by section. Cream page, navy capitals, Garamond text.">',1)
    Path(sys.argv[-1]).write_text(t);return
  ids=[o['date'] for o in I]
  (D/'index.html').write_text(page('VisNews',''.join(issue(o,'') for o in I[:EMBED]),'',ids[EMBED] if len(ids)>EMBED else None))
  for n,o in enumerate(I): (D/'issues'/f'{o["date"]}.html').write_text(page(f'VisNews, {day(o["date"])}',issue(o,'../'),'../',ids[n+1] if n+1<len(I) else None))
  picks=lambda o:[o['lead']]*bool(o.get('lead'))+o['nontraditional']+o['research']+[o['adjacent']]+o['data']
  ab='<div class="about"><h2>About</h2><p>VisNews is a weekly log of novel data visualization, from craft, art, science, maps and research. The aim is to show vis people what is happening in the fields next door, and why it matters to them.</p><p>Issues are drafted with AI and edited by <a href="https://richardbrath.wordpress.com">Richard Brath</a>. Pictures appear where the licence allows reuse, credited beside each one. You can also follow by <a href="feed.xml">RSS</a>.</p></div><section><h3>All issues</h3><ul class="list">'+''.join(f'<li><h4><a href="issues/{o["date"]}.html">{day(o["date"])}</a></h4><p>{e("; ".join(x["title"] for x in picks(o)[:4]))}</p></li>' for o in I)+'</ul></section>'
  t=page('About VisNews',ab,'');(D/'about.html').write_text(re.sub(r'<nav .*?</nav>|<script>.*?</script>|<footer>.*?</footer>','',t,flags=re.S))
  def rss(o):
    d=datetime.datetime.fromisoformat(o['date']);xs=[o['lead']]*bool(o.get('lead'))+o['nontraditional']+o['research']+[o['adjacent']]+o['data'];u=f'{BASE}issues/{o["date"]}.html'
    return f'<item><title>VisNews, {day(o["date"])}</title><link>{u}</link><guid>{u}</guid><pubDate>{d:%a, %d %b %Y} 12:00:00 GMT</pubDate><description>{e("; ".join(x["title"] for x in xs))}</description></item>'
  (D/'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>VisNews</title><link>{BASE}</link><description>A weekly log of novel data visualization</description>{"".join(map(rss,I[:20]))}</channel></rss>')
  (D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{u}</loc></url>' for u in ['','about.html']+[f'issues/{i}.html' for i in ids])+'</urlset>')
  (D/'.nojekyll').write_text('');print('built',len(I),'issues')
main()
