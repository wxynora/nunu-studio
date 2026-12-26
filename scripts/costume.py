"""Hats and animal hoods. They go over the hair and share the head's joint."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageChops

HOODS = ("bear", "bunny", "cat", "frog", "deer", "duck", "mouse")
HATS = ("none", *HOODS, "santa", "strawberry")
# A costume brings its own colours. Anything set by hand still wins.
COSTUMES = {
    "bear": dict(jacket="#c0936d", accent="#f3d9bd"),
    "bunny": dict(jacket="#f3d3da", accent="#fff1ee"),
    "cat": dict(jacket="#8d8a99", accent="#f6e9e4"),
    "frog": dict(jacket="#9cc587", accent="#f7efc4"),
    "deer": dict(jacket="#a87a58", accent="#f3dcc0"),
    "duck": dict(jacket="#f7d568", accent="#fff6d8", shoe_color="#f2a04e"),
    "mouse": dict(jacket="#b3aeb8", accent="#f7ecea"),
    "santa": dict(jacket="#d2424c", skirt="#d2424c", accent="#4f8a5b"),
    "strawberry": dict(jacket="#e4566a", accent="#6fa65c"),
}
OUTER = [(0,12),(68,17),(133,41),(188,87),(225,150),(241,220),(241,298),(223,372),(184,420),(136,443),(88,452)]
OPEN = [(88,447),(122,425),(154,382),(164,312),(157,240),(127,184),(72,151),(0,142)]


def both(half):
    """Mirror a half outline that starts on the centre line."""
    return [(300-x,y) for x,y in reversed(half)]+[(300+x,y) for x,y in half[1:]]


def soft(points):
    from nunu import curve
    return curve(points,False)


def lining(f, color, tint):
    f.felt(soft(both(OUTER)),tint(color,-30),16,0)


STRAPS = ("loop", "beads", "braid", "ribbon", "chain", "clasp", "none")


def loop(f, color, tint, x=300, y=54):
    """A small cloth loop on the crown. Every longer strap hooks into it."""
    style=getattr(f,"strap","loop")
    if style=="none":
        return
    path=[(x-9,y),(x-11,y-16),(x,y-25),(x+11,y-16),(x+9,y)]
    f.line(path,tint(color,-28),4.5)
    f.line(path,tint(color,22),1.6)
    f.hook=(x,y-23)


def trimmed(f, outline):
    """Tuck loose hair inside the hood."""
    from nunu import S, TOP
    mask=Image.new("L",f.page.size)
    ImageDraw.Draw(mask).polygon([(x*S,(y+TOP)*S) for x,y in outline],255)
    f.page.putalpha(ImageChops.multiply(f.page.getchannel("A"),mask))


def fleece(f, path, width, color="#fffaf3"):
    """A fluffy band, built from overlapping tufts with one scalloped edge."""
    path=np.array(soft(path))
    walk=np.r_[0,np.cumsum(np.hypot(*np.diff(path,axis=0).T))]
    n=max(4,round(walk[-1]/(width*.62)))
    at=np.linspace(0,walk[-1],n)
    xs,ys=np.interp(at,walk,path[:,0]),np.interp(at,walk,path[:,1])
    ring=[]
    dx,dy=np.gradient(xs),np.gradient(ys)
    size=np.hypot(dx,dy)
    nx,ny=-dy/size,dx/size
    for side in (1,-1):
        order=range(n) if side==1 else range(n-1,-1,-1)
        for i in order:
            for t in (-.5,0,.5):
                r=width*(.5+.11*math.cos(t*math.pi))
                step=t*size[i]*side
                ring.append((xs[i]+side*nx[i]*r+dx[i]/size[i]*step,ys[i]+side*ny[i]*r+dy[i]/size[i]*step))
    f.felt(ring,color,width*.42,4)


def pompom(f, x, y, r, color="#fffaf3"):
    f.felt([(x+(r+1.2*math.cos(9*a))*math.cos(a),y+(r+1.2*math.cos(9*a))*math.sin(a))
            for a in np.linspace(0,2*math.pi,73)[:-1]],color,r*.8,4)


def disc(f, x, y, a, b, color, loft=12):
    f.felt([(x+a*math.cos(t),y+b*math.sin(t)) for t in np.linspace(0,2*math.pi,61)[:-1]],color,loft,3)


def closed(points):
    from nunu import curve
    return curve(points)


def hood(f, kind, color, accent, tint):
    trimmed(f,soft(both(OUTER)))
    ink="#4a3636"
    for s in (-1,1):
        def m(points):
            return [(300+s*x,y) for x,y in points]
        if kind=="bear":
            disc(f,300+s*146,42,46,44,color,18)
            disc(f,300+s*148,44,27,25,accent)
        elif kind=="cat":
            f.felt(closed(m([(74,40),(108,2),(146,-32),(158,-33),(166,-20),(178,34),(186,96),(120,70)])),color,18,3)
            f.felt(closed(m([(112,30),(147,-8),(154,-8),(163,34),(166,66)])),"#f3b9bd",10,2)
        elif kind=="deer":
            for path in ([(92,40),(100,6),(122,-22),(126,-36)],[(103,2),(88,-14),(86,-26)],[(112,-10),(136,-10),(148,-22)]):
                f.line(m(path),"#7a563f",13)
            for path in ([(92,40),(100,6),(122,-22),(126,-36)],[(103,2),(88,-14),(86,-26)],[(112,-10),(136,-10),(148,-22)]):
                f.line(m([(x-1.5,y-1.5) for x,y in path]),"#94705a",6)
            f.felt(closed(m([(150,66),(184,34),(222,26),(240,38),(228,66),(192,92)])),color,14,3)
            f.felt(closed(m([(176,62),(200,44),(224,40),(212,60),(190,74)])),accent,8,2)
        elif kind=="mouse":
            disc(f,300+s*150,38,62,60,color,20)
            disc(f,300+s*152,41,41,40,"#f3b6bd")
        elif kind=="frog":
            disc(f,300+s*104,30,45,43,color,18)
    f.felt(soft(both(OUTER))+soft([(300+x,y) for x,y in OPEN]+[(300-x,y) for x,y in OPEN[-2::-1]]),color,34,7,dome=242)
    if kind=="bunny":
        # Lop ears hang from the crown, outside the hood.
        for s in (-1,1):
            f.felt(closed([(300+s*x,y) for x,y in [(84,36),(118,12),(164,18),(206,58),(238,122),(252,186),(240,226),
                           (214,230),(194,200),(180,142),(150,92),(108,64)]]),tint(color,3),18,8)
            f.felt(closed([(300+s*x,y) for x,y in [(150,44),(188,72),(216,126),(231,184),(224,208),(211,198),
                           (198,144),(176,92)]]),"#f0a9b6",10,0)
    if kind=="duck":
        # Two wisps of down, off to one side of the loop.
        f.felt(closed([(318,24),(322,0),(338,-20),(352,-24),(350,-10),(342,8),(336,26)]),tint(color,5),6,3)
        f.felt(closed([(330,26),(346,8),(364,0),(374,4),(366,14),(352,24),(344,32)]),tint(color,-4),6,3)
    # A sleepy little animal face, stitched above the opening.
    if kind=="frog":
        for s in (-1,1):
            f.patch((300+s*106,26,25,24),"#fffaf3",5,True)
            f.patch((300+s*103,28,13,14),ink,3,True)
            f.patch((300+s*103-4,22,4,4),"#fffaf3",1,True)
        f.line([(262,98),(280,108),(300,111),(320,108),(338,98)],tint(color,-62),4)
        for s in (-1,1):
            f.patch((300+s*62,100,10,6),"#f2a7a0",2,True)
    else:
        for s in (-1,1):
            f.patch((300+s*42,92,6.5,7.5),ink,2.5,True)
            f.patch((300+s*64,107,10,6),"#f0a3a0",2,True)
            if kind in ("cat","mouse"):
                for y,v in ((94,90),(103,104)):
                    f.line([(300+s*84,y),(300+s*106,v)],tint(color,-52),2.4)
        if kind=="bear":
            f.patch((300,108,21,15),accent,4,True)
        if kind=="duck":
            # A wide flat bill with a soft smile between its halves.
            f.patch([(270,107),(284,99),(300,96),(316,99),(330,107),(320,117),(300,121),(280,117)],"#ee9440",5,True)
            f.patch([(272,105),(285,97),(300,94),(315,97),(328,105),(314,109),(300,107),(286,109)],"#f7ab57",4,True)
            for s in (-1,1):
                f.patch((300+s*6,100,1.5,1.2),"#b9662a",.6,True)
            loop(f,color,tint,300,26)
            return
        nose={"bear":ink,"deer":"#d8414b"}.get(kind,"#e88a96")
        r=1.5 if kind=="deer" else 1
        f.patch((300,103,7*r,5.2*r),nose,2.5,True)
        if kind!="deer":
            f.line([(289,112),(295,116),(300,110),(305,116),(311,112)],ink,2.6)
    loop(f,color,tint,300,26)


def santa(f, color, tint):
    """A slouching cone. The tip falls past the temple and ends in a pompom."""
    cone=[(106,116),(120,62),(166,20),(226,-10),(292,-22),(366,-15),(436,16),(492,68),(522,138),(510,154),(494,150),
          (478,134),(440,128),(380,128),(300,130),(200,126)]
    f.felt(closed(cone),color,30,8)
    for path in ([(392,14),(430,50),(454,92)],[(352,2),(392,36),(416,74)]):
        f.line(path,tint(color,-26),3)
        f.line([(x-2,y-2) for x,y in path],tint(color,18),1.6)
    fleece(f,[(100,130),(156,124),(230,131),(300,134),(370,131),(444,124),(500,130)],40)
    f.felt(closed([(470,58),(500,74),(526,118),(532,152),(512,162),(496,150),(488,118),(472,88)]),color,16,5)
    pompom(f,516,172,27)
    loop(f,color,tint,292,-12)


def strawberry(f, color, leaf, tint):
    """A knitted cap with cream seeds and a leafy collar."""
    cap=[(0,13),(68,18),(131,41),(186,85),(221,144),(233,186),(196,192),(140,178),(70,170),(0,167)]
    outer=soft(both(cap[:6]))
    under=soft([(300+x,y) for x,y in cap[5:]]+[(300-x,y) for x,y in cap[-2:4:-1]])
    f.felt(outer+under,color,34,8,dome=238)
    for x,y in ((-150,140),(-104,96),(-92,146),(-44,120),(0,146),(46,118),(94,146),(106,96),(152,140)):
        f.patch((300+x,y,3.6,5.6),"#fff0c2",1.6,True)
    edge=[(300+s*x,y-8) for s,half in ((-1,[(224,190),(140,180),(70,172)]),(1,[(0,169),(70,172),(140,180),(224,190)]))
          for x,y in half]
    f.line(edge,tint(color,-30),2)
    for tip in ((-112,62),(-66,92),(0,102),(66,92),(112,62)):
        x,y=tip
        length=math.hypot(x,y-24)
        nx,ny=-(y-24)/length*17,x/length*17
        f.felt(closed([(300,18),(300+x*.5+nx,24+(y-24)*.5+ny),(300+x,y),(300+x*.5-nx,24+(y-24)*.5-ny)]),leaf,8,3)
        f.line([(300+x*.2,24+(y-24)*.2),(300+x*.8,24+(y-24)*.8)],tint(leaf,-28),1.6)
    f.patch((300,20,13,9),tint(leaf,-12),5)
    loop(f,leaf,tint,300,20)


def wear(f, kind, color, accent, tint):
    if kind in HOODS:
        hood(f,kind,color,accent,tint)
    elif kind=="santa":
        santa(f,color,tint)
    elif kind=="strawberry":
        strawberry(f,color,accent,tint)
