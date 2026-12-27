"""Check every issue.  python3 check.py          content rules
                       python3 check.py --links  also open each link in the newest four issues"""
import json,sys,urllib.request,urllib.error
from pathlib import Path
R=Path(__file__).parent;bad=[];seen={}
files=sorted((R/'issues').glob('*.json'))
for p in files:
  o=json.loads(p.read_text());say=lambda m:bad.append(f'{p.name}: {m}')
  if p.stem!=o['date']: say('file name and date differ')
  xs=([o['lead']] if o.get('lead') else [])+o['nontraditional']+o['research']+[o['adjacent']]+o['data']
  if not 3<=len(o['research'])+0<=7: say('research should have 3 to 7 papers')
  if len(o['adjacent']['links'])<2: say('adjacent field needs at least 2 links')
  if sum(x.get('via')=='datawrapper' and not x.get('editor_pick') for x in xs)>1: say('more than one item came through Datawrapper')
  for b in o.get('books') or []:
    if not b.get('links'): say(f'book "{b["title"]}" has no link')
  for x in xs:
    t=x['title']
    for k in('what','why','links'):
      if not x.get(k): say(f'"{t}" lacks {k}')
    u=x['links'][0]['url']
    if u in seen: say(f'"{t}" already ran in {seen[u]}')
    seen[u]=p.name
    for l in x['links']:
      if not l['url'].startswith('https://'): say(f'not https: {l["url"]}')
      if any(s in l['url'] for s in('utm_','rcm=','fbclid')): say(f'tracking code in {l["url"]}')
    i=x.get('image')
    if i and not(i.get('credit') and i.get('alt') and (R/'docs/img'/i['file']).exists()): say(f'"{t}" image lacks a file, credit or alt text')
if '--links' in sys.argv and files:
  o=[json.loads(p.read_text()) for p in files[-4:]]
  def walk(v):
    if isinstance(v,dict):
      if 'url' in v: yield v['url']
      for z in v.values(): yield from walk(z)
    elif isinstance(v,list):
      for z in v: yield from walk(z)
  for u in dict.fromkeys(walk(o)):
    try: s=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (VisNews link check)'}),timeout=30).status
    except urllib.error.HTTPError as x: s=x.code
    except Exception as x: s=type(x).__name__
    print(s,u)
    if s in(404,410): bad.append(f'dead link: {u}')
    elif s!=200: print('   could not confirm; open this one by hand')
print('\n'.join(bad) or 'All content checks passed');sys.exit(bool(bad))
