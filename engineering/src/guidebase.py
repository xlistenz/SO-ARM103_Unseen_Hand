"""UH02H fabrication guide • vector annotations, data-driven tables and projected CAD.
Run from the root of a release. Use --preview to keep renderings in UH_TEMP.
"""
import csv,hashlib,io,math,os,json,re,sys,shutil,unicodedata
from pathlib import Path
from collections import Counter
from functools import lru_cache
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4,landscape
from PIL import Image
import numpy as np
W,H=landscape(A4)
L=33;R=W-33;B=R-L
S=Path('01_inputs');M=Path('02_mechanism');A=Path('03_analysis');C=Path('04_cad');P=Path('05_bambu')
IMG=C/'illustrations'
TEMP=Path(os.environ.get('UH_TEMP','cache')).absolute()
D=TEMP/'guide';D.mkdir(exist_ok=True,parents=True)
FONTS=Path(os.environ.get('WINDIR',r'C:\Windows'))/'Fonts'
for f,file in [('J','msjh.ttc'),('JB','msjhbd.ttc'),('M','consola.ttf'),('MB','consolab.ttf'),('E','seguisb.ttf'),('ER','segoeui.ttf')]:
 pdfmetrics.registerFont(TTFont(f,str(FONTS/file)))
def publish_pdf(source,name):
 release=Path.cwd().resolve()
 if release.parts[-4:]!=('output','SO101_PETG','runs','v02'):return
 dest=release.parents[2]/'pdf'
 dest.mkdir(exist_ok=True)
 shutil.copyfile(source,dest/name)
def read(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def csvread(f):
 with Path(f).open(encoding='utf-8-sig',newline='') as file:return list(csv.DictReader(file))
def duration(sec):
 n=round(float(sec)/60);return f'{n//60:02d} h {n%60:02d} m'
def fnum(v,d=2):return f'{float(v):.{d}f}'
def pct(v,d=1):return f'{float(v)*100:.{d}f}%'
def fn(v):return fnum(v,1)
def short(v):return fnum(v,2)
def fontw(t,sz=10,font='J'):return pdfmetrics.stringWidth(str(t),font,sz)
def cval(c):return HexColor('#'+c.lstrip('#'))
deeps='0E2D41';ink='142F41';body='244356';mut='49677A';pale='ECF3F5';edge='CFDEE4';faint='F4F8F9';white='FFFFFF'
sea='006D65';mint='55BAA5';ice='E2F3EE';blue='15618B';sky='E4F2FA';vio='6753A6';lav='F1ECFB';rus='974110';org='DF722F';sand='FFF0DE';gold='F8B65D';red='9D392F';pink='FBE9E5'
COL={'A':sea,'B':blue,'C':vio,'D':rus,'E':sea,'F':blue,'G':vio,'H':rus,'I':sea}
SECTIONS={'A':('製作起點','START'),'B':('列印與試配','PRINT'),'C':('雙臂組裝','ARMS'),'D':('平行夾爪','GRIPPER'),'E':('藏線與相機','CABLES'),'F':('拓樸與結構','STRUCTURE'),'G':('負載與取放','MOTION'),'H':('校正與驗收','TEST'),'I':('檔案與出處','REFERENCES')}
cover='cover'
def normalize(s):
 return str(s).translate(str.maketrans({'−':'-','→':'→','–':'-','—':'-','‑':'-','≥':'≧','≤':'≦','∶':'∶','…':'…','×':'×','／':'／','²':'²','³':'³','µ':'μ','≈':'約'}))
@lru_cache(maxsize=3500)
def split(s,width,size,font):
 out=[]
 for paragraph in normalize(s).split('\n'):
  # Keep Latin units, numeric codes, part letters and full-width punctuation together.
  tokens=re.findall(r"[a-zA-Z0-9_Ø°×±+\-./%·]+|.",paragraph)
  curr=''
  for item in tokens:
   if (item in '，。；：、？！）］】》」』％°，．！' and curr) or fontw(curr+item,size,font)<=width+.1:
    curr+=item
   else:
    carry=''
    if curr and curr[-1] in '（【「『《[':curr,carry=curr[:-1],curr[-1]
    out.append(curr.rstrip());curr=carry+item.lstrip()
  out.append(curr.rstrip())
 return tuple(out)
@lru_cache(None)
def image_path(name):
 name=str(name)
 if name.startswith('!'):return Path(name[1:])
 if name.startswith('@'):return IMG/'installation'/(name[1:]+'.png')
 if name.startswith('$'):
  f=TEMP/'webtest'/(name[1:]+'.png')
  return f if f.is_file() else IMG/'analysis'/(name[1:]+'.png')
 return IMG/(name+'.png')
@lru_cache(None)
def source_info(filename):
 with Image.open(filename) as im:return im.size
@lru_cache(None)
def projected(path):
 file=Path(path).with_suffix('.json')
 return read(file).get('parts',{}) if file.is_file() else {}
def cache_jpeg(file,w,h,bg='FFFFFF',quality=94):
 k=hashlib.sha256(str((str(file),file.stat().st_mtime_ns,int(w),int(h),bg,quality)).encode()).hexdigest()
 out=D/('img_'+k[:24]+'.jpg')
 if not out.is_file():
  with Image.open(file) as im:
   im.thumbnail((int(w),int(h)),Image.Resampling.LANCZOS)
   if im.mode=='RGBA':
    back=Image.new('RGB',im.size,'#'+bg)
    back.paste(im,mask=im.getchannel('A'));im=back
   im.convert('RGB').save(out,'JPEG',quality=quality,subsampling=0,optimize=True)
 return str(out)
def tag(f):return f'UH02H / {str(f).upper()}'
class Plate:
 def __init__(self,file,x,y,w,h):
  self.x,self.y,self.w,self.h=x,y,w,h;self.file=file;self.parts=projected(file)
 def at(self,item):
  s=self.parts[item]['pos'] if isinstance(item,str) else item
  return self.x+self.w*s[0],self.y+self.h*s[1]
class Guide:
 def __init__(self,path,book=None):
  self.path=Path(path);self.book=book or {};self.meta={};self.n=0;self.titles=[];self.problems=[];self.allchars=set();self.dry=book is None
  self.c=canvas.Canvas(str(path) if not self.dry else io.BytesIO(),pagesize=(W,H),pageCompression=1,lang='zh-TW')
  self.c.setTitle('不可視之手 | UH02H 雙臂製作與驗證手冊')
  self.c.setAuthor('不可視之手 · UH02H')
  self.c.setSubject('SO-101 與 SO-102 機構改造、一般 PETG 製作及數位驗算')
  self.c.setCreator('UH02H · CadQuery / Bambu Studio / ReportLab')
  self.c.setViewerPreference('DisplayDocTitle','true');self.c.showOutline()
 def warn(self,*msg):
  if not self.dry:self.problems.append((self.id,*msg))
 def text(self,x,y,s,size=10.5,color=ink,font='J',align='l',maxw=None):
  s=normalize(s);z=fontw(s,size,font);sz=size
  if maxw and z>maxw:
   sz=size*maxw/z;z=maxw
   if sz<min(8,size*.87) or sz<size*.76:self.warn('small',round(sz,1),round(size,1),s[:100])
  if self.dry:return z
  left=x if align=='l' else x-z if align=='r' else x-z/2
  if left<-1 or left+z>W+.5 or y<0 or y+sz>H+.5:self.warn('out',left,y,z,s[:40])
  self.allchars.update((font,ch) for ch in s if ch not in '\n\t ')
  self.c.setFont(font,sz);self.c.setFillColor(cval(color));self.c.drawString(left,H-y-sz*.878,s)
  return z
 def h(self,x,y,s,w=None,color=None,size=13.5):self.text(x,y,s,size,color or self.accent,'JB',maxw=w)
 def label(self,x,y,s,color=None,size=9):self.text(x,y,s,size,color or self.accent,'MB')
 def para(self,x,y,w,s,sz=10.5,leading=None,col=body,bold=False,limit=None):
  font='JB' if bold else 'J';leading=leading or sz*1.6
  lines=split(s,float(w),float(sz),font)
  if limit is not None and len(lines)>limit:self.warn('wrap',len(lines),limit,s[:34])
  for i,t in enumerate(lines):self.text(x,y+i*leading,t,sz,col,font,maxw=w+.5)
  return y+leading*len(lines)
 def line(self,x,y,xx,yy,col=edge,sw=.7,dotted=None):
  if self.dry:return
  c=self.c;c.setStrokeColor(cval(col));c.setLineWidth(sw)
  if dotted:c.setDash(*dotted)
  c.line(x,H-y,xx,H-yy)
  if dotted:c.setDash()
 def rect(self,x,y,w,h,fill=faint,r=0,stroke=None,sw=.6):
  if self.dry:return
  c=self.c
  if fill:c.setFillColor(cval(fill))
  if stroke:c.setStrokeColor(cval(stroke));c.setLineWidth(sw)
  args=[x,H-y-h,w,h];fun=c.rect
  if r:fun=c.roundRect;args.append(r)
  fun(*args,fill=int(bool(fill)),stroke=int(bool(stroke)))
 def dot(self,x,y,r,fill,stroke=None,sw=.7):
  if self.dry:return
  c=self.c
  if fill:c.setFillColor(cval(fill))
  if stroke:c.setStrokeColor(cval(stroke));c.setLineWidth(sw)
  c.circle(x,H-y,r,fill=int(bool(fill)),stroke=int(bool(stroke)))
 def poly(self,xy,fill=None,stroke=None,sw=.8,close=True):
  if self.dry:return
  c=self.c;path=c.beginPath();path.moveTo(xy[0][0],H-xy[0][1])
  for x,y in xy[1:]:path.lineTo(x,H-y)
  if close:path.close()
  if fill:c.setFillColor(cval(fill))
  if stroke:c.setStrokeColor(cval(stroke));c.setLineWidth(sw)
  c.drawPath(path,stroke=int(bool(stroke)),fill=int(bool(fill)))
 def arrow(self,x,y,xx,yy,col=None,sw=1.3,size=5,both=False):
  col=col or self.accent;self.line(x,y,xx,yy,col,sw);a=math.atan2(yy-y,xx-x)
  for b,u,v in [(a,xx,yy)]+([(a+math.pi,x,y)] if both else []):
   self.poly([(u,v)]+[(u-size*math.cos(b+d),v-size*math.sin(b+d)) for d in [-.46,.46]],col)
 def link(self,key,x,y,w,h):
  if self.dry:return
  if key.startswith('https://'):self.c.linkURL(key,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
  elif key in self.book:self.c.linkRect('',key,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
  else:self.warn('bad link',key)
 def see(self,key,x,y,text='詳見',align='r',col=None):
  n=self.book.get(key,(0,))[0];st=text+'  '+str(n).zfill(2)+' →'
  w=self.text(x,y,st,9.2,col or self.accent,'JB',align)
  self.link(key,x-w if align=='r' else x,y-3,w,18)
 def logo(self,x,y,k=1,col=sea):
  o=[(0,23),(14,23),(11,18),(5,18),(0,23)]
  self.poly([(x+a*k,y+b*k) for a,b in o],None,col,k*1.45)
  for a,b,c,d in [(7,18,7,9),(11,4,18,8),(10,8,16,12),(18,14,17,18),(17,18,21,21),(20,14,22,17),(22,17,25,16)]:
   self.line(x+a*k,y+b*k,x+c*k,y+d*k,col,1.5*k)
  for a,b,r in [(7,6,3.3),(19,11,2.9)]:self.dot(x+a*k,y+b*k,r*k,None,col,1.4*k)
 def begin(self,key,sec,title):
  if self.n and not self.dry:self.c.showPage()
  self.n+=1;self.id=key;self.section=sec;self.accent=COL[sec]
  assert key not in self.meta,key
  self.meta[key]=(self.n,title,sec)
  if self.dry:return
  first=sec not in self.titles
  if first:
   self.c.bookmarkPage('ch'+sec);self.c.addOutlineEntry(sec+'    '+SECTIONS[sec][0],'ch'+sec,0,False);self.titles.append(sec)
  self.c.bookmarkPage(key);self.c.addOutlineEntry(f'{self.n:02}   '+title,key,1,False)
 def page(self,key,sec,title,deck='',source=''):
  self.begin(key,sec,title)
  c=self.accent
  self.logo(L,15,.72,c)
  self.text(L+26,18,'不可視之手',10.3,ink,'JB');self.text(L+97,19,'UH02H   /   01',9.5,mut,'MB')
  self.text(R,17.7,sec+'   /   '+SECTIONS[sec][0]+'     '+SECTIONS[sec][1],10.2,c,'JB','r')
  self.line(L,41,R,41,edge,.7);self.rect(L,40.2,46,2,c)
  self.text(L,52,title,23,ink,'JB',maxw=B)
  if deck:self.text(L,86,deck,10.9,body,'J',maxw=B)
  self.line(L,554,R,554,edge,.8)
  self.text(L,565,'回目錄',8.8,c,'JB');self.link('contents',L,560,48,20)
  self.text(L+59,565,source or 'UH02H    /    一般 PETG    /    數位試製版，實際配合與載重待驗',8.35,mut,'M' if source.isascii() and source else 'J',maxw=B-143)
  self.text(R,562.8,f'{self.n:02d}  /  {len(self.book):02d}',11,c,'MB','r')
 def fig(self,name,x,y,w,h,bg=None,rad=0,align='c',cover=False,pad=0,dpi=190):
  p=image_path(name);iw,ih=source_info(p)
  if bg:self.rect(x,y,w,h,bg,rad)
  x+=pad;y+=pad;w-=2*pad;h-=2*pad
  q=(max if cover else min)(w/iw,h/ih);ww=iw*q;hh=ih*q
  xp=x if align=='l' else x+w-ww if align=='r' else x+(w-ww)/2
  yp=y if align=='t' else y+h-hh if align=='b' else y+(h-hh)/2
  if not self.dry:
   f=cache_jpeg(p,ww*dpi/72,hh*dpi/72,bg or white)
   self.c.saveState()
   if cover or rad:
    clip=self.c.beginPath()
    if rad:clip.roundRect(x,H-y-h,w,h,rad)
    else:clip.rect(x,H-y-h,w,h)
    self.c.clipPath(clip,stroke=0,fill=0)
   self.c.drawImage(f,xp,H-yp-hh,ww,hh)
   self.c.restoreState()
  return Plate(p,xp,yp,ww,hh)
 def tag(self,x,y,s,col=None,sz=9,fill=None,align='l'):
  c=col or self.accent;w=fontw(s,sz,'JB')+15
  if align=='r':x-=w
  if align=='c':x-=w*.5
  self.rect(x,y,w,sz+9,fill or c,3)
  self.text(x+w/2,y+3.5,s,sz,c if fill else white,'JB','c');return w
 def callout(self,plate,key,label,x,y,side='l',col=None,sz=9):
  px,py=plate.at(key);cc=col or self.accent
  wd=fontw(label,sz,'JB')+15;h=sz+9
  xb=x if side=='l' else x-wd if side=='r' else x-wd*.5
  xx=min(max(px,xb+1.),xb+wd-1);yy=y+h/2
  self.line(xx,yy,px,py,white,2.45);self.line(xx,yy,px,py,cc,.8);self.dot(px,py,2.3,cc,white,.9)
  self.tag(xb,y,label,cc,sz)
 def caption(self,x,y,w,s,sz=9.2):self.text(x+w/2,y,s,sz,mut,'J','c',w)
 def band(self,x,y,w,h,title,s,theme='info',sz=10.3):
  fg,bg={'info':(sea,ice),'warn':(rus,sand),'error':(red,pink),'blue':(blue,sky),'vio':(vio,lav),'grey':(ink,pale)}[theme]
  self.rect(x,y,w,h,bg,5);self.rect(x,y+6,2.6,h-12,fg)
  if title:self.h(x+13,y+9,title,w-26,fg,11.7)
  top=y+(29 if title else 10);foot=self.para(x+13,top,w-26,s,sz,sz*1.5,body)
  if foot>y+h+1:self.warn('band over',round(foot-y-h,2),title)
 def fact(self,x,y,w,title,txt,sz=10.5,col=None):
  self.h(x,y,title,w,col,12.6);return self.para(x,y+21,w,txt,sz,sz*1.56)
 def stats(self,x,y,w,items,h=61):
  ww=w/len(items);self.rect(x,y,w,h,faint,5)
  for j,row in enumerate(items):
   text,val,*extras=row;col=extras[0] if extras else self.accent
   xx=x+j*ww
   if j:self.line(xx,y+10,xx,y+h-10,edge)
   self.text(xx+13,y+9,text,9.7,mut,'JB',maxw=ww-22)
   self.text(xx+12,y+25,val,18,col,'MB' if str(val).isascii() else 'JB',maxw=ww-22)
 def table(self,x,y,widths,head,rows,rh=24,sz=9.8,align='',codes=(),high=(),auto=False,first=False):
  w=sum(widths);ht=24
  def textcells(cells,yy,hh,header=False,pick=False):
   xx=x
   if len(cells)!=len(widths):raise ValueError(cells)
   for j,(s,ww) in enumerate(zip(cells,widths)):
    a=align[j] if j<len(align) else 'l'
    k=xx+7 if a=='l' else xx+ww-7 if a=='r' else xx+ww/2
    f='JB' if header else 'MB' if j in codes and pick else 'M' if j in codes else 'JB' if pick or (first and j==0) else 'J'
    color=white if header else self.accent if pick else ink if j==0 else body
    fs=min(9.6,sz) if header else sz
    ls=split(s,ww-13,fs,f) if auto and not header else str(s).split('\n')
    if hh<fs*1.3*len(ls):self.warn('table over',s)
    top=yy+(hh-fs*(1.+(len(ls)-1)*1.35))*.5-1
    for ii,line in enumerate(ls):self.text(k,top+ii*fs*1.35,line,fs,color,f,a,ww-13)
    xx+=ww
  if head:
   self.rect(x,y,w,ht,deeps,3);self.rect(x,y+ht/2,w,ht/2,deeps)
   textcells(head,y,ht,True);y+=ht
  for i,row in enumerate(rows):
   ht=rh[i] if isinstance(rh,list) else rh
   active=i in high
   if i%2==0 or active:self.rect(x,y,w,ht,ice if active else faint)
   textcells(row,y,ht,pick=active);y+=ht
   self.line(x,y,x+w,y,edge,.4)
  return y
 def finish(self):
  if not self.dry:
   self.c.save()
   missing=[(f,ch) for f,ch in sorted(self.allchars) if not pdfmetrics.getFont(f).face.charToGlyph.get(ord(ch))]
   print('glyphs',missing,'issues',len(self.problems),flush=True)
   for msg in self.problems[:62]:print(msg,flush=True)
   (D/'guidecheck.json').write_text(json.dumps(dict(pages=self.meta,errors=self.problems,glyphs=missing),ensure_ascii=False,indent=1),encoding='utf8')
   print('pages',self.n,'MB',round(self.path.stat().st_size/1.e6,3),self.path,flush=True)
  return self.meta
