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
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 240" font-family="Arial,sans-serif"><title>{escape(caption)}</title><rect width="360" height="240" rx="16" fill="#1b2130"/>{"".join(parts)}</svg>'
