from html import escape
from pathlib import Path
import math

out = Path(__file__).resolve().parent
svg = []
p = svg.append
W, H = 1600, 1000
ink, red, brass = '#382F2A', '#A72821', '#956A41'
bg, paper, pale, fine = '#F6F0E6', '#FCF9F3', '#EADDCB', '#D7C9B7'
blue = '#5F7070'

def rect(x,y,w,h,fill='none',stroke='none',sw=1,rx=0,extra=''):
    p(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
def line(x1,y1,x2,y2,color=ink,w=1,extra=''):
    p(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" {extra}/>')
def path(d,fill='none',color=ink,w=1,extra=''):
    p(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')
def circ(x,y,r,fill='none',stroke='none',sw=1):
    p(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def txt(x,y,s,sz=21,color=ink,bold=False,anchor='start',ls=0):
    p(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-family="Microsoft YaHei, SimHei, sans-serif" font-size="{sz}" font-weight="{700 if bold else 400}" letter-spacing="{ls}">{escape(s)}</text>')
def poly(points,fill,color='none',sw=1):
    vals=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
    p(f'<polygon points="{vals}" fill="{fill}" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"/>')
def node(x,y,num,r=20):
    # Die-cut, soft-corner postage stamp marker.
    n=56
    poly([(x+(r+(2 if i%4 in (1,2) else -.8))*math.cos(i*2*math.pi/n),
           y+(r+(2 if i%4 in (1,2) else -.8))*math.sin(i*2*math.pi/n)) for i in range(n)],red)
    circ(x,y,r-4,'none','#E9BDB0',.8)
    txt(x,y+r*.30,f'{num:02}',r*.85,'#FFFFFF',True,'middle')
def arrow(x,y,rot=0,c=red):
    p(f'<g transform="translate({x} {y}) rotate({rot})">')
    path('M -6 -5 L 0 0 L -6 5', 'none',c,2.5)
    p('</g>')
def magnetic(x,y):
    # Physical depth and side feet are exaggerated for recognition.
    for dx in (-13,13):
        rect(x+dx-2.7,y-8,5.4,16,paper,blue,1.5,1)
        circ(x+dx,y-8,2.4,blue); circ(x+dx,y+8,2.4,blue)
    rect(x-21,y-2.5,42,5,blue,blue,1,1.3)
def cart(x,y):
    rect(x-59,y-31,118,62,'#E9D5B8',brass,2.3,5)
    rect(x-49,y-24,98,43,'#FAF2E2',brass,1.2,3)
    rect(x-59,y+16,118,15,'#FAF1DE',brass,1.2)
    for i in range(8):
        rect(x-58+i*14.6,y+16,7.3,14.5,'#C96E53')
    for dx in (-39,39):
        rect(x+dx-8,y+31,16,5,ink,ink,1,1.6)
    line(x+59,y-12,x+72,y-12,brass,3)
    line(x+59,y+12,x+72,y+12,brass,3)
    line(x+72,y-12,x+72,y+12,ink,3)
    for j in range(3):
        rect(x-40+j*28,y-17,20,22,'#EBCBC0' if j%2==0 else '#DCC59F',brass,.8,1)
def chair(x,y):
    rect(x-8,y-5,16,10,'#E8D8BC',brass,1,2)
    line(x-7,y+7,x+7,y+7,brass,1.6)
def table(x,y):
    for dx in (-32,0,32):
        chair(x+dx,y+25); chair(x+dx,y-26)
    rect(x-51,y-15,102,30,'#FFFFFA',brass,1.7,2.5)
    for dx in (-21,20):
        rect(x+dx-5,y-3,10,7,'#D6BDA5',brass,.8,1)
    line(x-10,y-13,x-10,y+14,'#C58063',2)
def postbox(x,y,name):
    rect(x-22,y-22,44,44,'#EFDFCC',brass,1.5,5)
    circ(x,y,17,'#B4483C',red,1.8)
    rect(x-8,y+3,16,2.5,'#F9ECCF',rx=1)
    arc='M %s %s Q %s %s %s %s' %(x-9,y-6,x,y-16,x+9,y-6)
    path(arc,'none','#EBCB9F',1.5)
    txt(x,y+55,name,20,ink,True,'middle')

p(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
p('<title>2027新年邮局｜西岸梦中心布展总平面示意</title>')
p('<desc>访客由左进入，依次经过移动车、敲章、拍照、投信及市集。后场补给有独立入口。设备位置与场界均为布展概念。</desc>')
rect(0,0,W,H,bg)
rect(27,28,1159,944,paper,fine,1.2,15)
line(1208,48,1208,949,fine,1.2)
# Visual field with three gently shaded furnishing zones, separated by a continuous public aisle.
rect(61,131,374,273,'#F3E7D8',rx=12)
rect(451,131,388,273,'#F3E7D8',rx=12)
rect(854,131,299,273,'#F3E7D8',rx=12)
rect(223,654,524,174,'#F3E7D8',rx=12)
rect(780,654,373,174,'#F3E7D8',rx=12)
# Backstage, kept clear of the visitor entrance.
txt(68,86,'后场补给入口',19,blue,True)
path('M 208 79 H 262 Q 278 79 278 96 V 165','none',blue,2.25,'stroke-dasharray="6 6"')
arrow(278,161,90,blue)
txt(323,87,'车辆后侧补给',17,blue)
# Truck: mono-axle existing mobile vehicle's schematic plan, no assumptions about engine or hitch.
rect(95,184,302,124,'#E0C4AB',brass,1.3,12)
rect(91,176,302,124,'#AC3B31',red,2.5,12)
rect(105,188,274,100,'none','#D99178',1.2,6)
for dx in (135,338):
    rect(dx,171,24,5,ink,rx=1)
    rect(dx,299,24,5,ink,rx=1)
txt(243,230,'移动邮局车',26,'#FFF4DE',True,'middle')
txt(243,260,'4.0 × 2.0 m',20,'#F4D7BC',False,'middle')
path('M 116 302 H 361 L 353 331 H 124 Z','#ECD3AD',brass,1.4)
line(125,326,352,326,'#BC7759',2)
txt(241,368,'售卖窗口',20,ink,False,'middle')
# Two stamp tables and the tent/parasol canopy footprints.
txt(646,177,'敲章台',25,ink,True,'middle')
rect(474,205,162,125,'#F8EFDB',brass,1.4,2)
for ax,ay in [(474,205),(636,205),(474,330),(636,330)]:
    line(ax,ay,555,267,'#C5AB88',1)
    circ(ax,ay,3,brass)
table(555,267)
cx,cy=737,267
points=[(cx+65*math.cos(math.pi*(i+.5)/4),cy+65*math.sin(math.pi*(i+.5)/4)) for i in range(8)]
poly(points,'#F6E8D0',brass,1.5)
for ax,ay in points:
    line(ax,ay,cx,cy,'#C3AA87',1)
table(cx,cy)
txt(555,368,'帐篷桌',19,ink,False,'middle')
txt(737,368,'阳伞桌',19,ink,False,'middle')
# Photo wall top view and photographic standing positions.
txt(1004,178,'生肖邮票打卡墙',24,ink,True,'middle')
rect(879,215,250,15,'#AA4538',red,1.5,3)
for dx in range(890,1127,13):
    circ(dx,215,2.4,'#F3E7D8')
for dx in (903,1105):
    rect(dx-8,230,16,8,brass,rx=1)
path('M 939 293 H 1068','none',brass,1.4,'stroke-dasharray="5 5"')
txt(1004,282,'合影站位',18,brass,False,'middle')
path('M 974 326 l 30 -29 l 30 29','none','#C4A283',1.4,'stroke-dasharray="4 5"')
rect(991,333,26,15,'#FCF9F3',brass,1.5,3)
rect(998,330,10,4,'#FCF9F3',brass,1,1)
circ(1004,341,4,'none',brass,1.3)
txt(1004,376,'拍摄位',17,brass,False,'middle')
# Visitor loop.
path('M 56 495 H 104 Q 124 495 134 476 L 150 446 Q 158 431 177 431 H 1057 Q 1109 431 1109 483 V 531 Q 1109 588 1049 588 H 136 Q 108 588 96 612 L 85 630 Q 77 643 56 643','none','#DBA092',3)
for x,y,angle in [(111,491,-25),(422,431,0),(826,431,0),(1109,511,90),(749,588,180),(314,588,180),(92,620,120)]:
    arrow(x,y,angle)
for x,y,n in [(240,431,1),(645,431,2),(1002,431,3),(972,588,4),(490,588,5)]:
    node(x,y,n)
txt(68,540,'入场',19,red,True)
txt(66,683,'离场',19,red,True)
# Three wheeled boards logically placed off the curves; signage is perpendicular to route.
for x,lab in [(231,'活动导览'),(622,'邮品陈列'),(937,'祝福留言')]:
    magnetic(x,514)
    txt(x+35,521,lab,17,blue)
# Two market carts.
txt(255,694,'市集花车',23,ink,True)
cart(433,747); cart(622,747)
# Three outdoor postboxes.
txt(810,694,'室外配重邮筒',23,ink,True)
for ix,name in enumerate(['羊','龙','狮']):
    postbox(851+ix*112,741,name)
# Footer traces.
line(63,862,1150,862,fine,1)
txt(65,907,'布置依据',18,brass,True)
txt(175,907,'车辆营业面朝向访客，打卡拍摄位与寄信等候区分开。',20,ink)
txt(175,942,'按现场复尺调整间距、入口方向和后场位置。',17,'#776A60')
# Right-hand legend and reading sequence.
txt(1245,103,'游览动线',32,ink,True)
line(1246,124,1544,124,brass,1.2)
steps=[
    ('移动邮局车','点单取餐，领取明信片'),
    ('敲章台','选章并完成盖印'),
    ('生肖邮票墙','在邮票墙前合影'),
    ('造型邮筒','选择羊、龙或狮子投递'),
    ('市集花车','浏览市集后离场'),
]
for i,(head,sub) in enumerate(steps):
    y=187+i*92
    node(1269,y-4,i+1,17)
    txt(1305,y,head,23,ink,True)
    txt(1305,y+30,sub,17,'#79695C')
txt(1245,685,'图例',25,ink,True)
line(1246,705,1544,705,fine,1)
line(1248,751,1286,751,'#DBA092',3); arrow(1284,751)
txt(1307,758,'访客行走方向',18)
line(1248,793,1286,793,blue,2,'stroke-dasharray="5 5"'); arrow(1284,793,0,blue)
txt(1307,800,'后场补给动线',18)
magnetic(1266,835)
txt(1307,842,'带轮磁吸板',18)
txt(1307,870,'板面高 180 × 宽 60 cm',15,'#79695C')
node(1267,915,1,14)
txt(1307,921,'造型地贴，共 5 处',18)
p('</svg>')
(out/'布展总平面示意.svg').write_text('\n'.join(svg), encoding='utf-8')
