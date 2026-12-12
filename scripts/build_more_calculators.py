#!/usr/bin/env python3
"""Build the extra standalone calculators and link them from the shared index."""
from pathlib import Path
from html import escape
import json
import re

ROOT=Path(__file__).resolve().parents[1]
SITE='https://murcho.com.ua'
def E(value):return escape(str(value),quote=True)

def field(name,label,unit,value='',min_value=0,max_value=1000000000,integer=False,date=False):
    typ='date' if date else 'text'
    mode='' if date else f' inputmode="{"numeric" if integer else "decimal"}"'
    limit='' if date else f' data-min="{min_value}" data-max="{max_value}"'+(' data-integer="true"' if integer else '')
    return f'<label for="{name}">{E(label)} <span>{E(unit)}</span><input id="{name}" name="{name}" type="{typ}"{mode}{limit} value="{E(value)}" autocomplete="off"></label>'

def block(kind,heading,fields,outputs,tip=''):
    fields_html=''.join(fields)
    results=''.join(f'<div><span>{E(label)}</span><strong data-result="{key}">—</strong><small>{E(unit)}</small></div>' for key,label,unit in outputs)
    tip_html=f'<p class="calculator-hint">{E(tip)}</p>' if tip else ''
    return f'<section class="calculator-panel"><h2>{E(heading)}</h2><form data-calc="{kind}" novalidate><div class="calculator-fields">{fields_html}</div><div class="calculator-output" aria-live="polite"><p class="calculator-error" hidden>Перевірте введені значення. Усі поля мають містити допустимі числа або дати; ділити на нуль не можна.</p><div class="calculator-results">{results}</div>{tip_html}</div></form></section>'

CALCS=[
 dict(slug='vidsotky',title='Калькулятор відсотків онлайн',icon='%',summary='Знайдіть відсоток від числа, частку у відсотках і зміну між двома значеннями.',description='Калькулятор відсотків українською: обчисліть відсоток від суми, дізнайтеся, скільки відсотків становить число, або порівняйте два значення.',body=''.join([
  block('percent-of','Скільки становить відсоток від числа?',[field('percent-base','Число','',1000),field('percent-rate','Відсоток','%',15,min_value=0,max_value=1000000)],[('result','Результат','')],'Наприклад, 15% від 1000 — це 150.'),
  block('percent-ratio','Скільки відсотків становить одне число від іншого?',[field('part','Частина','',25),field('whole','Ціле','',200,min_value=0.000001)],[('result','Частка','%')],'Наприклад, 25 від 200 — це 12,5%.'),
  block('percent-change','На скільки відсотків змінилося значення?',[field('before','Було','',100,min_value=0.000001),field('after','Стало','',120)],[('result','Зміна','%')],'Додатний результат означає зростання, від’ємний — зменшення.'),
 ]),explanation='<h2>Як рахувати відсотки</h2><p>Щоб знайти відсоток від числа, помножте число на відсоток і поділіть на 100. Наприклад, 15% від 1000 = 1000 × 15 ÷ 100 = 150.</p><p>Щоб дізнатися частку у відсотках, поділіть частину на ціле та помножте на 100. Зміну між двома значеннями рахуйте від початкового значення: (нове − старе) ÷ старе × 100. Якщо початкове значення дорівнює нулю, таку відсоткову зміну визначити не можна.</p>',related=['znyzhka','pdv']),
 dict(slug='pdv',title='Калькулятор ПДВ: додати або виділити податок',icon='₴',summary='Обчисліть суму без ПДВ, суму податку й підсумок за введеною ставкою.',description='Калькулятор ПДВ онлайн: додайте податок до ціни або виділіть його із суми з ПДВ. Ставку податку введіть самостійно.',body=''.join([
  block('vat-add','Додати ПДВ до суми',[field('vat-net','Сума без ПДВ','грн',1000),field('vat-rate','Ставка ПДВ','%',20,min_value=0,max_value=100)],[('net','Без ПДВ','грн'),('tax','Сума ПДВ','грн'),('gross','З ПДВ','грн')]),
  block('vat-extract','Виділити ПДВ із підсумкової суми',[field('vat-gross','Сума з ПДВ','грн',1200),field('vat-rate-in','Ставка ПДВ','%',20,min_value=0,max_value=100)],[('net','Без ПДВ','грн'),('tax','Сума ПДВ','грн'),('gross','З ПДВ','грн')]),
 ]),explanation='<h2>Як працює розрахунок ПДВ</h2><p>Якщо ціна без ПДВ становить 1000 грн, а введена ставка — 20%, податок дорівнює 200 грн, а ціна з ПДВ — 1200 грн. Коли відома лише сума з ПДВ, її треба поділити на 1 + ставка ÷ 100. Тому 20% від 1200 грн — не та сума податку, що міститься всередині 1200 грн.</p><p>Калькулятор виконує арифметичний розрахунок за ставкою, яку ви вказали. Для документів і звітності перевіряйте чинну ставку та правила оподаткування для конкретної операції.</p>',related=['vidsotky','znyzhka']),
 dict(slug='znyzhka',title='Калькулятор знижки: ціна після знижки',icon='−%',summary='Порахуйте економію та нову ціну товару після знижки у відсотках.',description='Калькулятор знижки онлайн: введіть початкову ціну і відсоток знижки, щоб побачити суму економії та ціну до сплати.',body=block('discount','Розрахунок знижки',[field('price','Початкова ціна','грн',1000),field('discount-rate','Знижка','%',15,min_value=0,max_value=100)],[('saving','Економія','грн'),('final','Ціна після знижки','грн')],'Наприклад, товар за 1000 грн зі знижкою 15% коштуватиме 850 грн.'),explanation='<h2>Як порахувати знижку</h2><p>Суму знижки знаходимо так: початкова ціна × відсоток знижки ÷ 100. Потім віднімаємо її від початкової ціни. Для товару за 1000 грн знижка 15% становить 150 грн, а нова ціна — 850 грн.</p><p>Якщо в магазині вказана акційна ціна, звіряйте її з результатом. Калькулятор показує математичну знижку від введеної вами початкової ціни; доставка та інші платежі до неї не входять.</p>',related=['vidsotky','pdv']),
 dict(slug='daty',title='Калькулятор дат: різниця між датами й додавання днів',icon='31',summary='Дізнайтеся, скільки днів між датами, або додайте дні до вибраної дати.',description='Калькулятор дат онлайн: обчисліть кількість днів між двома датами та знайдіть дату після додавання або віднімання днів.',body=''.join([
  block('date-diff','Скільки днів між датами?',[field('date-start','Початкова дата','',date=True),field('date-end','Кінцева дата','',date=True)],[('result','Різниця','днів')],'Початковий день не додається: від понеділка до вівторка — один день.'),
  block('date-add','Додати або відняти дні',[field('add-start','Початкова дата','',date=True),field('add-days','Кількість днів','',30,min_value=-36500,max_value=36500,integer=True)],[('result','Нова дата','')],'Щоб відняти дні, введіть число зі знаком мінус.'),
 ]),explanation='<h2>Що враховує калькулятор дат</h2><p>Різниця між двома датами — це кількість повних календарних днів від однієї дати до іншої. Сам початковий день не входить до результату. Високосні роки враховуються автоматично.</p><p>Додавання днів зручне для планування подорожі, навчання чи особистих подій. Якщо дату потрібно рахувати за юридичними правилами, перевірте, чи включається початковий день і як переносяться строки з вихідних та свят: такі правила можуть відрізнятися.</p>',related=['vidsotky','palyvo']),
 dict(slug='palyvo',title='Калькулятор витрат пального на поїздку',icon='⛽',summary='Розрахуйте літри пального та вартість поїздки за відстанню і витратою авто.',description='Калькулятор пального: введіть відстань, середню витрату на 100 км і ціну літра, щоб оцінити кількість пального та вартість поїздки.',body=block('fuel','Витрати пального на маршрут',[field('distance','Відстань','км',250),field('consumption-rate','Середня витрата','л/100 км',7,min_value=0.01),field('fuel-price','Ціна пального','грн/л',55)],[('liters','Потрібно пального','л'),('cost','Орієнтовна вартість','грн')],'Наприклад, 250 км при витраті 7 л/100 км — це 17,5 л пального.'),explanation='<h2>Як порахувати пальне для поїздки</h2><p>Відстань множимо на середню витрату пального і ділимо на 100. Для 250 км і 7 л/100 км потрібно приблизно 17,5 л. Щоб оцінити вартість, множимо кількість літрів на введену ціну одного літра.</p><p>Реальна витрата залежить від швидкості, заторів, погоди, завантаження автомобіля та стану дороги. Для поїздки туди й назад введіть загальну відстань маршруту.</p>',related=['daty','vidsotky']),
 dict(slug='imt',title='Калькулятор ІМТ: індекс маси тіла',icon='ІМТ',summary='Обчисліть індекс маси тіла за зростом і вагою для дорослої людини.',description='Калькулятор ІМТ онлайн: введіть вагу в кілограмах і зріст у сантиметрах. Дізнайтеся індекс маси тіла та обмеження цього показника.',body=block('bmi','Обчислення індексу маси тіла',[field('weight','Вага','кг',70,min_value=0.1,max_value=1000),field('height','Зріст','см',175,min_value=30,max_value=300)],[('result','Ваш ІМТ','кг/м²')],'ІМТ — орієнтовний показник, а не медичний діагноз.'),explanation='<h2>Як обчислюється ІМТ</h2><p>Індекс маси тіла — це вага в кілограмах, поділена на квадрат зросту в метрах. Для людини вагою 70 кг і зростом 175 см результат становить приблизно 22,9 кг/м².</p><p>ІМТ використовують як загальний орієнтир для дорослих. Він не показує склад тіла й може бути неточним для дітей, вагітних, спортсменів та людей з особливими медичними обставинами. Якщо результат вас непокоїть, обговоріть його з медичним фахівцем.</p>',related=['vidsotky','daty']),
]

def render(row, overwrite=False):
    url=f'{SITE}/kalkuliatory/{row["slug"]}/';title=row['title'];desc=row['description']
    schema={'@context':'https://schema.org','@type':'WebApplication','name':title,'description':desc,'url':url,'applicationCategory':'UtilitiesApplication','operatingSystem':'Any','inLanguage':'uk-UA'}
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{E(desc)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><title>{E(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=13"><link rel="stylesheet" href="/kalkuliatory/calculator.css?v=2"><script src="/menu.js?v=5" defer></script><script src="/kalkuliatory/more-calculators.js?v=2" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><div id="site-shell"></div>'''
    links=''.join(f'<a href="/kalkuliatory/{rel}/">{E(next(c["title"] for c in CALCS if c["slug"]==rel))}</a>' for rel in row['related'])
    body=f'''<main class="page calculator-page"><nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/kalkuliatory/">Калькулятори</a><span aria-hidden="true">›</span><span aria-current="page">{E(title)}</span></nav><h1>{E(title)}</h1><p class="description">{E(desc)}</p>{row['body']}<section class="calculator-explanation">{row['explanation']}</section><nav class="calculator-related" aria-label="Інші калькулятори"><h2>Інші калькулятори</h2>{links}</nav><p class="calculator-back"><a href="/kalkuliatory/">Усі калькулятори</a></p></main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'''
    p=ROOT/'kalkuliatory'/row['slug']/'index.html';assert overwrite or not p.exists(),p
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(head+body)

def main():
    for row in CALCS:render(row)
    index=ROOT/'kalkuliatory/index.html';source=index.read_text()
    cards=''.join(f'<a class="calculator-link" href="/kalkuliatory/{r["slug"]}/"><span class="calculator-link-icon" aria-hidden="true">{E(r["icon"])}</span><span><strong>{E(r["title"])}</strong><small>{E(r["summary"])}</small></span><span class="calculator-link-arrow" aria-hidden="true">›</span></a>' for r in CALCS)
    source=source.replace('</section></main>',cards+'</section></main>')
    source=source.replace('Корисні онлайн-калькулятори українською. Розрахуйте споживання електроенергії та вартість роботи побутового приладу за власним тарифом.','Безкоштовні онлайн-калькулятори українською: відсотки, ПДВ, знижки, дати, пальне, ІМТ і витрати електроенергії.')
    source=source.replace('Розрахуйте споживання електроенергії та витрати за власним тарифом.','Зручні калькулятори відсотків, дат, пального та інших повсякденних розрахунків.')
    source=source.replace('Прості розрахунки для повсякденних справ.','Відсотки, ПДВ, знижки, дати, витрати на пальне й електроенергію та індекс маси тіла — усе в одному місці.')
    source=source.replace('calculator.css?v=1','calculator.css?v=2')
    index.write_text(source)
    sitemap=ROOT/'sitemap.xml';xml=sitemap.read_text()
    for row in CALCS:
        loc=f'{SITE}/kalkuliatory/{row["slug"]}/';assert '<loc>'+loc+'</loc>' not in xml
        xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>2026-12-10</lastmod></url>\n</urlset>')
    sitemap.write_text(xml)
    print('Created',len(CALCS),'calculators')

if __name__=='__main__':main()
