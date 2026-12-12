#!/usr/bin/env python3
"""Publish autumn event notes as indexable articles and link day pages."""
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
months={'veresnia':('вересня','Вересень',30),'zhovtnia':('жовтня','Жовтень',31),'lystopada':('листопада','Листопад',30)}
categories=dict(zip('hntsr',CATS))
notes,events,trees,aliases={},{},{},{}
years={'v18.3':1851,'v24.5':1992,'z9.4':1967,'z11.4':1869,'z15.2':1582,'z16.1':1945,'z17.4':1931,'z26.2':1904,'z26.3':1977,'z31.4':1517,'l1.4':1922,'l1.5':1520,'l15.4':1971,'l23.1':1963}
for m,(name,label,count) in months.items():
    rows=(ROOT/f'scripts/{m}.tsv').read_text().splitlines()
    assert len(rows)==5*count
    for d in range(1,count+1):
        day=f'{d}-{m}'
        tree=trees[day]=html.parse(str(ROOT/f'daily/{day}/index.html'))
        items=tree.xpath('//section[@id="ukraina" or @id="podii"]//li')
        assert len(items)==5
        for i,li in enumerate(items,1):
            key=f'{m[0]}{d}.{i}'
            time=li.xpath('./time')[0]
            if key in years:
                time.text=str(years[key])
                time.set('datetime',time.text+time.get('datetime')[-6:])
            events[key]=(li,day,f'{d} {name}')
            row=rows[(d-1)*5+i-1]
            if row.startswith('='):
                ref=row[1:].split('.')
                aliases[key]=(ref[0][0] if len(ref)==3 else m[0])+'.'.join(ref[-2:])
                continue
            title,copy=row[1:].split('|',1)
            if '|' in copy:fact,insight=copy.split('|',1)
            else:
                fact,insight=copy.split('. ',1)
                fact+='.'
            cat=categories[row[0]]
            path=f'/publications/{CATS[cat]}/{day}-{time.text}-{slug(title)}/'
            notes[key]=dict(url=path,title=title,cat=cat,fact=fact,insight=insight,date=f'{label} {time.text} року')
assert set(aliases.values())<=notes.keys()
assert len(set(n['url'] for n in notes.values()))==len(notes)
anchors={
'l5.1':('v2.2','закону про Національну поліцію'),'l18.2':('v6.2','український правопис'),'v26.1':('z18.1','членом Ради Європи'),'v30.4':('z13.3','Леоніда Кучму'),'z3.2':('v29.4','Європейською організацією ядерних досліджень'),
'z3.5':('z2.2','Павла Скоропадського'),'z13.2':('v27.5','газета «Свобода»'),'z13.3':('v30.4','відставки Вітольда Фокіна'),'z13.4':('z19.1','примусово вивезли'),
'z17.1':('z23.2','відставку Віталія Масола'),'z19.2':('l1.1','Львові'),'z21.1':('z21.2','Володимира Романюка'),'z22.2':('z17.2','усунення від керівництва УАПЦ'),'z23.2':('z2.1','студентського голодування'),'z26.4':('z21.4','Женевську конвенцію'),'z27.2':('z5.3','Лесь Курбас'),'z31.1':('l14.2','14 листопада'),'z31.5':('z16.5','Іван Павло II'),
'l2.2':('z25.3','рейд'),'l7.5':('z17.1','завершення голодування'),'l8.2':('z10.3','відкриття станції'),'l9.2':('l21.1','бої за Львів'),'l9.5':('l9.1','засновники групи'),'l14.2':('z31.1','Петро Симоненко'),'l15.1':('l22.4','повторне голосування'),'l17.3':('z25.3','Другого зимового походу'),'l20.1':('l22.4','Помаранчевої революції'),'l21.1':('l9.2','Державний секретаріат'),'l22.2':('z8.5','Місцевий уряд'),'l23.2':('l29.1','створення коаліції'),'l23.4':('l20.2','Третього Універсалу'),'l25.1':('l22.4','Помаранчевої революції'),'l26.1':('z3.5','Вільного козацтва'),'l28.2':('l2.4','Георгія Гонгадзе'),'l29.1':('l23.2','депутатів')}
for key,n in notes.items():
    _,day,date=events[key]
    title,cat,fact,insight=[n[k] for k in ('title','cat','fact','insight')]
    url=SITE+n['url']
    desc=fact if len(fact)<=165 else fact.split('. ')[0]+'.'
    published='2026-12-12T00:00:00+02:00'
    schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'datePublished':published,'dateModified':published,'author':{'@type':'Organization','name':'МурЧо'},'publisher':{'@type':'Organization','name':'МурЧо'},'mainEntityOfPage':url,'articleSection':cat,'inLanguage':'uk-UA'}
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{e(desc)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="article:published_time" content="{published}"><title>{e(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=14"><script src="/menu.js?v=6" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False,separators=(',',':'))}</script></head><body><div id="site-shell"></div>'''
    body=f'''<main class="page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/publications/{CATS[cat]}/">{cat}</a><span aria-hidden="true">›</span><span aria-current="page">{e(title)}</span></nav><article><header><small>{n["date"]}</small><h1>{e(title)}</h1><p class="description">{e(fact)}</p></header><div class="article-body">'''
    detail=e(insight)
    if key in anchors or key=='v11.2':
        if key=='v11.2':
            href='/'+str(next(ROOT.glob('publications/*/17-lypnia-1997-*')).relative_to(ROOT))+'/'
            phrase='липневої ратифікації'
        else:
            target,phrase=anchors[key]
            href=notes[target]['url']
        link=f'<a href="{href}">{phrase}</a>'
        assert phrase in insight or phrase in fact,key
        if phrase in insight:detail=detail.replace(phrase,link,1)
        else:body=body.replace(e(fact),e(fact).replace(phrase,link,1))
    body+=f'<p>{detail}</p></div></article><nav class="tags" aria-label="Теми публікації"><a href="/tags/{TAGS[cat]}/">{cat}</a></nav>'
    pool=[k for k,v in notes.items() if k!=key and v['cat']==cat]
    words=set(re.findall(r'\w{5,}',(title+' '+fact).lower()))
    def score(k):
        v=notes[k]
        return (anchors.get(k,('',))[0]==key,len(words.intersection(re.findall(r'\w{5,}',(v["title"]+' '+v["fact"]).lower()))),k[0]==key[0],-abs(int(k[1:-2])-int(key[1:-2])))
    picks=[notes[k] for k in sorted(pool,key=score,reverse=True)[:3]]
    links=''.join(f'<a href="{v["url"]}"><span>{e(v["title"])}</span></a>' for v in picks)
    body+=f'<section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{links}</div></section><p class="greeting-back"><a href="/daily/{day}/">Усі події {date}</a></p></main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'
    for k,target in aliases.items():
        if target==key:
            _,other,when=events[k]
            body=body.replace('</main>', f'<p class="greeting-back"><a href="/daily/{other}/">Усі події {when}</a></p></main>')
    path=ROOT/n['url'].strip('/')/'index.html'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(head+body)
for key,(li,day,date) in events.items():
    n=notes[aliases.get(key,key)]
    div=li.xpath('./div')[0]
    div.clear()
    etree.SubElement(etree.SubElement(div,'h3'),'a',href=n['url']).text=n['title']
    etree.SubElement(div,'p').text=n['fact']
xml=(ROOT/'sitemap.xml').read_text()
for day,tree in trees.items():
    (ROOT/f'daily/{day}/index.html').write_text(etree.tostring(tree,encoding='unicode',method='html'))
    xml=re.sub(r'(<loc>'+re.escape(SITE+'/daily/'+day+'/')+r'</loc><lastmod>)[^<]+',r'\g<1>2026-12-12',xml)
for n in notes.values():
    loc=SITE+n['url']
    if f'<loc>{loc}</loc>' not in xml:
        xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>2026-12-12</lastmod></url>\n</urlset>')
(ROOT/'sitemap.xml').write_text(xml)
print(len(notes),len(events),len(trees))
