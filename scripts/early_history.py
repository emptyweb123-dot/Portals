from html import escape
import re
from textwrap import wrap

def illustration(data):
    rows=data.split('|')
    svg=[]
    y=24
    for row in rows:
        label,detail=row.split(':')
        svg.append(f'<circle cx="18" cy="{y-5}" r="5" fill="#ffda73"/>')
        for value,color in [(label,'#93ccff'),(detail,'#f0f4ff')]:
            for line in wrap(value,31):
                svg.append(f'<text x="34" y="{y}" fill="{color}">{escape(line)}</text>')
                y+=21
        y+=12
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 {y-12}" font-family="sans-serif" font-size="16"><rect width="360" height="100%" rx="14" fill="#1b2130"/><path d="M18 19V{y-71}" stroke="#516585" stroke-width="2"/>{"".join(svg)}</svg>'

def build_history(base,sub,names,desc,texts,page,link,modern_urls=None):
    modern=modern_urls is not None
    items={}
    urls=[sub+'ostrozka-bibliia/']
    files=['modern.txt','postwar.txt'] if modern else ['early.txt']
    chapters=[(base/'scripts/osvita'/name).read_text() for name in files]
    entries=''.join(chapters)
    for entry in entries.split('@')[1:]:
        header,*lines=entry.strip().splitlines()
        slug,title,summary,refs,*date=header.split('|')
        url=sub+slug+'/'
        urls.append(url)
        names[url]=title
        desc[url]=summary
        items[url]=(lines,list(map(int,refs.split())),date)
    if modern: modern_urls.update(items)
    texts.update(items)
    sitemap=base/'sitemap.xml'
    xml=sitemap.read_text()
    for i,(url,(lines,refs,date)) in enumerate(items.items(),1):
        assert len(set(refs))==3 and i not in refs
        body=''
        for line in lines:
            text=escape(line[1:])
            if line.startswith('#'):
                body+=f'<h2>{text}</h2>'
            elif line.startswith('!'):
                svg=illustration(line[1:])
                alt=text.replace('|','. ').replace(':',' — ')
                body+=f'<img src="{url}skhema.svg" alt="{alt}" style="display:block;width:100%;max-width:460px;margin:24px auto">'
            elif line.startswith('?'):
                q,a=text.split('|')
                body+=f'<h2>Перевір себе</h2><p>{q}</p><details><summary style="cursor:pointer;color:var(--blue)">Показати відповідь</summary><p>{a}</p></details>'
            else:
                rich=re.sub(r'\[([^]]+)\]\((\d+)\)',lambda m:f'<a href="{urls[int(m[2])]}">{m[1]}</a>',escape(line))
                body+=f'<p>{rich}</p>'
        if modern:
            months="січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня".split()
            calendar=[]
            for day in date[0].split():
                path=base/f'daily/{day}/index.html'
                s=path.read_text()
                n,m=day.split('-')
                month="sichnia liutoho bereznia kvitnia travnia chervnia lypnia serpnia veresnia zhovtnia lystopada hrudnia".split().index(m)
                calendar.append(f'<a href="/daily/{day}/">{n} {months[month]}</a>')
                marker='<section class="day-sources"'
                if f'href="{url}"' not in s:
                    if 'id="osvita"' in s:
                        end=s.index('</div>',s.index('id="osvita"'))
                        s=s[:end]+link(url)+s[end:]
                    else:
                        assert marker in s
                        block=f'<section class="day-section" id="osvita"><h2>Історія України</h2><div class="greeting-links">{link(url)}</div></section>'
                        s=s.replace(marker,block+marker)
                    path.write_text(s.replace('style.css?v=11"', 'style.css?v=11-links"'))
            body+='<h2>Дати в календарі</h2><p>'+' · '.join(calendar)+'</p>'
            extra={40:('1-hrudnia-1991-ukrayintsi','Результати референдуму 1 грудня 1991 року'),6:('29-sichnia-1918-shcho','Бій під Крутами'),11:('22-sichnia-1919-shcho','Акт Злуки'),20:('28-lystopada-2006-shcho','Закон про Голодомор')}
            if i in extra:
                prefix,title=extra[i]
                target,=(base/'publications/history').glob(prefix+'*/index.html')
                body+=f'<p><a href="/{target.parent.relative_to(base)}/">{title}</a></p>'
        elif date:
            day,when=date
            path=base/f'daily/{day}/index.html'
            s=path.read_text()
            marker='<section class="day-sources"'
            if url not in s:
                assert marker in s and 'id="osvita"' not in s
                block=f'<section class="day-section" id="osvita"><h2>Історія України</h2><div class="greeting-links">{link(url)}</div></section>'
                path.write_text(s.replace(marker,block+marker))
            body+=f'<p><a href="/daily/{day}/">Події {when}</a></p>'
        book='Наталя Яковенко, «Нарис історії України з найдавніших часів до кінця XVIII століття».'
        if i in (1,6,8):book='Ярослав Ісаєвич, «Українське книговидання. Витоки, розвиток, проблеми».'
        if i in (5,9,10):book='«Історія української культури», том 2. Українська культура XIII — першої половини XVII століть.'
        if i>=11:book='«Історія українського козацтва. Нариси у двох томах», том 1.'
        if modern:
            book='Орест Субтельний, «Україна. Історія».'
            if 3<=i<=13:book='«Нариси історії Української революції 1917–1921 років» у двох книгах. Інститут історії України НАН України.'
            if i==20:book='Енн Епплбом, «Червоний голод. Війна Сталіна проти України». <a href="https://zakon.rada.gov.ua/laws/show/376-16#Text">Закон України про Голодомор</a>.'
            if 22<=i<=27:book='«Україна в Другій світовій війні. Погляд з XXI ст. Історичні нариси» у двох книгах.'
            if i==25:book+=' <a href="https://zakon.rada.gov.ua/laws/show/792-19#Text">Постанова Верховної Ради про визнання геноциду кримськотатарського народу</a>.'
            if i>=28:
                book='Сергій Плохій, «Брама Європи. Історія України від скіфських воєн до незалежності».'
                documents={
                    28:('https://www.un.org/en/about-us/un-charter/full-text','Статут ООН'),
                    36:('https://www.osce.org/helsinki-final-act','Гельсінський заключний акт'),
                    39:('https://zakon.rada.gov.ua/laws/show/55-12#Text','Декларація про державний суверенітет України'),
                    40:('https://zakon.rada.gov.ua/laws/show/1427-12#Text','Акт проголошення незалежності України'),
                    41:('https://zakon.rada.gov.ua/laws/show/254к/96-вр#Text','Конституція України'),
                    42:('https://zakon.rada.gov.ua/laws/show/762/96#Text','Указ про грошову реформу'),
                    43:('https://2001.ukrcensus.gov.ua/','Перепис населення 2001 року'),
                    46:('https://docs.un.org/en/A/RES/68/262','Резолюція Генеральної Асамблеї ООН 68/262'),
                    48:('https://zakon.rada.gov.ua/laws/show/984_011#Text','Угода про асоціацію з ЄС')}
                if i in documents:
                    source,title=documents[i]
                    book+=f' <a href="{source}">{title}</a>.'
        rec=''.join(link(urls[n]) for n in refs)
        opening='<article style="overflow-wrap:anywhere">' if modern else '<article>'
        page(url,['/osvita/',sub],f'''{opening}<h1>{names[url]}</h1><p class="description">{desc[url]}</p><div class="article-body">{body}<h2>Що почитати далі</h2><p>{book}</p></div></article><nav class="tags">{link(sub)}</nav><section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{rec}</div></section>''')
        (base/url.strip('/')/'skhema.svg').write_text(svg)
        stamp='2026-12-14' if modern else '2026-12-12'
        loc='https://murcho.com.ua'+url
        if '<loc>'+loc+'</loc>' not in xml:
            xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>{stamp}</lastmod></url>\n</urlset>')
    sitemap.write_text(xml)
    boundary=chapters[0].count('@')+1
    return urls[boundary:]+urls[1:boundary]
