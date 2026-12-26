"""Long straps for hanging the doll on a bag. Drawn above the head, on their own layer."""
import math

import numpy as np

# Height of the strap above the doll's cloth loop, and the free space over it.
LENGTH, MARGIN = 250, 24
GOLD = "#e2b45c"


def even(points, step):
    """Walk along a path in equal steps."""
    p=np.asarray(points,float)
    run=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))])
    t=np.linspace(0,run[-1],max(2,round(run[-1]/step)+1))
    return np.stack([np.interp(t,run,p[:,i]) for i in (0,1)],1)


def draw(f, style, dye, x, y, tint, curve):
    """The strap rises from (x,y), the top of the cloth loop."""
    metal=GOLD if style!="chain" or dye is None else dye
    def at(points):
        return [(x+u,y-v) for u,v in points]
    def wire(points, width, shade=metal):
        q=at(points)
        f.line(q,tint(shade,-72),width+2,False)
        f.line(q,shade,width,False)
        f.line([(a-width*.17,b-width*.2) for a,b in q],tint(shade,62),width*.26,False)
    def oval(cy, a, b, start=0, end=2*math.pi, cx=0):
        return [(cx+a*math.sin(t),cy+b*math.cos(t)) for t in np.linspace(start,end,60)]
    def drop(half, low, high):
        """An open loop: narrow where it is tied, round at the top."""
        k=high-low
        return curve([(2,low),(half*.62,low+k*.27),(half,low+k*.62),(half*.72,low+k*.9),(0,high),
                      (-half*.72,low+k*.9),(-half,low+k*.62),(-half*.62,low+k*.27),(-2,low)],False)
    def band(points, width, shade):
        f.line(at(points),tint(shade,-46),width+2,False)
        f.line(at(points),shade,width,False)
    def ring(cy=12, r=14):
        wire(oval(cy,r,r),4.6)

    if style=="beads":
        path=even(drop(56,38,236),18.2)
        f.line(at(path),"#b9a08c",2)
        for i,(u,v) in enumerate(path[:-1]):
            shade=(dye,"#fffaf0",tint(dye,38))[i%3]
            a,b=at([(u,v)])[0]
            r=10.2 if i%3==0 else 8.8
            f.patch((a,b,r,r),shade,6,True)
            f.patch((a-r*.34,b-r*.38,r*.24,r*.2),"#ffffff",1,True)
        ring()
    elif style=="braid":
        path=even(drop(50,46,238),6.2)
        # Pale rope is told apart by darker strands, or it fades into the paper.
        pale=sum(int(tint(dye,0)[i:i+2],16) for i in (1,3,5))>570
        f.line(at(path),tint(dye,-84 if pale else -44),19,False)
        way=np.gradient(path,axis=0)
        way/=np.hypot(*way.T)[:,None]
        side=np.stack([-way[:,1],way[:,0]],1)
        for i,(p,t,n) in enumerate(zip(path,way,side)):
            shade=dye if i//2%2 else tint(dye,-40 if pale else 30)
            f.line(at([p-n*7.4-t*4.6,p-n*2.4-t*2.6,p+n*2.4+t*2.6,p+n*7.4+t*4.6]),shade,4.8)
        # The two ends are bound together in a metal cap.
        band([(0,30),(0,56)],22,metal)
        for v in (35,51):
            f.line(at([(-10,v),(10,v)]),tint(metal,-52),1.8,False)
        f.line(at([(-6,33),(-6,53)]),tint(metal,62),3,False)
        ring()
    elif style=="ribbon":
        path=even(drop(50,52,238),5)
        band(path,19,dye)
        for d in (-6.6,6.6):
            way=np.gradient(path,axis=0)
            n=np.stack([-way[:,1],way[:,0]],1)/np.hypot(*way.T)[:,None]
            f.line(at(path+n*d),tint(dye,38),1.5,False)
        ring()
        for s in (-1,1):
            f.patch(at([(s*3,48),(s*27,34),(s*44,-2),(s*27,3),(s*17,-10)]),tint(dye,-14),5,.3*s)
            f.patch(at([(0,48),(s*32,74),(s*62,77),(s*69,52),(s*60,29),(s*30,34)]),dye,9,.3*s)
            f.line(at([(s*13,50),(s*42,56)]),tint(dye,-46),2.6)
        f.patch((x,y-49,13,14),tint(dye,14),6,True)
    elif style=="chain":
        ring()
        # Links alternate between lying flat and standing on edge.
        for i in range(7):
            wire(oval(36+i*22,*((9.5,15.5) if i%2 else (3.2,14))),5)
        hook(wire,f,at,metal,tint,curve,178,.62)
    elif style=="clasp":
        ring()
        # A stitched webbing tab between two metal ends.
        f.panel(at([(-15,28),(15,28),(15,122),(-15,122)]),dye,6)
        for u in (-10.5,10.5):
            for v in range(40,110,9):
                f.line(at([(u,v),(u,v+5)]),tint(dye,64),1.6,False)
        for v in (27,117):
            wire([(-15,v),(15,v)],9)
        hook(wire,f,at,metal,tint,curve,122,1)


def hook(wire, f, at, metal, tint, curve, base, k):
    """A swivel snap hook: an open metal curve closed by a spring gate."""
    q=lambda pts: [(u*k,base+v*k) for u,v in pts]
    wire(q([(12*math.sin(t),10+12*math.cos(t)) for t in np.linspace(0,2*math.pi,40)]),6*k+1)
    wire(q([(0,22),(0,36)]),15*k)
    wire(q([(-9,30),(9,30)]),5*k)
    wire(q(curve([(17,58),(18,44),(4,38),(-14,46),(-25,68),(-23,96),(-4,114),(17,107),(23,92)],False)),9.5*k)
    wire(q([(22,91),(18,57)]),6*k,tint(metal,20))
    f.patch((*at(q([(28,68)]))[0],6*k,5*k),metal,3,True)
