import os, collections, struct, re, sys
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw,ImageFont
inp=Path(sys.argv[1]); out=Path(sys.argv[2]); raw=inp.read_bytes()
u32=lambda b,i:struct.unpack_from('<I',b,i)[0]
u16=lambda b,i:struct.unpack_from('<H',b,i)[0]
s=2**u16(raw,30)
sec=lambda a:raw[(a+1)*s:(a+2)*s]
fatids=[a for a in struct.unpack_from('<109I',raw,76) if a<0xFFFFFFF0]
n=u32(raw,68)
while n<0xFFFFFFF0:
 seq=struct.unpack('<%dI'%(s//4),sec(n))
 fatids.extend(a for a in seq[:-1] if a<0xFFFFFFF0);n=seq[-1]
fat=struct.unpack('<%dI'%(len(fatids)*s//4),b''.join(sec(a) for a in fatids))
def stream(n):
 arr=[];seen=set()
 while n<0xFFFFFFF0 and n not in seen:
  seen.add(n);arr.append(sec(n));n=fat[n]
 return b''.join(arr)
dirs=stream(u32(raw,48)); pictures=[]
for i in range(0,len(dirs),128):
 e=dirs[i:i+128];name=e[:max(0,u16(e,64)-2)].decode('utf-16-le','ignore');size=u32(e,120)
 if size<4096 or e[66]!=2:continue
 dat=stream(u32(e,116))[:size]
 print(repr(name),size)
 for m in re.finditer(b'\xff\xd8\xff|\x89PNG\r\n\x1a\n|GIF8[79]a',dat):
  start=m.start()
  try:
   if dat[start]==255:end=dat.index(b'\xff\xd9',start+3)+2;ext='.jpg'
   elif dat[start]==137:end=dat.index(b'IEND',start+8)+8;ext='.png'
   else:continue
   img=Image.open(BytesIO(dat[start:end]));img.load()
   if min(img.size)<55:continue
   lab='ref_%02d'%(len(pictures)+1)
   (out/(lab+ext)).write_bytes(dat[start:end]);pictures.append((lab,img.copy(),img.size,start,ext))
  except Exception as ex: pass
print([(p[0],p[2],p[3],p[4]) for p in pictures])
for k in range(0,len(pictures),16):
 group=pictures[k:k+16];c=4;w,h=300,218
 sheet=Image.new('RGB',(w*c,h*((len(group)+c-1)//c)),(240,240,240));d=ImageDraw.Draw(sheet)
 for j,(label,im,size,start,ext) in enumerate(group):
  x=j%c*w;y=j//c*h
  im.thumbnail((w-12,h-30));im=im.convert('RGB');sheet.paste(im,(x+(w-im.width)//2,y+4))
  d.text((x+7,y+h-23),label+'  '+str(size),fill='black')
 sheet.save(out/('sheet_%02d.jpg'%(k//16+1)),quality=86)
