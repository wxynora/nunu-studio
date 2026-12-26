"""A continuous eye pattern. Local x points towards the temple on both sides."""
import math
from PIL import ImageDraw


def deep(color):
    return '#'+''.join(f'{round(int(color[i:i+2],16)*.2+8):02x}' for i in (1,3,5))


def blend_color(a, b, t):
    return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}' for i in (1,3,5))


def embroider(f, sign, shape, settings, eyes, skin, hair, brows, crease, tint, lids, sparkle, tears):
    defaults = dict(width=66, height=76, spacing=152, y=350, shine=[-2,-15,9.5],
                    brow_color=tint(hair,-48), brow_width=5, brow_shift=0,
                    crease_color="#d08f86", crease_width=2.6, crease_gap=6.5,
                    stroke=10, bean_radius=15,
                    ink="#1c1a22", lid=11, tilt=0, fill=7,
                    arch=1 if shape=="round" else 0,
                    tail=24,
                    drop=39 if shape=="round" else 36)
    if unknown := settings.keys() - defaults.keys():
        raise ValueError(f"未知眼绣参数 {unknown}")
    p=defaults | settings
    sx,sy=p["width"]/64,p["height"]/70
    if min(sx,sy)<=0 or p["lid"]<0 or p["tail"]<0:
        raise ValueError("眼宽高须为正，眼线厚度和眼尾长度不能为负")
    x,y=300+sign*p["spacing"]/2,p["y"]
    def coords(points):
        return [(x+sign*u*sx,y+v*sy) for u,v in points]

    def patch(points,color):
        f.patch(coords(points),color,1.5,True)

    def line(points,color,w):
        f.line(coords(points),color,w*sy)

    ink,arch,tilt=p["ink"],p["arch"],p["tilt"]
    closed=lids in ("sleep","happy","squeeze","spiral","bean","droop","half","puppy") or (lids=="wink" and sign==1)
    if closed:
        if lids=="bean":
            r=p["bean_radius"]
            if r<=0:
                raise ValueError("豆豆眼半径须为正")
            f.patch((x,y+3*sy,r*sx,r*1.1*sy),ink,2,True)
        elif lids=="puppy":
            f.patch((x,y+3*sy,34*sx,35*sy),ink,2.5,True)
            f.patch((x,y+3*sy,30*sx,31*sy),deep(eyes),2,True)
            for u,v,a,b in ((2,-11,15,12),(-15,14,9,8),(14,15,7,6)):
                f.patch((x+u*sx,y+v*sy,a*sx,b*sy),"#fffaf3",1.6,True)
        elif lids=="half":
            # A flat heavy lid over a cup-shaped iris.
            bowl=[(-31,-12),(31,-12)]+[(31*math.cos(i*math.pi/36),2+32*math.sin(i*math.pi/36)) for i in range(37)]
            f.patch(coords(bowl),deep(eyes),2,True,flat=True)
            f.patch(coords([(-22,-6),(20,-8),(24,2),(19,11),(-19,12),(-24,3)]),"#fffaf3",1.6,True)
            f.patch((x,y+21*sy,11*sx,5*sy),"#fffaf3",1.4,True)
            f.line(coords([(-37,-15),(37,-15)]),ink,10*sy)
            for u in (-37,37):
                f.patch((x+u*sx,y-15*sy,5*sy,5*sy),ink,1,True)
        elif lids=="droop":
            # A short satin block, slanting down towards the temple.
            patch([(-15,-12),(-7,-16),(6,-9),(20,2),(21,11),(14,14),(0,4),(-14,-3)],ink)
        elif lids in ("spiral","squeeze"):
            # Keep the ink continuous over the tight turn, with round thread ends.
            width=p["stroke"]
            if width<=0:
                raise ValueError("表情线宽须为正")
            if lids=="spiral":
                path=[]
                for i in range(181):
                    t=i/180
                    a=math.pi*(3.8*t-.45)
                    r=2+32*t
                    path.append((r*math.cos(a),r*math.sin(a)))
            else:
                path=[(26,-20),(-20,4),(26,27)]
            f.line(coords(path),ink,width*sy,smooth=False)
            # Cover the little wedges between adjacent segments on tight bends.
            scale=f.page.width/600
            r=width*sy*scale/2
            draw=ImageDraw.Draw(f.page)
            for px,py in f.place(coords(path)):
                draw.ellipse((px-r,py-r,px+r,py+r),fill=ink)
        elif lids=="sleep":
            patch([(-32,0),(-15,9),(10,10),(34,0),(23,12),(0,18),(-20,13)],ink)
        else:
            patch([(-34,9),(-19,-8),(4,-15),(26,-9),(38,4),(17,-2),
                   (-5,-4),(-24,3)],ink)
            line([(23,-6),(33,-12)],ink,4)
    else:
        def top(u):
            # An upright oval for round eyes, a level cut for flat ones.
            u=max(-32,min(32,u))
            # Tuck the inner rim beneath the curved start of the lash.
            inset=8*max(0,(-u-20)/12)**2 if shape=="flat" and p["lid"] else 0
            return (-35+inset)*(1-arch) - 37*arch*max(0,1-abs(u/32)**2.5)**.4 - tilt*u/32

        def cup(radius, height, i):
            a=i*math.pi/48
            bend=.8+.12*arch
            return (radius*math.copysign(abs(math.cos(a))**bend,math.cos(a)),height*max(0,math.sin(a)))

        # One solid dark oval, then one coloured panel. Nothing else goes inside.
        rim=[(u,top(u)) for u in range(-32,33)]+[cup(32,36,i) for i in range(49)]
        f.patch(coords(rim),ink,2,True,flat=True)
        start=p["fill"]
        if not -10<=start<30:
            raise ValueError("下半部绣色起点需在 -10 到 30 之间")
        # Thread ends never stop on a ruled line. A darker row interlocks with
        # the ink first, then the bright row stops a little short of it.
        for shade,grow,rise,rough in ((blend_color(eyes,ink,.5),.8,-.9,.8),(eyes,0,0,.65)):
            bowl=[(u,v) for u,v in (cup(25.5+grow,31.5+grow,i/2) for i in range(97)) if v>=start+rise]
            side=bowl[0][0]
            n=round(side*2/1.15)
            ends=f.rng.uniform(-rough,rough,n+1)
            ends[1::2]+=.45*rough
            upper=[(-side+2*side*i/n,start+rise+1.6*(1-2*i/n)**2+ends[i]) for i in range(n+1)]
            fray=f.rng.uniform(-.45,.3,len(bowl))
            lower=[(u*(1+d/26),v*(1+d/32)) for (u,v),d in zip(bowl,fray)]
            f.patch(coords(upper+lower),shade,1.2,.5*sign,flat=True)

        # The usual lids of this kind of doll. Both outlines share their order:
        # inner corner, over the lid, down to the tip, then back underneath.
        over={"round":[(-32.5,-19),(-26.5,-28),(-16.5,-35.5),(-5,-39),(10,-40.5),(24.5,-39),(37,-35.5),
                       (46,-30),(52.5,-23),(56,-15.5),(55,-7),(51.5,2)],
              "flat":[(-32,-27),(-28,-33),(-20,-37.5),(-5,-39.8),(10,-40),(24,-39.5),(37,-37),
                      (45,-34),(51,-28),(52,-21),(49,-13),(43,-4)]}
        under={"round":[(51.5,2),(49.5,-6),(45.5,-14),(39,-20.5),(31,-25),(22,-27),(0,-29),(-18,-24),(-32.5,-19)],
               "flat":[(43,-4),(42,-11),(40,-15),(36,-18),(32,-20),(22,-25),(0,-28),(-20,-25.5),(-32,-27)]}
        blend=min(1,max(0,arch))
        tail0=52+4*blend-32
        def shaped(table, thick):
            pts=[]
            for (u,v),(m,n) in zip(table["round"],table["flat"]):
                u,v=u*blend+m*(1-blend),v*blend+n*(1-blend)
                v+=(p["drop"]-(39 if shape=="round" else 36))*max(0,min(1,(u-30)/20))
                v+=thick*(p["lid"]-11)*(1-max(0,min(1,(u-40)/12)))
                if u>32:
                    u=32+(u-32)*p["tail"]/tail0
                pts.append((u,v-tilt*u/32))
            return pts
        from nunu import curve
        lid_top=curve(shaped(over,0),False)
        if p["lid"]:
            f.patch(coords(lid_top+curve(shaped(under,1),False)[1:]),ink,1.8,True,flat=True)

        if p["shine"] is not None:
            dx,dy,r=p["shine"]
            if r<=0:
                raise ValueError("高光半径应为正，关闭高光用 null")
            if sparkle=="dot":
                f.patch((x+dx*sx,y+dy*sy,r*sx,r*sy),'#fffaf3',1.6,True)
            else:
                if sparkle=="star":
                    symbol=[(math.sin(i*math.pi/4)*v,-math.cos(i*math.pi/4)*v)
                            for i,v in enumerate([2,.65]*4)]
                else:
                    symbol=[(-1.6,-.6),(-1,-1.4),(0,-.9),(1,-1.4),(1.6,-.6),(0,1.6)]
                patch([(dx*sign+r*u,dy+8+r*v) for u,v in symbol],"#fff4ae" if sparkle=="star" else "#ffafbc")
    if tears:
        if lids=="puppy" and sign==-1:
            pass
        elif lids=="puppy":
            patch([(6,31),(14,31),(17,45),(10,52),(3,45)],"#78c4ec")
            line([(8,36),(8,44)],"#e8f8ff",2.6)
        else:
            patch([(16,28),(26,22),(35,26),(37,39),(30,44),(20,41)],"#96caec")
            line([(23,30),(30,28)],"#ffffff",3)
    # Local x runs from the bridge of the nose towards the temple.
    if brows in ("tiny","pleading"):
        # Short pink stitches below the fringe, never hair coloured.
        mark={"tiny":[(-10,-43),(8,-44)],"pleading":[(-24,-41),(-6,-29)]}[brows]
        mark=[(u,v+p["brow_shift"]-(8 if lids in ("puppy","half") else 0)) for u,v in mark]
        line(mark,"#ea8285",4)
    elif brows != "none":
        profile = {
            "arc": [(-30,-55),(-15,-59),(3,-60),(22,-56),(30,-52)],
            "straight": [(-29,-56),(-12,-57),(10,-57),(29,-56)],
            "angled": [(-30,-53),(-12,-58),(11,-64),(31,-65)],
            "worried": [(-29,-65),(-16,-58),(0,-54),(24,-53)],
        }[brows]
        # Taper at the temple like a short run of satin stitches.
        widths = [p["brow_width"] * (.64-.47*i/(len(profile)-1))
                  for i in range(len(profile))]
        center = [(u,v+p["brow_shift"]) for u,v in profile]
        upper = [(u,v-r) for (u,v),r in zip(center,widths)]
        lower = [(u,v+r) for (u,v),r in zip(center,widths)]
        patch(upper+lower[::-1],p["brow_color"])

    if not closed and crease != "none":
        if crease == "auto":
            crease = "arc" if shape == "round" else "short"
        # The fold is the lid's own upper outline, moved straight outwards.
        start,end = {"arc":(-20,29), "short":(-20,4), "parallel":(-29,45)}[crease]
        fold=[]
        for (a,b),(c,d) in zip(lid_top,lid_top[2:]):
            u,v=(a+c)/2,(b+d)/2
            size=math.hypot(c-a,d-b)
            if start<=u<=end and size and c>=a:
                fold.append((u+(d-b)/size*p["crease_gap"],v-(c-a)/size*p["crease_gap"]))
        line(fold[::3]+fold[-1:],p["crease_color"],p["crease_width"])
