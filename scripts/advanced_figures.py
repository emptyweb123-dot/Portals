from math import sin,cos,pi
from html import escape
from math_figures import B,G,Y,W,M

def figure(i,caption):
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="240" viewBox="0 0 360 240" font-family="sans-serif"><title>{escape(caption)}</title><rect width="360" height="240" rx="14" fill="#1b2130"/>']
    def t(x,y,msg,c=W,size=16):
        a.append(f'<text x="{x}" y="{y}" text-anchor="middle" fill="{c}" font-size="{size}">{msg}</text>')
    def path(points,c=B,w=2):
        coords=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
        a.append(f'<polyline points="{coords}" stroke="{c}" stroke-width="{w}" fill="none"/>')
    def line(x,y,u,v,c=M,w=2):
        path([(x,y),(u,v)],c,w)
    def arrow(x,y,u,v,c=B):
        line(x,y,u,v,c)
        d=((u-x)**2+(v-y)**2)**.5
        h,k=10*(u-x)/d,10*(v-y)/d
        path([(u-h-k/2,v-k+h/2),(u,v),(u-h+k/2,v-k-h/2)],c)
    def dot(x,y,c=Y,r=4):
        a.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
    def wave(x,y,w,h,f,c):
        path([(x+w*j/120,y-h*f(2*pi*j/120)) for j in range(121)],c)
    if i in (42,43,44,49,57,60):
        lx,ly,xs,ys,f={
            42:('Час, с','Заряд, Кл',[0,1,2,3],[0,2,4,6],lambda x:2*x),
            43:('Струм, А','Напруга, В',[0,.5,1],[0,1,2,3],lambda x:3-x),
            44:('Струм, відн. од.','Теплота, відн. од.',[0,1,2,3],[0,1,4,9],lambda x:x*x),
            49:('Час, с','Потік, мВб',[0,1,2,3],[0,1,2],lambda x:2*min(x,1,3-x)),
            57:('Частота, відн. од.','Енергія фотона, відн. од.',[0,1,2,3],[0,1,2,3],lambda x:x),
            60:('Кількість періодів','Ядра, що залишилися, %',[0,1,2,3,4],[0,25,50,75,100],lambda x:100*2**(-x))
        }[i]
        def pt(x,y):return 48+270*x/max(xs),180-140*y/max(ys)
        t(180,23,ly);t(180,229,lx)
        for n in ys:
            _,v=pt(0,n);line(48,v,320,v);t(25,v+5,n)
        for n in xs:
            u,v=pt(n,f(n));line(u,40,u,180);t(u,201,str(n).replace('.',','));dot(u,v)
        path([pt(j*max(xs)/120,f(j*max(xs)/120)) for j in range(121)])
    elif i==45:
        for y,sign,c in [(50,'+',Y),(121,'−',B)]:
            for j in range(4):
                x=60+80*j;dot(x,y,c,15);t(x,y+6,sign,'#151820',20)
        arrow(60,80,300,80,Y);arrow(300,151,60,151,B);arrow(60,190,300,190,G);t(180,218,'Напрямок струму',G)
    elif i==46:
        for j in range(3):
            for k in range(6):
                x=52+51*k;y=44+j*68
                dot(x,y,Y if k==j+2 else B,17)
                t(x,y+5,'+' if k==j+2 else '−','#111217',18)
        t(180,225,'Переміщення вакансії →',Y)
    elif i==47:
        for h in (43,74,100):
            for s in [-1,1]:
                wave(82,120,196,h*s,lambda z:sin(z/2),B)
                arrow(164,120-h*s,196,120-h*s,B)
        line(79,120,281,120,M,42);t(92,126,'N');t(268,126,'S');arrow(230,120,130,120,Y)
    elif i==48:
        path([(145+79*cos(j*pi/60),128+79*sin(j*pi/60)) for j in range(121)],M)
        dot(145,128);dot(224,128);arrow(224,128,145,128,Y);arrow(224,128,224,24,G)
        t(284,44,'Швидкість',G);t(180,151,'Сила',Y)
    elif i in (50,51):
        for j,(label,f) in enumerate([('Заряд',cos),('Струм',sin)] if i==50 else [('Струм',sin),('Потужність',lambda z:sin(z)**2)]):
            y=70+j*98;t(180,y-45,label)
            line(28,y,332,y)
            wave(28,y,304,32,f,[B,Y][j])
        for k,n in enumerate(['0','T/4','T/2','3T/4','T']):t(28+k*76,233,n)
    elif i==52:
        for j,(label,n) in enumerate([('Радіохвилі',1),('Світло',3),('Рентгенівські',7)]):
            t(81,54+j*62,label);wave(160,48+j*62,166,17,lambda z:sin(z*n),[B,G,Y][j])
        t(180,222,'Частота зростає ↓')
    elif i==53:
        for x,label,h in [(91,'Дзеркало',97),(269,'Скло → повітря',-45)]:
            t(x,28,label);line(x-78,145,x+78,145,W);line(x,40,x,218)
            arrow(x-74,145-h,x,145,Y);arrow(x,145,x+74,145-h,B)
        t(270,113,'Повітря');t(270,215,'Скло')
    elif i==54:
        line(15,120,345,120);line(180,22,180,219,G,4)
        arrow(40,120,40,60,Y);arrow(320,120,320,180,Y)
        path([(40,60),(180,60),(320,180)]);line(40,60,320,180,B)
        for x in (110,250):dot(x,120);t(x,144,'F')
        t(64,32,'Предмет');t(280,213,'Зображення')
    elif i==55:
        a.append('<defs><linearGradient id="s">'+''.join(f'<stop offset="{k/6}" stop-color="{c}"/>' for k,c in enumerate(['#794de3','#3377ff','#00cfea','#56e679','#ffeb54','#ff9237','#ff4949']))+'</linearGradient></defs>')
        for j,n in enumerate(['Суцільний','Випромінювання','Поглинання']):
            y=34+j*75;t(180,y-10,n)
            fill='#090b10' if j==1 else 'url(#s)'
            a.append(f'<rect x="22" y="{y}" width="316" height="33" fill="{fill}"/>')
            if j:
                for x,c in [(48,'#965bef'),(103,B),(161,G),(242,Y),(302,'#ff6748')]:
                    line(x,y,x,y+33,c if j==1 else '#090b10',4)
    elif i==56:
        for x,s in [(20,1),(205,-1)]:
            for j,h in enumerate([19,19*s,19*(1+s)]):
                y=40+70*j;line(x,y,x+135,y);wave(x,y,135,h,sin,[B,Y,G][j])
            t(x+68,234,'Підсилення' if s>0 else 'Гасіння')
    elif i==58:
        for y,n in [(48,5),(132,2),(188,0)]:
            line(85,y,320,y,B);t(45,y+5,f'{n} еВ')
        arrow(163,48,163,132,Y);t(237,96,'3 еВ',Y)
    elif i==59:
        for j,n in enumerate([12,14]):
            x=36+172*j;t(x+56,32,f'Вуглець-{n}')
            for k in range(n):dot(x+k%4*35,65+k//4*33,Y if k<6 else B,12)
        t(92,216,'Протони',Y);t(267,216,'Нейтрони',B)
    elif i==61:
        t(180,22,'Енергія зв’язку на нуклон')
        line(22,190,338,190);line(22,190,22,40)
        path([(26,185),(46,95),(68,72),(111,53),(149,54),(210,61),(330,80)],G,3)
        t(139,44,'Fe, Ni',Y);t(76,145,'Легкі');t(274,145,'Важкі');t(180,221,'Масове число →')
    else: raise ValueError(i)
    return ''.join(a)+'</svg>'
