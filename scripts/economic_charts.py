from html import escape
from math_figures import B,G,Y,M,W

def chart(i,caption):
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 240" width="360" height="240" font-family="sans-serif"><title>{escape(caption)}</title><rect width="360" height="240" rx="16" fill="#1b2130"/>']
    def text(x,y,s,c=W,size=15):
        out.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" fill="{c}">{escape(str(s))}</text>')
    def line(a,b,x,y,c=M):
        out.append(f'<path d="M{a} {b}L{x} {y}" stroke="{c}" stroke-width="2"/>')
    def box(x,y,w,h,c):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" stroke="{c}" fill="{c}" fill-opacity=".2"/>')
    def arrow(x,y,end,c):
        line(x,y,end,y,c)
        d=7 if end<x else -7
        for dy in [-5,5]:line(end+d,y+dy,end,y,c)
    bars={
      3:('Продажі какао, порцій',['А до','А після','Б до','Б після'],[100,130,80,100]),
      5:('Скільки літрів дозволяє кожен ресурс',['Яблука','Прес','Пляшки'],[300,600,180]),
      8:('Додана вартість, грн',['Фермер','Млин','Кондитер'],[60,40,200]),
      9:('Плакатів за людино-годину',['Перша','Друга','Друга без браку'],[5,6.25,5]),
      13:('Гранична корисність, бали',['1-й','2-й','3-й','4-й'],[8,6,3,0]),
      16:('Кількість пасажирів',['08:00','09:00'],[70,30]),
      19:('Залишок після витрат на порції, грн',['10 напоїв','11 напоїв','12 напоїв'],[350,385,420]),
      20:('Додаткові піци за годину',['1-й','2-й','3-й','4-й','5-й'],[8,12,10,6,2])}
    plots={
      4:('Учні в черзі','Час, хв',[(0,0),(10,20),(15,0)]),
      14:('Книжки','Походи в кіно',[(1,6),(2,3),(3,2)]),
      15:('Книжки','Квитки',[(0,6),(2,3),(4,0)]),
      17:('Печиво, шт.','Торти, шт.',[(0,100),(1,90),(2,70),(3,40),(4,0)])}
    if i in bars:
        title,labels,values=bars[i]
        text(180,26,title)
        step=320/len(values)
        for j,(label,n) in enumerate(zip(labels,values)):
            x=20+step*(j+.5)
            h=125*n/max(values)
            c=[B,G,Y][j%3] if i!=3 else [B,B,G,G][j]
            box(x-22,190-h,44,h,c)
            text(x,(215 if i==19 else 180)-h,str(n).replace('.',','),c)
            text(x,214,label,W,13 if i==9 else 15)
        line(18,190,342,190)
        if i in (16,19):
            limit=50 if i==16 else 400
            y=190-125*limit/max(values)
            line(15,y,345,y,Y)
            text(180,45,'Місць — 50' if i==16 else 'Витрати за годину — 400',Y,14)
    elif i in plots:
        title,xlabel,pairs=plots[i]
        text(180,22,title);text(180,231,xlabel)
        line(35,36,35,186);line(35,186,335,186)
        prev=None
        for j,(x,y) in enumerate(pairs):
            a=35+277*x/max(x for x,y in pairs)
            b=186-137*y/max(y for x,y in pairs)
            if prev:line(*prev,a,b,B)
            prev=a,b
            out.append(f'<circle cx="{a}" cy="{b}" r="4" fill="{Y}"/>')
            text(a,206,x)
            text(a+12,b-10,('АБВ'[j]+' · ' if i==14 else '')+str(y),G)
    elif i==10:
        text(59,31,'Родина',B);text(285,31,'Підприємство',G)
        for j,label in enumerate(['Праця','Зарплата','Товари','Оплата покупок']):
            y=72+j*48
            text(180,y-9,label)
            arrow(54 if j in (0,3) else 306,y,306 if j in (0,3) else 54,Y if j in (1,3) else B)
    elif i==7:
        text(180,26,'Спільний привод')
        line(40,50,320,50,Y)
        for x in (65,180,295):
            line(x,50,x,73,Y);box(x-27,73,54,32,B)
        text(180,144,'Окремі приводи')
        for j,x in enumerate([65,180,295]):
            box(x-36,170,72,40,G);text(x,196,f'Етап {j+1}')
            if j<2:arrow(x+40,190,x+75,Y)
    else:
        rows={
          1:['Міський зал · 16:00–18:00','Концерт','Шаховий фінал'],
          2:['1776 · Сміт і поділ праці','1871 · Менгер і цінність','1936 · Кейнс і попит'],
          6:['Поле · зерно','Млин · борошно','Пекарня · хліб','Доставка до крамниці'],
          11:['Спілкування','Голосовий зв’язок','Відеодзвінок','Спільний файл'],
          12:['Велосипед','Прогулянка · споживання','Доставка · капітал','Прокат · послуга'],
          18:['Вільні чотири години','Фестиваль','Робота · 500 грн','Замовлення · 350 грн']}[i]
        h=204/len(rows)
        for j,label in enumerate(rows):
            y=18+j*h
            c=Y if j==0 else B
            if j:
                if i in (2,6):line(180,y-10,180,y)
                else:line(15,18+(h-10)/2,15,y+(h-10)/2);line(15,y+(h-10)/2,29,y+(h-10)/2)
            box(29,y,304,h-10,c);text(181,y+h/2,label,c,16)
        if i not in (2,6):line(15,18+(h-10)/2,29,18+(h-10)/2)
    return ''.join(out)+'</svg>'
