from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
import shutil
root=Path(r"D:\demo\agent")
tmp=root/"tmp"
book=tmp/"post2027_book"
out=root/"2027新年邮局-全套设计图"
out.mkdir(exist_ok=True)
if (out/"设计单图与矢量稿.zip").exists():
    raise FileExistsError("Output archive already exists")
plates=[
 ("01-整体布展效果",book/"scene.png"),
 ("02-布展总平面与游览动线",tmp/"post2027_plan/布展总平面示意.png"),
 ("03-现有移动车外观改装",book/"vehicle.png"),
 ("04-移动车内部与照明",book/"interior.png"),
 ("05-生肖邮票打卡墙场景",book/"wall_view.png"),
 ("06-十二生肖邮票墙正面图",tmp/"post2027_wall/zodiac-wall.png"),
 ("07-双敲章台与遮蔽照明",book/"stamp_tables.png"),
 ("08-羊龙狮造型邮筒",book/"postboxes.png"),
 ("09-明信片与文创市集花车",book/"carts.png"),
 ("10-三组带轮磁吸板",book/"magnet.png"),
 ("11-五款异形导览地贴",tmp/"post2027_print/五款异形导览地贴.png"),
 ("12-展示架挂钩展示筐与指示牌",book/"accessories.png"),
 ("13-海报易拉宝与工作证",tmp/"post2027_print/活动平面物料.png"),
]
with ZipFile(out/"设计单图与矢量稿.zip","w",compression=ZIP_DEFLATED,compresslevel=5) as z:
    for title,src in plates:
        with Image.open(src) as im:
            print(title,im.size)
            im.verify()
        z.write(src,"高清设计单图/"+title+".png")
    z.write(tmp/"post2027_wall/zodiac-wall.svg","矢量稿/十二生肖邮票墙.svg")
    z.write(tmp/"post2027_plan/布展总平面示意.svg","矢量稿/布展总平面示意.svg")
    for f in sorted((tmp/"post2027_print/单件矢量稿").glob("*.pdf")):
        z.write(f,"矢量稿/"+f.name)
with ZipFile(out/"设计单图与矢量稿.zip") as z:
    assert len(z.namelist())==23 and z.testzip() is None
shutil.copyfile(book/"scene.png",out/"整体布展效果.png")
print("23 archive members verified")
