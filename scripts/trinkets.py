"""Glasses and hair clips, sewn onto the head."""
import math

import numpy as np
from PIL import Image, ImageColor, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter

GLASSES = ("none","round","square","cat","heart","half","lower","lower_square","tears")
TEARS = ("auto","none","left","right","both")
CLIPS = ("star","bow","snap","ribbon","pearl","cherry","strawberry",
         "fluff_bear","fluff_lamb","fluff_cat","fluff_pig","bar_bunny","bar_chick","bar_lemon","cookie_paw","cookie_fish",
         "patch_icecream","patch_candy","patch_cloud","jelly_flower","jelly_heart","jelly_drops","orange","mushroom",
         "crochet","buttons","gingham","button_snap")
# Long clips lie along the hair instead of standing up.
LONG = ("snap","pearl","bar_bunny","bar_chick","bar_lemon","cookie_fish","patch_candy","jelly_flower","jelly_heart","orange",
        "gingham","button_snap")
# Where clips go when no place is given: right, left, then a second one higher on each side.
SLOTS = ((446,226),(154,226),(420,172),(180,172))
FRAME = {"round": "#6b4a45", "square": "#3f3b45", "cat": "#c9566c", "heart": "#e2677f", "half": "#d9ab58", "lower": "#3f3b45",
         "lower_square": "#3f3b45", "tears": "#3f3b45"}
SHADES = {"snap": "#f29bb0", "cherry": "#d8434f", "strawberry": "#e2525c", "pearl": "#fff8f0", "ribbon": "#c9627c",
          "fluff_bear": "#d9a877", "fluff_lamb": "#fff7ea", "fluff_cat": "#a9a6b8", "fluff_pig": "#f8bcc4",
          "bar_bunny": "#fbd3dc", "bar_chick": "#ffd86b", "bar_lemon": "#f9dc4e", "cookie_paw": "#f3cf97", "cookie_fish": "#f3cf97",
          "patch_icecream": "#f6b7c6", "patch_candy": "#f08fa8", "patch_cloud": "#fdfaf6", "jelly_flower": "#b99be6",
          "jelly_heart": "#f58cae", "jelly_drops": "#6fb4dd", "orange": "#f8983c", "mushroom": "#e2525c", "crochet": "#fff6ee",
          "buttons": "#f2c14e", "gingham": "#e8799a", "button_snap": "#6f8fc4"}
DARK = "#4a3533"


def oval(cx, cy, a, b, start=0, end=2*math.pi):
    return [(cx+a*math.cos(t),cy+b*math.sin(t)) for t in np.linspace(start,end,49)]


def loop(points):
    """A smooth closed outline through the points."""
    p=np.array(points,float)
    a,b,c,d=(np.roll(p,k,0)[:,None] for k in (1,0,-1,-2))
    t=np.linspace(0,1,9)[None,:-1,None]
    return [tuple(q) for q in (b+.5*t*((c-a)+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))).reshape(-1,2)]


def pill(a, b, waves=0, depth=0):
    """A bar with round ends. `waves` cuts a scalloped edge."""
    run,arc=2*(a-b),math.pi*b
    whole=2*(run+arc)
    out=[]
    for k in range(240):
        d=k/240*whole
        bump=b+depth*abs(math.sin(k/240*math.pi*waves)) if waves else b
        if d<run: out.append((-a+b+d,-bump))
        elif d<run+arc:
            t=(d-run)/b-math.pi/2; out.append((a-b+bump*math.cos(t),bump*math.sin(t)))
        elif d<2*run+arc: out.append((a-b-(d-run-arc),bump))
        else:
            t=(d-2*run-arc)/b+math.pi/2; out.append((-a+b+bump*math.cos(t),bump*math.sin(t)))
    return out


def bloom(n, inner, outer):
    """A flower outline with n round petals."""
    return [((inner+(outer-inner)*abs(math.cos(t*n/2))**.7)*math.sin(t),-(inner+(outer-inner)*abs(math.cos(t*n/2))**.7)*math.cos(t))
            for t in np.linspace(0,2*math.pi,181)]


def heart(cx, cy, a, b):
    pts=[]
    for t in np.linspace(0,2*math.pi,61):
        u=math.sin(t)**3
        v=-(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16
        pts.append((cx+a*u,cy+b*v))
    return pts


def lens(kind, side, a, b):
    """Rim of one lens around (0,0). `side` is +1 towards the ear on the right."""
    if kind in ("square","lower_square"):
        return [(a*1.02*math.copysign(abs(math.cos(t))**.42,math.cos(t)),b*.88*math.copysign(abs(math.sin(t))**.42,math.sin(t)))
                for t in np.linspace(0,2*math.pi,73)]
    if kind=="cat":
        # The outer upper corner sweeps up into a point.
        out=[]
        for t in np.linspace(0,2*math.pi,73):
            u,v=math.cos(t),math.sin(t)
            lift=max(0,1-math.hypot(u-.72,v+.70)/.75)**1.4
            out.append((side*(a*u+lift*17),b*.9*v-lift*20))
        return out
    if kind=="heart":
        return heart(0,-17,a*1.24,b*1.26)
    return oval(0,0,a,b)


def weep(rim):
    """The rim itself bulges into a tear at its lowest point. Points run right to left there."""
    low=max(v for _,v in rim)
    neck,r=8.4,10.4
    hit=[i for i,(u,v) in enumerate(rim) if v>0 and abs(u)<neck+1.6]
    drop=[(neck+1.4,low-.6),(neck,low+2)]+oval(0,low+8.6,r,r*1.02,-.4,math.pi+.4)+[(-neck,low+2),(-neck-1.4,low-.6)]
    if rim[hit[0]][0]<0:
        drop=drop[::-1]
    return rim[:hit[0]]+drop+rim[hit[-1]+1:]


def glasses(f, kind, color, tear, eye, tint):
    if kind=="none":
        return
    eye=eye or {}
    half,y=eye.get("spacing",152)/2,eye.get("y",350)+2
    a,b=eye.get("width",66)/2+20,eye.get("height",76)/2+13
    a=min(a,half-8)
    color=color or FRAME[kind]
    weeping={"auto": (1,) if kind=="tears" else (), "none": (), "left": (-1,), "right": (1,), "both": (-1,1)}[tear]
    def rod(path, width):
        f.line([(u+1.5,v+4) for u,v in path],"#5a343055",width+1,False)
        f.line(path,tint(color,-62),width+1.8,False)
        f.line(path,color,width,False)
        f.line([(u-width*.16,v-width*.22) for u,v in path],tint(color,64),width*.26,False)
    slim=kind=="half"
    width=4.2 if slim else 5.4 if weeping else 6.4
    edge={"square": b*.5, "cat": b*.52, "heart": b*.36, "lower": b*.42, "lower_square": b*.42}.get(kind,b*.2)
    top=b*(.18 if kind=="heart" else .32)
    def reach(v, way):
        """How far the right lens goes at this height, so rods stop on its rim."""
        rim=lens(kind,1,a,b)
        return max(way*u for u,w in rim if abs(w+v)<5)
    for s in (-1,1):
        rod([(300+s*(half+reach(edge,1)),y-edge),(300+s*(half+a+24),y-edge-3)],width)
    inner=half-reach(top,-1)
    rod([(300+u*inner,y-top-7*(1-u*u)) for u in np.linspace(-1,1,17)],width)
    for s in (-1,1):
        rim=lens(kind,s,a,b)
        if kind.startswith("lower"):
            # Open above the eye, like half of a frame turned upside down.
            cut=next(i for i,(u,v) in enumerate(rim) if v<-b*.44)
            back=next(i for i in range(len(rim)-1,-1,-1) if rim[i][1]<-b*.44)
            rim=rim[back+1:-1]+rim[:cut]
        if slim:
            # Only the upper half is framed. A thin wire holds the lens below.
            wire=weep(rim) if s in weeping else rim
            f.line([(300+s*half+u,y+v) for u,v in wire],tint(color,-20)+("" if s in weeping else "77"),2.2 if s in weeping else 1.6,False)
            rim=oval(0,0,a,b,math.pi*.96,math.pi*2.04)
        elif s in weeping:
            rim=weep(rim)
        rod([(300+s*half+u,y+v) for u,v in rim],width)


class Clip:
    """Draw around (0,0), then place, turn and scale it on the head."""
    def __init__(self, f, x, y, size, turn):
        self.f,self.x,self.y,self.k=f,x,y,size
        self.c,self.s=math.cos(math.radians(turn)),math.sin(math.radians(turn))

    def at(self, pts):
        return [(self.x+self.k*(u*self.c-v*self.s),self.y+self.k*(u*self.s+v*self.c)) for u,v in pts]

    def patch(self, pts, color, loft=4, stitch=True, flat=False, depth=1):
        self.f.patch(self.at(pts),color,loft*self.k,stitch,flat=flat,depth=depth)

    def dot(self, x, y, a, b, color, loft=2, stitch=True):
        self.patch(oval(x,y,a,b),color,loft,stitch,True)

    def line(self, pts, color, width, smooth=True):
        self.f.line(self.at(pts),color,width*self.k,smooth)


    def cut(self, pts, pad=14):
        """Distance inside the outline in page pixels, and where that box sits on the page."""
        xy=self.f.place(self.at(pts))
        lo=np.floor(xy.min(0)).astype(int)-pad
        w,h=np.ceil(xy.max(0)).astype(int)+pad-lo
        mask=Image.new("L",(int(w)*3,int(h)*3))
        ImageDraw.Draw(mask).polygon([tuple(v) for v in (xy-lo)*3],255)
        cover=np.asarray(mask.resize((int(w),int(h)),Image.Resampling.BOX),dtype="f")/255
        return cover,distance_transform_edt(cover>.5),(int(lo[0]),int(lo[1]))

    def lay(self, rgb, alpha, at):
        sheet=np.dstack([np.broadcast_to(np.asarray(rgb,dtype="f"),(*alpha.shape,3)),alpha*255])
        ink=Image.fromarray(np.clip(sheet,0,255).astype("uint8"),"RGBA")
        x,y=at
        self.f.page.alpha_composite(ink,(max(x,0),max(y,0)),(max(-x,0),max(-y,0)))

    def shadow(self, cover, at, strength=.36, drop=3):
        self.lay((70,38,44),gaussian_filter(np.roll(cover,drop,0),2.2)*strength,at)

    def gel(self, pts, color, clear=1, loft=5, shade=True, shine=1):
        """Poured resin. `clear` below 1 lets the hair show through."""
        cover,inside,at=self.cut(pts)
        r=max(2,loft*self.k*2)
        roll=gaussian_filter(np.minimum(inside/r,1),r*.28)
        gy,gx=np.gradient(roll)
        lit=(gx*.6+gy)*r
        if shade:
            self.shadow(cover,at,.36 if clear==1 else .26)
        rgb=np.array(ImageColor.getrgb(color)[:3],dtype="f")+(lit*20-14*(1-roll))[:,:,None]
        # Light gathers at the far edge of clear resin.
        rgb+=(np.clip(-lit,0,1)*(16 if clear==1 else 50))[:,:,None]
        gleam=np.clip((lit-.62)/.3,0,1)*np.clip((inside-1.5)/2,0,1)*.8*shine
        rgb=rgb*(1-gleam[:,:,None])+255*gleam[:,:,None]
        self.lay(rgb,cover*np.clip(clear+(1-roll)*.3*(clear<1)+gleam*.5,0,1),at)

    def fluff(self, pts, color, shade=True):
        """Looped fleece with a fuzzy outline."""
        cover,inside,at=self.cut(pts)
        out=distance_transform_edt(cover<=.5)
        def tufts(sigma):
            n=gaussian_filter(self.f.rng.standard_normal(cover.shape,dtype="f"),sigma)
            return n/n.std()
        loops=tufts(1.7)
        edge=np.clip((inside-out+loops*1.3+tufts(.7)*.6)/1.6+.5,0,1)
        roll=gaussian_filter(np.minimum(inside/(8*self.k),1),2.4*self.k)
        gy,gx=np.gradient(roll)
        ly,lx=np.gradient(loops)
        if shade:
            self.shadow(edge,at,.4)
        light=(lx*.5+ly)*17+loops*4+(gx*.5+gy)*self.k*95-20*(1-roll)+6
        self.lay(np.array(ImageColor.getrgb(color)[:3],dtype="f")+light[:,:,None],edge,at)

    def rosy(self, x, y, a, b, color="#f2918f", strength=.6):
        cover,_,at=self.cut(oval(x,y,a,b))
        self.lay(ImageColor.getrgb(color)[:3],gaussian_filter(cover,2.4)*strength,at)

    def bead(self, x, y, r, color=DARK):
        self.line([(x,y-.01),(x,y+.01)],color,r*2,False)

    def badge(self, pts, color, rim):
        """Embroidered patch: a corded border around satin stitches."""
        self.shadow(*self.cut(pts)[::2],.4)
        self.patch(pts,color,3,.5,True)
        self.line(list(pts)+[pts[0]],rim,2.6,False)


def snap(q, color, tint):
    """A lacquered snap clip: a long drop with a pressed slot."""
    body=loop([(-34,0),(-28,-7),(-8,-11),(14,-13.5),(28,-10),(34,0),(28,10),(14,13.5),(-8,11),(-28,7)])
    q.gel(body,color,1,4)
    slot=loop([(-17,0),(4,-4.8),(17,-4.8),(22,0),(17,4.8),(4,4.8)])
    q.gel(slot,tint(color,-52),1,2,False,0)
    q.gel([(u*.9-1.5,v*.52) for u,v in slot],tint(color,14),1,2,False,.5)


def pinned(q, kind, color, accent, tint):
    if kind=="snap":
        for v,shade in ((-14,color),(15,tint(color,26))):
            sub=Clip(q.f,*q.at([(0,v)])[0],q.k*.86,math.degrees(math.atan2(q.s,q.c)))
            snap(sub,shade,tint)
    elif kind=="cherry":
        for x,y in ((-14,14),(13,19)):
            q.line([(x,y-10),(x*.5,-8),(3,-23)],"#6f8f58",2.8)
        q.patch([(3,-23),(12,-34),(28,-33),(34,-24),(22,-17),(10,-17)],"#8bb072",4,.4)
        q.line([(6,-23),(28,-27)],"#6f8f58",1.4)
        for x,y in ((-14,14),(13,19)):
            q.gel(oval(x,y,13.5,13),color,1,8)
    elif kind=="strawberry":
        q.patch([(0,30),(-15,17),(-23,-2),(-15,-15),(0,-17),(15,-15),(23,-2),(15,17)],color,8)
        for x,y in ((-11,-3),(0,2),(11,-3),(-6,12),(6,12),(0,21)):
            q.dot(x,y,1.5,2.2,"#ffe9b8",.6)
        for s in (-1,0,1):
            q.patch([(0,-14),(s*13-5,-19),(s*20,-22+abs(s)*8),(s*13+5,-13)] if s else [(-6,-13),(-3,-24),(3,-24),(6,-13)],"#7fa877",3)
        q.line([(0,-20),(3,-29)],"#6f8f58",3)
    elif kind=="pearl":
        q.line([(-34,4),(34,4)],"#b58a44",7,False)
        q.line([(-34,3),(34,3)],"#e8c06a",5,False)
        for i,x in enumerate((-28,-14,0,14,28)):
            r=8.6 if i%2 else 10
            q.gel(oval(x,1,r,r),tint(color,-12),1,r*.8,i==0,.6)
            q.rosy(x+r*.25,1+r*.3,r*.5,r*.4,"#f3cfd2",.5)
            q.bead(x-r*.34,1-r*.38,r*.2,"#ffffff")
    elif kind=="ribbon":
        for s in (-1,1):
            q.patch([(0,2),(s*12,8),(s*27,42),(s*15,39),(s*7,46)],tint(color,-18),4,.3*s)
        for s in (-1,1):
            q.patch([(0,0),(s*20,-21),(s*42,-23),(s*49,-4),(s*42,15),(s*20,13)],color,8,.3*s)
            q.line([(s*9,-1),(s*30,-6)],tint(color,-44),2)
            q.line([(s*10,4),(s*26,5)],tint(color,-34),1.6)
        q.dot(0,0,9,11,tint(color,16),4)
    elif kind.startswith("fluff_"):
        fluffy(q,kind[6:],color,tint)
    elif kind.startswith("bar_"):
        bar(q,kind[4:],color,tint)
    elif kind.startswith("cookie_"):
        cookie(q,kind[7:],color,tint)
    elif kind.startswith("patch_"):
        emblem(q,kind[6:],color,tint)
    elif kind in ("jelly_flower","jelly_heart","orange"):
        # A clear duckbill clip shows behind the charm.
        q.gel(loop([(-4,-8),(20,-8.5),(37,-6.5),(42,0),(37,6.5),(20,8.5),(-4,8)]),tint(color,50) if kind!="orange" else "#fff3e2",.62,4)
        q.line([(24,-4),(34,-3)],"#ffffffaa",1.6,False)
        q.line([(24,4),(34,3)],"#ffffff66",1.2,False)
        if kind=="jelly_flower":
            petals=[(round(math.sin(i*2*math.pi/5)*15.5-10,2),-math.cos(i*2*math.pi/5)*15.5) for i in range(5)]
            q.gel([(u-10,v) for u,v in bloom(5,18,27)],color,.8,6)
            for x,y in petals:
                for t in range(5):
                    q.bead(x+2.7*math.sin(t*1.257),y-2.7*math.cos(t*1.257),1.7,"#fffaf2")
                q.bead(x,y,1.3,"#f2b63f")
            q.gel(oval(-10,0,7,7),tint(color,48),.9,4,False)
        elif kind=="jelly_heart":
            q.gel(heart(-9,1,27,26),color,.8,7)
            for x,y,r,c in ((-19,-3,2.2,"#fff6c9"),(-2,-7,1.6,"#ffffff"),(-9,5,2.6,"#ffffff"),(3,0,1.5,"#fff6c9"),(-13,12,1.6,"#ffffff"),(-10,-5,1.2,"#fff6c9")):
                q.patch([(x+math.sin(i*math.pi/5)*r*(1.9 if i%2==0 else .9),y-math.cos(i*math.pi/5)*r*(1.9 if i%2==0 else .9)) for i in range(10)],c,1,flat=True,depth=.3)
        else:
            q.gel(oval(-9,0,25,25),color,1,4)
            q.gel(oval(-9,0,21,21),"#fff0d2",1,2,False,0)
            for i in range(8):
                t=i*math.pi/4+.39
                wedge=[(-9+r*math.cos(t+a),r*math.sin(t+a)) for r,a in ((3,0),(13,-.32),(17.5,-.27),(18.6,0),(17.5,.27),(13,.32))]
                q.gel(loop(wedge),tint(color,14),.92,2.4,False,.7)
    elif kind=="jelly_drops":
        for i,(dy,lean) in enumerate(((-15,-13),(0,0),(15,13))):
            sub=Clip(q.f,*q.at([(0,dy)])[0],q.k,math.degrees(math.atan2(q.s,q.c))+lean)
            sub.gel(loop([(-33,0),(-28,-4.5),(0,-6),(22,-8),(31,-5),(34,0),(31,5),(22,8),(0,6),(-28,4.5)]),tint(color,(44,14,-22)[i]),.84,4)
            sub.bead(25,0,1.7,"#ffffffaa")
    elif kind=="mushroom":
        q.gel(loop([(-9,2),(9,2),(12,18),(9,27),(-9,27),(-12,18)]),"#fff1dc",1,6)
        q.gel(loop([(-31,5),(-28,-10),(-14,-24),(0,-28),(14,-24),(28,-10),(31,5),(16,9),(0,10),(-16,9)]),color,1,8)
        for x,y,a,b in ((-15,-7,5.5,5),(4,-16,5,4.2),(17,-3,4.6,4.4),(1,1,3.4,3)):
            q.gel(oval(x,y,a,b),"#fff8ec",1,2,False,.3)
        for s in (-1,1):
            q.bead(s*5,16,1.6)
            q.rosy(s*8.5,20,3,2)
        q.line([(-2,19),(0,20.5),(2,19)],DARK,1.1)
    elif kind=="crochet":
        for ring,(n,r,size,shade) in enumerate(((13,22,7.4,color),(10,14.5,6.4,"#f7c3cf"),(7,7.5,5.2,tint("#f7c3cf",-16)))):
            if not ring:
                q.shadow(*q.cut(oval(0,0,28,28))[::2],.42)
            for i in range(n):
                t=i*2*math.pi/n+ring*.3
                c,s=math.cos(t),math.sin(t)
                q.patch(oval(c*r,s*r,size,size),shade,3,.6,True)
                for w in (-.55,0,.55):
                    q.line([(c*(r-size*.7)-s*w*3,s*(r-size*.7)+c*w*3),(c*(r+size*.72)-s*w*8,s*(r+size*.72)+c*w*8)],tint(shade,-30),.9,False)
        q.patch(oval(0,0,4.6,4.6),"#fbe3a6",3,.5,True)
    elif kind=="buttons":
        for x,y,r,shade,holes in ((-24,7,14,color,2),(25,-9,12.5,"#ef8a55",4),(3,9,15,"#d9576b",4),(-7,-12,10.5,"#fbf0dc",4),(23,13,9,"#a9cf6d",2)):
            q.gel(oval(x,y,r,r),shade,1,3)
            q.gel(oval(x,y,r*.68,r*.68),tint(shade,-16),1,2,False,0)
            spots=[(-1,0),(1,0)] if holes==2 else [(-1,-1),(1,1),(1,-1),(-1,1)]
            for u,v in spots:
                q.bead(x+u*r*.2,y+v*r*.2,r*.1,tint(shade,-105))
            for k in range(0,holes,2):
                (a,b),(c,d)=spots[k:k+2]
                q.line([(x+a*r*.2,y+b*r*.2),(x+c*r*.2,y+d*r*.2)],"#fff8ec" if shade!="#fbf0dc" else "#d9576b",1.3,False)
    elif kind=="gingham":
        q.gel(pill(41,14,22,3.4),"#fff4ee",.8,4)
        q.patch([(-34,-9),(34,-9),(34,9),(-34,9)],"#fff6f2",1.5,flat=True,depth=.5)
        for x in range(-30,34,8):
            q.line([(x,-7),(x,7)],color+"88",4,False)
        for y in (-5.5,2.5):
            q.line([(-32,y+1.4),(32,y+1.4)],color+"88",4,False)
        knot=Clip(q.f,*q.at([(-22,-2)])[0],q.k*.44,math.degrees(math.atan2(q.s,q.c)))
        pinned(knot,"ribbon","#9fd3cb",accent,tint)
    elif kind=="button_snap":
        sub=Clip(q.f,*q.at([(12,0)])[0],q.k*1.08,math.degrees(math.atan2(q.s,q.c))+180)
        snap(sub,"#fff3ec",tint)
        for x,y in ((10,-9.4),(20,-8.8),(30,-7.5),(39,-4.6),(10,9.4),(20,8.8),(30,7.5),(39,4.6)):
            q.bead(x,y,1.5,tint(color,-10))
        q.shadow(*q.cut(oval(-15,0,20,20))[::2],.42)
        q.patch(oval(-15,0,20,20),color,6,flat=True)
        for i in range(-2,3):
            for j in range(-2,3):
                if math.hypot(i,j)<2.4 and (i+j)%2==0:
                    q.bead(-15+i*7,j*7,1.2,"#ffffffbb")
        knot=Clip(q.f,*q.at([(-15,-1)])[0],q.k*.42,math.degrees(math.atan2(q.s,q.c)))
        pinned(knot,"ribbon","#d9576b",accent,tint)


def fluffy(q, kind, color, tint):
    """Fleece animal heads."""
    if kind=="lamb":
        for s in (-1,1):
            q.fluff(loop([(s*20,-6),(s*33,-10),(s*41,-3),(s*36,5),(s*22,5)]),"#f0c9b4")
        q.fluff([(u*1.12,v-1) for u,v in bloom(9,24,29)],color)
        q.fluff(oval(0,6,19,14.5),"#f7dcc8",False)
        for x,y in ((-10,-17),(0,-20),(10,-17)):
            q.fluff(oval(x,y+5,8,7),color,False)
    else:
        for s in (-1,1):
            if kind=="cat":
                ear=[(s*8,-16),(s*27,-32),(s*31,-6)]
            elif kind=="pig":
                ear=loop([(s*10,-18),(s*20,-31),(s*30,-28),(s*29,-9),(s*20,-8)])
            else:
                ear=oval(s*22,-17,10.5,10.5)
            q.fluff(ear,tint(color,-8))
            if kind=="bear":
                q.fluff(oval(s*22,-16,5.5,5.5),"#f7dcb8",False)
            elif kind=="cat":
                q.fluff([(s*15,-16),(s*25,-25),(s*27,-10)],"#f7c3c9",False)
        q.fluff(loop([(-33,3),(-26,-14),(0,-20),(26,-14),(33,3),(25,18),(0,23),(-25,18)]),color)
        if kind=="cat":
            q.fluff(loop([(0,-12),(9,1),(22,9),(16,18),(0,21),(-16,18),(-22,9),(-9,1)]),"#fbf6f0",False)
    y=3 if kind=="lamb" else -1
    wide=9 if kind=="lamb" else 15
    for s in (-1,1):
        q.bead(s*wide,y,2.7 if kind!="lamb" else 2.2)
        q.rosy(s*(wide+6),y+8,5,3.4)
    if kind=="pig":
        q.fluff(oval(0,6,10,7),"#ef9aa8",False)
        for s in (-1,1):
            q.line([(s*3.4,4.6),(s*3.4,7.4)],"#a85868",2.2,False)
    elif kind=="bear":
        q.fluff(oval(0,7,10.5,8),"#fbead0",False)
        q.gel(oval(0,3.5,4,3),DARK,1,1.5,False,.4)
        q.line([(0,6),(0,10)],DARK,1.2,False)
    else:
        z=y+6
        q.gel(oval(0,z,2.4,1.7),"#e98795",1,1,False,0)
        q.line([(-6,z+3.4),(-4.6,z+5.6),(-2.4,z+5.8),(-.4,z+4),(0,z+2.6),(.4,z+4),(2.4,z+5.8),(4.6,z+5.6),(6,z+3.4)],DARK,1.2)


def bar(q, kind, color, tint):
    """A long glossy hair slide wearing a tiny face."""
    a,b=(34,17) if kind=="lemon" else (43,12.5)
    if kind=="bunny":
        for s in (-1,1):
            q.gel(loop([(s*4,-6),(s*3,-20),(s*8,-29),(s*14,-26),(s*15,-6)]),color,1,4)
            q.gel(loop([(s*7,-9),(s*7,-19),(s*9,-24),(s*11,-19),(s*11,-9)]),"#f28fa5",1,2,False,0)
    elif kind=="chick":
        for x,t in ((-4,-.5),(1,0),(6,.5)):
            q.gel(loop([(x*.4-2,-8),(x-3+t*4,-18),(x+t*8,-21),(x+3+t*4,-17),(x*.4+3,-8)]),color,1,2.4)
    else:
        q.gel(loop([(-29,-9),(-37,-6),(-42,0),(-37,6),(-29,9)]),color,1,3)
        q.gel(loop([(29,-9),(37,-6),(42,0),(37,6),(29,9)]),color,1,3)
    body=[(a*math.copysign(abs(math.cos(t))**.8,math.cos(t)),b*math.copysign(abs(math.sin(t))**.8,math.sin(t))) for t in np.linspace(0,2*math.pi,97)]
    q.gel(body,color,1,6)
    if kind=="lemon":
        q.gel(loop([(24,-13),(28,-24),(42,-28),(40,-17),(31,-10)]),"#86b865",1,3)
        q.line([(27,-13),(38,-24)],"#5f8f4a",1.2,False)
    for s in (-1,1):
        q.bead(s*8,0,2)
        q.rosy(s*14.5,4,3.6,2.3)
    if kind=="chick":
        q.gel(loop([(-4,2.6),(0,.6),(4,2.6),(0,6)]),"#f08a3c",1,1.5,False,.3)
    elif kind=="bunny":
        q.line([(-4,2.8),(-3,4.6),(-1.4,4.6),(0,3),(1.4,4.6),(3,4.6),(4,2.8)],DARK,1.2)
    else:
        q.line([(-3,3),(0,5.4),(3,3)],DARK,1.3)


def cookie(q, kind, color, tint):
    """A biscuit with a baked brown edge and piped icing."""
    baked="#a8693c"
    if kind=="paw":
        shape=loop([(-29,4),(-25,-16),(-11,-26),(0,-27),(11,-26),(25,-16),(29,4),(20,21),(0,27),(-20,21)])
        q.gel(shape,baked,1,4,shine=.5)
        q.gel([(u*.87,v*.87-.6) for u,v in shape],color,1,4,False,.4)
        q.gel(loop([(-12,11),(-9,3),(0,-2),(9,3),(12,11),(6,16),(0,14),(-6,16)]),"#f29aa8",1,4,False,.8)
        for x,y in ((-16,-3),(-6,-13),(6,-13),(16,-3)):
            q.gel(oval(x,y,4.3,5.2),"#f29aa8",1,3,False,.8)
    else:
        body=loop([(-40,1),(-31,-12),(-13,-17),(7,-12),(20,-4),(35,-16),(41,-12),(36,1),(41,14),(35,18),(20,6),(7,14),(-13,19),(-31,14)])
        q.gel(body,baked,1,4,shine=.5)
        q.gel([(-3+(u+3)*.89,1+(v-1)*.8) for u,v in body],color,1,4,False,.4)
        for x,r in ((-12,8),(-2,7.4),(8,5)):
            q.line([(x-3,-r),(x+2.5,-r*.5),(x-1,0),(x+2.5,r*.5),(x-3,r)],"#fffaf0",2.6)
        for y in (-5,1,7):
            q.line([(27,y*.7),(33,y*1.3)],"#fffaf0",2,False)
        q.bead(-26,-2,2.4)
        q.rosy(-23,5,3.6,2.4)


def emblem(q, kind, color, tint):
    """Iron-on embroidered patches."""
    if kind=="icecream":
        q.badge([(-15,3),(15,3),(2,34),(-2,34)],"#e9b779","#b9783f")
        for a,b in (((-9,6),(5,26)),((0,6),(8,18)),((9,6),(-5,26)),((0,6),(-8,18))):
            q.line([a,b],"#c98a4c",1.4,False)
        q.badge(loop([(-20,2),(-22,-10),(-13,-23),(0,-27),(13,-23),(22,-10),(20,2),(13,7),(7,3),(0,8),(-7,3),(-13,7)]),color,tint(color,-62))
        for x,y,c in ((-11,-9,"#fff6e4"),(-2,-19,"#8fc9d6"),(6,-8,"#ffdf86"),(13,-14,"#fff6e4"),(-4,-4,"#8fc9d6")):
            q.line([(x-1.6,y-1.2),(x+1.6,y+1.2)],c,2.4,False)
        q.badge(oval(3,-30,6,6),"#d8434f","#a82f3f")
    elif kind=="candy":
        for s in (-1,1):
            q.badge(loop([(s*15,0),(s*29,-14),(s*37,-12),(s*33,-4),(s*39,1),(s*33,6),(s*36,14),(s*28,14)]),color,tint(color,-62))
            for v in (-6,0,6):
                q.line([(s*20,v*.3),(s*29,v)],"#fff4ee",1.5,False)
        q.badge(oval(0,0,18,15),"#fff4ee",tint(color,-62))
        for x in (-9,0,9):
            r=13*math.sqrt(1-(x/18)**2)
            q.line([(x-2,-r+1),(x+2.5,0),(x-2,r-1)],color,4)
    else:
        for i,c in enumerate(("#ef8f96","#f7c873","#8fc7a4","#8fb4e0")):
            q.line([(4+(33-i*5)*math.cos(t),10-(33-i*5)*math.sin(t)) for t in np.linspace(.1,math.pi*.8,25)],c,5.4,False)
        q.badge(loop([(-34,13),(-36,3),(-27,-4),(-20,-13),(-7,-13),(1,-5),(11,-5),(15,4),(12,14),(-10,16)]),color,"#a9b8d6")
        for x in (-19,-3):
            q.bead(x,2,1.9,"#5a5870")
            q.rosy(x+(-6 if x<-10 else 6),7,3.4,2.2)
        q.line([(-14,5),(-11,7.6),(-8,5)],"#5a5870",1.3)


def clips(pin):
    """Read the pin option: a name, an object, or a list of either."""
    result=[]
    for i,item in enumerate(pin if isinstance(pin,(list,tuple)) else [pin]):
        spec=dict(item) if isinstance(item,dict) else dict(kind=item)
        if wrong:=spec.keys()-{"kind","at","color","size","turn"}:
            raise ValueError(f"发夹没有 {sorted(wrong)}，可选 kind、at、color、size、turn")
        kind=spec.get("kind")
        if kind=="none":
            continue
        if kind not in CLIPS:
            raise ValueError(f"pin 可选 {('none',)+CLIPS}")
        if kind in ("star","bow") and len(spec)==1 and i==0:
            result.append(dict(kind=kind,classic=True))
            continue
        x,y=spec.get("at") or SLOTS[i%len(SLOTS)]
        side=1 if x>=300 else -1
        lean=0 if abs(x-300)<40 else 24
        flat=kind in LONG
        turn=spec.get("turn")
        result.append(dict(kind=kind,at=(x,y),color=spec.get("color"),size=spec.get("size",1)*1.22,
                           turn=turn if turn is not None else side*(lean+(10 if flat else -8))))
    return result


def wear(f, pins, accent, tint, classic):
    for pin in pins:
        if pin.get("classic"):
            classic(pin["kind"])
            continue
        kind=pin["kind"]
        q=Clip(f,*pin["at"],pin["size"],pin["turn"])
        if kind=="star":
            q.patch([(math.sin(i*math.pi/5)*r,-math.cos(i*math.pi/5)*r) for i,r in enumerate([25,12]*5)],pin["color"] or "#ffda89",3)
        elif kind=="bow":
            q.k*=.72
            pinned(q,"ribbon",pin["color"] or "#ffe1c6",accent,tint)
        else:
            pinned(q,kind,pin["color"] or SHADES[kind],accent,tint)
