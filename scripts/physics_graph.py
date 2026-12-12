from html import escape
from math import sqrt, asin, sin, degrees, radians

# Axis labels, horizontal sample points, vertical scale, physical model.
plots = [
 ('Час, хв','Шлях, км',[0,30,60,90],20,lambda x:min(x/3,5+x/6)),
 ('Час, с','Швидкість, м/с',range(5),8,lambda x:2*x),
 ('Маса, кг','Прискорення, м/с²',[10,20,30,40],2,lambda x:20/x),
 ('Час, с','Шлях, м',range(5),80,lambda x:4.9*x*x),
 ('Швидкість, м/с','Енергія, Дж',[0,2.5,5,7.5,10],4000,lambda x:40*x*x),
 ('Час, с','Потужність, Вт',[5,10,15,20],120,lambda x:600/x),
 ('Плече, см','Момент сили, Н·м',[0,20,40,60,80],16,lambda x:.2*x),
 ('Площа, см²','Тиск, кПа',[400,800,1200,1600,2000],16,lambda x:6000/x),
 ('Глибина, м','Додатковий тиск, кПа',range(6),50,lambda x:9.8*x),
 ('Об’єм, л','Сила Архімеда, Н',range(5),40,lambda x:9.8*x),
 ('Об’єм, см³','Маса, г',[0,10,20,30,40],108,lambda x:2.7*x),
 ('Температура, °C','Теплота, кДж',[20,40,60,80],128,lambda x:2.1*(x-20)),
 ('Теплота, кДж','Температура, °C',[0,10,20,33.4,41.8],20,lambda x:max(0,(x-33.4)/.42)),
 ('Напруга, В','Сила струму, мА',range(6),50,lambda x:10*x),
 ('Кількість гілок','Загальний струм, А',range(1,5),.4,lambda x:x/10),
 ('Час, год','Енергія, кВт·год',[0,2,4,6],.32,lambda x:.05*x),
 ('Затримка, с','Відстань, м',[0,.2,.4,.6,.8],136,lambda x:170*x),
 ('Частота, Гц','Довжина хвилі, м',[100,200,300,400],4,lambda x:340/x),
 ('Довжина, см','Період, с',[0,25,50,75,100],2.04,lambda x:2*3.14159*sqrt(x/980)),
 ('Кут падіння, °','Кут заломлення, °',[0,15,30,45,60,75],48,lambda x:degrees(asin(sin(radians(x))/1.33))),
 ('Відстань до стовпа, м','Довжина тіні, м',[0,3,6,9,12],4,lambda x:x/3),
 ('Час, год','Температура, °C',range(5),80,lambda x:20+60*(2/3)**(x/4)),
 ('Час, с','Відстань від знака, м',[0,15,30,45,60],1000,lambda x:x*1000/60),
 ('Час, с','Шлях, м',[0,20,40,60,80],400,lambda x:5*x),
 ('Час, с','Координата, м',[0,10,20,30,40],60,lambda x:60-2*x),
 ('Час, с','Шлях, м',[0,2,4,6],12,lambda x:x if x<=2 else 3*x-4 if x<=4 else 2*x),
 ('Радіус, см','Швидкість, см/с',[0,10,20,30,40],64,lambda x:1.570796*x),
 ('Час, с','Швидкість, м/с',range(5),16,lambda x:8),
 ('Сила ліворуч, Н','Рівнодійна праворуч, Н',[0,60,120,180,240,300],320,lambda x:300-x),
 ('Видовження, см','Сила пружності, Н',range(5),8,lambda x:2*x),
 ('Прискорення вгору, м/с²','Вага, Н',[0,.5,1,1.5,2],600,lambda x:490+50*x),
 ('Прикладена сила, Н','Тертя спокою, Н',[0,10,20,30],32,lambda x:x),
 ('Час, діб','Кутове зміщення, °',[0,6.825,13.65,20.475,27.3],360,lambda x:360*x/27.3),
 ('Сила на малому поршні, Н','Сила на великому поршні, Н',[0,2,5,8,10],40,lambda x:4*x),
 ('Висота, км','Атмосферний тиск, гПа',range(5),1100,lambda x:1013.25*(1-x/44.33)**5.256),
 ('Висота шару олії, см','Висота стовпа води, см',[0,5,10,15,20],16,lambda x:.8*x),
 ('Об’єм, м³','Маса витісненого повітря, кг',[0,50,100,150,200],240,lambda x:1.2*x),
 ('Висота, м','Потенціальна енергія, Дж',range(5),20,lambda x:5*x),
 ('Потенціальна енергія, Дж','Кінетична енергія, Дж',[0,20,40,60,80,100],100,lambda x:100-x),
 ('Висота підйому, м','Хід кінця мотузки, м',[0,.25,.5,.75,1],2,lambda x:2*x),
 ('Витрачена енергія, Дж','Корисна робота, Дж',[0,100,200,300,400],320,lambda x:.8*x),
]

def graph(i,caption):
    xlabel,ylabel,ticks,top,f=plots[i-1]
    start,end=ticks[0],ticks[-1]
    low={22:40,25:-20,31:400,35:600}.get(i,0)
    def point(x):
        return (72 if i==15 else 54)+(238 if i==15 else 274)*(x-start)/(end-start),185-145*(f(x)-low)/(top-low)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 240" width="360" height="240"><title>{escape(caption)}</title><rect width="360" height="240" rx="14" fill="#1b2130"/>']
    def label(x,y,value,anchor='middle'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="sans-serif" font-size="15" fill="#e6edf9">{str(value).replace(".",",")}</text>')
    label(16,23,ylabel,'start')
    label(190,231,xlabel)
    for j in range(5):
        y=185-145*j/4
        label(46,y+5,f'{low+(top-low)*j/4:g}','end')
        out.append(f'<path d="M54 {y}H328" stroke="#506179"/>')
    for x in ticks:
        a,b=point(x)
        label(a,205,x)
        out.append(f'<path d="M{a} 40V185" stroke="#39465d"/>')
    if i!=15:
        samples=sorted([start+(end-start)*j/100 for j in range(101)]+list(ticks))
        coords=' '.join('%.2f,%.2f'%point(x) for x in samples)
        out.append(f'<polyline points="{coords}" fill="none" stroke="#80c4ff" stroke-width="3"/>')
    for x in ticks:
        a,b=point(x)
        if i==15:
            out.append(f'<path d="M{a} 185V{b}" stroke="#80c4ff" stroke-width="18"/>')
        out.append(f'<circle cx="{a}" cy="{b}" r="4" fill="#ffd567"/>')
    return ''.join(out)+'</svg>'
