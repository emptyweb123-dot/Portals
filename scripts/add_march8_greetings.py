#!/usr/bin/env python3
"""Create recipient-specific 8 March greeting pages and connect the hub."""
from pathlib import Path
from html import escape
from lxml import html, etree
import json

ROOT=Path(__file__).resolve().parents[1]
SITE='https://murcho.com.ua'
ROWS=[
 ('mami','мамі',[
  ('Від доньки','Мамо, з 8 березня! Дякую, що ти вмієш вислухати мене без поспіху й завжди знаходиш слова, після яких стає легше. Бажаю тобі часу для себе, улюблених справ і людей, які так само уважні до тебе.'),
  ('Від сина','Вітаю з 8 березня, мамо! Твої поради не раз допомагали мені знайти власний шлях. Бажаю тобі здоров’я, спокійних днів і можливості здійснити плани, які ти відкладала заради інших.'),
  ('Коротко','Мамо, з 8 березня! Люблю тебе й дуже ціную. Нехай сьогодні й щодня знаходиться привід усміхнутися та відпочити.'),
  ('Коли ви далеко','Мамо, сьогодні мені особливо бракує наших розмов за чаєм. З 8 березня! Бажаю тобі тепла, гарних новин і скорої зустрічі. Обіймаю здалеку.'),
  ('Для листівки','Дякую за твою турботу й силу, мамо. Бажаю, щоб у твоєму житті завжди було місце не лише для справ, а й для власних мрій. З 8 березня!')]),
 ('babusi','бабусі',[
  ('Від онуки','Бабусю, з 8 березня! Люблю твої історії та те, як ти радієш нашим зустрічам. Бажаю тобі затишних ранків, доброго самопочуття й нових приводів збиратися всією родиною.'),
  ('Від онука','Вітаю тебе, бабусю! Дякую за терпіння, домашні смаколики й за те, що ти завжди цікавишся моїми справами. Нехай поруч будуть люди, готові подбати про тебе.'),
  ('Коротко','З 8 березня, дорога бабусю! Бажаю здоров’я, тепла вдома й багато радісних зустрічей із нами.'),
  ('Коли не виходить приїхати','Бабусю, шкода, що сьогодні не можу обійняти тебе особисто. З 8 березня! Зателефоную, щоб почути твій голос і розповісти всі новини.'),
  ('Для листівки','Ти вмієш зробити родинну зустріч особливою. Бажаю тобі стільки ж уваги й ніжності, скільки ти даруєш нам. Зі святом, бабусю!')]),
 ('tittsi','тітці',[
  ('Тепло й особисто','Тітко, з 8 березня! Мені завжди приємно згадувати наші розмови й твій сміх. Бажаю тобі цікавих планів, сил на їх здійснення та часу для того, що любиш.'),
  ('Від племінниці','Дякую, що поруч із тобою можна бути собою й говорити про все. Вітаю з 8 березня! Нехай у тебе буде більше легких днів і приємних несподіванок.'),
  ('Від племінника','З 8 березня, тітко! Бажаю тобі міцного здоров’я, добрих друзів поряд і приводів частіше збиратися всією родиною. Дуже ціную тебе.'),
  ('Коротке повідомлення','Вітаю з 8 березня! Бажаю натхнення, поваги до твоїх рішень і чудового дня серед близьких людей.'),
  ('Для листівки','Нехай кожен новий задум знаходить підтримку, а щоденні клопоти залишають час на відпочинок і радість. З 8 березня, люба тітко!')]),
 ('divchyni','дівчині',[
  ('Коханій','З 8 березня, кохана! Мені подобається, як захоплено ти говориш про свої мрії. Бажаю тобі сміливості йти до них, а я завжди готовий вислухати й підтримати.'),
  ('Ніжно','Твої жарти й наші довгі розмови роблять мої дні щасливішими. Вітаю з 8 березня! Нехай у нас попереду буде ще багато спільних пригод.'),
  ('Коротко','З 8 березня! Ти для мене дуже важлива. Бажаю тобі свободи бути собою й радості від усього, що обираєш.'),
  ('На відстані','Сьогодні хотілося б просто бути поруч і запросити тебе на прогулянку. З 8 березня, кохана! Сумую й чекаю, коли знову побачимося.'),
  ('Без зайвих слів','Дякую за твою щирість, сміливість і за те, що ти є в моєму житті. Вітаю з 8 березня. Я поруч, коли тобі потрібна підтримка.')]),
 ('druzhyni','дружині',[
  ('Від чоловіка','Кохана, з 8 березня! Дякую за наш дім, розмови до пізнього вечора й за те, що ми разом ухвалюємо важливі рішення. Бажаю тобі часу на власні бажання, а не лише на спільні справи.'),
  ('Після багатьох років разом','Стільки всього ми вже прожили, а мені досі цікаво дізнаватися тебе краще. З 8 березня! Нехай попереду буде більше спокійних днів і поїздок, які давно плануємо.'),
  ('Коротко','З 8 березня, моя люба! Люблю тебе й ціную все, що ми створюємо разом. Сьогодні хочеться просто побути поруч.'),
  ('Підтримка','Бачу, скільки сил ти вкладаєш у свою справу. Вітаю з 8 березня й бажаю, щоб твої досягнення помічали, а вдома завжди було місце для відпочинку.'),
  ('Для листівки','З тобою я навчився цінувати прості спільні моменти. Дякую за довіру, любов і гумор навіть у непрості дні. З 8 березня, кохана дружино!')]),
 ('kolezi','колезі',[
  ('Від команди','Вітаємо з 8 березня! Дякуємо за твої ідеї, уважність до деталей і готовність підтримати колег. Бажаємо справедливого визнання твоєї праці та часу на відпочинок.'),
  ('Особисто','З 8 березня! Мені легко працювати з тобою: можна і порадитися, і разом знайти рішення. Бажаю тобі цікавих проєктів і поваги до твоїх меж.'),
  ('Коротко','Вітаю з 8 березня! Бажаю рівних можливостей, хороших колег і достатньо вільного часу після роботи.'),
  ('Для повідомлення в чаті','З 8 березня! Нехай цей день принесе приємні зустрічі, а робочий рік — нові можливості та визнання твоїх досягнень.'),
  ('З повагою','Вітаю вас з 8 березня. Бажаю реалізувати професійні задуми, мати підтримку команди й берегти час для всього важливого поза роботою.')]),
]

hub_path=ROOT/'vitannia/pryvitannia-z-8-bereznia/index.html'
hub=html.parse(str(hub_path))
variants=hub.xpath('//div[@class="greeting-variants"]')[0]
section=html.Element('section',{'class':'day-section'})
h2=html.Element('h2');h2.text='Кому надіслати привітання';section.append(h2)
box=html.Element('div',{'class':'greeting-links'});section.append(box)
variants.addnext(section)
index_path=ROOT/'vitannia/index.html';index=html.parse(str(index_path))
holiday=next(s for s in index.xpath('//main/section') if s.xpath('./h2') and s.xpath('./h2')[0].text_content()=='Свята та іменини')
index_box=holiday.xpath('./div[@class="greeting-links"]')[0]
date_path=ROOT/'daily/8-bereznia/index.html';date=html.parse(str(date_path))
date_section=date.xpath('//section[@id="sviata"]')[0]
sitemap_path=ROOT/'sitemap.xml';sitemap=sitemap_path.read_text()

for slug,person,messages in ROWS:
    assert len(messages)==5
    path=ROOT/f'vitannia/z-8-bereznia-{slug}/index.html'
    assert not path.exists(),path
    title=f'Привітання з 8 березня {person} своїми словами'
    desc=f'П’ять щирих привітань з 8 березня {person}: короткі слова, теплі побажання та варіант для листівки українською.'
    url=f'{SITE}/vitannia/z-8-bereznia-{slug}/'
    schema={'@context':'https://schema.org','@type':'WebPage','name':title,'description':desc,'url':url,'inLanguage':'uk-UA','isPartOf':{'@type':'WebSite','name':'МурЧо','url':SITE+'/'}}
    e=lambda s:escape(s,quote=True)
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{e(desc)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><title>{e(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=14"><script src="/menu.js?v=6" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><div id="site-shell"></div><main class="page greetings-page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/vitannia/">Привітання</a><span aria-hidden="true">›</span><a href="/vitannia/pryvitannia-z-8-bereznia/">8 березня</a><span aria-hidden="true">›</span><span aria-current="page">{e(title)}</span></nav><header><h1>{e(title)}</h1><p class="description">{e(desc)}</p></header><div class="greeting-variants">'''
    content=''.join(f'<section class="greeting-variant"><h2>{e(label)}</h2><blockquote>{e(message)}</blockquote></section>' for label,message in messages)
    tail='</div><p class="greeting-back"><a href="/vitannia/pryvitannia-z-8-bereznia/">Усі привітання до 8 березня</a></p></main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'
    path.parent.mkdir(parents=True)
    path.write_text(head+content+tail)
    for parent in (box,index_box):
        a=html.Element('a',href=f'/vitannia/z-8-bereznia-{slug}/')
        span=html.Element('span');span.text=f'З 8 березня {person}';a.append(span);parent.append(a)
    p=html.Element('p');a=html.Element('a',href=f'/vitannia/z-8-bereznia-{slug}/');a.text=f'Привітання з 8 березня {person}';p.append(a);date_section.append(p)
    assert f'<loc>{url}</loc>' not in sitemap
    sitemap=sitemap.replace('</urlset>',f'<url><loc>{url}</loc><lastmod>2026-12-10</lastmod></url>\n</urlset>')

for path,tree in [(hub_path,hub),(index_path,index),(date_path,date)]:
    path.write_text(etree.tostring(tree,encoding='unicode',method='html'))
sitemap_path.write_text(sitemap)
print('Added six recipient-specific 8 March pages')
