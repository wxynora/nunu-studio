"""A doll bag with a clear window. The doll sits inside, behind the front panel."""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import nunu
from nunu import S, W, H, TOP, Fabric, curve, tint
from straps import GOLD, draw, even

# Outline of the body and the clear window: left, top, right, bottom, corner.
BAGS = {
    "backpack": dict(body=(80,104,520,626,92), window=(120,156,480,500,64)),
}


def rounded(x0, y0, x1, y1, r, top=None):
    """A soft rectangle. The top corners may be rounder than the bottom ones."""
    path=[]
    for cx,cy,a,q in ((x1,y0,-90,top or r),(x1,y1,0,r),(x0,y1,90,r),(x0,y0,180,top or r)):
        sx,sy=(1 if cx==x1 else -1),(1 if cy==y1 else -1)
        for t in np.linspace(0,90,16):
            c,s=math.cos(math.radians(a+t)),math.sin(math.radians(a+t))
            # A squircle corner, so the bag looks padded rather than drawn with a compass.
            path.append((cx-sx*q+q*math.copysign(abs(c)**.88,c),cy-sy*q+q*math.copysign(abs(s)**.88,s)))
    return path


def mask(path, blur=0):
    m=Image.new("L",(W*S,H*S))
    ImageDraw.Draw(m).polygon([(x*S,(y+TOP)*S) for x,y in path],255)
    return m.filter(ImageFilter.GaussianBlur(blur*S)) if blur else m


def ring(path, step):
    return even([*path,path[0]],step)[:-1]


def outward(points):
    way=np.roll(points,-1,0)-np.roll(points,1,0)
    way/=np.hypot(*way.T)[:,None]
    return np.stack([way[:,1],-way[:,0]],1)


def stitches(f, path, color, gap=11, long=6.5, width=2):
    pts=even(path,1)
    for i in range(3,len(pts)-int(long),gap):
        a,b=pts[i],pts[i+int(long)]
        f.line([tuple(a+(.6,1.2)),tuple(b+(.6,1.2))],tint(color,-60),width,False)
        f.line([tuple(a),tuple(b)],color,width,False)


def webbing(f, path, color, width):
    pts=[tuple(p) for p in even(curve(path,False),3)]
    f.line([(x+1,y+2) for x,y in pts],tint(color,-58),width+2,False)
    f.line(pts,color,width,False)
    n=outward(np.array(pts))
    for d in (-.34,.34):
        stitches(f,np.array(pts)[2:-2]+n[2:-2]*width*d,tint(color,46),8,4.5,1.5)


def metal(f, path, width):
    pts=[tuple(p) for p in path]
    f.line(pts,tint(GOLD,-72),width+1.8,False)
    f.line(pts,GOLD,width,False)
    f.line([(x-width*.16,y-width*.2) for x,y in pts],tint(GOLD,62),width*.28,False)


def oval(cx, cy, a, b):
    return [(cx+a*math.cos(t),cy+b*math.sin(t)) for t in np.linspace(0,2*math.pi,49)]


def lace(f, path, color):
    """A gathered frill sewn around the window."""
    p=ring(path,2)
    n=outward(p)
    count=round(len(p)*2/23)
    k=np.arange(len(p))/len(p)*count
    bump=np.abs(np.sin(k*math.pi))**.6
    f.felt([tuple(v) for v in p+n*(7+11*bump)[:,None]],color,5,3)
    for i in range(count):
        j=int((i+.5)/count*len(p))
        f.patch((*(p[j]+n[j]*11),2.1,2.1),tint(color,-40),1,True)


def badge(f, x, y, r, color, kind):
    f.patch((x+1,y+3,r+1,r+1),"#5a4048",3)
    f.patch((x,y,r,r),color,5,True)
    metal(f,oval(x,y,r,r),2)
    if kind=="star":
        f.patch([(x+math.sin(i*math.pi/5)*q,y-math.cos(i*math.pi/5)*q) for i,q in enumerate([r*.62,r*.3]*5)],"#fff3cf",2,True)
    elif kind=="heart":
        f.patch([(x+u*r/22,y+v*r/22) for u,v in ((0,12),(-13,-1),(-13,-10),(-6,-13),(0,-7),(6,-13),(13,-10),(13,-1))],"#fff3ee",2,True)
    elif kind=="bear":
        for s in (-1,1):
            f.patch((x+s*r*.4,y-r*.36,r*.22,r*.22),"#b98a63",2,True)
        f.patch((x,y+r*.04,r*.56,r*.5),"#c79a72",3,True)
        f.patch((x,y+r*.2,r*.24,r*.17),"#fff0dc",1.5,True)
        for s in (-1,1):
            f.patch((x+s*r*.24,y-r*.04,r*.07,r*.08),"#43302f",1,True)
        f.patch((x,y+r*.12,r*.08,r*.06),"#43302f",1,True)
    f.line([(x-r*.62,y-r*.3),(x-r*.4,y-r*.58),(x-r*.1,y-r*.74)],"#ffffff",1.8)


def sew(kind="backpack", color="#e9a7b4", trim="#fff6ea", accent="#c9627c", lining="#fff0e4", edge="lace", pins=("bear","star")):
    """The bag in two halves: what is behind the doll, and what is in front of it."""
    if kind not in BAGS:
        raise ValueError(f"bag 可选 {tuple(BAGS)}")
    shape=BAGS[kind]
    x0,y0,x1,y1,r=shape["body"]
    body=rounded(x0,y0,x1,y1,r*.72,top=r*1.35)
    hole=rounded(*shape["window"])
    back,front=(Fabric(np.random.default_rng(3+i)) for i in range(2))

    # Shoulder straps look out on both sides, the carrying loop on top.
    for s in (-1,1):
        webbing(back,[(300+s*u,v) for u,v in ((150,150),(214,170),(246,262),(247,390),(228,500),(178,566))],tint(color,-22),25)
        f=back
        metal(f,[(300+s*(233-13),462),(300+s*(233+21),470),(300+s*(233+17),486),(300+s*(233-17),478),(300+s*(233-13),462)],4)
    webbing(back,[(256,126),(252,84),(270,54),(300,46),(330,54),(348,84),(344,126)],tint(color,-22),19)
    back.felt([(300+(x-300)*1.022,y+(5 if y>300 else -4)) for x,y in body],tint(color,-34),16,3)
    # The lining inside, with a small print.
    back.patch(hole,lining,3,flat=True,depth=.4)
    wx0,wy0,wx1,wy1,_=shape["window"]
    for row,y in enumerate(range(wy0+16,wy1,34)):
        for x in range(wx0+14+17*(row%2),wx1,34):
            back.patch((x,y,2.6,2.6),tint(color,14),1,True)
    inner=ImageChops.subtract(mask(hole),mask([(x,y+13) for x,y in hole],8))
    dark=Image.new("RGBA",back.page.size,tint(color,-120))
    dark.putalpha(inner.point(lambda v: int(v*.42)))
    back.page.alpha_composite(dark)

    # Front panel with the window cut out.
    front.felt(body,color,26,0)
    cut=ImageChops.subtract(front.page.getchannel("A"),mask(hole,.4))
    front.page.putalpha(cut)
    # The zip runs over the shoulders of the bag.
    track=even([(x0+13,262),*[(x,y) for x,y in rounded(x0+13,y0+13,x1-13,y1,r*.7,top=r*1.27)[48:]],*[(x,y) for x,y in rounded(x0+13,y0+13,x1-13,y1,r*.7,top=r*1.27)[:16]],(x1-13,262)],1.5)
    front.line([tuple(p) for p in track],tint(color,-46),13,False)
    front.line([tuple(p) for p in track],tint(trim,-6),10,False)
    n=outward(track)
    for i in range(3,len(track)-3,4):
        s=1 if i//4%2 else -1
        a,b=track[i]+n[i]*s*3.1,track[i]-n[i]*s*.8
        front.line([tuple(a),tuple(b)],GOLD,2.6,False)

    # Clear film: a faint cool tint and two slanted reflections.
    film=Image.new("RGBA",front.page.size,(226,240,250,0))
    film.putalpha(mask(hole).point(lambda v: v*20//255))
    shine=Image.new("L",front.page.size)
    d=ImageDraw.Draw(shine)
    for u,w,a in ((wx0+34,40,74),(wx0+92,13,60),(wx1-54,24,44)):
        d.polygon([(px*S,(py+TOP)*S) for px,py in ((u+96,wy0),(u+96+w,wy0),(u-60+w,wy1),(u-60,wy1))],a)
    fade=Image.linear_gradient("L").resize(shine.size).point(lambda v: max(0,min(255,int(330-v*1.5))))
    shine=ImageChops.multiply(ImageChops.multiply(shine.filter(ImageFilter.GaussianBlur(1.6*S)),mask(hole)),fade)
    white=Image.new("RGBA",front.page.size,"#ffffff")
    white.putalpha(shine)
    glass=Image.alpha_composite(film,white)

    trimmed=Fabric(np.random.default_rng(9))
    if edge=="lace":
        lace(trimmed,hole,trim)
    else:
        trimmed.felt([tuple(v) for v in ring(hole,3)+outward(ring(hole,3))*11],tint(color,-16),5,3)
    trimmed.page.putalpha(ImageChops.subtract(trimmed.page.getchannel("A"),mask(hole,.4)))
    page=Image.alpha_composite(glass,front.page)
    page.alpha_composite(trimmed.page)
    front.page=page
    piping=ring(hole,2)
    piping=[tuple(v) for v in np.vstack([piping,piping[:1]])+0]
    front.line(piping,tint(accent,-34),7,False)
    front.line(piping,accent,5.4,False)
    front.line([(x-1,y-1.2) for x,y in piping],tint(accent,42),1.5,False)

    # A low pocket, which also hides where the doll's legs go.
    px0,px1,py=x0+46,x1-46,wy1+20
    pocket=[(px0,py+7),(px0+60,py+1),(300,py-2),(px1-60,py+1),(px1,py+7),(px1-4,y1-36),(px1-30,y1-17),(300,y1-12),(px0+30,y1-17),(px0+4,y1-36)]
    front.felt(curve(pocket),tint(color,9),12,5)
    front.line([(px0+4,py+13),(px0+60,py+8),(300,py+5),(px1-60,py+8),(px1-4,py+13)],trim,5)
    stitches(front,curve([(px0+9,py+22),(px0+11,y1-40),(px0+34,y1-24),(300,y1-19),(px1-34,y1-24),(px1-11,y1-40),(px1-9,py+22)],False),tint(trim,-4))
    for s,pin in zip((-1,1),pins):
        badge(front,300+s*112,py+50,25,tint(accent,34) if s<0 else tint(color,-40),pin)
    # The bow in the middle of the pocket.
    bx,by=300,py+46
    for s in (-1,1):
        front.patch([(bx,by+2),(bx+s*16,by+6),(bx+s*26,by+33),(bx+s*15,by+27),(bx+s*7,by+32)],tint(accent,-16),4,.3*s)
        front.patch([(bx,by),(bx+s*20,by-17),(bx+s*40,by-17),(bx+s*44,by),(bx+s*38,by+15),(bx+s*18,by+10)],accent,7,.3*s)
        front.line([(bx+s*9,by-1),(bx+s*26,by-4)],tint(accent,-44),2)
    front.patch((bx,by,9,10),tint(accent,16),5,True)

    # Zip pull with a small charm.
    zx,zy=track[int(len(track)*.76)]
    metal(front,oval(zx,zy+2,6,7),3.4)
    metal(front,[(zx,zy+8),(zx+1,zy+22)],4.4)
    metal(front,oval(zx+1,zy+28,5,5),2.6)
    front.patch([(zx+1+u,zy+48+v) for u,v in ((0,16),(-15,1),(-16,-10),(-8,-15),(0,-8),(8,-15),(16,-10),(15,1))],accent,6,True)
    front.patch((zx-6,zy+40,3,2.4),tint(accent,80),1,True)
    return back.page,front.page


def carry(layers, **spec):
    """One still picture of the doll sitting in its bag."""
    shape=BAGS[spec.get("kind","backpack")]
    back,front=sew(**spec)
    # Hats and ears count: the whole head and both hands stay inside the window.
    crown=min(layers[n].getbbox()[1] for n in layers if n!="strap")/S-nunu.sky(layers)-TOP
    top,low=shape["window"][1]+11,shape["window"][3]-9
    k=min(.7,(low-top)/(505-crown))
    doll=nunu.frame({n:l for n,l in layers.items() if n!="strap"},{},round(W*S*k))
    seat=Image.new("RGBA",back.size)
    seat.alpha_composite(doll,(round((300-300*k)*S),round((low+TOP-(505+TOP+nunu.sky(layers))*k)*S)))
    hole=mask(rounded(*shape["window"]),.4)
    # The doll throws a soft shadow on the lining.
    shade=Image.new("RGBA",back.size,"#7a4c58")
    soft=ImageChops.offset(seat.getchannel("A"),6*S,8*S).filter(ImageFilter.GaussianBlur(7*S))
    shade.putalpha(ImageChops.multiply(soft,hole).point(lambda v: int(v*.3)))
    seat.putalpha(ImageChops.multiply(seat.getchannel("A"),hole))
    page=back.copy()
    for part in (shade,seat,front):
        page.alpha_composite(part)
    return page


# ---- Soft pouches: cotton, gathers and frills instead of a stiff satchel.

def paint(f, inside, color, strength, *marks, blur=2.5):
    """Soft light or shade along lines (points, width), kept inside a mask."""
    m=Image.new("L",f.page.size)
    d=ImageDraw.Draw(m)
    for pts,width in marks:
        d.line([(x*S,(y+TOP)*S) for x,y in pts],255,round(width*S),joint="curve")
    m=ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(blur*S)),inside)
    ink=Image.new("RGBA",f.page.size,color)
    ink.putalpha(m.point(lambda v: int(v*strength)))
    f.page.alpha_composite(ink)


def frill(f, path, color, deep=34, fold=30, inner=8):
    """A gathered ruffle all around a closed path: tight at the seam, wavy at the hem."""
    p=ring(path,1)
    n=outward(p)
    count=round(len(p)/fold)
    rng=np.random.default_rng(5)
    f.felt([tuple(v) for v in p+n*(deep*.8)],tint(color,-34),6,4)
    # Every other fold lies on top of its neighbours.
    for turn in (0,1):
        for i in range(turn,count-(count%2),2):
            mid=i/count*len(p)
            half=len(p)/count*(.62 if turn else .5)
            d=deep*(1+rng.uniform(-.06,.06))*(1 if turn else .93)
            rows=[]
            for u in np.linspace(-1,1,13):
                rows.append((u,d-3.5*abs(u)**3+1.4*math.cos(u*5)))
            at=lambda u,v: tuple(p[int(mid+u*half)%len(p)]+n[int(mid+u*half)%len(p)]*v)
            shape=[at(u*.7,-inner) for u in np.linspace(-1,1,5)]+[at(u*1.12,v) for u,v in rows[::-1]]
            f.patch(shape,tint(color,0 if turn else -13),7,flat=True,depth=.75)
            for u in (-.34,.28):
                f.line([at(u*.6,2),at(u*.9,d*.62)],tint(color,-30),1.5,False)
            f.line([at(u*1.02,v-3.4) for u,v in rows],tint(color,-22),1,False)


def flower(f, x, y, r, petal, heart, turn=0):
    for i in range(5):
        a=turn+i*2*math.pi/5
        f.patch((x+math.cos(a)*r*.62,y+math.sin(a)*r*.62,r*.46,r*.46),petal,2,True)
    f.patch((x,y,r*.34,r*.34),heart,1.5,True)


def berry(f, x, y, r, color, leaf="#7fa877"):
    f.patch([(x,y+r),(x-r*.72,y+r*.2),(x-r*.74,y-r*.48),(x,y-r*.66),(x+r*.74,y-r*.48),(x+r*.72,y+r*.2)],color,3,True)
    for u,v in ((-.32,-.1),(.3,-.14),(0,.32)):
        f.patch((x+u*r,y+v*r,r*.08,r*.11),"#fff0d2",.6,True)
    for a in (-1,0,1):
        f.patch([(x,y-r*.5),(x+a*r*.6-r*.16,y-r*.72),(x+a*r*.72,y-r*(1.02-.2*abs(a))),(x+a*r*.6+r*.16,y-r*.66)],leaf,1.5,True)


def inside(f, hole, lining, deep=15):
    """The padded lining behind the doll, darker towards the seam."""
    f.patch(hole,lining,3,flat=True,depth=.4)
    m=ImageChops.subtract(mask(hole),mask([(300+(x-300)*.93,y+deep) for x,y in hole],9))
    dark=Image.new("RGBA",f.page.size,tint(lining,-125))
    dark.putalpha(m.point(lambda v: int(v*.42)))
    f.page.alpha_composite(dark)


def film(page_size, hole):
    """Soft vinyl: bent streaks of light near the edge, not flat bars."""
    xs,ys=[p[0] for p in hole],[p[1] for p in hole]
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    w,h=x1-x0,y1-y0
    base=Image.new("RGBA",page_size,(228,240,250,0))
    base.putalpha(mask(hole).point(lambda v: v*14//255))
    glow=Image.new("L",page_size)
    for blur,level,streaks in ((3,95,[(.125,.62,.16,.25,17),(.905,.86,.885,.5,12)]),(1,235,[(.07,.52,.1,.29,8),(.14,.21,.24,.1,8),(.94,.8,.935,.62,6)])):
        m=Image.new("L",page_size)
        d=ImageDraw.Draw(m)
        for ax,ay,bx,by,t in streaks:
            bow=curve([(x0+w*ax,y0+h*ay),(x0+w*((ax+bx)/2-(.012 if ax<.5 else -.012)),y0+h*(ay+by)/2),(x0+w*bx,y0+h*by)],False)
            for i,(x,y) in enumerate(bow):
                r=t*.5*math.sin(math.pi*(i+.6)/(len(bow)+.2))*S
                d.ellipse((x*S-r,(y+TOP)*S-r,x*S+r,(y+TOP)*S+r),fill=level)
        glow=ImageChops.lighter(glow,m.filter(ImageFilter.GaussianBlur(blur*S)))
    white=Image.new("RGBA",page_size,"#ffffff")
    white.putalpha(ImageChops.multiply(glow,mask(hole,.6)))
    return Image.alpha_composite(base,white)


def cut_out(f, hole):
    f.page.putalpha(ImageChops.subtract(f.page.getchannel("A"),mask(hole,.4)))


def piping(f, hole, color, width=6):
    p=[tuple(v) for v in ring(hole,2)]
    p.append(p[0])
    f.line(p,tint(color,-40),width+1.6,False)
    f.line(p,color,width,False)
    f.line([(x-width*.18,y-width*.2) for x,y in p],tint(color,34),width*.26,False)


def ribbon(f, x, y, k, color):
    for s in (-1,1):
        f.patch([(x,y+2),(x+s*12*k,y+12*k),(x+s*30*k,y+46*k),(x+s*17*k,y+42*k),(x+s*9*k,y+50*k)],tint(color,-14),4,.3*s)
    for s in (-1,1):
        f.patch([(x,y),(x+s*22*k,y-20*k),(x+s*46*k,y-19*k),(x+s*50*k,y+2*k),(x+s*41*k,y+17*k),(x+s*18*k,y+10*k)],color,7,.3*s)
        f.line([(x+s*10*k,y-1),(x+s*30*k,y-5*k)],tint(color,-42),2)
    f.patch((x,y,9*k,10*k),tint(color,14),5,True)


NEST=dict(body=rounded(104,58,496,566,74,top=178), hole=rounded(134,90,466,534,56,top=152), low=440, top=126)
BUNNY=dict(hole=rounded(166,258,434,528,112,top=126), low=520, top=272)


def nest(color="#f3c9c6", trim="#fff8ee", accent="#d9727c", lining="#fff4e6", skin="#ffe9de", quilt=True):
    """An arched bed: the doll lies on a pillow under a gingham quilt."""
    body,hole=NEST["body"],NEST["hole"]
    back,over,front=(Fabric(np.random.default_rng(3+i)) for i in range(3))
    frill(back,body,trim)
    back.patch(body,tint(color,-26),12,flat=True)
    inside(back,hole,lining)
    # The pillow has its own little frill.
    pillow=curve([(160,190),(228,158),(300,152),(372,158),(440,190),(452,280),(436,372),(300,388),(164,372),(148,280)])
    back.felt([(300+(x-300)*1.03,270+(y-270)*1.04) for x,y in pillow],tint(color,8),4,5)
    back.felt(pillow,trim,30,3)
    for x,y in ((184,212),(416,212)):
        flower(back,x,y,9,color,"#f0c46a",.3)

    if quilt:
        top=lambda x: 402+9*math.cos((x-300)/54)
        xs=np.linspace(120,480,60)
        sheet=[(x,top(x)) for x in xs]+[(480,560),(120,560)]
        over.felt(sheet,trim,14,7)
        cover=mask(sheet)
        # Gingham: two transparent stripe directions crossing over each other.
        for way in range(2):
            m=Image.new("L",over.page.size)
            d=ImageDraw.Draw(m)
            for i in range(-4,18):
                if way:
                    d.line([(x*S,(top(x)+48+i*26+TOP)*S) for x in xs],255,13*S)
                else:
                    x=124+i*26
                    d.line([((x+(x-300)*.0004*(v-400)*2)*S,(v+TOP)*S) for v in range(380,570,10)],255,13*S)
            ink=Image.new("RGBA",over.page.size,tint(accent,34))
            ink.putalpha(ImageChops.multiply(m,cover).point(lambda v: int(v*.36)))
            over.page.alpha_composite(ink)
        paint(over,cover,tint(accent,-70),.3,([(214,440),(196,500),(200,560)],9),([(392,440),(410,500),(404,560)],9),([(300,456),(304,560)],7),blur=6)
        # The turned-down hem with a scalloped edge.
        edge=[(x,top(x)+27+5*abs(math.sin((x-120)*math.pi/24))) for x in xs[::-1]]
        edge=[(x,top(x)+27+5*abs(math.sin((x-120)*math.pi/24))) for x in np.linspace(480,120,240)]
        over.felt([(x,top(x)-3) for x in xs]+edge,trim,8,5)
        stitches(over,np.array([(x,top(x)+20) for x in xs]),accent,10,5.5,1.8)
        for x,y in ((206,486),(394,486)):
            berry(over,x,y,17,accent)
        # Two paws hold on to the hem.
        for s in (-1,1):
            over.felt(oval(300+s*46,top(346)+4,19,16),skin,14,4)
            for u in (-5,4):
                over.line([(300+s*46+u,top(346)+11),(300+s*46+u*1.1,top(346)+17)],tint(skin,-46),1.4,False)

    front.felt(body,color,20,0)
    cut_out(front,hole)
    seam=mask(body)
    p=ring(body,1)
    n=outward(p)
    # Padding dimples between the seam and the window.
    marks=[([tuple(p[i]-n[i]*3),tuple(p[i]-n[i]*13)],3) for i in range(0,len(p),17)]
    paint(front,ImageChops.subtract(seam,mask(hole)),tint(color,-80),.36,*marks,blur=1.6)
    stitches(front,p-n*8,tint(trim,-4),10,5.5,1.8)
    piping(front,hole,accent,5)
    glass=film(front.page.size,hole)
    glass.alpha_composite(front.page)
    front.page=glass
    ribbon(front,300,60,1.02,accent)
    return back.page,over.page,front.page


def bunny(color="#cdd9b8", trim="#fffaf0", accent="#e79a86", lining="#fff6ea", inner="#f6cfc6"):
    """A drawstring sack: gathered neck, two soft ears, embroidered window."""
    hole=BUNNY["hole"]
    back,front=(Fabric(np.random.default_rng(13+i)) for i in range(2))
    # Ears stand behind the gathered mouth, one of them flopping over.
    left=curve([(236,140),(206,84),(194,14),(212,-40),(242,-46),(262,-4),(270,70),(276,140)])
    right=curve([(326,140),(334,66),(354,4),(388,-30),(432,-28),(462,8),(466,52),(446,60),(424,38),(400,46),(382,90),(368,140)])
    for ear,pink in ((left,[(240,118),(222,70),(214,14),(226,-20),(240,-18),(250,20),(256,74),(258,118)]),
                     (right,[(344,118),(350,70),(366,22),(392,-6),(424,-6),(440,16),(420,18),(396,24),(374,60),(360,118)])):
        back.felt(ear,color,18,5)
        back.patch(curve(pink),inner,5,flat=True,depth=.6)
    # Feet peek out underneath.
    for s in (-1,1):
        back.felt(oval(300+s*78,606,42,25),tint(color,8),18,4)
        for u in (-13,0,13):
            back.line([(300+s*78+u,614),(300+s*78+u*1.1,624)],tint(color,-52),2,False)
    neck=170
    half=[(56,0),(72,14),(104,42),(134,84),(152,140),(163,210),(168,290),(164,360),(146,408),(108,430),(50,436)]
    sack=curve([(300+u,neck+v) for u,v in half]+[(300-u,neck+v) for u,v in half[::-1]])
    back.patch([(300+(x-300)*1.01,y+3) for x,y in sack],tint(color,-30),12,flat=True)
    inside(back,hole,lining)

    front.felt(sack,color,34,0)
    cloth=mask(sack)
    # A loose print of flowers and leaves, clear of the window.
    rng=np.random.default_rng(8)
    clear=np.asarray(mask([(300+(x-300)*1.24,393+(y-393)*1.24) for x,y in hole]))>0
    room=np.asarray(mask([(300+(x-300)*.93,390+(y-390)*.95) for x,y in sack]))>0
    put=[]
    for _ in range(1500):
        x,y=rng.uniform(130,470),rng.uniform(236,600)
        if clear[int((y+TOP)*S),int(x*S)] or not room[int((y+TOP)*S),int(x*S)] or any(math.hypot(x-a,y-b)<27 for a,b in put):
            continue
        put.append((x,y))
        if len(put)%2:
            flower(front,x,y,6.2,trim,accent,rng.uniform(0,2))
        else:
            front.patch((x,y,2.4,2.4),tint(color,-44),1,True)
    # Folds fan out from the cord and fade into the round belly.
    dark,light=[],[]
    for i,u in enumerate(np.linspace(-1,1,13)):
        long=(66,44,84)[i%3]*(1-.25*abs(u))
        q=lambda d,t: (300+u*(50+t*.92)+d,neck+4+t)
        dark.append((curve([q(0,0),q(2*u,long*.5),q(3*u,long)],False),5))
        light.append((curve([q(6,2),q(6+2*u,long*.45),q(6+3*u,long*.8)],False),4))
    paint(front,cloth,tint(color,-110),.5,*dark,blur=2.2)
    paint(front,cloth,tint(color,60),.5,*light,blur=1.8)
    # The mouth of the sack flares above the cord in tight pleats.
    xs=np.linspace(-1,1,11)
    mouth=[(300+u*60,neck+4) for u in xs]+[(300+u*86,neck-46+9*abs(u)+4*math.sin(i*2.4)) for i,u in reversed(list(enumerate(np.linspace(-1,1,31))))]
    front.felt(mouth,tint(color,6),8,5)
    lip=mask(mouth)
    paint(front,lip,tint(color,-110),.55,*[([(300+u*54,neck+2),(300+u*76,neck-36)],4) for u in xs],blur=1.8)
    paint(front,lip,tint(color,60),.5,*[([(306+u*54,neck),(307+u*78,neck-38)],3) for u in xs[:-1]],blur=1.5)
    front.line([(x,y+5) for x,y in mouth[11:]],trim,2.2)
    cut_out(front,hole)
    # Window edge: a cream band with a daisy chain stitched on it.
    band=Fabric(np.random.default_rng(4))
    p=ring(hole,1)
    n=outward(p)
    turns=round(len(p)/26)
    wave=np.abs(np.sin(np.arange(len(p))/len(p)*turns*math.pi))
    band.felt([tuple(v) for v in p+n*(16+6*wave)[:,None]],trim,7,5)
    stitches(band,p+n*4.5,tint(trim,-40),8,4.5,1.4)
    for i in range(turns):
        j=int((i+.5)/turns*len(p))
        x,y=p[j]+n[j]*12.5
        if i%2:
            flower(band,x,y,6.6,accent,"#f5cf74",i)
        else:
            band.patch((x,y,2.6,2.6),tint(color,-30),1,True)
    cut_out(band,hole)
    front.page.alpha_composite(band.page)
    # The cord: twisted, tied in a bow, with soft pom-poms.
    def cord(pts):
        w=even(curve(pts,False),1)
        front.line([(x+.8,y+2) for x,y in w[::3]],tint(accent,-90),8.4,False)
        front.line([tuple(v) for v in w[::3]],accent,7,False)
        nn=outward(w)
        for i in range(4,len(w)-6,7):
            front.line([tuple(w[i]-nn[i]*2.8),tuple(w[i+4]+nn[i+4]*2.8)],tint(accent,-34),1.5,False)
    cord([(238,neck+2),(270,neck+8),(300,neck+10),(330,neck+8),(362,neck+2)])
    for s in (-1,1):
        cord([(300,neck+12),(300+s*22,neck-6),(300+s*52,neck-8),(300+s*60,neck+12),(300+s*42,neck+26),(300,neck+13)])
        end=(300+s*(62 if s<0 else 48),neck+(70 if s<0 else 78))
        cord([(300,neck+14),(300+s*22,neck+34),(300+s*44,neck+48),end])
        puff(front,*end,15,tint(accent,34))
    front.patch((300,neck+12,9,9),tint(accent,10),5,True)

    piping(front,hole,tint(color,-20),4.4)
    glass=film(front.page.size,hole)
    glass.alpha_composite(front.page)
    front.page=glass
    return back.page,None,front.page


def puff(f, x, y, r, color):
    """A yarn pom-pom."""
    f.felt(oval(x,y,r,r),color,r*.9,4)
    rng=np.random.default_rng(int(x))
    for i in range(46):
        a,b=rng.uniform(0,2*math.pi),r*rng.uniform(.3,.98)
        c,s=math.cos(a),math.sin(a)
        f.line([(x+c*b*.6,y+s*b*.6),(x+c*(b+2),y+s*(b+2))],tint(color,int(rng.uniform(-26,8))),1.1,False)


POUCHES={"nest": (nest,NEST), "bunny": (bunny,BUNNY)}


def pouch(layers, kind="nest", chain="#d9b26a", **spec):
    """One still picture: the doll in a soft pouch, hanging from its chain."""
    sewn,shape=POUCHES[kind]
    back,over,front=sewn(**spec)
    layers={n:l for n,l in layers.items() if n!="strap"}
    sky=nunu.sky(layers)
    # Buns and ponytails count for the height; long tails may leave the window sideways.
    crown=min(l.getbbox()[1] for l in layers.values())/S-sky-TOP
    boxes=[l.getbbox() for n,l in layers.items() if not n.startswith("tie")]
    hole=shape["hole"]
    wide=max(x for x,_ in hole)-min(x for x,_ in hole)
    # On its pillow only the head has to fit; the quilt hides the rest.
    chin=432 if over else 505
    span=2*max(max(abs(b[0]/S-300),abs(b[2]/S-300)) for b in boxes)
    low=412 if over else shape["low"]
    k=min((low-shape["top"])/(chin-crown),wide*(.9 if over else 1.04)/span)
    doll=nunu.frame(layers,{},round(W*S*k))
    seat=Image.new("RGBA",back.size)
    seat.alpha_composite(doll,(round((300-300*k)*S),round((low+TOP-(chin+TOP+sky)*k)*S)))
    window=mask(hole,.4)
    shade=Image.new("RGBA",back.size,"#7a4c58")
    soft=ImageChops.offset(seat.getchannel("A"),5*S,7*S).filter(ImageFilter.GaussianBlur(7*S))
    shade.putalpha(ImageChops.multiply(soft,window).point(lambda v: int(v*.3)))
    page=back.copy()
    for part in (shade,seat,over):
        if part:
            part=part.copy()
            part.putalpha(ImageChops.multiply(part.getchannel("A"),window))
            page.alpha_composite(part)
    page.alpha_composite(front)
    # The chain comes down to a cloth tab at the top of the bag.
    links=Fabric(np.random.default_rng(2))
    links.panel([(288,300),(312,300),(314,344),(286,344)],spec.get("color","#f3c9c6" if kind=="nest" else "#cdd9b8"),5)
    draw(links,"chain",chain,300,306,tint,curve)
    tall=Image.new("RGBA",(W*S,(H+230)*S))
    meet=36 if kind=="nest" else 138
    tall.alpha_composite(links.page,(0,(meet-330+230)*S)) if meet-330+230>=0 else tall.alpha_composite(links.page,(0,0),(0,(330-230-meet)*S))
    tall.alpha_composite(page,(0,230*S))
    return tall.crop((0,tall.getbbox()[1]-24*S,tall.width,tall.height))


KINDS=("nest","bunny","backpack")
OPTIONS={"nest": ("color","trim","accent","lining","chain"),
         "bunny": ("color","trim","accent","lining","inner","chain"),
         "backpack": ("color","trim","accent","lining","edge","pins")}


def render(out, bag, width, design):
    """A still PNG of the doll in its bag. `bag` is a name, or an object with colours."""
    if out.suffix!=".png":
        raise ValueError("娃包目前只出 .png")
    spec=dict(bag) if isinstance(bag,dict) else dict(kind=bag)
    kind=spec.pop("kind","nest")
    if kind not in KINDS:
        raise ValueError(f"bag 可选 {KINDS}")
    if wrong:=spec.keys()-set(OPTIONS[kind]):
        raise ValueError(f"{kind} 娃包没有 {sorted(wrong)}，可选 {OPTIONS[kind]}")
    # The bag brings its own chain, so the doll's strap comes off.
    layers=nunu.puppet(**(design|dict(strap="none")))
    if kind=="backpack":
        if spec.get("edge","lace") not in ("lace","plain"):
            raise ValueError("edge 可选 ('lace', 'plain')")
        pins=spec.get("pins",())
        if len(pins)>2 or set(pins)-{"bear","star","heart"}:
            raise ValueError("pins 最多两枚，可选 ('bear', 'star', 'heart')")
        pic=carry(layers,kind=kind,**spec)
    else:
        if kind=="nest":
            skin=design.get("skin",nunu.DEFAULT["skin"])
            spec["skin"]=nunu.SKINS.get(skin,skin)
        pic=pouch(layers,kind,**spec)
    pic.resize((width,round(pic.height*width/pic.width)),Image.Resampling.LANCZOS).save(out)
