#!/usr/bin/env python3
"""Build entertainment landing pages and two game-specific nickname generators."""
from pathlib import Path
from html import escape
import json

ROOT=Path(__file__).resolve().parents[1]
SITE='https://murcho.com.ua'
def E(s):return escape(str(s),quote=True)

def page(path,title,description,content,kind='WebPage',scripts='',robots='index,follow'):
    url=SITE+'/'+path.strip('/')+'/'
    schema={'@context':'https://schema.org','@type':kind,'name':title,'description':description,'url':url,'inLanguage':'uk-UA'}
    if kind=='WebApplication':schema.update({'applicationCategory':'EntertainmentApplication','operatingSystem':'Any'})
    head=f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111217"><meta name="description" content="{E(description)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="МурЧо"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{url}"><title>{E(title)} — МурЧо</title><link rel="stylesheet" href="/style.css?v=14"><link rel="stylesheet" href="/rozvahy/nickname.css?v=1"><script src="/menu.js?v=6" defer></script>{scripts}<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><div id="site-shell"></div><main class="page entertainment-page">{content}</main><footer class="site-footer"><p>© МурЧо</p></footer></body></html>'''
    p=ROOT/path.strip('/')/'index.html';assert not p.exists(),p
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(head)

def breadcrumbs(current,hub=False):
    base='<nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><a href="/rozvahy/">Розваги</a>'
    if hub:base+='<span aria-hidden="true">›</span><a href="/rozvahy/henerator-nikiv/">Генератор нікнеймів</a>'
    return base+f'<span aria-hidden="true">›</span><span aria-current="page">{E(current)}</span></nav>'

def choice(game,title,subtitle,icon):
    return f'<a class="nickname-choice {game}" href="/rozvahy/henerator-nikiv/{game}/"><span class="nickname-choice-icon" aria-hidden="true">{icon}</span><strong>{E(title)}</strong><small>{E(subtitle)}</small></a>'

def main():
    content='<nav class="breadcrumbs" aria-label="Хлібні крихти"><a href="/">Головна</a><span aria-hidden="true">›</span><span aria-current="page">Розваги</span></nav><h1>Розваги</h1><p class="entertainment-intro">Легкі інструменти для гри й творчості. Почніть із генератора нікнеймів.</p>'
    content+='<div class="nickname-choices"><a class="nickname-choice minecraft" href="/rozvahy/henerator-nikiv/"><span class="nickname-choice-icon" aria-hidden="true">✦</span><strong>Генератор нікнеймів</strong><small>Ідеї для Minecraft і Roblox: створіть добірку та виберіть ім’я, яке подобається.</small></a></div>'
    page('rozvahy','Розваги онлайн українською','Розваги на МурЧо: генератор нікнеймів для Minecraft і Roblox. Обирайте стиль і створюйте нові варіанти імен для гри.',content,robots='noindex,follow')

    content=breadcrumbs('Генератор нікнеймів')+'<h1>Генератор нікнеймів</h1><p class="entertainment-intro">Шукаєте ім’я для гри? Виберіть Minecraft або Roblox, стиль нікнейма та створіть добірку варіантів латиницею.</p>'
    content+='<div class="nickname-choices">'+choice('minecraft','Ніки для Minecraft','Короткі імена латиницею для ігрового профілю.','▣')+choice('roblox','Ніки для Roblox','Ідеї імен без пробілів і складних символів.','◆')+'</div>'
    content+='<p class="nickname-landing-note">Генератор пропонує ідеї, але не перевіряє, чи нікнейм уже зайнятий. Остаточну можливість використати ім’я покаже сама гра.</p>'
    page('rozvahy/henerator-nikiv','Генератор нікнеймів для ігор онлайн','Безкоштовний генератор нікнеймів українською: створіть варіанти імен для Minecraft або Roblox і скопіюйте обране.',content)

    games=[
      ('minecraft','Генератор нікнеймів для Minecraft','Створіть короткі ніки для Minecraft латиницею. Оберіть стиль, згенеруйте 12 варіантів і скопіюйте вподобане ім’я.','Для Minecraft ми пропонуємо імена з латинських літер і цифр завдовжки до 16 символів. Це зручний формат для імені користувача в Java Edition. Якщо граєте в іншій версії, перевірте її власні правила для імен.','Спробуйте короткий нік, який легко прочитати й назвати в голосовому чаті. Можна змінити стиль або згенерувати нову добірку, поки не знайдете вдалий варіант. Генератор не перевіряє зайнятість імен.'),
      ('roblox','Генератор нікнеймів для Roblox','Створіть ідеї нікнеймів для Roblox латиницею: оберіть стиль, отримайте 12 варіантів і скопіюйте той, що сподобався.','Для Roblox генератор використовує латинські літери й цифри, без пробілів та спеціальних символів. Варіанти мають до 20 символів. Правила платформи можуть змінюватися, а окремі слова — не пройти її фільтр.','Нікнейм зручно вибирати за звучанням: він має бути зрозумілим друзям і приємним вам. Якщо ім’я вже зайняте, згенеруйте нову добірку або змініть тему. Генератор не має доступу до перевірки в Roblox.'),
    ]
    for game,title,description,rules,advice in games:
        content=breadcrumbs(game.capitalize(),hub=True)+f'<h1>{E(title)}</h1><p class="entertainment-intro">{E(description)}</p>'
        content+=f'''<section class="nickname-panel" data-nickname-game="{game}" aria-label="Створення нікнеймів"><div class="nickname-controls"><label for="nickname-theme">Стиль нікнейма<select id="nickname-theme"><option value="adventure">Пригоди</option><option value="space">Космос</option><option value="nature">Природа</option></select></label><button type="button" id="nickname-generate">Згенерувати ще</button></div><h2>Варіанти нікнеймів</h2><ul class="nickname-results" id="nickname-results"></ul><p class="nickname-status" id="nickname-status" role="status" aria-live="polite"></p></section>'''
        content+=f'<section class="nickname-advice"><h2>Як вибрати нік для {E(game.capitalize())}</h2><p>{E(rules)}</p><p>{E(advice)}</p></section>'
        other='roblox' if game=='minecraft' else 'minecraft'
        content+=f'<nav class="nickname-other" aria-label="Інші генератори"><a href="/rozvahy/henerator-nikiv/{other}/">Ніки для {E(other.capitalize())}</a><a href="/rozvahy/henerator-nikiv/">Усі генератори нікнеймів</a></nav>'
        page(f'rozvahy/henerator-nikiv/{game}',title,description,content,'WebApplication','<script src="/rozvahy/nickname.js?v=1" defer></script>')

    sitemap=ROOT/'sitemap.xml';xml=sitemap.read_text()
    for path in ['rozvahy/henerator-nikiv','rozvahy/henerator-nikiv/minecraft','rozvahy/henerator-nikiv/roblox']:
        url=f'{SITE}/{path}/';assert '<loc>'+url+'</loc>' not in xml
        xml=xml.replace('</urlset>',f'<url><loc>{url}</loc><lastmod>2026-12-10</lastmod></url>\n</urlset>')
    sitemap.write_text(xml)
    print('Created 4 entertainment pages')

if __name__=='__main__':main()
