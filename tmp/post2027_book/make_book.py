from pathlib import Path
import sys, io, re
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader

wd=Path(__file__).resolve().parent
tmp=wd.parent
W,H=1200,738
paper='#FAF6EE'
red='#972C26'
ink='#2F2924'
muted='#766B60'
fine='#D9CFC1'
brass='#856B4A'
for name,fn in [('Body','msyh.ttc'),('Bold','msyhbd.ttc'),('Serif','simsun.ttc')]:
    pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+fn,subfontIndex=0))

# Each plate has its own physical brief and two short design notes.
entries=[
    dict(title='2027 新年邮局',group='整体布展效果',file=wd/'scene.png',kind='cover',
        spec='上海 · 西岸梦中心',spec2='2026 年 12 月—2027 年 1 月',
        para='从红色移动车出发，领取明信片、敲章、合影，再把新年祝福投入邮筒。市集花车设在游线末端。',
        foot='场景中的建筑与江岸景观用于表达活动氛围。'),
    dict(title='布展总平面',group='场地与动线',file=tmp/'post2027_plan'/'布展总平面示意.png',
        spec='五个游览站点',spec2='访客动线与后场补给',
        para='从移动车沿地贴依次前往敲章台、生肖邮票墙、造型邮筒和市集花车。车辆后侧留出独立补给入口。',
        foot='图示为布局建议。入口朝向、设备间距与等候空间需结合现场复尺调整。'),
    dict(title='移动车外观',group='移动邮局',file=wd/'vehicle.png',
        spec='1 辆现有移动车',spec2='整车长 4 × 宽 2 × 高 2.3 m',
        para='依照询价函中右侧近景原车的长窗和铁皮外壳布置红色饰面。窗下的羊纹与西岸岸线组成一枚横向邮票。',
        foot='覆装分缝、车门及轮拱位置按实车放样，窗框与活动部件预留开启空间。'),
    dict(title='车内陈列\n与照明',group='移动邮局',file=wd/'interior.png',
        spec='双侧工作面',spec2='热饮点心与邮品陈列',
        para='按热饮和点心的经营设想，临窗侧安排备餐与交付，对侧用阶梯架展示邮品。顶面线灯和层板补光分别照亮操作台与陈列面。',
        foot='设备、供电和内装净空待经营品类及现车尺寸确认。'),
    dict(title='生肖邮票\n打卡墙',group='互动装置',file=wd/'wall_view.png',
        spec='1 面主题合影墙',spec2='十二生肖邮票',
        para='大幅标题与十二枚原创生肖票面共同构成合影背景。左侧留出人物站位，右侧保留完整票面，远景和近照都有可读的主题。',
        foot='图中为场景效果，完整的十二生肖排列和字样见下一页平面原稿。'),
    dict(title='十二生肖墙面原稿',group='互动装置',file=tmp/'post2027_wall'/'zodiac-wall.png',kind='wide',
        spec='1 套连续墙面画稿',spec2='建议画面宽 4.8 × 高 2.4 m',
        para='左侧为主题与新年邮戳，右侧按鼠至猪的顺序排布十二枚原创生肖票面。',foot='制作前按现场可用墙面和结构分缝复尺。'),
    dict(title='双敲章台',group='互动装置',file=wd/'stamp_tables.png',
        spec='2 张白色木质长条桌',spec2='桌布、座椅与夜间照明',
        para='同款白木长桌与红色桌旗统一桌面。两站分别配帐篷和太阳伞，桌上留出铺放明信片、蘸印及晾印的位置。',
        foot='布置时按两桌朝向安排桌面照明，留出盖章操作与笔具归位的位置。'),
    dict(title='动物造型邮筒',group='互动装置',file=wd/'postboxes.png',
        spec='3 个 · 单体高 1.5 m',spec2='羊、龙、狮子各 1 个',
        para='三款采用同一红色筒身和水平投信口，以顶部的羊角、龙首和醒狮区分。加宽底座容纳配重，使三只邮筒成组陈列。',
        foot='配重、固定方式与检修取信空间按露天点位及制作结构确定。'),
    dict(title='市集花车',group='活动设施',file=wd/'carts.png',
        spec='2 辆装饰花车',spec2='明信片与文创分车陈列',
        para='一辆用红白条纹篷搭配信封饰面，另一辆用朱红篷顶和羊纹邮票。木色层架让两车可并列摆放，也可独立经营。',
        foot='实际饰面、篷顶与台面陈列根据花车实物尺寸调整。'),
    dict(title='落地磁吸板',group='活动设施',file=wd/'magnet.png',
        spec='3 块 · 含展示组件',spec2='每块高 180 × 宽 60 cm',
        para='活动导览、邮品陈列与祝福留言各用一块板。带轮底座便于调整位置，磁吸组件搭配搁板、挂钩和收纳篮换展。',
        foot='总平面中用蓝灰色符号标记三块带轮板的位置。'),
    dict(title='异形导览地贴',group='导览与印刷',file=tmp/'post2027_print'/'五款异形导览地贴.png',
        spec='5 款造型地贴',spec2='沿五个站点设置',
        para='从邮票齿边、邮戳、拱窗、信封与箭头提取五种轮廓。文字提示与箭头共同指引方向，和总平面的五站顺序对应。',
        foot='单枚尺寸、箭头朝向及铺贴位置按实际场地测量确认。'),
    dict(title='陈列与指示\n组件',group='活动设施',file=wd/'accessories.png',
        spec='合计 20 件',spec2='按实际需求分配',
        para='阶梯展示架放置明信片，洞洞板和各类挂钩悬挂小件，展示筐归拢可取用物料。朱红色指示牌标明投递与敲章方向。',
        foot='四类组件共用询价函数量 20 件，具体款式和分项数量由陈列清单确定。'),
    dict(title='活动平面物料',group='导览与印刷',file=tmp/'post2027_print'/'活动平面物料.png',
        spec='三类合计 20 件',spec2='海报、易拉宝、工作证',
        para='海报以羊纹邮票呈现主题，易拉宝承载现场参与步骤，工作证突出人员身份。三种幅面沿用同一套朱红与纸色。',
        foot='各类印量、成品尺寸及工作证个人信息按实际需求确认。'),
]

def width(s,font,size): return pdfmetrics.stringWidth(s,font,size)
def color(value): return HexColor(value)
def text(s,x,y,font,size,fill=ink,align='left'):
    c.setFont(font,size)
    c.setFillColor(color(fill))
    getattr(c,{'left':'drawString','center':'drawCentredString','right':'drawRightString'}[align])(x,H-y,s)
def line(x1,y1,x2,y2,col=fine,sw=.8):
    c.setStrokeColor(color(col));c.setLineWidth(sw);c.line(x1,H-y1,x2,H-y2)
def wrap(s,font,size,maxw):
    words=re.findall(r'[0-9A-Za-z]+(?:\.[0-9]+)?|.',s)
    rows=[]; r=''
    for w in words:
        if w.isspace() and not r: continue
        if width(r+w,font,size)<=maxw:
            r+=w
        elif w in '，。；、！）？：':
            if r and len(r)>1:
                rows.append(r[:-1].rstrip());r=r[-1]+w
            else:r+=w
        else:
            rows.append(r.rstrip());r=w.lstrip()
    if r:rows.append(r)
    return rows
def paragraph(s,x,y,maxw,size=15.2,leading=24,font='Body',fill=ink):
    for row in wrap(s,font,size,maxw):
        text(row,x,y,font,size,fill)
        y+=leading
    return y
def place(f,x0,y0,w,h,photo):
    with Image.open(f) as im:
        im.load()
        iw,ih=im.size
        scale=min(w/iw,h/ih)
        dx,dy=iw*scale,ih*scale
        if photo:
            buf=io.BytesIO()
            im.convert('RGB').save(buf,format='JPEG',quality=92,subsampling=0,optimize=True)
            buf.seek(0); image=ImageReader(buf)
        else:
            image=ImageReader(im.convert('RGB'))
        c.drawImage(image,x0+(w-dx)/2,H-y0-(h+dy)/2,dx,dy)
def running(i,e):
    c.setFillColor(color(paper));c.rect(0,0,W,H,fill=1,stroke=0)
    text('2027 新年邮局',40,40,'Bold',13,red)
    line(147,27,147,42,brass,.8)
    text(e['group'],164,40,'Body',13,muted)
    text('上海 · 西岸梦中心',1160,40,'Body',13,muted,'right')
    line(40,57,1160,57)
    line(40,677,1160,677)
    text('整体布展与物料设计',40,706,'Body',12,muted)
    text(f'{i:02d} / {len(entries):02d}',1160,706,'Bold',13,red,'right')
def plate(i,e,test):
    running(i,e)
    kind=e.get('kind')
    f=e['file']
    if test and not f.exists(): f=wd/'vehicle.png'
    if kind=='wide':
        text(e['title'],40,112,'Bold',32)
        text(e['spec']+'    /    '+e['spec2'],1160,107,'Body',15,brass,'right')
        place(f,40,133,1120,497,False)
        text(e['para']+'  '+e['foot'],600,654,'Body',14,muted,'center')
    else:
        l=40; cw=237
        if kind=='cover':
            text('2027',l,199,'Serif',72,red)
            text('新年邮局',l,258,'Bold',48)
            line(l,289,l+49,289,red,2)
            text(e['spec'],l,334,'Bold',19)
            text(e['spec2'],l,364,'Body',14.6,muted)
            paragraph(e['para'],l,427,cw,16,26)
        else:
            heads=e['title'].split('\n')
            for j,s in enumerate(heads):
                size=min(36,237/max(1,len(s)))
                text(s,l,155+47*j,'Bold',size)
            rule_y=188+(len(heads)-1)*47
            line(l,rule_y,l+45,rule_y,red,2)
            text(e['spec'],l,rule_y+57,'Bold',17.8,red)
            text(e['spec2'],l,rule_y+87,'Body',15.2,muted)
            end=paragraph(e['para'],l,rule_y+153,cw,16.1,26)
            assert end<581,(i,end)
        paragraphs=wrap(e['foot'],'Body',13.2,cw)
        paragraph(e['foot'],l,642-(len(paragraphs)-1)*20,cw,13.2,20,'Body',muted)
        place(f,300,79,860,577,photo=e['file'].parent==wd)
    key=f'plate{i}'
    c.bookmarkPage(key)
    c.addOutlineEntry(e['title'].replace('\n',''),key,level=0)
    c.showPage()

test='--test' in sys.argv
missing=[e['file'].name for e in entries if not e['file'].is_file()]
if not test and missing: raise SystemExit('Missing: '+', '.join(missing))
dest=wd/('draft-qa.pdf' if test else '2027新年邮局全套设计图.pdf')
c=canvas.Canvas(str(dest),pagesize=(W,H),pageCompression=1)
c.setTitle('2027新年邮局全套设计图')
c.setSubject('上海西岸梦中心 2026年12月—2027年1月 整体布展与物料设计')
c.setAuthor('2027新年邮局设计方案')
for n,e in enumerate(entries,1): plate(n,e,test)
c.save()
reader=PdfReader(dest)
assert len(reader.pages)==13
for i,(pg,e) in enumerate(zip(reader.pages,entries),1):
    tx=pg.extract_text().replace('\n','')
    assert str(i).zfill(2)+' / 13' in tx,(i,tx)
    assert ('新年邮局' if i==1 else e['title'].replace('\n','')) in tx,(i,tx)
print(str(dest),dest.stat().st_size)
