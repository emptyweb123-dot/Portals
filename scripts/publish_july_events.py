#!/usr/bin/env python3
"""Publish reviewed July event notes as indexable articles and link day pages."""
from pathlib import Path
from lxml import html, etree
from html import escape
import json
import re

ROOT=Path(__file__).resolve().parents[1]
SITE='https://murcho.com.ua'
CATS={'Історія':'history','Наука':'science','Технології':'technology','Суспільство':'suspilstvo','Релігія':'religion'}
TAGS={'Історія':'svitova-istoriia','Наука':'nauka','Технології':'tekhnolohii','Суспільство':'suspilstvo','Релігія':'religiia'}
TRANSLIT={'зг':'zgh','дж':'dzh','дз':'dz','є':'ye','ї':'yi','ю':'iu','я':'ia','ж':'zh','ч':'ch','ш':'sh','щ':'shch','х':'kh','ц':'ts','ь':'','ґ':'g','г':'h','и':'y','й':'i','і':'i','е':'e','а':'a','б':'b','в':'v','д':'d','з':'z','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','’':'','\'':''}

def slug(s):
    s=s.lower()
    for old in sorted(TRANSLIT,key=len,reverse=True):s=s.replace(old,TRANSLIT[old])
    return re.sub('[^a-z0-9]+','-',s).strip('-')[:72].rstrip('-')

def e(s):return escape(str(s),quote=True)

notes={}
events={}
trees={}
DUPLICATE={}
categories=dict(zip('hn tsr'.replace(' ',''),['Історія','Наука','Технології','Суспільство','Релігія']))
rows=(ROOT/'scripts/july.tsv').read_text().splitlines()
assert len(rows)==155
for d in range(1,32):
    trees[d]=html.parse(str(ROOT/f'daily/{d}-lypnia/index.html'))
    items=trees[d].xpath('//section[@id="ukraina" or @id="podii"]//li')
    assert len(items)==5
    for i,li in enumerate(items,1):
        key=d,i
        row=rows[(d-1)*5+i-1]
        if row.startswith('='):
            target=tuple(map(int,row[1:].split('.')))
            DUPLICATE[key]=target
            notes[key]=notes[target].copy()
        else:
            title,fact,insight=row[1:].split('|')
            notes[key]=dict(title=title,cat=categories[row[0]],fact=fact,insight=insight)
        events[key]=dict(year=li.xpath('./time')[0].text,li=li,fact=notes[key]['fact'])
anchors={(2,4):((4,4),'Декларації'),(9,1):((11,3),'Італія'),(13,5):((12,5),'Джеймс Кук'),(15,3):((31,4),'Червоного корпусу'),(20,2):((21,2),'першого кроку'),(26,2):((31,3),'електромобіль'),(29,4):((27,1),'Лондоні'),(31,1):((13,1),'шестиметрового стрибка'),(31,2):((3,3),'наради'),(31,3):((26,2),'«Аполлон-15»'),(31,4):((15,3),'відкриття Університету святого Володимира')}

for key,n in notes.items():
    d,i=key;year=events[key]['year']
    n['url']=f'/publications/{CATS[n["cat"]]}/{d}-lypnia-{year}-{slug(n["title"])}/'
for key,target in DUPLICATE.items():notes[key]['url']=notes[target]['url']
assert len({n['url'] for n in notes.values()})==151

for key,n in notes.items():
    if key in DUPLICATE:continue
    d,i=key;event=events[key];year=event['year'];title=n['title'];cat=n['cat'];url=SITE+n['url']
    fact=event['fact'];insight=n['insight']
    desc=fact if len(fact)<=165 else fact.split('. ')[0]+'.'
    published='2026-12-12T00:00:00+02:00'
    schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'datePublished':published,'dateModified':published,'author':{'@type':'Organization','name':'МурЧо'},'publisher':{'@type':'Organization','name':'МурЧо'},'mainEntityOfPage':url,'articleSection':cat,'inLanguage':'uk-UA'}
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{e(desc)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="article:published_time" content="{published}"><title>{e(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=14"><script src="/menu.js?v=6" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False,separators=(',',':'))}</script></head><body><div id="site-shell"></div>'''
    body=f'''<main class="page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/publications/{CATS[cat]}/">{cat}</a><span aria-hidden="true">›</span><span aria-current="page">{e(title)}</span></nav><article><header><small>Липень {year} року</small><h1>{e(title)}</h1><p class="description">{e(fact)}</p></header><div class="article-body">'''
    detail=e(insight)
    if key in anchors:
        target,label=anchors[key]
        link=f'<a href="{notes[target]["url"]}">{label}</a>'
        if label in detail:
            detail=detail.replace(label,link,1)
        else:
            body=body.replace(e(fact),e(fact).replace(label,link,1))
    body+=f'<p>{detail}</p>'
    for day in [d]+[k[0] for k,v in DUPLICATE.items() if v==key]:
        body+=f'<p><a href="/daily/{day}-lypnia/">Календар подій на {day} липня</a></p>'
    body+=f'<p><a href="https://uk.wikipedia.org/wiki/{d}_липня">Хронологія за {d} липня у Вікіпедії</a></p></div></article>'
    body+=f'<nav class="tags" aria-label="Теми публікації"><a href="/tags/{TAGS[cat]}/">{cat}</a></nav>'
    pool=[(k,v) for k,v in notes.items() if k!=key and k not in DUPLICATE and v['cat']==cat]
    pool.sort(key=lambda item:(item[0]!=anchors.get(key,[None])[0],abs(item[0][0]-d),item[0]))
    picks=[v for _,v in pool[:3]]
    if len(picks)<3:picks+= [v for k,v in notes.items() if k!=key and k not in DUPLICATE and v not in picks][:3-len(picks)]
    assert len(picks)==3
    links=''.join(f'<a href="{v["url"]}"><span>{e(v["title"])}</span></a>' for v in picks)
    body+=f'<section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{links}</div></section><p class="greeting-back"><a href="/daily/{d}-lypnia/">Усі події {d} липня</a></p></main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'
    path=ROOT/n['url'].strip('/')/'index.html';assert not path.exists(),path
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(head+body)

for key,n in notes.items():
    li=events[key]['li'];content=li.xpath('./div')[0];h=content.xpath('./h3')[0]
    h.clear();a=html.Element('a',href=n['url']);a.text=n['title'];h.append(a)
    p=content.xpath('./p')
    if p:p[0].text=events[key]['fact']
    else:
        par=html.Element('p');par.text=events[key]['fact'];h.addnext(par)
for d,tree in trees.items():
    (ROOT/f'daily/{d}-lypnia/index.html').write_text(etree.tostring(tree,encoding='unicode',method='html'))

sitemap_path=ROOT/'sitemap.xml';xml=sitemap_path.read_text()
for key,n in notes.items():
    if key in DUPLICATE:continue
    loc=SITE+n['url'];assert f'<loc>{loc}</loc>' not in xml
    xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>2026-12-12</lastmod></url>\n</urlset>')
for d in range(1,32):
    loc=f'{SITE}/daily/{d}-lypnia/'
    xml=re.sub(r'(<loc>'+re.escape(loc)+r'</loc><lastmod>)[^<]+',r'\g<1>2026-12-12',xml)
sitemap_path.write_text(xml)
print('Created 151 July articles and linked 31 date pages')
