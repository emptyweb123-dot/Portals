#!/usr/bin/env python3
"""Publish August and December event notes as indexable articles and link day pages."""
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

months={'serpnia':('серпня','Серпень'),'hrudnia':('грудня','Грудень')}
categories=dict(zip('hntsr',CATS))
notes,events,trees,aliases,reuse={},{},{},{},{}
years={'s3.2':1492,'s4.5':1944,'s6.3':1991,'s24.4':2006,'s26.5':1789,'s27.2':1939}
titles={'h9.1':'Коли світ подолав натуральну віспу','h18.4':'Як викрили підробку пілтдаунської людини','h29.1':'Коли набула чинності Конституція Ірландії','h18.5':'Як у США офіційно засвідчили скасування рабства','h3.1':'Перша пересадка серця людині в Кейптауні','h25.4':'Як Ефраїм Макдавелл врятував Джейн Кроуфорд','h25.1':'Як телескоп Джеймса Вебба вирушив у космос','h30.3':'Де в Шотландії зафіксували мороз у 27,2 градуса','h31.3':'Чому на Таймс-сквер у новорічну ніч опускають кулю','h19.3':'Як Стенлі Кубрик переніс «Механічний апельсин» на екран','h16.5':'Як виверження Фудзі засипало попелом Едо','h19.4':'Як Дікенс написав «Різдвяну пісню» за шість тижнів','h13.3':'Чому метеорит із Йоркширу зацікавив науковців','h22.4':'Як Макс Вольф знайшов астероїд на фотографії','h24.1':'Як астронавти Apollo 8 сфотографували схід Землі','h24.2':'Як виникла традиція стежити за польотом Санти','h22.2':'Як упав режим Чаушеску в Румунії','h7.5':'З чого почався театр Ковент-Гарден','h9.4':'Чому на прапорі Європи дванадцять зірок','h20.3':'Як загинув іспанський прем’єр Карреро Бланко'}
for m,(name,label) in months.items():
    rows=iter((ROOT/f'scripts/{m}.tsv').read_text().splitlines())
    for d in range(1,32):
        day=f'{d}-{m}'
        tree=trees[day]=html.parse(str(ROOT/f'daily/{day}/index.html'))
        items=tree.xpath('//li[time]')
        assert len(items)>=5
        i=0
        for li in items:
            h=li.xpath('./div/h3')[0]
            old=h.xpath('./a/@href')
            if li.xpath('./div/p/a') and m=='hrudnia':
                if not old:
                    title=h.text_content(); h.clear()
                    etree.SubElement(h,'a',href=li.xpath('./div/p/a/@href')[0]).text=title
                continue
            if old and m=='hrudnia' and '-hrudnia-' not in old[0] and not any(x in old[0] for x in ['30-lystopada-1918','roza-parks-boikot','chomu-18-hrudnia-den-mihrantiv']):continue
            if d==1 and m=='hrudnia' and li.xpath('./time')[0].text=='1955':continue
            i+=1
            key=f'{m[0]}{d}.{i}'
            time=li.xpath('./time')[0]
            if key in years:
                time.text=str(years[key])
                time.set('datetime',time.text+time.get('datetime')[-6:])
            events[key]=(li,day,f'{d} {name}')
            row=next(rows)
            if row.startswith('@'):
                path,=ROOT.glob('publications/*/'+row[1:]+'*/index.html')
                reuse[key]='/'+str(path.parent.relative_to(ROOT))+'/'
                continue
            if row.startswith('='):
                aliases[key]=key[0]+row[1:]
                continue
            if m=='serpnia':
                title,copy=row[1:].split('|',1)
                fact,insight=copy.split('. ',1)
                fact+='.'
            else:
                title=titles.get(key,h.text_content())
                fact=li.xpath('./div/p')[0].text_content()
                insight=row[1:]
                if key in ('h9.1','h29.1','h18.4','h30.3','h19.4'):
                    fact,insight=insight.split('. ',1)
                    fact+='.'
            cat=categories[row[0]]
            path=f'/publications/{CATS[cat]}/{day}-{time.text}-{slug(title)}/'
            notes[key]=dict(url=path,title=title,cat=cat,fact=fact,insight=insight,date=f'{label} {time.text} року')
assert set(aliases.values())<=notes.keys()
assert len(set(n['url'] for n in notes.values()))==len(notes)

anchors={'s2.4':('s6.1','легіону Українських січових стрільців'),'s8.3':('s14.3','Ігри'),'s14.1':('s19.3','Бердичева'),'s17.4':('s20.2','Замостя'),'s18.1':('s19.1','Перший такий форум'),'s19.5':('s24.1','Акт проголошення незалежності України'),'s19.3':('s25.2','Фастова'),'s22.1':('s19.1','Всесвітнього форуму українців'),'s24.1':('h1.1','всеукраїнському референдумі'),'s25.2':('s30.3','дісталися столиці'),'s29.4':('s5.4','Сергієві Бубці'),'s31.2':('s17.2','апарати серії'),'h1.1':('s24.1','текст Акта'),'h1.3':('s13.3','Центральноафриканська Республіка'),'h6.3':('h3.1','пересадила серце'),'h8.5':('h7.3','нападу на Перл-Гарбор'),'h9.3':('h14.2','Танзанія'),'h16.1':('h1.1','референдуму 1 грудня'),'h22.2':('h25.2','Ніколае та Елена Чаушеску'),'h27.1':('h2.2','Бхутто'),'h30.2':('h13.1','іракського диктатора')}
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

    if key in anchors:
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

    h=li.xpath('./div/h3')[0]
    title=h.text_content()
    if key in reuse:url=reuse[key]
    else:
        n=notes[aliases.get(key,key)]
        url=n['url']
        if key=='h18.5':
            title=titles[key]
        elif key.startswith('s') or key in titles:
            title=n['title']
            if not li.xpath('./div/p'): etree.SubElement(h.getparent(),'p')
            li.xpath('./div/p')[0].text=n['fact']
    if key=='h18.5':
        li.xpath('./div/p')[0].text='18 грудня державний секретар засвідчив ратифікацію Тринадцятої поправки, яка відбулася 6 грудня.'
    h.clear()
    etree.SubElement(h,'a',href=url).text=title
for day,tree in trees.items():
    for href in tree.xpath('//li[time]/div/h3/a/@href'):
        path=ROOT/href.strip('/')/'index.html'
        data=path.read_text()
        if f'/daily/{day}/' not in data:
            data=data.replace('</main>',f'<p class="greeting-back"><a href="/daily/{day}/">Усі події {day.split("-")[0]} грудня</a></p></main>')
            path.write_text(data)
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
