#!/usr/bin/env python3
"""Add curated Ukrainian holiday greetings to the existing static site."""
from pathlib import Path
from html import escape
from lxml import html, etree
import json

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://murcho.com.ua'

# Five distinct messages per holiday; no fixed date for movable holidays.
ROWS = [
 ('z-dnem-sviatoho-valentyna','Привітання з Днем святого Валентина своїми словами','14 лютого','14-liutoho',[
  ('Коханій людині','З тобою навіть звичайний день стає теплішим. Дякую за наші розмови, сміх і тишу, в якій нам добре разом. З Днем закоханих!'),
  ('Для листівки','Люблю тебе за те, ким ти є, і за те, ким я можу бути поруч із тобою. Нехай у нас попереду буде ще багато маленьких спільних радощів.'),
  ('Коротке повідомлення','З Днем святого Валентина! Сьогодні хочу ще раз сказати: ти для мене дуже важлива людина. Обіймаю й чекаю нашої зустрічі.'),
  ('Після багатьох років разом','Ми пройшли через різні дні, і я досі радію, коли бачу тебе вдома. Дякую, що ми вміємо бути командою. Люблю тебе.'),
  ('Тому, хто далеко','Хотілося б сьогодні просто взяти тебе за руку. Поки ми не поруч, надсилаю ці слова: я сумую, ціную нас і дуже чекаю зустрічі.')]),
 ('pryvitannia-z-8-bereznia','Привітання з 8 березня своїми словами','8 березня','8-bereznia',[
  ('Мамі','Мамо, дякую за твою підтримку, прямі слова й уміння бути поруч, коли це найбільше потрібно. Бажаю тобі часу на власні мрії, відпочинок і те, що приносить радість.'),
  ('Подрузі','З 8 березня! Бажаю тобі людей, які слухають і поважають твій вибір. Нехай вистачає сміливості йти своїм шляхом та можливостей для всього, що задумала.'),
  ('Колезі','Вітаю з 8 березня! Дякую за твою роботу, ідеї та готовність допомогти. Бажаю справедливого визнання, цікавих завдань і часу для життя поза ними.'),
  ('Коханій','Ти надихаєш мене своєю щирістю і наполегливістю. У цей день бажаю тобі свободи бути собою та підтримки в кожному важливому рішенні. Я поруч.'),
  ('Коротко','З 8 березня! Бажаю поваги до твоїх рішень, рівних можливостей, теплих зустрічей і днів, у яких є місце для себе.')]),
 ('z-dnem-materi','Привітання з Днем матері своїми словами',None,None,[
  ('Від дорослої дитини','Мамо, з роками я все краще розумію, скільки уваги ти вкладала в наше життя. Дякую за розмови без осуду й за те, що можу повернутися до тебе з будь-якою новиною.'),
  ('Тепле повідомлення','З Днем матері! Бажаю тобі спокійного ранку, часу на улюблені справи й людей поруч, які дбають про тебе так само уважно, як ти дбаєш про них.'),
  ('Коли ви далеко','Сьогодні особливо хочу обійняти тебе. Дякую за наш зв’язок, який не губиться навіть на відстані. З Днем матері, мамо. Скоро почуємося!'),
  ('Від маленької дитини','Мамо, мені подобається, коли ми сміємося разом і ти розповідаєш мені історії. Я дуже тебе люблю. Вітаю з Днем матері!'),
  ('Для листівки','Нехай у тебе буде більше часу на себе, менше турбот і багато приводів усміхатися. Дякую за любов, яку не потрібно заслужити. З Днем матері!')]),
 ('pryvitannia-z-velykodnem','Привітання з Великоднем своїми словами',None,None,[
  ('Для родини','Христос воскрес! Нехай Великдень збере нас за одним столом, подарує теплу розмову й нагадає, як цінно берегти одне одного. Бажаю дому миру та затишку.'),
  ('Коротко','З Великоднем! Бажаю світлих думок, добрих новин і часу побути з тими, кого любиш. Нехай це свято принесе надію.'),
  ('Друзям','Вітаю з Великоднем! Нехай сьогодні знайдеться нагода відкласти справи, зустрітися, посміятися й розділити смачний святковий сніданок.'),
  ('Тим, хто далеко','Цього Великодня ми не за одним столом, але я згадую наші спільні свята. Бажаю тобі безпеки, тепла й зустрічі, на яку ми так чекаємо.'),
  ('Для колег','Щиро вітаю з Великоднем! Бажаю спокійних святкових днів, відпочинку від робочих турбот і добрих новин для ваших родин.')]),
 ('z-dnem-nezalezhnosti-ukrainy','Привітання з Днем Незалежності України своїми словами','24 серпня','24-serpnia',[
  ('Близьким','З Днем Незалежності України! Нехай у кожного з нас буде можливість жити й працювати вдома у безпеці. Бережімо людей поруч і те, що нас об’єднує.'),
  ('Друзям','Сьогодні хочеться побажати нам не лише сили, а й щасливих буднів у вільній країні. З Днем Незалежності! Дякую, що ми поруч одне з одним.'),
  ('Коротко','З Днем Незалежності України! Бажаю миру, свободи, безпечного дому й віри в завтрашній день.'),
  ('Для родини','Україна для мене починається з наших голосів за столом, знайомих вулиць і мови, якою ми говоримо вдома. Зі святом, рідні. Нехай ми частіше будемо разом.'),
  ('Колегам','Вітаю з Днем Незалежності України. Бажаю нам працювати й планувати майбутнє у вільній та безпечній країні. Дякую кожному, хто робить це можливим.')]),
 ('pryvitannia-z-rizdvom','Привітання з Різдвом Христовим своїми словами','25 грудня','25-hrudnia',[
  ('Для родини','З Різдвом! Нехай цього вечора за столом знайдеться час не поспішати, слухати одне одного й згадати все добре, що ми прожили разом.'),
  ('Тим, хто далеко','Різдво нагадує мені про наші зустрічі й домашнє тепло. Хоч зараз ми далеко, я думаю про тебе і бажаю безпеки, добрих новин та швидкої зустрічі.'),
  ('Коротко','З Різдвом Христовим! Бажаю миру вашій родині, світла вдома й спокою в серці.'),
  ('Друзям','Вітаю з Різдвом! Нехай свята принесуть не лише подарунки, а й нагоду побачити близьких, відпочити та почути довгоочікувані добрі новини.'),
  ('Для листівки','Нехай різдвяне світло зігріє ваш дім, а поруч будуть люди, з якими добре ділити і радість, і турботи. Щасливого Різдва!')]),
 ('pryvitannia-z-novym-rokom','Привітання з Новим роком своїми словами','1 січня','1-sichnia',[
  ('Рідним','З Новим роком, рідні! Бажаю нам частіше збиратися разом, знаходити час на розмови й берегти ті звичайні моменти, з яких складається щастя.'),
  ('Подрузі чи другові','Нехай новий рік принесе тобі сміливість почати те, що давно відкладаєш, і людей, з якими легко святкувати навіть невеликі перемоги.'),
  ('Коротко','З Новим роком! Бажаю здоров’я, безпеки, добрих новин і сил для всього важливого.'),
  ('Колегам','Вітаю з Новим роком! Бажаю нам зрозумілих завдань, взаємної підтримки й часу на відпочинок. Нехай поза роботою буде багато хороших подій.'),
  ('Коханій людині','Хочу, щоб у новому році в нас було більше часу одне для одного: на прогулянки, спонтанні плани й тихі вечори. Дякую, що ми зустрічаємо його разом.')]),
]

def esc(s): return escape(s, quote=True)

index_path=ROOT/'vitannia/index.html'
index=html.parse(str(index_path))
sections=index.xpath('//main/section')
holiday_section=next(s for s in sections if s.xpath('./h2') and s.xpath('./h2')[0].text_content()=='Свята та іменини')
list_box=holiday_section.xpath('./div[@class="greeting-links"]')[0]

for slug,title,date,day,messages in ROWS:
    path=ROOT/f'vitannia/{slug}/index.html'
    assert not path.exists(),path
    assert len(messages)==5
    url=f'{SITE}/vitannia/{slug}/'
    desc=f'{title}: п’ять теплих і різних варіантів для близьких, друзів та колег. Оберіть слова, які пасують саме вам.'
    schema={'@context':'https://schema.org','@type':'WebPage','name':title,'description':desc,'url':url,'inLanguage':'uk-UA','isPartOf':{'@type':'WebSite','name':'МурЧо','url':SITE+'/'}}
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><title>{esc(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=14"><script src="/menu.js?v=6" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><div id="site-shell"></div><main class="page greetings-page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/vitannia/">Привітання</a><span aria-hidden="true">›</span><span aria-current="page">{esc(title)}</span></nav><header><h1>{esc(title)}</h1><p class="description">{esc(desc)}</p></header><div class="greeting-variants">'''
    variants=''.join(f'<section class="greeting-variant"><h2>{esc(label)}</h2><blockquote>{esc(message)}</blockquote></section>' for label,message in messages)
    related=[r for r in ROWS if r[0]!=slug][:3]
    recs=''.join(f'<a href="/vitannia/{r[0]}/"><span>{esc(r[1])}</span></a>' for r in related)
    tail=f'</div><section class="day-section"><h2>Схожі привітання</h2><div class="greeting-links">{recs}</div></section><p class="greeting-back"><a href="/vitannia/">Усі привітання</a></p></main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'
    path.parent.mkdir(parents=True)
    path.write_text(head+variants+tail)
    link=html.Element('a',href=f'/vitannia/{slug}/')
    span=html.Element('span');span.text=title;link.append(span);list_box.append(link)
    if day:
        date_path=ROOT/f'daily/{day}/index.html'
        tree=html.parse(str(date_path))
        holiday=tree.xpath('//section[@id="sviata"]')[0]
        p=html.Element('p');p.text='До свята: '
        a=html.Element('a',href=f'/vitannia/{slug}/');a.text=title;p.append(a)
        holiday.append(p)
        date_path.write_text(etree.tostring(tree,encoding='unicode',method='html'))

index_path.write_text(etree.tostring(index,encoding='unicode',method='html'))
sitemap=ROOT/'sitemap.xml';xml=sitemap.read_text()
for slug,*_ in ROWS:
    url=f'{SITE}/vitannia/{slug}/'
    assert f'<loc>{url}</loc>' not in xml
    xml=xml.replace('</urlset>',f'<url><loc>{url}</loc><lastmod>2026-12-10</lastmod></url>\n</urlset>')
sitemap.write_text(xml)
print(f'Added {len(ROWS)} holiday greeting pages')
