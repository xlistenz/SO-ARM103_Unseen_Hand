"""Comparative proof sheets generated directly from the engineering renders."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
p=Path('06_design/colors')
names=dict(zip('ABCDEFGHIJKLM',['手肘分界','肩座分界','手腕分界','底座與末端呼應','底座與末端反配','沿關節交替','鏤空主枝同色','關節與指尖跳色','上下對調','線蓋與握持面','實心座與鏤空反配','關節分段','肩腕連接座']))
def board(keys,name):
 w=948;g=24;h=480;top=88
 pic=Image.new('RGB',(g+2*(w+g),top+(len(keys)+1)//2*(h+g)),'#F8F7F3')
 d=ImageDraw.Draw(pic)
 def face(s):return ImageFont.truetype('C:/Windows/Fonts/msjhbd.ttc',s)
 d.text((g,18),'不可視之手    /    雙色分區試樣',font=face(38),fill='#152C36')
 d.text((pic.width-g,42),'UH   02H       /       LEADER    +    FOLLOWER',anchor='rm',font=face(21),fill='#3F6168')
 for i,k in enumerate(keys):
  x=g+(i%2)*(w+g);y=top+(i//2)*(h+g)
  d.rounded_rectangle((x,y,x+w,y+h),17,'white')
  d.rounded_rectangle((x+12,y+10,x+60,y+55),12,'#162F3C')
  d.text((x+36,y+31),k,anchor='mm',fill='#FAFAFA',font=face(31))
  d.text((x+80,y+31),names[k],anchor='lm',fill='#1C3440',font=face(30))
  im=Image.open(p/(k+'_duo8.png')).convert('RGB');im.thumbnail((w,h-68),Image.Resampling.LANCZOS);pic.paste(im,(x+(w-im.width)//2,y+68))
  for j,c in enumerate(['#8664CC','#49BF8E','#FC913A','#DC3942']):d.ellipse((x+w-171+j*40,y+20,x+w-145+j*40,y+46),fill=c)
 pic.save(p/(name+'.png'),optimize=True)
if __name__=='__main__':
 board('DEFGHI','Mix_01');board('JKLM','Mix_02')
