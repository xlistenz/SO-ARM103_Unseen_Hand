"""Dimensioning and even-odd closed CAD sections for the UH01 technical diagrams."""
from guidebase import *
COLORS={
 'F60':('F7BC8D','A95B2B'),'F62R':('F6AE75',rus),'F62L':('F6AE75',rus),
 'F63R':('8FD6C3',sea),'F63L':('8CC7E6',blue),'F64R':('8A6DAE','634780'),
 'F65R':('FFE2A1','B97724'),'F61':('FFCE7E','AB6423'),
 'bearing1':('CFDCE5','455D70'),'bearing2':('CFDCE5','455D70'),
 'F6horn':('99BFD9','42657D'),'F6screw':('68859A',ink),'bearing_bolt-18':('708A9B',ink),
 'rail1':('C7D8E0',mut),'rail2':('C7D8E0',mut),
 'F22':('7C96AC','324C67'),'F24':('84C7E1','2B6480'),'F20':('A8E1CF','387A70'),
 'FM2H':('ACBFCC',ink),'FM2I':('B9CAD8',ink),'FM2':('E1E8EC',mut)}
@lru_cache(None)
def curves(name):return read(C/'sections'/(name+'.json'))['parts']
class Diagram:
 def __init__(self,g,x,y,w,h,bounds,bg=faint,radius=5,unit=None):
  self.g=g;self.x=x;self.y=y;self.w=w;self.h=h
  x0,y0,x1,y1=bounds;self.s=unit or min(w/(x1-x0),h/(y1-y0));self.px=x+w*.5-(x0+x1)/2*self.s;self.py=y+h*.5+(y0+y1)/2*self.s
  if bg:g.rect(x,y,w,h,bg,radius)
 def at(self,p):return (self.X(p[0]),self.Y(p[1]))
 def X(self,v):return self.px+self.s*v
 def Y(self,v):return self.py-self.s*v
 def shape(self,name,co=None,width=.68,subset=None):
  g=self.g
  if g.dry:return
  c=g.c;c.saveState();clip=c.beginPath();clip.rect(self.x,H-self.y-self.h,self.w,self.h);c.clipPath(clip,stroke=0,fill=0)
  for key,loops in curves(name).items():
   if subset and key not in subset:continue
   fill,stroke=(co or COLORS).get(key,('7690A3',ink))
   p=c.beginPath()
   for loop in loops:
    p.moveTo(self.X(loop[0][0]),H-self.Y(loop[0][1]))
    for u,v in loop[1:]:p.lineTo(self.X(u),H-self.Y(v))
    p.close()
   if fill:c.setFillColor(cval(fill))
   if stroke:c.setStrokeColor(cval(stroke));c.setLineWidth(width)
   c.drawPath(p,fill=int(bool(fill)),stroke=int(bool(stroke)),fillMode=0)
  c.restoreState()
 def center(self,x,y,size=.9,c=mut):
  a,b=self.at((x,y));sz=size*self.s
  self.g.line(a-sz,b,a+sz,b,c,.5);self.g.line(a,b-sz,a,b+sz,c,.5)
 def line(self,a,b,color=mut,sw=.7,dotted=None):self.g.line(*self.at(a),*self.at(b),color,sw,dotted)
 def dot(self,x,y,r,fill=white,c=mut,sw=.7):self.g.dot(self.X(x),self.Y(y),r*self.s,fill,c,sw)
 def dimx(self,x1,x2,y,ref,s,col=ink,sz=9,above=True):
  a,b=self.at((x1,y));c=self.X(x2)
  for x in [a,c]:self.g.line(x,self.Y(ref),x,b+(-3 if self.Y(ref)>b else 3),col,.55)
  self.g.arrow(a,b,c,b,col,.68,4,True)
  self.g.text((a+c)/2,b+(-sz-4 if above else 3),s,sz,col,'MB' if str(s).isascii() else 'JB','c')
 def dimy(self,y1,y2,x,ref,s,col=ink,sz=9,side='r'):
  a,b=self.at((x,y1));d=self.Y(y2)
  for y in [b,d]:self.g.line(self.X(ref),y,a+(3 if self.X(ref)<a else -3),y,col,.55)
  self.g.arrow(a,b,a,d,col,.68,4,True)
  self.g.text(a+(5 if side=='r' else -5),(b+d)/2-sz*.6,s,sz,col,'MB' if str(s).isascii() else 'JB','l' if side=='r' else 'r')
 def mark(self,pt,label,x,y,color=None,side='l',sz=8.8):
  self.g.callout(self,pt,label,x,y,side,color or ink,sz)
 def legend(self,x,y,items,step=85,dot=8):
  for i,(k,label) in enumerate(items):
   a,b=COLORS.get(k,('7690A3',ink));xx=x+i*step
   self.g.rect(xx,y,dot,dot,a,1.5,b,.5);self.g.text(xx+dot+5,y-1,label,9,body,'JB',maxw=step-dot-7)
