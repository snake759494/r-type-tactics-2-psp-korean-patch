"""Render Hangul glyphs for the game PGF (DFHSGothic-W7, 18px cell)."""
import os
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT=os.path.join(ROOT,'NanumSquareNeo-dEb.ttf')
SS=4
_f={}
def render(ch,size=17.5,font=FONT,cellw=18,cellh=17,base=15):
    """returns rows (0..15) of cellh x cellw, baseline at row 'base' from top"""
    k=(font,size)
    if k not in _f: _f[k]=ImageFont.truetype(font,int(size*SS))
    f=_f[k]
    W,H=cellw*SS,cellh*SS
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    l,t,r,b=d.textbbox((0,0),'가',font=f,anchor='ls')
    l2,t2,r2,b2=d.textbbox((0,0),'한',font=f,anchor='ls')
    gh=max(b,b2)-min(t,t2)
    # vertical: centre hangul box inside the cell
    y=(H-gh)/2-min(t,t2)
    gw=d.textbbox((0,0),ch,font=f,anchor='ls'); 
    x=(W-(gw[2]-gw[0]))/2-gw[0]
    d.text((x,y),ch,font=f,fill=255,anchor='ls')
    im=im.resize((cellw,cellh),Image.LANCZOS)
    px=list(im.getdata())
    return [[min(15,(px[r*cellw+c]*15+127)//255) for c in range(cellw)] for r in range(cellh)]
