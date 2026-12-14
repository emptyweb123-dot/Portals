from math_figures import diagram
from html import escape

def build_math(base,root,names,desc,texts,page,link,physics=False,economics=False,dated=None):
    section=root+'matematyka/'
    names[section]='Математика'
    desc[section]='Шкільна математика з наочними схемами, графіками та задачами для самоперевірки.'
    if physics:
        from physics_graph import graph
        section=root+'fizyka/'
        names[section]='Фізика'
        desc[section]='Шкільна фізика в побуті, спорті й природі. Графіки, приклади обчислень і задачі з розв’язаннями.'
    if economics:
        from economic_charts import chart
        section=root+'ekonomika/'
        names[section]='Економіка'
        desc[section]='Як працюють гроші, виробництво й споживчий вибір. Шкільна економіка з прикладами, схемами й задачами.'
    maths=not (physics or economics)
    rows=(base/'scripts'/('economics.txt' if economics else 'physics.txt' if physics else 'maths.txt')).read_text().splitlines()
    if physics:
        from advanced_figures import figure
        first=len(rows)//10+1
        rows.extend((base/'scripts/advanced.txt').read_text().splitlines())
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
        if economics:
            for target,word in [(18,'альтернативна вартість'),(9,'продуктивності праці'),(7,'поділ праці'),(6,'інфраструктури'),(14,'кривій байдужості'),(5,'виробничий капітал'),(11,'потребу'),(16,'обмеженість'),(13,'рівнів задоволення'),(12,'послуги'),(15,'бюджет'),(10,'розподіл доходів')]:
                if target in refs and word in (p+' '+q+' '+r):
                    anchor=f'<a href="{lessons[target-1]}">{word}</a>'
                    if word in p: p=p.replace(word,anchor,1)
                    elif word in q: q=q.replace(word,anchor,1)
                    else: r=r.replace(word,anchor,1)
                    break
        if physics:
            for target,term in [(28,'інерцією'),(47,'магнітного поля'),(49,'магнітного потоку'),(57,'енергія фотона'),(29,'рівнодійна'),(30,'закону Гука'),(38,'потенціальної енергії'),(10,'Сила Архімеда'),(11,'густині'),(9,'Тиск у воді'),(2,'прискорення')]:
                if target in refs and term in p:
                    p=p.replace(term,f'<a href="{lessons[target-1]}">{term}</a>',1)
                    break
            if i>20:
                for target,term in [(20,'заломлюється'),(14,'сила струму'),(28,'інерцією'),(38,'потенціальної енергії'),(32,'тертя'),(6,'корисної роботи'),(27,'оберту'),(3,'прискорення')]:
                    if target in refs and term in r:
                        r=r.replace(term,f'<a href="{lessons[target-1]}">{term}</a>',1)
                        break
            if i==15:
                answer=answer.replace('За законом Ома',f'<a href="{lessons[13]}">За законом Ома</a>')
        related={27:(21,'відношенні'),30:(28,'діаметра'),37:(35,'множенні')}
        if maths and i in related:
            target,term=related[i]
            def annotate(value):
                return value.replace(term,f'<a href="{lessons[target-1]}">{term}</a>',1)
            if term in p: p=annotate(p)
            elif term in r: r=annotate(r)
            else: question=annotate(question)
        if maths and i==8:
            q=q.replace('теоремою Піфагора',f'<a href="{lessons[0]}">теоремою Піфагора</a>')
        if maths and i==15:
            r=r.replace('дискримінант',f'<a href="{lessons[13]}">дискримінант</a>')
        if maths and i in (6,13):
            slug='pitsa' if maths and i==6 else 'vidsotky'
            r+=f' <a href="/kalkuliatory/{slug}/">Перевірити в калькуляторі</a>'
        body=f'''<article style="overflow-wrap:anywhere"><h1>{names[url]}</h1><p class="description">{desc[url]}</p>
<div class="article-body"><p>{lead}</p><h2>{h1}</h2><p>{p}</p>
<p style="background:#202739;color:#ffda73;padding:14px;border-radius:12px;text-align:center"><strong>{formula}</strong></p>
<figure style="max-width:540px;margin:20px auto"><img src="{url}shema.svg" width="360" height="240" style="width:100%;height:auto" alt="{caption}"><figcaption style="color:var(--muted);line-height:1.5">{caption}</figcaption></figure>
<h2>{h2}</h2><p>{q}</p><p>{r}</p><h2>Перевір себе</h2><p>{question}</p>
<details style="background:#1b2130;border-radius:12px;padding:14px"><summary style="color:var(--blue);cursor:pointer">Показати розв’язання</summary><p>{answer}</p></details></div></article>
<nav class="tags">{link(section)}</nav><section class="recommendations"><h2>Рекомендовані публікації</h2><div class="greeting-links">{links}</div></section>'''
        advanced=physics and i>=first
        if advanced:
            dated.add(url)
        page(url,[root,section],body)
        (base/url.strip('/')/'shema.svg').write_text(figure(i,lines[4]) if advanced else chart(i,lines[4]) if economics else graph(i,lines[4]) if physics else diagram(i,lines[4]))
        loc='https://murcho.com.ua'+url
        if '<loc>'+loc+'</loc>' not in xml:
            stamp='2026-12-14' if advanced else '2026-12-12'
            xml=xml.replace('</urlset>',f'<url><loc>{loc}</loc><lastmod>{stamp}</lastmod></url>\n</urlset>')
    sitemap.write_text(xml)
    return section,lessons
