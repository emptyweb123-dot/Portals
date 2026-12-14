"""Build the education catalog and its linked calendar cards."""
from pathlib import Path as P
import json
import re
from html import escape
from hashlib import sha256

base=P(__file__).resolve().parents[1]
site='https://murcho.com.ua'
root='/osvita/'
sub=root+'istoriia-ukrainy/'
names={root:'Освіта',sub:'Історія України'}
desc={root:'Історія України, математика, фізика й економіка з прикладами й ілюстраціями.',sub:'Історія України через археологічні знахідки, історичні документи й повсякденне життя людей.'}
texts={}
modern_urls=set()
menu=base/'menu.js'
version=sha256(menu.read_bytes()).hexdigest()[:12]
def link(u):
 return f'<a href="{u}">{names[u]}</a>'
def page(u,parents,body):
 title=names[u]
 description=desc[u]
 robots='index,follow,max-image-preview:large' if u in texts else 'noindex,follow'
 schema={'@context':'https://schema.org','@type':'Article' if u in texts else 'CollectionPage','name':title,'description':description,'url':site+u,'inLanguage':'uk-UA'}
 if u in texts:schema.update(headline=title,datePublished='2026-12-14' if u in modern_urls else '2026-12-12',author={'@type':'Organization','name':'МурЧо'})
 nav=''.join(link(v)+'<span>›</span>' for v in parents)
 path=base/P(u.strip('/'))/'index.html'
 path.parent.mkdir(exist_ok=True,parents=True)
 path.write_text(f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><title>{title} — МурЧо</title><meta name="robots" content="{robots}"><meta name="description" content="{description}"><link rel="canonical" href="{site+u}"><meta property="og:title" content="{title}"><meta property="og:url" content="{site+u}"><meta property="og:description" content="{description}"><link rel="stylesheet" href="/style.css?v=14"><script src="/menu.js?v={version}" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><div id="site-shell"></div><main class="page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span>›</span>{nav}<span aria-current="page">{title}</span></nav>{body}</main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>''')

sitemap=base/'sitemap.xml'
xml=sitemap.read_text()
for slug in ['shchedryk','chumaky','ostrozka-bibliia','sofiia','pektoral']:
 u=sub+slug+'/'
 title,summary,meta,sources,*lines=(base/'scripts/osvita'/f'{slug}.txt').read_text().splitlines()
 names[u]=escape(title)
 desc[u]=escape(summary)
 texts[u]=(meta,sources,lines)
for u,(meta,sources,lines) in texts.items():
 day,date,prefix,phrase=meta.split('|')
 target,=(base/'publications').glob('*/'+prefix+'*/index.html')
 href='/'+str(target.parent.relative_to(base))+'/'
 body=''.join('<h2>'+escape(line[1:])+'</h2>' if line.startswith('#') else '<p>'+escape(line)+'</p>' for line in lines)
 assert phrase in body
 body=body.replace(phrase,f'<a href="{href}">{phrase}</a>',1)
 related=''.join(link(v) for v in list(v for v in texts if v!=u)[:3])
 page(u,[root,sub],f'''<article><h1>{names[u]}</h1><p class="description">{desc[u]}</p><div class="article-body">{body}<h2>Джерела</h2><p>{escape(sources)}</p><p><a href="/daily/{day}/">Календар подій на {date}</a></p></div></article><nav class="tags">{link(sub)}</nav><section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{related}</div></section>''')
 path=base/f'daily/{day}/index.html'
 s=path.read_text()
 marker='<section class="day-sources">'
 assert marker in s
 block=f'<section class="day-section" id="osvita"><h2>Історія України</h2><div class="greeting-links">{link(u)}</div></section>'
 s=re.sub('<section class="day-section" id="osvita">.*?</section>','',s)
 path.write_text(s.replace(marker,block+marker))
 if site+u+'<' not in xml:
  xml=xml.replace('</urlset>',f'<url><loc>{site+u}</loc><lastmod>2026-12-12</lastmod></url>\n</urlset>')
sitemap.write_text(xml)
history=list(texts)
from early_history import build_history
history=build_history(base,sub,names,desc,texts,page,link)+history
history=build_history(base,sub,names,desc,texts,page,link,modern_urls)+history
from math_lessons import build_math
math,lessons=build_math(base,root,names,desc,texts,page,link)
physics,topics=build_math(base,root,names,desc,texts,page,link,physics=True,dated=modern_urls)
# School sequence, followed by the other lessons.
course=[*range(21,29),11,29,30,31,33,32,8,34,9,35,36,10,37,6,38,39,40,41]
course=list(range(42,len(topics)+1))+course
topics=[topics[j-1] for j in course]+[v for j,v in enumerate(topics,1) if j not in course]
economics,units=build_math(base,root,names,desc,texts,page,link,economics=True)
for u,items in [(root,[sub,math,physics,economics]),(economics,units),(physics,topics),(sub,history),(math,lessons)]:
 pages=[u]+[f'{u}page/{n}/' for n in range(2,(len(items)+19)//20+1)]
 if u==math:
  items=items[20:]+items[:20]
 for n,url in enumerate(pages):
  if n:
   names[url]=names[u]+f' — сторінка {n+1}'
   desc[url]=desc[u]+f' Сторінка {n+1}.'
  cards=''.join(f'<article class="article-card"><div class="card-copy"><h2>{link(v)}</h2><p>{desc[v]}</p></div></article>' for v in items[n*20:n*20+20])
  nav=''
  if len(pages)>1:
   nav='<nav class="tags" aria-label="Сторінки">'+''.join(f'<a href="{v}"'+(' aria-current="page" style="color:var(--blue);border-color:currentColor"' if v==url else '')+f'>{k}</a>' for k,v in enumerate(pages,1))+'</nav>'
  page(url,[] if u==root else [root,u] if n else [root],f'<h1 class="section-title">{names[url]}</h1>{nav}<section class="article-list">{cards}</section>{nav}')
