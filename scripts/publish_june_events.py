#!/usr/bin/env python3
"""Publish reviewed June event notes as indexable articles and link day pages."""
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
for line in (ROOT/'scripts/june_events.tsv').read_text().splitlines():
    d,i,cat,title,insight=line.split('|')
    key=(int(d),int(i));assert key not in notes and cat in CATS and len(title)<115,key
    notes[key]={'cat':cat,'title':title,'insight':insight}
assert len(notes)==150

more={}
for line in (ROOT/'scripts/june_context.tsv').read_text().splitlines():
    d,i,paragraph=line.split('|')
    key=(int(d),int(i));assert key not in more,key
    more[key]=paragraph
assert set(more)==set(notes)

# These original calendar descriptions were truncated, misleading or overconfident.
FACT={
 (1,1):'Почалася битва під Батогом між козацько-татарським військом і силами Речі Посполитої.',
 (1,5):'У шотландському казначейському записі згадано ячмінь для ченця Джона Кора, який виготовляв напій.',
 (4,1):'У Львові відбулися перші загальні збори Товариства імені Тараса Шевченка.',
 (4,4):'Завершилася евакуація союзних військ із Дюнкерка під час Другої світової війни.',
 (5,2):'У Києві тривали ранні авіаційні польоти; серед їхніх учасників був молодий Ігор Сікорський.',
 (13,1):'Біля села Прислоп на Прикарпатті без суду розстріляли діячів ЗУНР, зокрема Михайла Мартинця.',
 (13,2):'У США компанія Motorola представила комерційний мобільний телефон DynaTAC 8000X.',
 (13,4):'У Франції відбулися ранні автомобільні перегони, на яких перевіряли можливості машин.',
 (16,1):'У Харкові відкрився з’їзд письменників радянської України, пов’язаний зі створенням офіційної спілки.',
 (16,2):'У США провели ранню пряму інтернет-трансляцію пологів.',
 (18,4):'В Іспанській монархії ухвалили конституцію 1837 року.',
 (19,5):'Нікейський собор сформулював основи символу віри; його пізніша форма змінювалася.',
 (23,1):'Європейська рада надала Україні статус кандидата на вступ до ЄС.',
 (24,4):'У Лондоні кілька масонських лож домовилися про створення спільної великої ложі.',
 (27,3):'Ігор Сікорський отримав патент на конструкцію вертольота, а не на «перший вертоліт» взагалі.',
 (29,1):'У ПАР закони поступово закріплювали расову сегрегацію; політика апартеїду не почалася в один день.',
 (29,5):'Війська Кастилії під проводом Фердинанда III захопили Кордову.',
 (30,4):'Науковий журнал отримав статтю Альберта Ейнштейна «До електродинаміки рухомих тіл».',
 (30,5):'Під час повстання в Теночтітлані загинув Монтесума II; обставини його смерті залишаються суперечливими.',
}
YEAR={(4,4):'1940',(30,4):'1905'}
DUPLICATE={(19,2):(17,3)}


trees={};events={}
for d in range(1,31):
    tree=html.parse(str(ROOT/f'daily/{d}-chervnia/index.html'));trees[d]=tree
    items=tree.xpath('//section[@id="ukraina" or @id="podii"]//li');assert len(items)==5,(d,len(items))
    for i,li in enumerate(items,1):
        year=YEAR.get((d,i),li.xpath('./time')[0].text)
        if (d,i) in YEAR:
            li.xpath('./time')[0].text=year
            li.xpath('./time')[0].set('datetime',f'{year}-06-{d:02}')
        h=li.xpath('.//h3')[0];assert not h.xpath('./a'),(d,i)
        p=li.xpath('.//p')
        fact=FACT.get((d,i)) or (p[0].text_content() if p else h.text_content())
        fact=' '.join(fact.split()).strip()
        if fact and fact[0].islower():fact=fact[0].upper()+fact[1:]
        fact=fact.rstrip('. ') + '.'
        events[d,i]={'year':year,'li':li,'fact':fact}
assert set(notes)==set(events)

for key,n in notes.items():
    d,i=key;year=events[key]['year']
    n['url']=f'/publications/{CATS[n["cat"]]}/{d}-chervnia-{year}-{slug(n["title"])}/'
for key,target in DUPLICATE.items():notes[key]['url']=notes[target]['url']
assert len({n['url'] for n in notes.values()})==149

for key,n in notes.items():
    if key in DUPLICATE:continue
    d,i=key;event=events[key];year=event['year'];title=n['title'];cat=n['cat'];url=SITE+n['url']
    fact=event['fact'];insight=n['insight']
    desc=f'{d} червня {year} року — {title}. {insight}'
    if len(desc)>160:desc=desc[:157].rsplit(' ',1)[0].rstrip(' ,;:—.')+'.'
    published='2026-12-11T00:00:00+02:00'
    schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'datePublished':published,'dateModified':published,'author':{'@type':'Organization','name':'МурЧо'},'publisher':{'@type':'Organization','name':'МурЧо'},'mainEntityOfPage':url,'articleSection':cat,'inLanguage':'uk-UA'}
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{e(desc)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="article:published_time" content="{published}"><title>{e(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=14"><script src="/menu.js?v=6" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False,separators=(',',':'))}</script></head><body><div id="site-shell"></div>'''
    body=f'''<main class="page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/publications/{CATS[cat]}/">{cat}</a><span aria-hidden="true">›</span><span aria-current="page">{e(title)}</span></nav><article><header><h1>{e(title)}</h1><p class="description">{e(desc)}</p></header><div class="article-body"><h2>Що сталося {d} червня</h2><p><strong>{d} червня {year} року.</strong> {e(fact)}</p><h2>Чому про це згадують</h2><p>{e(insight)}</p>'''
    body+=f'<p>{e(more[key])}</p>'
    if key==(17,3):body+='<p>Цю саму подію згадано також на сторінці <a href="/daily/19-chervnia/">19 червня</a>.</p>'
    body+=f'<p>Інші події та пам’ятні дати — на сторінці <a href="/daily/{d}-chervnia/">{d} червня</a>.</p>'
    body+=f'<h2>Джерело для перевірки дати</h2><ul><li><a href="https://uk.wikipedia.org/wiki/{d}_червня">Хронологія подій {d} червня</a></li></ul></div></article>'
    body+=f'<nav class="tags" aria-label="Теми публікації"><a href="/tags/{TAGS[cat]}/">{cat}</a></nav>'
    pool=[(k,v) for k,v in notes.items() if k!=key and k not in DUPLICATE and v['cat']==cat]
    pool.sort(key=lambda item:(abs(item[0][0]-d),item[0]))
    picks=[v for _,v in pool[:3]]
    if len(picks)<3:picks+= [v for k,v in notes.items() if k!=key and k not in DUPLICATE and v not in picks][:3-len(picks)]
    assert len(picks)==3
    links=''.join(f'<a href="{v["url"]}"><span>{e(v["title"])}</span></a>' for v in picks)
    body+=f'<section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{links}</div></section><p class="greeting-back"><a href="/daily/{d}-chervnia/">Усі події {d} червня</a></p></main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'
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
    (ROOT/f'daily/{d}-chervnia/index.html').write_text(etree.tostring(tree,encoding='unicode',method='html'))

sitemap_path=ROOT/'sitemap.xml';xml=sitemap_path.read_text()
for key,n in notes.items():
    if key in DUPLICATE:continue
    loc=SITE+n['url'];assert f'<loc>{loc}</loc>' not in xml
    xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>2026-12-11</lastmod></url>\n</urlset>')
for d in range(1,31):
    loc=f'{SITE}/daily/{d}-chervnia/'
    xml=re.sub(r'(<loc>'+re.escape(loc)+r'</loc><lastmod>)[^<]+',r'\g<1>2026-12-11',xml)
sitemap_path.write_text(xml)
print('Created 149 June articles and linked 30 date pages')
