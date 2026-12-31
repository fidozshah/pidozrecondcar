"""SEO pages + sitemap. Run after every new stock, index.html must contain the <!--SEO--> block:
  python3 tools/landing.py <stock.json> <repo_dir>
- /<model-slug>/ : full copy of the site (from <repo_dir>/index.html) that opens straight on that model,
  with its own title, description, canonical, Open Graph, JSON-LD (Google can index each model)
- /u/<stock-slug>/ : share pages for WhatsApp preview -> /#kereta-<slug> (noindex)
- sitemap.xml + robots.txt"""
def SID(i):
  m=re.match(r'([A-Za-z]+)\s*(\d+)',i)
  return f'FS{m.group(1).upper()}[{m.group(2)}]' if m else 'FS'+i
import json,re,sys,os,html,shutil,datetime
st=json.load(open(sys.argv[1]));out=sys.argv[2]
U='https://pidozrecondcar.com/'
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # source index.html (project files) wins, so run order doesn't matter
home=open(os.path.join(W,'index.html') if os.path.exists(os.path.join(W,'index.html')) else os.path.join(out,'index.html')).read()
assert '<!--SEO-->' in home,'index.html has no <!--SEO--> block'
# motorcycles: stock-motor.json ({date,at,bk,units}) sits next to index.html; copied to the site and given the same pages
mp=os.path.join(W,'stock-motor.json');mp=mp if os.path.exists(mp) else os.path.join(out,'stock-motor.json')
mot=json.load(open(mp))['units'] if os.path.exists(mp) else []
if mot and os.path.abspath(mp)!=os.path.abspath(os.path.join(out,'stock-motor.json')): shutil.copyfile(mp,os.path.join(out,'stock-motor.json'))
st=st+mot
ms={}
for c in st:
  k=re.sub(r'[^a-z0-9]+','-',(c['b']+'-'+c['m']).lower())
  m=ms.setdefault(k,{'n':c['b']+' '+c['m'],'b':c['b'],'u':0,'p':[],'y':[],'cv':None,'mt':c.get('mt')})
  m['u']+=1
  if c.get('p'):m['p'].append(c['p'])
  if c.get('y'):
    try:m['y'].append(int(c['y']))
    except:pass
  if not m['cv'] and c.get('cv') and c.get('st')=='ready' and not c.get('bk'): m['cv']=c['cv']
old=os.path.join(out,'.models.json')
if os.path.exists(old):
  for k in json.load(open(old)):
    if k not in ms and os.path.isdir(os.path.join(out,k)): shutil.rmtree(os.path.join(out,k))
for k,m in ms.items():
  n=m['n'];url=U+k+'/'
  yr=(f" {min(m['y'])}" if min(m['y'])==max(m['y']) else f" {min(m['y'])}-{max(m['y'])}") if m['y'] else ''
  T=f"{n} Recond Bangi{yr} | Pidoz Recond Car"
  WR=" Waranti 8 tahun, servis percuma 2 tahun." if not m['mt'] else ''
  D=f"{m['u']} unit {n} recond dijual di Bandar Baru Bangi, Selangor"+(f", harga dari RM{min(m['p']):,}" if m['p'] else '')+f".{WR} WhatsApp Pidoz Shah 012-684 2677."
  img=f"https://drive.google.com/thumbnail?id={m['cv']}&sz=w1200" if m['cv'] else U+'img/og-pidoz.jpg'
  ld=[{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Pidoz Recond Car","item":U},{"@type":"ListItem","position":2,"name":f"{n} recond","item":url}]}]
  if m['p']:
    ld.append({"@context":"https://schema.org","@type":"Product","name":f"{n} recond","brand":{"@type":"Brand","name":m['b']},"image":img,"description":D,"url":url,
      "offers":{"@type":"AggregateOffer","priceCurrency":"MYR","lowPrice":min(m['p']),"highPrice":max(m['p']),"offerCount":len(m['p']),"availability":"https://schema.org/InStock","seller":{"@id":U+"#dealer"}}})
  e=html.escape
  blk=f'''<!--SEO--><title>{e(T)}</title>
<meta name="description" content="{e(D)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="Pidoz Recond Car"><meta property="og:locale" content="ms_MY">
<meta property="og:title" content="{e(T)}"><meta property="og:description" content="{e(D)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{e(img)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(T)}"><meta name="twitter:description" content="{e(D)}"><meta name="twitter:image" content="{e(img)}">
<script>if(!location.hash)history.replaceState(null,'',location.pathname+'#model-{k}')</script>
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False).replace('</','<\\/')}</script><!--/SEO-->'''
  os.makedirs(os.path.join(out,k),exist_ok=True)
  open(os.path.join(out,k,'index.html'),'w').write(re.sub(r'<!--SEO-->.*?<!--/SEO-->',lambda _:blk,home,count=1,flags=re.S).replace('<head>','<head><base href="/">',1))
json.dump(sorted(ms),open(old,'w'))
# per-unit share pages: /u/<stock-slug>/ (nice WhatsApp/Messenger preview) -> /#kereta-<slug>
ud=os.path.join(out,'u')
if os.path.isdir(ud): shutil.rmtree(ud)
for c in st:
  k=re.sub(r'[^a-z0-9]+','-',c['id'].lower())
  t=html.escape(f"{c['y']} {c['b']} {c['m']}"+('' if c.get('v')=='Standard' else ' '+c.get('v','')))
  pr=f"RM{c['p']:,}" if c.get('p') else 'Hubungi kami'
  d=html.escape(' · '.join(x for x in [c.get('c'),SID(c['id']),f"{c['km']:,} km" if c.get('km') is not None else '',('Gred '+c['g']) if c.get('g') else '',pr] if x))
  im=f"https://drive.google.com/thumbnail?id={c['cv']}&amp;sz=w1200" if c.get('cv') else U+'img/og-pidoz.jpg'
  os.makedirs(os.path.join(ud,k),exist_ok=True)
  open(os.path.join(ud,k,'index.html'),'w').write(f'''<!DOCTYPE html><html lang="ms"><head><meta charset="utf-8"><title>{t} | {pr}</title><meta name="robots" content="noindex,follow"><meta name="description" content="{d}"><meta property="og:type" content="product"><meta property="og:site_name" content="Pidoz Recond Car"><meta property="og:title" content="{t} | {pr}"><meta property="og:description" content="{d}. Pidoz Recond Car, Bandar Baru Bangi."><meta property="og:image" content="{im}"><meta property="og:url" content="{U}u/{k}/"><meta name="twitter:card" content="summary_large_image"><meta name="viewport" content="width=device-width,initial-scale=1"><script>location.replace('/#kereta-{k}')</script><meta http-equiv="refresh" content="0;url=/#kereta-{k}"></head><body><a href="/#kereta-{k}">{t}</a></body></html>''')
# article pages: /artikel/<k>/ (copy of site opening #artikel-k, own title/description/JSON-LD) + /artikel/ index
import subprocess
mjs=re.search(r'const POSTS=(\[.*?\n\]);',home,re.S).group(1)
posts=json.loads(subprocess.run(['node','-e','process.stdout.write(JSON.stringify('+mjs+'))'],capture_output=True,text=True,check=True).stdout)
MON={'Jan':1,'Feb':2,'Mac':3,'Apr':4,'Mei':5,'Jun':6,'Jul':7,'Ogo':8,'Sep':9,'Okt':10,'Nov':11,'Dis':12}
def iso(d):
  try:a,b,c=d.split();return f"{int(c):04d}-{MON[b[:3]]:02d}-{int(a):02d}"
  except Exception:return today
ad=os.path.join(out,'artikel')
if os.path.isdir(ad): shutil.rmtree(ad)
def page(url,T,D,ld,hashv,og='img/og-pidoz.jpg'):
  e=html.escape
  blk=f'''<!--SEO--><title>{e(T)}</title>
<meta name="description" content="{e(D)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article"><meta property="og:site_name" content="Pidoz Recond Car"><meta property="og:locale" content="ms_MY">
<meta property="og:title" content="{e(T)}"><meta property="og:description" content="{e(D)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{U}{og}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(T)}"><meta name="twitter:description" content="{e(D)}">
<script>if(!location.hash)history.replaceState(null,'',location.pathname+'#{hashv}')</script>
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False).replace('</','<\\/')}</script><!--/SEO-->'''
  return re.sub(r'<!--SEO-->.*?<!--/SEO-->',lambda _:blk,home,count=1,flags=re.S).replace('<head>','<head><base href="/">',1)
today=datetime.date.today().isoformat()
for a in posts:
  url=f"{U}artikel/{a['k']}/";D=a['b'][0][:155]
  ld=[{"@context":"https://schema.org","@type":"Article","headline":a['t'],"datePublished":iso(a['d']),"inLanguage":"ms","articleSection":a['c'],"articleBody":' '.join(x[3:] if x.startswith('## ') else x for x in a['b']),
       "author":{"@type":"Person","name":"Pidoz Shah"},"publisher":{"@id":U+"#dealer"},"mainEntityOfPage":url,"image":U+(a['im']+'.jpg' if a.get('im') else "img/og-pidoz.jpg")},
      {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Pidoz Recond Car","item":U},{"@type":"ListItem","position":2,"name":"Artikel","item":U+"artikel/"},{"@type":"ListItem","position":3,"name":a['t'],"item":url}]}]
  os.makedirs(os.path.join(ad,a['k']),exist_ok=True)
  open(os.path.join(ad,a['k'],'index.html'),'w').write(page(url,a['t']+' | Pidoz Recond Car',D,ld,'artikel-'+a['k'],a['im']+'.jpg' if a.get('im') else 'img/og-pidoz.jpg'))
open(os.path.join(ad,'index.html'),'w').write(page(U+'artikel/','Artikel & Panduan Kereta Recond | Pidoz Recond Car','Artikel dan panduan beli kereta recond: gred auction, harga OTR, loan, waranti dan trade-in. Oleh Pidoz Shah, Bandar Baru Bangi.',
  [{"@context":"https://schema.org","@type":"Blog","name":"Artikel Pidoz Recond Car","url":U+"artikel/","blogPost":[{"@type":"BlogPosting","headline":a['t'],"url":f"{U}artikel/{a['k']}/","datePublished":iso(a['d'])} for a in posts]}],'panduan'))
print(len(posts),'article pages')
# /motor/ : landing page for all motorcycles
if mot:
  os.makedirs(os.path.join(out,'motor'),exist_ok=True);pr=[c['p'] for c in mot if c.get('p')];u=U+'motor/'
  br=list(dict.fromkeys(c['b'] for c in sorted(mot,key=lambda c:c['b'])))
  open(os.path.join(out,'motor','index.html'),'w').write(page(u,'Motor Recond Bangi: X-ADV, Harley, BMW, Ducati | Pidoz Recond Car',
    f"{len(mot)} unit motor recond {', '.join(br)} di Bandar Baru Bangi, Selangor, harga dari RM{min(pr):,}. WhatsApp Pidoz Shah 012-684 2677.",
    [{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Pidoz Recond Car","item":U},{"@type":"ListItem","position":2,"name":"Motor recond","item":u}]}],'motor').replace('content="article"','content="website"',1))
# sitemap + robots
today=datetime.date.today().isoformat()
urls=[(U,'1.0')]+[(U+k+'/','0.8') for k in sorted(ms)]+([(U+'motor/','0.9')] if mot else [])+[(U+'artikel/','0.7')]+[(f"{U}artikel/{a['k']}/",'0.6') for a in posts]
open(os.path.join(out,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>{p}</priority></url>\n' for u,p in urls)+'</urlset>\n')
open(os.path.join(out,'robots.txt'),'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {U}sitemap.xml\n')
print(len(st),'unit share pages')
print(len(ms),'model pages + sitemap.xml + robots.txt')
