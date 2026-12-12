"""Diagrams in a shared 360 × 240 coordinate system."""
from html import escape
B='#86caff'
Y='#ffda73'
G='#74e3bd'
W='#f0f3ff'
M='#57637e'

def diagram(i,caption):
 parts=[]
 def line(x,y,X,T,c=B,dash=False,width=2):
  parts.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{T}" stroke="{c}" stroke-width="{width}" stroke-dasharray="{"5 4" if dash else "none"}"/>')
 def txt(x,y,t,c=W,s=16):
  parts.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{s}" text-anchor="middle">{escape(str(t))}</text>')
 def dot(x,y,r=4,c=Y):
  parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
 def box(x,y,w,h,c=B):
  parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{c}" fill="{c}" fill-opacity=".18"/>')
 def path(points,c=B):
  parts.append(f'<polyline points="{points}" fill="none" stroke="{c}" stroke-width="3"/>')
 def axes(x,y):
  line(25,y,339,y,M);line(x,14,x,222,M)
  txt(344,y-6,'x');txt(x-13,22,'y')
 if i==1:
  path('60,66 60,136 300,136');box(60,122,14,14)
  line(60,66,300,136,Y);txt(180,84,'2,5 м',Y);txt(180,162,'2,4 м');txt(32,106,'0,7 м')
 elif i==2:
  for x,h in [(24,24),(184,144)]:
   path(f'{x},190 {x+h},190 {x+h},{190-h*2/3}');line(x,190,x+h,190-h*2/3,Y)
  txt(42,214,'1,5 м');txt(70,159,'1 м');txt(256,214,'9 м');txt(302,151,'6 м',G)
 elif i==3:
  path('216,34 36,184 312,184')
  for j,l in enumerate('ABCD'):
   x=36+j*92
   txt(x,210,l);dot(x,184)
   if j:
    line(x,184,36+60*j,184-50*j,G);dot(36+60*j,184-50*j)
 elif i==4:
  line(26,58,334,58);path('40,198 138,58 338,198 40,198')
  for x,y,v,c in [(87,48,'55°',Y),(138,106,'90°',W),(206,48,'35°',G),(91,186,'55°',Y),(272,186,'35°',G)]:txt(x,y,v,c)
 elif i==5:
  path('30,190 230,190 310,65 30,190');line(230,190,310,190,M,True);line(310,190,310,65,Y,True);box(296,176,14,14,Y)
  txt(130,215,'8 м');txt(333,136,'5 м',Y)
 elif i==6:
  for x,r in [(70,43),(235,86)]:
   dot(x,120,r,B);dot(x,120,r-2,'#203450');line(x,120,x+r,120,Y);dot(x,120,3);txt(x,148,f'{10 if x==70 else 20} см')
 elif i==7:
  box(55,48,190,152);box(55,63.2,190,136.8,G)
  path('55,48 110,18 300,18 245,48');path('300,18 300,170 245,200')
  line(245,63,300,33,G);txt(150,222,'50 см');txt(287,208,'30 см');txt(147,138,'36 см',G);txt(328,104,'40 см')
 elif i==8:
  for j in range(-3,4):
   line(180+j*30,25,180+j*30,214,M,False,1);line(75,120+j*30,285,120+j*30,M,False,1)
  axes(180,120);path('120,150 240,150 240,60');line(120,150,240,60,Y)
  dot(120,150);dot(240,60);txt(111,177,'A(−2, −1)');txt(268,49,'B(2, 2)')
 elif i in (9,10):
  axes(47,196)
  if i==9:
   line(47,136,287,28,B,False,3)
   for n in (0,2,5):
    x=47+40*n;y=136-18*n
    line(x,y,x,196,M,True);dot(x,y);txt(x,218,n);txt(x+10,y-18,10+3*n,Y)
  else:
   line(47,136,317,46,B,False,3);line(47,196,317,16,G,False,3)
   line(227,76,227,196,Y,True);dot(227,76);txt(227,217,6);txt(177,62,'(6, 120)',Y)
 elif i==11:
  for j in range(6):
   box(30+50*j,85,50,70,B if j<3 else Y if j<5 else M)
   txt(55+50*j,125,'1/6')
  txt(105,68,'1/2',B);txt(230,68,'1/3',Y)
 elif i==12:
  for n,y in [(6,63),(10,153)]:
   for j in range(n):box(35+j*29,y,29,36,B if j<6 else Y)
   txt(180,y-14,f'{n} шт.  ·  {30*n} г')
 elif i==13:
  for j,n in enumerate([1000,800,960]):
   y=24+70*j;box(30,y,n*.3,45,[B,Y,G][j]);txt(108,y+29,f'{n} грн')
  line(330,20,330,220,M,True)
 elif i==14:
  for j,k in enumerate([-28,0,28]):
   x=63+j*117;line(x-53,140,x+53,140,M)
   path(' '.join(f'{x+t},{140-k-t*t*.037}' for t in range(-48,49)),[B,Y,G][j])
   txt(x,209,['D > 0','D = 0','D < 0'][j])
   if j==0:dot(x-27.5,140);dot(x+27.5,140)
   if j==1:dot(x,140)
 elif i==15:
  for j,(w,h) in enumerate([(12,1),(6,2),(4,3)]):
   for t in range(w):
    for q in range(h):box(24+t*21,20+70*j+q*21,21,21,Y if j==2 else B)
   txt([310,215,175][j],37+j*70,'1 + 12' if not j else '2 + 6' if j==1 else '3 + 4',Y if j==2 else W)
 elif i==16:
  axes(60,155);line(180,24,180,215,Y,True)
  path(' '.join(f'{180+t},{195-t*t/90}' for t in range(-126,127)))
  for j in range(5):
   x=60+60*j;y=195-40*(j-2)**2
   dot(x,y);txt(x+(-27 if j in (0,1) else 27 if j in (3,4) else 0),y+24,f'({j}, {3 if j in (0,4) else -1 if j==2 else 0})',W,14)
 elif i==17:
  for x,w in [(82,140),(222,56)]:
   for y,h in [(22,140),(162,56)]:
    box(x,y,w,h,B if w!=h else G if w==140 else Y)
    txt(x+w/2,y+h/2+6,'ab' if w!=h else 'a²' if w==140 else 'b²')
 elif i==18:
  for j in range(10):
   n=12+2*j;x=23+j*32
   box(x,190-5*n,26,n*5,Y if j in (0,9) else B);txt(x+13,182-5*n,n);txt(x+13,213,j+1)
 elif i==19:
  for j in range(6):
   txt(95+34*j,23,j+1,Y);txt(56,51+j*33,j+1,B)
   for k in range(6):
    x=95+34*j;y=45+33*k;box(x-17,y-16,34,33,Y if j+k==5 else M)
    txt(x,y+6,j+k+2,Y if j+k==5 else W)
 elif i==20:
  for j,n in enumerate([5,7,8,10,60]):
   box(32+j*46,202-3*n,32,3*n,G);txt(48+j*46,224,n)
  for n,c in [(18,Y),(8,B)]:
   line(16,202-3*n,266,202-3*n,c,True);txt(306,207-3*n,f'{n} хв',c)
 elif i==21:
  for j in range(5):dot(60+j*60,100,23,B if j<2 else Y)
  txt(90,165,'2 сині',B);txt(240,165,'3 жовті',Y)
 elif i==22:
  for j in range(8):
   x=35+80*(j%4);y=42+88*(j//4);c=Y if j in (1,4,7) else B
   box(x,y,50,65,c);txt(x+25,y+38,j+1,c)
 elif i==23:
  for x,w in [(15,36),(160,60)]:
   for j in range(6):box(x+j%3*w,172-(1+j//3)*w,w,w)
   txt(x+1.5*w,200,'18 × 12' if x==15 else '30 × 20')
 elif i==24:
  path('52,170 180,74 308,170');line(52,170,308,170,Y,True)
  txt(180,54,'2,5 + 2,5 см');txt(180,197,'4 см',Y)
 elif i==25:
  for y,n,c in [(80,75,B),(165,60,G)]:
   box(30,y,300,30,M);box(30,y,n*3,30,c);txt(180,y-12,f'{n} %',c)
 elif i==26:
  for x in [36,212]:
   line(x,180,x+120,180,M);line(x,180,x,40,M);txt(x+60,216,'км/год')
   for j in [10,20,30]:txt(x+j*4,197,j,W,13)
  line(36,180,156,60);txt(95,27,'Шлях, км');txt(265,27,'Час, год')
  path(' '.join(f'{212+4*j},{180-800/j}' for j in range(6,31)),G)
  for j in (10,20):
   dot(36+4*j,180-4*j);txt(25,185-4*j,2*j)
   dot(212+4*j,180-800/j);txt(200,185-800/j,40//j)
 elif i==27:
  for j in range(10):
   c=B if j<2 else Y if j<5 else G
   box(20+j*32,85,32,55,c);txt(36+j*32,119,85,c)
  for x,n in [(52,170),(132,255),(260,425)]:txt(x,174,n)
 elif i==28:
  dot(180,120,91,B);dot(180,120,89,'#1b2130');line(90,120,270,120);dot(180,120)
  line(102,75,258,75,Y);txt(180,65,'хорда',Y);txt(180,148,'діаметр',B)
 elif i==29:
  for x,b in [(38,0),(208,46)]:
   for j,n in enumerate([48,52]):
    h=(n-b)*144/(52-b);box(x+j*65,182-h,45,h,B if not j else Y);txt(x+j*65+22,174-h,n)
   line(x-8,182,x+118,182,M);txt(x+55,208,f'від {b}')
 elif i==30:
  box(20,60,80,120);box(60,60,40,120,G)
  path('133,180 180,60 227,180 133,180')
  dot(294,120,50,B);dot(294,120,48,'#1b2130')
  for x,t in [(60,'Циліндр'),(180,'Конус'),(294,'Куля')]:
   line(x,32,x,195,Y,True);txt(x,219,t)
 elif i in (31,32,34,37):
  labels={31:['−1','−3/4','−1/2','−1/4','0'],32:['−11/15','−10/15','−9/15','−8/15'],34:['4','5','6','7'],37:['−6','−4,5','−3','−1,5','0']}[i]
  line(20,128,340,128,M)
  for j,t in enumerate(labels):
   x=42+j*276/(len(labels)-1);dot(x,128);txt(x,158,t)
  a,b={31:(318,111),32:(134,226),34:(42,318),37:(318,42)}[i]
  line(a,95,b,95,G);d=10 if a>b else -10
  path(f'{b+d},88 {b},95 {b+d},102',G)
  txt((a+b)/2,72,{31:'−3/4',32:'+1/15',34:'+3',37:'4 × (−1,5)'}[i])
 elif i==33:
  for j in range(7):
   x=42+j*46;dot(x,90,17,Y);txt(x,95,'−','#111217')
   if j<4:
    dot(x,150,17,B);txt(x,155,'+','#111217');box(x-21,62,42,116,M)
 elif i==35:
  axes(180,120);parts.pop();path('48,30 312,210')
  for j in range(-3,4):
   x=180+j*44;y=120+j*30;dot(x,y)
   if j:txt(x,140 if j<0 else 109,j);txt(161,y+5,-2*j)
  txt(299,35,'x — час, с');txt(80,213,'y — висота, м')
 elif i==36:
  for j in range(12):
   x=25+j%4*80;y=24+j//4*68
   for k in range(4):box(x+15*k,y,14,36,G)
   txt(x+30,y+53,100)
 elif i in (38,40):
  for j in range(3):
   x=32+j*102;box(x,45,56,50);txt(x+28,75,'x')
   if i==40:txt(x+75,75,'8',Y)
  if i==38:
   for j in range(5):line(55+j*47,138,55+j*47,192,Y,False,8)
   line(232,38,299,105,G);line(180,132,266,198,G)
  else:
   for x in (32,134):box(x,144,56,50);txt(x+28,174,'x')
   txt(265,174,'65',Y);txt(180,125,'=')
 elif i==39:
  for j in range(9):
   x=40+j%3*140;y=42+j//3*72
   txt(x,y,'1,5' if not j else f'1,5×10{str(j).translate(str.maketrans("12345678","¹²³⁴⁵⁶⁷⁸"))}',Y)
   if j%3<2:txt(x+70,y,'→',B)
 elif i==41:
  for j in range(-4,5):
   line(180+32*j,25,180+32*j,215,M);line(52,120+j*22,308,120+j*22,M)
  axes(180,120);line(52,120,312,120,W);line(180,24,180,216,W)
  for x,y,t in [(84,76,'A'),(276,76,'B'),(84,164,'C')]:
   dot(x,y);txt(x+14,y-6,t,Y)
  txt(84,138,'−3');txt(276,138,3);txt(166,81,2);txt(166,169,'−2')
 elif i==42:
  line(42,185,330,185,M);line(42,185,42,40,M);txt(71,27,'км');txt(320,225,'хв')
  path('42,185 162,55 222,55 312,185')
  for x,y,n in [(42,185,0),(162,55,20),(222,55,30),(312,185,45)]:
   dot(x,y);txt(x,207,n)
  txt(24,60,1)
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 240" font-family="Arial,sans-serif"><title>{escape(caption)}</title><rect width="360" height="240" rx="16" fill="#1b2130"/>{"".join(parts)}</svg>'
