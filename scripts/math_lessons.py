from math_figures import diagram
from html import escape

def build_math(base,root,names,desc,texts,page,link):
    section=root+'matematyka/'
    names[section]='Математика'
    desc[section]='Шкільна математика з наочними схемами, графіками та задачами для самоперевірки.'
    rows=(base/'scripts/maths.txt').read_text().splitlines()
    assert len(rows)%10==0
    lessons=[]
    for start in range(0,len(rows),10):
        slug,title,summary,refs=rows[start].split('|')
        url=section+slug+'/'
        lessons.append(url)
        names[url]=escape(title)
        desc[url]=escape(summary)
        texts[url]=(rows[start+1:start+10],list(map(int,refs.split())))
    sitemap=base/'sitemap.xml'
    xml=sitemap.read_text()
    for i,url in enumerate(lessons,1):
        lines,refs=texts[url]
        lead,h1,p,formula,caption,h2,q,r,exercise=map(escape,lines)
        question,answer=exercise.split('|')
        assert i not in refs and len(set(refs))==3
        links=''.join(link(lessons[n-1]) for n in refs)
        if i==8:
            q=q.replace('теоремою Піфагора',f'<a href="{lessons[0]}">теоремою Піфагора</a>')
        if i==15:
            r=r.replace('дискримінант',f'<a href="{lessons[13]}">дискримінант</a>')
        if i in (6,13):
            slug='pitsa' if i==6 else 'vidsotky'
            r+=f' <a href="/kalkuliatory/{slug}/">Перевірити в калькуляторі</a>'
        body=f'''<article style="overflow-wrap:anywhere"><h1>{names[url]}</h1><p class="description">{desc[url]}</p>
<div class="article-body"><p>{lead}</p><h2>{h1}</h2><p>{p}</p>
<p style="background:#202739;color:#ffda73;padding:14px;border-radius:12px;text-align:center"><strong>{formula}</strong></p>
<figure style="max-width:540px;margin:20px auto"><img src="{url}shema.svg" width="360" height="240" style="width:100%;height:auto" alt="{caption}"><figcaption style="color:var(--muted);line-height:1.5">{caption}</figcaption></figure>
<h2>{h2}</h2><p>{q}</p><p>{r}</p><h2>Перевір себе</h2><p>{question}</p>
<details style="background:#1b2130;border-radius:12px;padding:14px"><summary style="color:var(--blue);cursor:pointer">Показати розв’язання</summary><p>{answer}</p></details></div></article>
<nav class="tags">{link(section)}</nav><section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{links}</div></section>'''
        page(url,[root,section],body)
        (base/url.strip('/')/'shema.svg').write_text(diagram(i,lines[4]))
        loc='https://murcho.com.ua'+url
        if '<loc>'+loc+'</loc>' not in xml:
            xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>2026-12-12</lastmod></url>\n</urlset>')
    sitemap.write_text(xml)
    return section,lessons
