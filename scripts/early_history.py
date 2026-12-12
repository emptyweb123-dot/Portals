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

def build_history(base,sub,names,desc,texts,page,link):
    items={}
    urls=[sub+'ostrozka-bibliia/']
    for entry in (base/'scripts/osvita/early.txt').read_text().split('@')[1:]:
        header,*lines=entry.strip().splitlines()
        slug,title,summary,refs,*date=header.split('|')
        url=sub+slug+'/'
        urls.append(url)
        names[url]=title
        desc[url]=summary
        items[url]=(lines,list(map(int,refs.split())),date)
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
        if date:
            day,when=date
            path=base/f'daily/{day}/index.html'
            s=path.read_text()
            marker='<section class="day-sources">'
            if url not in s:
                assert marker in s and 'id="osvita"' not in s
                block=f'<section class="day-section" id="osvita"><h2>Історія України</h2><div class="greeting-links">{link(url)}</div></section>'
                path.write_text(s.replace(marker,block+marker))
            body+=f'<p><a href="/daily/{day}/">Події {when}</a></p>'
        book='Наталя Яковенко, «Нарис історії України з найдавніших часів до кінця XVIII століття».'
        if i in (1,6,8):book='Ярослав Ісаєвич, «Українське книговидання. Витоки, розвиток, проблеми».'
        if i in (5,9,10):book='«Історія української культури», том 2. Українська культура XIII — першої половини XVII століть.'
        if i>=11:book='«Історія українського козацтва. Нариси у двох томах», том 1.'
        rec=''.join(link(urls[n]) for n in refs)
        page(url,['/osvita/',sub],f'''<article><h1>{names[url]}</h1><p class="description">{desc[url]}</p><div class="article-body">{body}<h2>Що почитати далі</h2><p>{book}</p></div></article><nav class="tags">{link(sub)}</nav><section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{rec}</div></section>''')
        (base/url.strip('/')/'skhema.svg').write_text(svg)
        loc='https://murcho.com.ua'+url
        if '<loc>'+loc+'</loc>' not in xml:
            xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>2026-12-12</lastmod></url>\n</urlset>')
    sitemap.write_text(xml)
    return list(items)
