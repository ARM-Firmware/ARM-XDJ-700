"""ARM 2.41 menu captions for the controls available on the target. GPL-3.0."""
from PIL import Image,ImageDraw,ImageFont
import os
FONT=os.path.join(os.environ.get("WINDIR","C:/Windows"),'Fonts','arialbd.ttf')
def text(px,w,h,caption,sz,fg,align=False):
    a=Image.new("L",(w*4,h*4))
    font=ImageFont.truetype(FONT,sz*4)
    d=ImageDraw.Draw(a)
    x,y,x1,y1=d.textbbox((0,0),caption,font=font)
    assert x1-x<=w*4-8 and y1-y<=h*4
    d.text(((8 if align else (w*4-x1+x)//2)-x,(h*4-y1-y)//2),caption,font=font,fill=255)
    for i,coverage in enumerate(a.resize((w,h),Image.Resampling.LANCZOS).tobytes()):
        if not coverage:continue
        pixel=px[i]
        if pixel==0xf81f:continue
        px[i]=sum(((((fg>>bit)&mask)*coverage+((pixel>>bit)&mask)*(255-coverage)+127)//255)<<bit for bit,mask in ((11,31),(5,63),(0,31)))
def compose(images):
    rows=[(0x55a,0x55b,0x55c,0x55d),(0x55e,0x55f,0x560,0x561),(0x556,0x557,0x558,0x559),
          (0x576,0x577,0x578,0x579),(0x571,0x572,0x573,0x574),(0x56c,0x56d,0x56e,0x56f),(0x56a,0x56b,0x570,0x575)]
    labels=['1x','2x','4x','NORMAL','FINE','1 DEC','2 DEC']
    for w,h,px,(src,k) in images:
        if src=='ph':
            px[:]=[0 if p!=0xf81f else p for p in px]
        if src!='mk2':continue
        if k in (0x580,0x583):
            px[:]=[0]*(w*h)
            text(px,w,h,'VINYL BRAKE' if k==0x580 else 'PITCH  /  BPM DECIMALS',11,0xffff,True)
        for group,ids in enumerate(rows):
            if k not in ids:continue
            st=ids.index(k)
            assert (w,h)==(72,53)
            for y in range(3,h-3):
                for x in range(4,66):
                    px[y*w+x]=px[y*w+2+(x-2)%4]
            text(px,w,h,labels[group],16 if group<3 else 12,0x10c6 if st>=2 else 0xffff)
