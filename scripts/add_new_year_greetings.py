#!/usr/bin/env python3
"""Create recipient-specific New Year greetings in Ukrainian."""
from pathlib import Path
from html import escape
from lxml import html, etree
import json

ROOT=Path(__file__).resolve().parents[1]
SITE='https://murcho.com.ua'
ROWS=[
 ('rodyni','родині',[
  ('За святковим столом','З Новим роком, рідні! Нехай у нас буде більше вечорів, коли всі збираються за одним столом, розповідають новини й нікуди не поспішають. Бажаю кожному здоров’я, безпеки та часу на те, що любить.'),
  ('Коли живете окремо','Хоч цього року ми зустрічаємо свято не разом, я подумки з вами. З Новим роком! Дуже чекаю нашої наступної зустрічі й тих довгих розмов, для яких завжди бракує часу.'),
  ('Коротко','Рідні, з Новим роком! Нехай удома буде тепло, у серці — спокій, а попереду — більше радісних зустрічей.'),
  ('Від дітей','З Новим роком, наша родино! Дякуємо, що з вами завжди можна бути собою. Бажаємо всім нам частіше бачитися, сміятися й підтримувати одне одного.'),
  ('Для сімейного чату','З Новим роком усіх нас! Нехай у чаті частіше з’являються фото зі зустрічей і добрі новини. Обіймаю кожного, навіть якщо зараз нас розділяють кілометри.')]),
 ('druziam','друзям',[
  ('Найближчим друзям','З Новим роком, друзі! Дякую, що поруч із вами можна і сміятися до сліз, і мовчати, коли важко. Бажаю нам нових зустрічей, спільних планів та часу втілити хоча б один із них.'),
  ('У спільний чат','Друзі, бажаю нам року з більшою кількістю зустрічей, ніж повідомлень «треба якось побачитися». З Новим роком! Хай кожному з нас вистачає сил і приводів радіти.'),
  ('Коротко','З Новим роком! Нехай будуть гарні новини, вдалий час для мрій і люди, з якими хочеться ділитися ними.'),
  ('Другові далеко','Цього разу не можемо зустріти рік разом, але я вже чекаю нашої наступної розмови наживо. Бажаю тобі безпеки, спокою й нових можливостей. Зі святом!'),
  ('З легким гумором','З Новим роком! Бажаю, щоб у календарі вистачало вихідних, у телефоні — заряду для наших дзвінків, а в планах — місця для спонтанної зустрічі.')]),
 ('koleham','колегам',[
  ('Від команди','Колеги, з Новим роком! Дякую за роботу, у якій можна попросити допомоги й разом знайти рішення. Бажаю нам зрозумілих завдань, поваги до часу одне одного й повноцінного відпочинку.'),
  ('Для робочого чату','З Новим роком, команда! Нехай нові проєкти будуть цікавими, зустрічі — змістовними, а вечори після роботи належать нам самим. Дякую за цей рік разом.'),
  ('Коротко','Вітаю з Новим роком! Бажаю вам здоров’я, хороших новин, підтримки колег і часу на життя поза роботою.'),
  ('Керівниці чи керівникові','З Новим роком! Дякую за довіру й можливість працювати відкрито. Бажаю вам сил на важливі рішення, надійної команди та справжнього відпочинку у святкові дні.'),
  ('Особисто колезі','Мені було приємно працювати з тобою цього року. Дякую за поради й допомогу в складні моменти. З Новим роком! Нехай наступний принесе тобі заслужені можливості.')]),
 ('mami','мамі',[
  ('Від доньки','Мамо, з Новим роком! Бажаю тобі частіше обирати власні бажання й не відкладати відпочинок на потім. Дякую, що ти завжди знаходиш час вислухати мене.'),
  ('Від сина','З Новим роком, мамо! Хочу, щоб у тебе попереду було більше легких днів, цікавих справ і зустрічей, які приносять радість. Люблю тебе й дуже ціную.'),
  ('Коли ви далеко','Мамо, цього вечора дуже хочеться обійняти тебе. З Новим роком! Нехай він принесе нам нагоду побути разом довше, ніж на один поспішний день.'),
  ('Коротко','З Новим роком, мамо! Бажаю здоров’я, спокою, тепла вдома й часу на все, про що мрієш.'),
  ('Для листівки','Ти навчила мене помічати хороше навіть у звичайних днях. Дякую за це. З Новим роком, мамо! Нехай для тебе він буде щедрим на турботу й добрі новини.')]),
 ('kokhanii-liudyni','коханій людині',[
  ('Разом на свято','З Новим роком, кохана людино! Найкраще в цьому вечорі — зустрічати його з тобою. Бажаю нам часу на спільні мрії, прогулянки й ті прості розмови, після яких стає добре.'),
  ('Коли вас розділяє відстань','Сьогодні ми не поруч, та я уявляю, як святкуватимемо разом наступного разу. З Новим роком! Бережи себе. Я дуже чекаю нашої зустрічі.'),
  ('Коротко','З Новим роком, любове! Дякую, що ти є в моєму житті. Нехай попереду в нас буде більше щасливих днів удвох.'),
  ('Після багатьох років','Ми вже зустріли разом не один новий рік, але мені й досі цікаво, які спільні спогади принесе наступний. Люблю тебе. Зі святом!'),
  ('Для повідомлення','Бажаю тобі року, в якому вистачить місця для твоїх задумів і для нашого часу разом. З Новим роком! Я поруч і завжди готовий підтримати.')]),
 ('ditiam','дітям',[
  ('Маленькій дитині','З Новим роком! Бажаю тобі цікавих книжок, веселих ігор і часу на все, що любиш. Нехай поруч завжди будуть люди, з якими можна ділитися своїми відкриттями.'),
  ('Підлітку','Вітаю з Новим роком! Нехай у тебе буде сміливість пробувати нове, право помилятися й люди, які слухають без осуду. Я вірю в тебе.'),
  ('Доньці чи синові','З Новим роком, моя люба дитино! Бажаю тобі здоров’я, хороших друзів і радості від власних досягнень. Я завжди поруч, навіть коли ти вже багато вмієш самостійно.'),
  ('Коротко','З Новим роком! Нехай кожен місяць подарує тобі маленьку пригоду, нове вміння й теплу зустріч.'),
  ('Дорослим дітям','Дорогі наші, з Новим роком! Бажаємо вам не боятися змін і знаходити час на себе серед усіх справ. Ми радіємо вашим успіхам і завжди чекаємо вдома.')]),
]

hub_path=ROOT/'vitannia/pryvitannia-z-novym-rokom/index.html'
hub=html.parse(str(hub_path));variants=hub.xpath('//div[@class="greeting-variants"]')[0]
section=html.Element('section',{'class':'day-section'});h2=html.Element('h2');h2.text='Кому надіслати привітання';section.append(h2)
box=html.Element('div',{'class':'greeting-links'});section.append(box);variants.addnext(section)
index_path=ROOT/'vitannia/index.html';index=html.parse(str(index_path))
holiday=next(s for s in index.xpath('//main/section') if s.xpath('./h2') and s.xpath('./h2')[0].text_content()=='Свята та іменини')
index_box=holiday.xpath('./div[@class="greeting-links"]')[0]
date_path=ROOT/'daily/1-sichnia/index.html';date=html.parse(str(date_path));date_section=date.xpath('//section[@id="sviata"]')[0]
sitemap_path=ROOT/'sitemap.xml';sitemap=sitemap_path.read_text()

for slug,person,messages in ROWS:
    assert len(messages)==5
    path=ROOT/f'vitannia/z-novym-rokom-{slug}/index.html';assert not path.exists(),path
    title=f'Привітання з Новим роком {person} своїми словами'
    desc=f'П’ять привітань з Новим роком {person} українською: теплі побажання, короткі повідомлення та слова для святкової листівки.'
    url=f'{SITE}/vitannia/z-novym-rokom-{slug}/';e=lambda s:escape(s,quote=True)
    schema={'@context':'https://schema.org','@type':'WebPage','name':title,'description':desc,'url':url,'inLanguage':'uk-UA','isPartOf':{'@type':'WebSite','name':'МурЧо','url':SITE+'/'}}
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{e(desc)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><title>{e(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=14"><script src="/menu.js?v=6" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><div id="site-shell"></div><main class="page greetings-page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/vitannia/">Привітання</a><span aria-hidden="true">›</span><a href="/vitannia/pryvitannia-z-novym-rokom/">Новий рік</a><span aria-hidden="true">›</span><span aria-current="page">{e(title)}</span></nav><header><h1>{e(title)}</h1><p class="description">{e(desc)}</p></header><div class="greeting-variants">'''
    content=''.join(f'<section class="greeting-variant"><h2>{e(label)}</h2><blockquote>{e(message)}</blockquote></section>' for label,message in messages)
    tail='</div><p class="greeting-back"><a href="/vitannia/pryvitannia-z-novym-rokom/">Усі привітання з Новим роком</a></p></main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'
    path.parent.mkdir(parents=True);path.write_text(head+content+tail)
    for parent in (box,index_box):
        a=html.Element('a',href=f'/vitannia/z-novym-rokom-{slug}/');span=html.Element('span');span.text=f'З Новим роком {person}';a.append(span);parent.append(a)
    p=html.Element('p');a=html.Element('a',href=f'/vitannia/z-novym-rokom-{slug}/');a.text=f'Привітання з Новим роком {person}';p.append(a);date_section.append(p)
    assert f'<loc>{url}</loc>' not in sitemap
    sitemap=sitemap.replace('</urlset>',f'<url><loc>{url}</loc><lastmod>2026-12-10</lastmod></url>\n</urlset>')

for path,tree in [(hub_path,hub),(index_path,index),(date_path,date)]:path.write_text(etree.tostring(tree,encoding='unicode',method='html'))
sitemap_path.write_text(sitemap)
print('Added six recipient-specific New Year pages')
