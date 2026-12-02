from pathlib import Path
import math
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from PIL import Image
import pypdfium2 as pdfium

ROOT=Path(r'D:\demo\agent\tmp\post2027_print')
FACES=ROOT/'单件矢量稿'
FACES.mkdir(exist_ok=True)
for n,f in [('Serif','simsun.ttc'),('Sans','Deng.ttf'),('Bold','msyhbd.ttc'),('Latin','bahnschrift.ttf'),('Italic','georgiai.ttf'),('Roman','georgia.ttf')]:
    pdfmetrics.registerFont(TTFont(n,'C:/Windows/Fonts/'+f))
RED='#A72821'; WINE='#72271F'; IV='#F6ECDA'; PALE='#F9F3E6'; GOLD='#BA9560'; INK='#272C28'; GROUND='#E7DFD0'; DARKRED='#84231D'; LINE='#D7C5A5'; SAGE='#555C4E'
def clr(x): return HexColor(x)
def rect(c,x,y,w,h,f,s=None,lw=1):
    if f: c.setFillColor(clr(f))
    if s:c.setStrokeColor(clr(s));c.setLineWidth(lw)
    c.rect(x,y,w,h,stroke=int(bool(s)),fill=int(bool(f)))
def circle(c,x,y,r,f=None,s=None,lw=1):
    if f:c.setFillColor(clr(f))
    if s:c.setStrokeColor(clr(s));c.setLineWidth(lw)
    c.circle(x,y,r,stroke=int(bool(s)),fill=int(bool(f)))
def path(c,pts,f=None,s=None,lw=1):
    p=c.beginPath()
    for v in pts:
        {'M':p.moveTo,'L':p.lineTo,'C':p.curveTo,'Z':p.close}[v[0]](*v[1:])
    if f:c.setFillColor(clr(f))
    if s:c.setStrokeColor(clr(s));c.setLineWidth(lw);c.setLineJoin(1);c.setLineCap(1)
    c.drawPath(p,fill=int(bool(f)),stroke=int(bool(s)))
def line(c,x1,y1,x2,y2,color,lw=1):path(c,[('M',x1,y1),('L',x2,y2)],s=color,lw=lw)
def txt(c,x,y,s,n,f='Sans',col=INK,align='l',track=None):
    c.saveState();c.translate(x,y);c.scale(1,-1);c.setFillColor(clr(col));c.setFont(f,n)
    if track is not None:
        w=sum(pdfmetrics.stringWidth(ch,f,n) for ch in s)+max(0,len(s)-1)*track
        at={'l':0,'c':-w/2,'r':-w}[align]
        for ch in s:
            c.drawString(at,0,ch);at+=pdfmetrics.stringWidth(ch,f,n)+track
    else:
        {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](0,0,s)
    c.restoreState()
def stampPath(w,h,nx=15,ny=11,notch=2.4):
    # Traverse a continuous scalloped outline; semicircular bites face inward.
    pts=[('M',0,0)]
    for i in range(nx):
        x=(i+.5)*w/nx
        pts.extend([('L',x-notch,0),('C',x-notch,notch*1.4,x+notch,notch*1.4,x+notch,0)])
    pts.append(('L',w,0))
    for i in range(ny):
        y=(i+.5)*h/ny
        pts.extend([('L',w,y-notch),('C',w-notch*1.4,y-notch,w-notch*1.4,y+notch,w,y+notch)])
    pts.append(('L',w,h))
    for i in reversed(range(nx)):
        x=(i+.5)*w/nx
        pts.extend([('L',x+notch,h),('C',x+notch,h-notch*1.4,x-notch,h-notch*1.4,x-notch,h)])
    pts.append(('L',0,h))
    for i in reversed(range(ny)):
        y=(i+.5)*h/ny
        pts.extend([('L',0,y+notch),('C',notch*1.4,y+notch,notch*1.4,y-notch,0,y-notch)])
    pts.extend([('L',0,0),('Z',)])
    return pts
def waves(c,x,y,w,sp=4,color=GOLD,lw=1,rows=3,n=3):
    for r in range(rows):
        yy=y+r*sp
        pts=[('M',x,yy)]
        unit=w/n
        for k in range(n):
            xx=x+k*unit
            pts.extend([('C',xx+unit*.18,yy-sp*.85,xx+unit*.32,yy-sp*.85,xx+unit*.5,yy),('C',xx+unit*.68,yy+sp*.85,xx+unit*.82,yy+sp*.85,xx+unit,yy)])
        path(c,pts,s=color,lw=lw)
def arrow(c,x,y,w,col=RED,d='r'):
    c.saveState();c.translate(x,y)
    if d=='l':c.translate(w,0);c.scale(-1,1)
    if d=='u':c.rotate(-90)
    path(c,[('M',0,-.082*w),('L',.62*w,-.082*w),('L',.62*w,-.29*w),('L',w,0),('L',.62*w,.29*w),('L',.62*w,.082*w),('L',0,.082*w),('Z',)],col);c.restoreState()
def ram(c,x,y,w,body=IV,mark=RED,accent=GOLD):
    # Original three-colour paper-cut sheep, oriented right. Central spiral and broken-carved wool.
    c.saveState();c.translate(x,y);c.scale(w/270,w/270)
    P=lambda a,col: path(c,a,col)
    # far leg pair and dark hoof strokes
    P([('M',45,96),('C',42,120,39,139,27,153),('L',15,177),('L',21,182),('L',33,180),('L',46,160),('L',67,142),('L',85,107),('Z',)],accent)
    P([('M',141,104),('L',153,132),('L',163,151),('L',176,172),('L',188,173),('L',191,169),('L',182,159),('L',173,135),('L',170,108),('Z',)],accent)
    # connected body, lifted neck, face and beard
    P([('M',35,72),('C',50,57,75,55,103,58),('C',133,61,149,52,167,32),('C',181,17,199,17,215,28),('L',226,45),('L',246,57),('L',258,67),('Q',)][:0],body) if False else None
    P([('M',35,72),('C',48,58,73,53,101,56),('C',132,59,146,52,162,34),('C',179,17,200,14,216,29),('L',229,45),('L',247,56),('L',257,66),('L',251,75),('L',239,78),('L',229,91),('L',228,82),('L',219,96),('L',221,79),('L',212,82),('L',204,74),('C',201,101,189,119,168,129),('L',157,147),('L',154,173),('L',157,181),('L',145,181),('L',142,174),('L',143,143),('L',147,123),('C',129,128,110,129,85,122),('L',73,136),('L',66,155),('L',68,176),('L',59,183),('L',50,182),('L',54,174),('L',52,149),('L',56,130),('C',44,123,35,110,31,99),('C',26,105,20,106,14,109),('L',20,99),('L',8,103),('C',17,87,24,78,35,72),('Z',)],body)
    # chin and nostril
    path(c,[('M',245,68),('L',252,67)],s=mark,lw=1.8)
    path(c,[('M',232,57),('L',239,60),('L',233,61)],mark)
    path(c,[('M',213,44),('C',225,31,234,32,241,31),('C',237,40,226,47,216,49),('Z',)],body)
    path(c,[('M',216,46),('L',233,36)],s=mark,lw=1.8)
    # horn, broad inward curling shape with carved spiral
    path(c,[('M',210,44),('C',211,25,201,11,185,12),('C',164,11,152,26,153,45),('C',153,65,168,77,187,74),('C',202,71,207,60,202,49),('C',198,39,186,36,178,41),('C',168,47,171,60,182,63),('C',173,63,165,55,165,45),('C',166,33,176,26,187,28),('C',197,29,203,35,210,44),('Z',)],accent,s=mark,lw=2.2)
    path(c,[('M',183,62),('C',193,65,198,57,195,51),('C',193,46,187,46,185,50)],s=mark,lw=1.9)
    for a,b,ex,ey in [(158,38,163,41),(159,27,165,31),(167,19,171,24),(178,15,180,21),(188,15,187,21),(198,20,193,24)]:
        line(c,a,b,ex,ey,mark,1.25)
    # Charcoal linework references carved printing blocks.
    for xx,yy,wide in [(49,81,24),(67,73,27),(83,88,27),(107,80,23),(122,94,17),(61,105,26),(91,111,18),(138,71,12)]:
        path(c,[('M',xx,yy),('C',xx+wide*.25,yy-5,xx+wide*.55,yy-6,xx+wide,yy-5)],s=mark,lw=2.0)
    path(c,[('M',160,112),('C',173,104,182,94,186,84)],s=mark,lw=2)
    c.restoreState()
def art_stamp(c,x,y,w,h):
    c.saveState();c.translate(x,y)
    path(c,stampPath(w,h,nx=max(7,int(w/10)),ny=max(6,int(h/10)),notch=min(2.2,w/90)),IV)
    mx=w*.055;my=h*.08
    rect(c,mx,my,w-2*mx,h-2*my,RED)
    # Screen-print sun with river-wave underprint
    circle(c,w*.70,h*.39,h*.25,DARKRED)
    for i in range(3):
        line(c,w*.10,h*(.81+i*.025),w*.91,h*(.81+i*.025),DARKRED,.7)
    ram(c,w*.095,h*.105,w*.79,IV,RED,GOLD)
    txt(c,w*.89,h*.86,'2027',w*.052,'Latin',IV,'r',.25)
    c.restoreState()
def main_title(c,x,y,sz):
    txt(c,x,y,'新年邮局',sz,'Bold',IV,track=-sz*.07)
def topcode(c,x,y,label,col=IV,sz=5):
    txt(c,x,y,label,sz,'Latin',col,track=1.02)
def poster(c):
    w,h=275,392
    rect(c,0,0,w,h,RED)
    topcode(c,16,17,'SHANGHAI   /   WEST BUND')
    txt(c,259,17,'冬季限定',6,'Bold',IV,'r')
    line(c,16,24,259,24,GOLD,.7)
    txt(c,14,59,'2027',30,'Roman',IV)
    main_title(c,11,113,59)
    topcode(c,17,131,'NEW YEAR POST OFFICE',IV,6.8)
    art_stamp(c,31,145,213,164)
    waves(c,197,291,74,3,GOLD,1.1,3,3)
    txt(c,16,341,'在西岸，寄出新年第一封信',12.5,'Serif',IV)
    line(c,16,352,259,352,GOLD,.7)
    txt(c,16,368,'上海 · 西岸梦中心',8.3,'Bold',IV)
    txt(c,16,382,'2026年12月 — 2027年1月',7,'Sans',IV)
    txt(c,259,379,'01 / 2027',6,'Latin',IV,'r',.4)
def roll(c):
    w,h=150,392
    rect(c,0,0,w,h,IV);rect(c,0,0,w,106,RED)
    topcode(c,11,13,'NEW YEAR POST',IV,5)
    txt(c,139,14,'2027',8,'Italic',IV,'r')
    line(c,11,19,139,19,GOLD,.5)
    main_title(c,8,59,35)
    txt(c,11,78,'上海 · 西岸梦中心',7.3,'Sans',IV)
    waves(c,11,91,56,3,GOLD,.9,2,2)
    art_stamp(c,12,118,126,94)
    txt(c,12,239,'来邮局做三件事',12.6,'Bold',RED)
    for i,(a,b) in enumerate([('盖一枚章','敲章台'),('寄一张卡','造型邮筒'),('拍一张照','生肖邮票墙')]):
        yy=258+i*25
        line(c,12,yy-7,138,yy-7,LINE,.65)
        txt(c,12,yy+7,str(i+1).zfill(2),7,'Latin',RED)
        txt(c,28,yy+7,a,9,'Bold',INK)
        txt(c,138,yy+7,b,6.4,'Sans',SAGE,'r')
    rect(c,0,339,150,53,RED)
    txt(c,12,361,'2026年12月—2027年1月',7.3,'Bold',IV)
    topcode(c,12,378,'WEST BUND  /  SHANGHAI',IV,3.9)
def badge(c):
    w,h=128,176
    rect(c,0,0,w,h,IV)
    rect(c,0,0,w,101,RED)
    topcode(c,9,14,'WEST BUND',IV,4)
    txt(c,119,15,'2027',8,'Italic',IV,'r')
    line(c,9,21,119,21,GOLD,.55)
    ram(c,15,27,92,IV,RED,GOLD)
    txt(c,10,119,'新年邮局',9,'Bold',RED)
    txt(c,9,146,'工作证',24,'Bold',INK,track=-1)
    line(c,10,152,118,152,LINE,.6)
    txt(c,10,167,'姓名',6.5,'Sans',SAGE);line(c,27,167,80,167,SAGE,.5)
    txt(c,118,166,'STAFF',5.5,'Latin',RED,'r',.4)
def small_circle_icon(c,xx,yy,r=8,col=GOLD):
    circle(c,xx,yy,r,None,col,1)
    for a in range(0,360,45):
        th=math.radians(a);line(c,xx+math.cos(th)*(r-2.4),yy+math.sin(th)*(r-2.4),xx+math.cos(th)*(r-1.1),yy+math.sin(th)*(r-1.1),col,.5)
def mark(c,x,y):
    small_circle_icon(c,x,y,10)
    path(c,[('M',x-4,y+2),('L',x,y-4),('L',x+4,y+2)],s=GOLD,lw=.9)
decs=[('移动邮局','MOBILE POST'),('前往敲章','STAMP'),('祝福投递','POST'),('合影留念','PHOTO'),('逛逛市集','MARKET')]
def shape(i):
    if i==0:return stampPath(186,113,13,8,3.1)
    if i==1:
        pts=[('M',75,0)]
        for a in range(1,145):
            ang=-math.pi/2+2*math.pi*a/144;r=59+(1+math.cos(a*2*math.pi/6))*1.9
            x=75+math.cos(ang)*r;y=62+math.sin(ang)*r
            if a==1:pts=[('M',x,y)]
            else:pts.append(('L',x,y))
        return pts+[('Z',)]
    if i==2:return [('M',0,30),('L',83,0),('L',166,30),('L',166,113),('L',0,113),('Z',)]
    if i==3:return [('M',0,112),('L',0,66),('C',0,30,28,0,65,0),('L',87,0),('C',124,0,152,30,152,66),('L',152,112),('Z',)]
    return [('M',0,0),('L',145,0),('L',183,55),('L',145,110),('L',0,110),('Z',)]
def decal(c,i):
    sh=shape(i);name,en=decs[i]
    fill=[RED,IV,WINE,IV,RED][i];typecol=IV if fill!=IV else RED
    path(c,sh,fill)
    if i==0:
        rect(c,7.8,8,170.4,97,None,GOLD,.85)
        txt(c,16,28,'2027',11,'Italic',IV);txt(c,169,26,'MOBILE POST',5.5,'Latin',IV,'r',.4)
        txt(c,16,64,name,23,'Bold',IV,track=-.9)
        line(c,16,73,170,73,GOLD,.7)
        txt(c,16,92,'新年邮局',8,'Sans',IV);arrow(c,137,88,32,IV)
    elif i==1:
        circle(c,75,61,54,None,RED,1.25);circle(c,75,61,50.5,None,GOLD,.75)
        txt(c,75,39,'WEST BUND',6,'Latin',SAGE,'c',.85)
        txt(c,75,67,name,20,'Bold',RED,'c',-1.0)
        arrow(c,60,84,30,RED)
        txt(c,75,102,'2027',6.5,'Italic',RED,'c')
    elif i==2:
        path(c,[('M',0,30),('L',83,65),('L',166,30)],s=GOLD,lw=1.2)
        path(c,[('M',0,113),('L',53,76)],s=GOLD,lw=.9)
        path(c,[('M',166,113),('L',112,77)],s=GOLD,lw=.9)
        circle(c,83,34,13,RED,GOLD,.8);txt(c,83,36.5,'POST',5,'Latin',IV,'c',.2)
        rect(c,15,60,136,36,WINE)
        txt(c,20,83,name,19.5,'Bold',IV,track=-.9);arrow(c,118,76,28,IV)
        txt(c,83,101,'NEW YEAR MAIL',4.6,'Latin',GOLD,'c',1)
    elif i==3:
        path(c,[('M',6,106),('L',6,66),('C',6,32,31,6,65,6),('L',87,6),('C',121,6,146,32,146,66),('L',146,106),('Z',)],s=RED,lw=1.1)
        waves(c,50,23,52,3,GOLD,.9,3,2)
        txt(c,76,55,name,20,'Bold',RED,'c',-1)
        arrow(c,60,72,32,RED)
        txt(c,76,94,'ZODIAC STAMP WALL',5.3,'Latin',SAGE,'c',.5)
    else:
        path(c,[('M',7,7),('L',141,7),('L',174,55),('L',141,103),('L',7,103),('Z',)],s=GOLD,lw=.9)
        txt(c,16,28,'MARKET',6.2,'Latin',IV,track=.9)
        txt(c,15,61,name,23,'Bold',IV,track=-1.2)
        txt(c,16,87,'新年邮局',8,'Sans',IV)
        arrow(c,125,54,29,IV)
def shadowRect(c,x,y,w,h):
    rect(c,x+2.8,y+3.2,w,h,'#D3C9B9');rect(c,x+1.2,y+1.2,w,h,'#D9D0C0')
def place(c,x,y,sc,draw):
    c.saveState();c.translate(x,y);c.scale(sc,sc);draw(c);c.restoreState()
def render_pdf(name,w,h,draw,scale=3,dest=ROOT,also_png=True):
    pp=dest/(name+'.pdf'); ps=dest/(name+'.png')
    co=canvas.Canvas(str(pp),pagesize=(w,h),pageCompression=1)
    co.setTitle(name)
    co.translate(0,h);co.scale(1,-1);draw(co);co.showPage();co.save()
    if also_png:
        doc=pdfium.PdfDocument(str(pp));pg=doc[0];im=pg.render(scale=scale).to_pil().convert('RGB');im.save(ps);pg.close();doc.close()
def printboard(c):
    rect(c,0,0,780,490,GROUND)
    for x,y,w,h,sc,fn in [(40,28,275,392,1,poster),(374,28,150,392,1,roll),(601,113,128,176,1,badge)]:
        shadowRect(c,x,y,w*sc,h*sc);place(c,x,y,sc,fn)
    labels=[(177.5,443,'活动海报','POSTER'),(449,443,'现场易拉宝','ROLL-UP'),(665,312,'工作人员证','STAFF PASS')]
    for x,y,title,sub in labels:
        txt(c,x,y,title,10,'Bold',INK,'c',.8);txt(c,x,y+12,sub,5.4,'Latin',SAGE,'c',1.2)
def floorboard(c):
    rect(c,0,0,780,490,GROUND)
    lays=[(53,51,1.06,0,186,113),(310,44,1.10,1,150,122),(544,49,1.12,3,152,112),(156,275,1.12,2,166,113),(447,278,1.14,4,183,110)]
    subs=['引向移动邮局餐车','从入口引向敲章台','引向三座造型邮筒','引向生肖邮票合影墙','引向两辆市集花车']
    for x,y,sc,i,w,h in lays:
        c.saveState();c.translate(x+2.4,y+3.4);c.scale(sc,sc);path(c,shape(i),'#D3C9B9');c.restoreState()
        place(c,x,y,sc,lambda cc:decal(cc,i))
        cx=x+w*sc/2;yy=y+h*sc+22
        txt(c,cx,yy,subs[i],9,'Sans',INK,'c',.15)
        txt(c,cx,yy+12,'0%d   /   %s'%([1,2,4,3,5][i],decs[i][1]),5.1,'Latin',SAGE,'c',1)
render_pdf('活动平面物料',780,490,printboard,3)
render_pdf('五款异形导览地贴',780,490,floorboard,3)
for n,w,h,fn in [('海报',275,392,poster),('易拉宝',150,392,roll),('工作证',128,176,badge)]:
    render_pdf(n,w,h,fn,4,dest=FACES,also_png=False)
for i,(w,h) in enumerate([(186,113),(150,124),(166,113),(152,112),(183,110)]):
    render_pdf('地贴'+str([1,2,4,3,5][i])+'-'+decs[i][0],w,h,lambda c,i=i:decal(c,i),5,dest=FACES,also_png=False)
print('ready')
