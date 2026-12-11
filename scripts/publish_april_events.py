#!/usr/bin/env python3
"""Publish reviewed April event notes as indexable articles and link day pages."""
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
for line in (ROOT/'scripts/april_events.tsv').read_text().splitlines():
    d,i,cat,title,insight=line.split('|')
    key=(int(d),int(i));assert key not in notes and cat in CATS and len(title)<115,key
    notes[key]={'cat':cat,'title':title,'insight':insight}
assert len(notes)==150

# These original calendar descriptions were truncated, misleading or overconfident.
FACT={
 (1,1):'У Києві відбулася велика українська маніфестація — Свято Свободи. Дату подають за новим стилем.',
 (2,1):'Аргентинські війська висадилися на Фолклендських островах; Велика Британія відповіла військовою операцією.',
 (3,3):'Французький експериментальний поїзд TGV досяг швидкості 574,8 км/год і встановив рекорд для рейкового транспорту.',
 (4,3):'Під час підводних пошуків біля Антикітери на межі 1900–1901 років виявили рештки античного механічного приладу.',
 (5,3):'На індонезійському острові Сумбава почалося виверження вулкана Тамбора; найпотужніший вибух стався 10 квітня.',
 (5,4):'Кораблі Якоба Роггевена досягли острова Рапа-Нуї, де вже жили місцеві мешканці.',
 (6,5):'За традиційною розповіддю, Петрарка вперше побачив Лауру в Авіньйоні; їй присвячено багато його віршів.',
 (7,2):'Набув чинності статут Всесвітньої організації охорони здоров’я; тому 7 квітня відзначають Всесвітній день здоров’я.',
 (8,1):'Навесні 2014 року навколо Луганського аеропорту наростало протистояння; масштабні бої відбулися пізніше.',
 (8,3):'У Лондоні відбувся перший Всесвітній конгрес ромів, на якому обговорили спільні символи.',
 (8,4):'На екрани Києва вийшов фільм Олександра Довженка «Земля».',
 (9,3):'Армія генерала Роберта Лі капітулювала перед військами Улісса Гранта біля Аппоматтокса; війна завершувалася поступово.',
 (9,4):'Скотт де Мартінвілль зафіксував звукові коливання фонавтографом; запис вдалося відтворити лише значно пізніше.',
 (10,4):'Вулкан Тамбора перейшов до катастрофічної фази виверження, що вплинула на клімат наступного року.',
 (11,1):'У прямому ефірі українського телепроєкту «Великі українці» обговорювали історичні постаті та їхню роль.',
 (11,2):'Гаррі Трумен звільнив Дугласа Макартура з командування під час Корейської війни.',
 (12,4):'Учасники Четвертого хрестового походу захопили Константинополь.',
 (13,1):'Виконувач обов’язків президента Олександр Турчинов оголосив рішення про проведення антитерористичної операції на сході України.',
 (14,2):'Під час польоту «Аполлона-13» стався вибух кисневого бака; екіпаж повідомив центр управління про проблему.',
 (15,4):'У Лейпцигу прозвучали «Страсті за Матвієм» Йоганна Себастьяна Баха.',
 (16,3):'У Афінах підписали договір про вступ десяти країн до Європейського Союзу; членами ЄС вони стали 1 травня 2004 року.',
 (18,3):'Дослідники повідомили про створення транзистора на основі графену.',
 (19,2):'Британія та США уклали договір Клейтона — Булвера про можливий міжокеанський канал у Центральній Америці.',
 (19,3):'Лондонський договір закріпив міжнародне визнання Бельгії та визначив становище Люксембургу.',
 (19,5):'Карл VI проголосив Прагматичну санкцію про спадкування володінь Габсбургів.',
 (20,2):'Після початку студентських протестів влада Китаю вимагала звільнити площу Тяньаньмень у Пекіні.',
 (21,1):'У другому турі президентських виборів переміг Володимир Зеленський.',
 (21,2):'Під час військових навчань ракета влучила в житловий будинок у Броварах; загинули люди.',
 (21,4):'У 1910 році повернення комети Галлея привернуло увагу астрономів і публіки; найближче зближення із Землею було у травні.',
 (22,3):'Французький винахідник Жозеф Мерлен демонстрував ранні роликові ковзани; відомий переказ описує зіткнення з дзеркалом.',
 (23,5):'Церковна традиція пов’язує пам’ять святого Георгія з мучеництвом за часів імператора Діоклетіана.',
 (24,3):'Навесні 1918 року війська держав Антанти з’явилися в Мурманську; точні дати окремих висадок різняться.',
 (25,4):'Британський винахідник Семюел Браун запатентував ранню конструкцію двигуна внутрішнього згоряння.',
 (25,5):'Після поразки клану Тайра в морській битві при Данноура загинув малолітній імператор Антоку.',
 (27,5):'Фернан Магеллан загинув у битві на острові Мактан; експедицію довели до завершення його супутники.',
 (29,1):'Збірна України провела перший матч проти Угорщини; Іван Гецко забив перший гол української команди.',
 (29,2):'Павло Скоропадський став гетьманом України після політичного перевороту в Києві.',
 (29,5):'Жанна д’Арк прибула до обложеного Орлеана; місто звільнили у травні.',
}

trees={};events={}
for d in range(1,31):
    tree=html.parse(str(ROOT/f'daily/{d}-kvitnia/index.html'));trees[d]=tree
    items=tree.xpath('//section[@id="ukraina" or @id="podii"]//li');assert len(items)==5,(d,len(items))
    for i,li in enumerate(items,1):
        year=li.xpath('./time')[0].text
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
    n['url']=f'/publications/{CATS[n["cat"]]}/{d}-kvitnia-{year}-{slug(n["title"])}/'
assert len({n['url'] for n in notes.values()})==150

for key,n in notes.items():
    d,i=key;event=events[key];year=event['year'];title=n['title'];cat=n['cat'];url=SITE+n['url']
    fact=event['fact'];insight=n['insight']
    desc=f'{d} квітня {year} року — {title}. {insight}'
    if len(desc)>160:desc=desc[:157].rsplit(' ',1)[0].rstrip(' ,;:—.')+'.'
    published='2026-12-11T00:00:00+02:00'
    schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'datePublished':published,'dateModified':published,'author':{'@type':'Organization','name':'МурЧо'},'publisher':{'@type':'Organization','name':'МурЧо'},'mainEntityOfPage':url,'articleSection':cat,'inLanguage':'uk-UA'}
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{e(desc)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="article:published_time" content="{published}"><title>{e(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=14"><script src="/menu.js?v=6" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False,separators=(',',':'))}</script></head><body><div id="site-shell"></div>'''
    body=f'''<main class="page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/publications/{CATS[cat]}/">{cat}</a><span aria-hidden="true">›</span><span aria-current="page">{e(title)}</span></nav><article><header><h1>{e(title)}</h1><p class="description">{e(desc)}</p></header><div class="article-body"><h2>Що сталося {d} квітня</h2><p><strong>{d} квітня {year} року.</strong> {e(fact)}</p><h2>Чому про це згадують</h2><p>{e(insight)}</p>'''
    if key==(10,4):body+='<p>Перші прояви виверження описано також у матеріалі про <a href="/daily/5-kvitnia/">5 квітня</a>.</p>'
    if key==(18,2):body+='<p>Інші матеріали з історії України зібрано в розділі <a href="/publications/history/">«Історія»</a>.</p>'
    body+=f'<p>Інші події та пам’ятні дати — на сторінці <a href="/daily/{d}-kvitnia/">{d} квітня</a>.</p>'
    body+=f'<h2>Джерело для перевірки дати</h2><ul><li><a href="https://uk.wikipedia.org/wiki/{d}_квітня">Хронологія подій {d} квітня</a></li></ul></div></article>'
    body+=f'<nav class="tags" aria-label="Теми публікації"><a href="/tags/{TAGS[cat]}/">{cat}</a></nav>'
    pool=[(k,v) for k,v in notes.items() if k!=key and v['cat']==cat]
    pool.sort(key=lambda item:(abs(item[0][0]-d),item[0]))
    picks=[v for _,v in pool[:3]]
    if len(picks)<3:picks+= [v for k,v in notes.items() if k!=key and v not in picks][:3-len(picks)]
    assert len(picks)==3
    links=''.join(f'<a href="{v["url"]}"><span>{e(v["title"])}</span></a>' for v in picks)
    body+=f'<section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{links}</div></section><p class="greeting-back"><a href="/daily/{d}-kvitnia/">Усі події {d} квітня</a></p></main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'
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
    (ROOT/f'daily/{d}-kvitnia/index.html').write_text(etree.tostring(tree,encoding='unicode',method='html'))

sitemap_path=ROOT/'sitemap.xml';xml=sitemap_path.read_text()
for n in notes.values():
    loc=SITE+n['url'];assert f'<loc>{loc}</loc>' not in xml
    xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>2026-12-11</lastmod></url>\n</urlset>')
for d in range(1,31):
    loc=f'{SITE}/daily/{d}-kvitnia/'
    xml=re.sub(r'(<loc>'+re.escape(loc)+r'</loc><lastmod>)[^<]+',r'\g<1>2026-12-11',xml)
sitemap_path.write_text(xml)
print('Created 150 April articles and linked 30 date pages')
