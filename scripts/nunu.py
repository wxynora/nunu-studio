"""A cut-and-sewn 2D puppet. Coordinates are in pattern units, not screen pixels."""
import base64
import io
import json
import math
from pathlib import Path

import numpy as np
import locks
from locks import fringe, hairline, back_hair
import wardrobe
import costume
import straps
import trinkets
from embroidery import embroider
from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, distance_transform_edt

S = 2
W, H = 600, 720
# Room above the pattern's y=0 for ears and hats.
TOP = 70
# Everything below the neck is cut on this short, chubby block.
NECK, WIDE, SHORT = 430, 1.13, .92
PIVOTS = {name: (x, y+TOP) if name in ("backHair","head","prop") else
          (300+(x-300)*WIDE, NECK+(y-NECK)*SHORT+TOP) for name,(x,y) in {"backHair": (300,402), "leftFoot": (261, 540), "rightFoot": (339, 540),
          "leftArm": (234, 450), "rightArm": (366, 450),
          "body": (300, 470), "skirt": (300, 500), "top": (300, 470), "head": (300, 402), "prop": (300, 402)}.items()}
# Dolls in a pair lean around the middle of the head.
LEAN = (300, 230+TOP)
DEFAULT = dict(hair="#b64e70", eyes="#8c5a78", skin="#ffe9de", jacket="#455473",
               accent="#c9627c", skirt="#dab7ad", bangs="split", cut="auto", tie="none",
               pin="bow", mouth="o", outfit="skirt", seed=14, pieces=None, hair_stitch="soft", thread_color=None,
               eye_shape="round", brows="auto", crease="auto", clothes=None, eye=None, expression="neutral",
               lids="open", sparkle="dot", tears=False, blush="soft",
               prop="none", hat="auto", hat_color=None, strap="loop", strap_color=None, glasses="none", glasses_color=None, tear="auto", shoes="auto", shoe_color=None, socks="#fff3e2")
SILVER = dict(hair="#c3bfd6", eyes="#9b86cf", jacket="#8f8abf", accent="#e7b45e",
              skirt="#5f5a80", bangs="side", cut="short", pin="star", eye_shape=None, mouth=None, outfit="shorts")

PRESETS = {"berry": {}, "silver": SILVER}


def curve(points, closed=True):
    p = np.array(points, float)
    ctrl = np.vstack([p[-1],p,p[:2]]) if closed else np.vstack([p[0],p,p[-1]])
    result = []
    for a,b,c,d in zip(ctrl,ctrl[1:],ctrl[2:],ctrl[3:]):
        for t in np.arange(0,1,.08):
            result.append(tuple(b+.5*t*((c-a)+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))))
    return result+[points[0] if closed else points[-1]]


def tint(hexcode, amount):
    rgb = np.array(ImageColor.getrgb(hexcode))
    return '#%02x%02x%02x' % tuple(np.clip(rgb+amount, 0, 255).astype(int))


# Named skins, light to dark. Any hex colour works too.
SKINS = {"porcelain":"#fff3ec", "fair":"#ffe9de", "peach":"#fbd9c4", "honey":"#eebf98",
         "tan":"#cf9468", "cocoa":"#99644a"}


def flush(skin):
    """Blush follows the skin: coral on light cloth, brick on dark cloth."""
    r,g,b=ImageColor.getrgb(skin)[:3]
    k=min(1,max(0,(232-(.3*r+.59*g+.11*b))/120))
    return tuple(round(a*(1-k)+c*k) for a,c in zip((250,130,135),(176,58,50)))


class Fabric:
    def __init__(self, rng, block=False, hair_stitch="soft", thread_color=None):
        self.hair_stitch=hair_stitch
        self.thread_color=thread_color
        self.rng = rng
        self.block = block
        self.page = Image.new("RGBA", (W*S,H*S))
        self.rosy = (250,130,135)

    def place(self, points):
        """Pattern units to page pixels."""
        q = np.array(points,float)
        if self.block:
            q = (q-[300,NECK])*[WIDE,SHORT]+[300,NECK]
        return (q+[0,TOP])*S

    def unplace(self, x, y):
        """Page pixels back to pattern units."""
        x,y = x/S,y/S-TOP
        if self.block:
            x,y = (x-300)/WIDE+300,(y-NECK)/SHORT+NECK
        return x,y

    def line(self, pts, color, width=1, smooth=True):
        """Even thread with round ends, drawn oversampled so curves stay clean."""
        path=self.place(curve(pts, False) if smooth and len(pts)>2 else pts)
        r=width*S/2
        lo=np.floor(path.min(0)-r-2).astype(int)
        size=np.ceil(path.max(0)+r+2).astype(int)-lo
        k=4
        mask=Image.new("L",tuple(int(v)*k for v in size))
        draw=ImageDraw.Draw(mask)
        q=[tuple(v) for v in (path-lo)*k]
        draw.line(q,255,width=max(1,round(r*2*k)),joint="curve")
        for x,y in q:
            draw.ellipse((x-r*k,y-r*k,x+r*k,y+r*k),fill=255)
        ink=Image.new("RGBA",tuple(int(v) for v in size),color)
        ink.putalpha(ImageChops.multiply(ink.getchannel("A"),mask.resize(ink.size,Image.Resampling.BOX)))
        x,y=(int(v) for v in lo)
        u,v=max(0,-x),max(0,-y)
        self.page.alpha_composite(ink,(x+u,y+v),(u,v))

    def panel(self, points, color, loft=5):
        # Keep the long edges of cut cloth straight, rounding only the corners.
        p=np.asarray(points,float)
        path=[]
        for i,b in enumerate(p):
            a,c=p[i-1],p[(i+1)%len(p)]
            u=b+(a-b)*.095
            v=b+(c-b)*.095
            for t in np.linspace(0,1,7):
                path.append(tuple((1-t)**2*u+2*t*(1-t)*b+t*t*v))
        self.patch(path,color,loft,flat=True)

    def patch(self, shape, color, loft=9, stitch=False, flat=False, depth=1):
        ellipse = isinstance(shape[0], (float,int))
        pts = [(shape[0]-shape[2],shape[1]-shape[3]),(shape[0]+shape[2],shape[1]+shape[3])] if ellipse else (shape if flat else curve(shape))
        xy = self.place(pts)
        x,y = np.floor(xy.min(0)).astype(int)-12
        w,h = np.ceil(xy.max(0)).astype(int)+12-[x,y]
        mask = Image.new("L",(w,h))
        coords = [tuple(p) for p in xy-[x,y]]
        draw = ImageDraw.Draw(mask)
        (draw.ellipse if ellipse else draw.polygon)(coords,255)
        dist = distance_transform_edt(np.asarray(mask)>0).astype('f')
        noise = self.rng.standard_normal((h,w),dtype='f')
        yy,xx = np.ogrid[:h,:w]
        if stitch:
            # A number tilts the satin stitch, True keeps it nearly level.
            slant = .16 if stitch is True else stitch
            grain = gaussian_filter(noise,(.5,1.6))*20 + 11*np.sin(yy*1.9+xx*slant*1.9)
        else:
            grain = gaussian_filter(noise,(1.5,.38))*17 + noise*3
        roll = gaussian_filter(np.minimum(dist/(loft*S),1), max(1,loft*S*.33))
        gy,gx = np.gradient(roll)
        form = ((gx*.55+gy)*loft*S*31 - 24*(1-roll) + 7-yy*14/h)*depth
        # Stuffed skin turns rosy in the folds, never grey.
        warm = np.array([.55,1.05,1.1] if depth<1 else [1,1,1],dtype='f')
        rgb = np.clip(np.array(ImageColor.getrgb(color),dtype='f')
                      +(grain*(.55 if depth<1 else 1))[:,:,None]+form[:,:,None]*warm,0,255)
        cloth = Image.fromarray(rgb.astype('uint8'))
        cloth.putalpha(mask.filter(ImageFilter.GaussianBlur(.55 if stitch else 1.1)))
        self.page.alpha_composite(cloth,(int(x),int(y)))

    def felt(self, path, color, loft=16, lift=5, fade=None, dome=None, seams=()):
        """Short pile cloth with a cut edge, casting a shadow on what is below."""
        pad=16*S
        xy=self.place(path)
        lo=np.maximum(np.floor(xy.min(0)).astype(int)-pad,0)
        hi=np.minimum(np.ceil(xy.max(0)).astype(int)+pad,(W*S,H*S))
        w,h=hi-lo
        if min(w,h)<=0:
            raise ValueError("发片在画布外")
        mask=Image.new("L",(int(w),int(h)))
        ImageDraw.Draw(mask).polygon([tuple(q) for q in xy-lo],255)
        solid=np.asarray(mask)>0
        if not solid.any():
            raise ValueError("发片在画布外")
        inside=distance_transform_edt(solid)
        signed=inside-distance_transform_edt(~solid)
        def fibre(*sigma):
            n=gaussian_filter(self.rng.standard_normal((h,w),dtype='f'),sigma)
            return n/n.std()
        # Loose fibres break up the outline by about one pattern unit.
        alpha=np.clip((signed+fibre(1.6,1)*1.05)/2+.5,0,1)
        pile=fibre(3.4,.6)*5.5+fibre(.6,.6)*2.6
        nap=fibre(30,18)*1.7+fibre(9,4)*1.8
        roll=gaussian_filter(np.minimum(inside/(loft*S),1),loft*S*.3)
        gy,gx=np.gradient(roll)
        rim=np.exp(-(np.maximum(inside,0)/3.2)**2)*11
        shade=pile+nap+rim+(gx*.4+gy)*loft*S*13-9*(1-roll)
        if dome or fade:
            # Compressed pile just inside the cut, then a thin raised lip.
            edge=inside/S
            shade+=6*np.exp(-((edge-1.6)/1.1)**2)-10*np.exp(-((edge-3.6)/1.5)**2)
        if dome:
            # The head turns away at both sides, so the cloth darkens there.
            across=np.abs((np.arange(w)+lo[0])/S-300)/dome
            shade=shade+7*(1-across**2)-30*np.minimum(across,1.05)**3.6
        rgb=np.clip(np.array(ImageColor.getrgb(color),dtype='f')+shade[:,:,None],0,255)
        if seams and self.hair_stitch!="none":
            dye=ImageColor.getrgb(self.thread_color) if self.thread_color else None
            for seam in seams:
                locks.satin(rgb,self.place(locks.smooth(seam))-lo,S,self.hair_stitch,dye)
        if fade:
            top,bottom=[(v+TOP)*S-lo[1] for v in fade]
            t=np.clip((np.arange(h)-top)/max(1,bottom-top),0,1)
            alpha=alpha*(t*t*(3-2*t))[:,None]
        cloth=Image.fromarray(rgb.astype('uint8'))
        cloth.putalpha(Image.fromarray((alpha*255).astype('uint8')))
        box=(int(lo[0]),int(lo[1]))
        if lift:
            under=np.asarray(self.page.crop((*box,int(hi[0]),int(hi[1]))).getchannel("A"),dtype='f')/255
            soft=gaussian_filter(np.roll(alpha,round(lift*S*.8),0),lift*S*.6)*.34
            tight=gaussian_filter(np.roll(alpha,S,0),S*.8)*.3
            dark=Image.new("RGBA",cloth.size,tint(color,-105))
            dark.putalpha(Image.fromarray((np.maximum(soft,tight)*under*255).astype('uint8')))
            self.page.alpha_composite(dark,box)
        self.page.alpha_composite(cloth,box)

    def blush(self,x,y,rx=25,ry=15,strength=105):
        pad = Image.new("L",(W*S,H*S))
        ImageDraw.Draw(pad).ellipse([(x-rx)*S,(y+TOP-ry)*S,(x+rx)*S,(y+TOP+ry)*S],strength)
        self.page.paste(self.rosy,(0,0),ImageChops.multiply(
            pad.filter(ImageFilter.GaussianBlur(9*S)),self.page.getchannel("A")))


EXPRESSIONS = {
    "neutral": {},
    "laugh": dict(lids="happy", mouth="laugh", blush="lines"),
    "wink": dict(lids="wink", mouth="cat", blush="lines"),
    "plead": dict(tears=True, mouth="wobble", brows="worried", eye_shape="round"),
    "grumpy": dict(eye_shape="flat", brows="angled", mouth="pout", blush="lines"),
    "star": dict(sparkle="star", mouth="o", eye_shape="round"),
    "sleep": dict(lids="sleep", mouth="dot"),
    "love": dict(sparkle="heart", mouth="cat", blush="lines"),
    "squeeze": dict(lids="squeeze", mouth="laugh", blush="dash", brows="tiny"),
    "spiral": dict(lids="spiral", mouth="wobble", brows="none"),
    "bean": dict(lids="bean", mouth="dot", brows="none"),
    # Kaomoji faces. Tiny pink brows, a warm nose and a mouth close beneath it.
    "pitiful": dict(lids="bean", mouth="speck", brows="pleading", blush="dash"),
    "kiss": dict(lids="bean", mouth="kiss", brows="tiny", blush="dash"),
    "touched": dict(lids="droop", mouth="open", brows="tiny", blush="dash", prop="heart"),
    "doubt": dict(lids="half", mouth="flat", brows="tiny", blush="dash", prop="question"),
    "teary": dict(lids="puppy", mouth="wavy", brows="tiny", blush="dash", tears=True),
    "sulk": dict(lids="bean", mouth="caret", brows="tiny", blush="dash"),
    "kitty": dict(lids="bean", mouth="cat", brows="tiny", blush="dash"),
    "shy": dict(lids="squeeze", mouth="tiny", brows="tiny", blush="dash", prop="hearts"),
}
KAOMOJI = {"•́.•̀": "pitiful", "´•.•`": "pitiful", "•3•": "kiss", "≥ᗜ≤": "squeeze", ">ᗜ<": "squeeze",
           "´ᗜ`": "touched", "´ᗜ`♡": "touched", "ᗜ-ᗜ": "doubt", "ᗜ-ᗜ?": "doubt",
           "ಥ_ಥ": "teary", "T_T": "teary", ">‿<": "shy", "@_@": "spiral", "•_•": "bean",
           "^_^": "laugh", "-_-": "sleep", "•^•": "sulk", "•︿•": "sulk", "•ω•": "kitty"}


def face(f, back, hair, skin, eyes, bangs, cut, ties, pin, mouth, accent, pieces, eye_shape, brows, crease, eye, lids, sparkle, tears, blush, hat, hat_color, glasses, glasses_color, tear):
    patch, line = f.patch, f.line
    f.rosy=flush(skin)
    hooded=hat in costume.HOODS
    if hooded:
        costume.lining(back,hat_color,tint)
    else:
        back_hair(back,hair,cut,tint)
        for bun in ties:
            if bun["kind"]=="bun":
                locks.gather(back,bun,hair,accent,tint)
    # A bun on the crown carries the loop on its own top.
    knots=[t["at"][1]-t["width"]*.47 for t in ties if t["kind"]=="bun" and abs(t["at"][0]-300)<20]
    crown=min([27]+[y+8 for y in knots])
    if hat=="none" and f.strap=="loop":
        # Hanging loop, sewn into the crown seam.
        costume.loop(f,hair,tint,300,crown+4)
    for sign in (() if hooded else (-1,1)):
        bare=cut=="short" or bool((locks.cut_shape(cut) or {}).get("ears"))
        ear=300+sign*(178 if bare else 164)
        patch((ear,356,31,33),skin,15,depth=.5)
        if blush!="none":
            f.blush(ear+sign*5,357,11,14,120)
        if bare:
            line([(ear+sign*9,343),(ear-sign*3,345),(ear-sign*5,359),(ear+sign*3,367)],tint(skin,-34),2.2)
    # Full cheeks set low, then a broad round chin, like a resting mochi.
    cheek=[(118,178),(154,262),(165,326),(165,374),(148,409),(108,432),(54,442)]
    patch([(300,141)]+[(300+x,y) for x,y in cheek]+[(300,443)]
          +[(300-x,y) for x,y in cheek[::-1]],skin,30,depth=.5)
    if blush in ("soft","dash"):
        f.blush(300,374,15,11,60 if blush=="soft" else 95)
    for sign in (-1,1):
        if blush != "none":
            f.blush(300+sign*112,393)
        if blush == "dash":
            f.line([(300+sign*112-13,397),(300+sign*112+13,396)],"#ee8f90",3)
        if blush == "lines":
            for j in (-9,0,9):
                x=300+sign*112+j
                f.line([(x-3,397),(x+2,388)],"#e7898c",1.8)
        base_rng=f.rng
        f.rng=np.random.default_rng(base_rng.integers(2**32))
        embroider(f,sign,eye_shape,{} if eye is None else eye,eyes,skin,hair,brows,crease,tint,lids,sparkle,tears)
        f.rng=base_rng
    thread="#d4626f"
    if mouth=="speck":
        patch((300,392,3.2,3.2),thread,1,True)
    elif mouth=="kiss":
        line([(296,386),(304,387),(303,392),(298,393),(304,394),(304,400),(296,401)],thread,3)
    elif mouth=="open":
        patch([(289,387),(300,388),(311,387),(310,399),(300,407),(290,399)],"#e5606b",2,True)
        patch([(294,400),(300,397),(306,400),(300,405)],"#f9a3a4",1,True)
    elif mouth=="flat":
        line([(292,393),(300,392.5),(308,393)],thread,3)
    elif mouth=="wavy":
        line([(284,394),(289,391),(295,394),(300,391),(305,394),(311,391),(316,394)],thread,2.8)
    elif mouth=="tiny":
        line([(291,389),(295,394),(300,395),(305,394),(309,389)],thread,3)
    elif mouth=="laugh":
        patch([(282,384),(300,383),(318,384),(313,401),(300,408),(287,401)],"#8f4057",2,True)
        patch([(288,398),(300,393),(312,398),(300,405)],"#f5969f",1,True)
    elif mouth=="cat":
        # Two small round cheeks meeting in a lifted middle.
        for s in (-1,1):
            line([(300+s*x,y) for x,y in ((0,388.5),(1.6,393),(6,395.5),(10.4,393.5),(12,389))],"#a8485a",3)
    elif mouth=="caret":
        f.line([(293.5,396.5),(300,389.5),(306.5,396.5)],"#a8485a",3.2,False)
    elif mouth=="nyan":
        # The cat mouth again, open with a tongue.
        patch([(293.5,395),(300,393.5),(306.5,395),(305.5,403),(300,407.5),(294.5,403)],"#c95868",2,True)
        patch([(296,403),(300,400.5),(304,403),(300,406.3)],"#f9b0b3",1,True)
        for s in (-1,1):
            line([(300+s*x,y) for x,y in ((0,388),(1.6,392.5),(6,395),(10.4,393),(12,388.5))],"#a34457",2.8)
    elif mouth=="fang":
        patch([(288,388.5),(300,390),(312,388.5),(308,398),(300,402),(292,398)],"#b04a5e",2,True)
        f.patch([(303,389.8),(309.5,389.2),(306.6,396.6)],"#fffdf8",1,True,flat=True)
    elif mouth=="tongue":
        patch([(300,394),(309,392),(309.5,399),(305,403),(300.5,400)],"#f08d97",2,True)
        line([(289,389),(295,393.5),(302,394.5),(312,389)],"#a8485a",3)
    elif mouth=="beam":
        patch([(287,388),(300,389),(313,388),(309.5,399),(300,405),(290.5,399)],"#b04a5e",2,True)
        patch([(292.5,399.5),(300,395.5),(307.5,399.5),(300,403.8)],"#f7a3a8",1,True)
    elif mouth=="triangle":
        f.panel([(292,388.5),(308,388.5),(300,401.5)],"#dd6a76",1.6)
    elif mouth=="chu":
        patch([(300,390.5),(304.5,388),(307.5,391.5),(305,396.5),(300,400.5),(295,396.5),(292.5,391.5),(295.5,388)],"#e0727f",2,True)
    elif mouth=="wobble":
        line([(284,398),(292,392),(300,396),(308,392),(316,398)],"#984355",3)
    elif mouth=='dot':
        line([(295,388),(300,387),(305,388)],'#945059',3)
    elif mouth=='pout':
        line([(289,399),(300,393),(311,399)],'#884858',3)
    elif mouth=='o':
        patch((300,395,9,10),'#ac5366',2,True)
        patch((300,395,5,6),'#ed919a',1,True)
    else:
        line([(291,392),(300,396),(309,392)],'#a34c61',3.5)
    hairline(f,hair,cut,bangs,tint,hat in ("none","santa"))
    fringe(f,hair,bangs,tint,pieces)
    if hat=='none' and f.strap!='loop':
        costume.loop(f,hair,tint,300,crown)
    costume.wear(f,hat,hat_color,costume.COSTUMES[hat]["accent"] if hat in costume.COSTUMES else accent,tint)
    if hat=='none':
        def classic(pin):
            if pin=='star':
                patch([(446+math.sin(i*math.pi/5)*r,221-math.cos(i*math.pi/5)*r)
                       for i,r in enumerate([25,12]*5)],'#ffda89',3,True)
            elif pin=='bow':
                for s in (-1,1):
                    f.panel([(446,226),(446+s*12,226),(443+s*18,255),
                             (444+s*10,249),(442+s*5,253)],'#edc6ac',2)
                    patch([(446,226),(446+s*27,212+s*6),(446+s*31,227+s*6),
                           (446+s*25,238+s*6)],'#ffe1c6',5)
                    line([(446,226),(446+s*20,225+s*4)],'#dca98e',1.4)
                patch((446,226,8,9),accent,3,True)
        trinkets.wear(f,trinkets.clips(pin),accent,tint,classic)
    trinkets.glasses(f,glasses,glasses_color,tear,eye,tint)


def prop(f, kind):
    """Embroidered patches floating beside the head."""
    def heart(x,y,r,turn):
        co,si=math.cos(turn),math.sin(turn)
        def at(scale):
            pts=[]
            for i in range(60):
                a=i*math.pi/30
                u=16*math.sin(a)**3/16
                v=-(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/16
                pts.append((x+r*scale*(u*co-v*si),y+r*scale*(u*si+v*co)))
            return pts
        f.patch(at(1.18),"#d8424c",3,True,flat=True)
        f.patch(at(.86),"#ff8f8c",4,True,flat=True)
    def ask(x,y,r,turn):
        co,si=math.cos(turn),math.sin(turn)
        def at(pts):
            return [(x+r*(u*co-v*si),y+r*(u*si+v*co)) for u,v in pts]
        f.line(at([(-.55,-.55),(-.2,-.95),(.35,-.9),(.55,-.45),(.25,-.05),(0,.2),(0,.45)]),"#d8424c",r*.3)
        dot=at([(0,.9)])[0]
        f.patch((*dot,r*.19,r*.19),"#d8424c",1,True)
    def bubble():
        for x,y,r in ((543,100,46),(503,163,9)):
            f.patch((x,y,r+3.5,r+3.5),"#5b5058",2,True)
            f.patch((x,y,r-1.5,r-1.5),"#fffdf9",5,depth=.5)
    if kind=="hearts":
        heart(547,122,27,.24)
        heart(44,214,19,-.3)
        heart(556,432,17,.2)
    elif kind=="heart":
        bubble()
        heart(543,102,21,0)
    else:
        bubble()
        ask(543,100,25,.08)
        ask(46,140,18,.3)
        ask(38,330,20,.3)


def puppet(**design):
    if unknown := design.keys()-DEFAULT.keys():
        raise ValueError(f"未知娃体参数 {unknown}")
    expression=design.get("expression","neutral")
    expression=KAOMOJI.get(expression.replace(" ","").strip("()（）"),expression)
    design["expression"]=expression
    if expression not in EXPRESSIONS:
        raise ValueError(f"未知表情 {expression}")
    for key, silver_default in (("eye_shape","flat"),("mouth","smile")):
        if key in design and design[key] is None:
            design[key]=EXPRESSIONS[expression].get(key,silver_default)
    # An outfit written out piece by piece never brings a hat along.
    dressed=design.get("outfit") if design.get("clothes") is None else None
    c=DEFAULT|EXPRESSIONS[expression]|costume.COSTUMES.get(dressed,{})|design
    if c["hat"]=="auto":
        c["hat"]=dressed if dressed in costume.COSTUMES else "none"
    if c["hat_color"] is None:
        # Match a full costume. A hat worn with other clothes keeps its own colour.
        c["hat_color"]=c["jacket"] if c["hat"]==dressed else costume.COSTUMES.get(c["hat"],c)["jacket"]
    ties=locks.tied(c["tie"],c["hat"],costume.HOODS)
    if c["cut"]=="auto":
        # Tied hair is gathered up, unless only its top half is.
        c["cut"]="up" if c["tie"] not in (None,"none","half") else "long"
    trinkets.clips(c["pin"])
    if c["glasses"]=="heart" and c["tear"] not in ("auto","none"):
        raise ValueError("爱心镜框没有泪滴，tear 换别的镜框用")
    locks.cut_shape(c["cut"])
    locks.cut_edge(c["bangs"])
    if c["thread_color"] is not None:
        color=c["thread_color"]
        if not isinstance(color,str) or not color.startswith("#") or len(color) not in (4,7):
            raise ValueError("thread_color 请填 #RGB 或 #RRGGBB")
        ImageColor.getrgb(color)
    for key, choices in dict(hair_stitch=("none","soft","satin"),glasses=trinkets.GLASSES, tear=trinkets.TEARS,
                             eye_shape=('round','flat'), brows=('auto','none','arc','straight','angled','worried','tiny','pleading'),
                             crease=('auto','none','short','arc','parallel'),
                             shoes=('auto','strap','sneaker','socks','paws','boots'), hat=costume.HATS, strap=costume.STRAPS,
                             lids=('open','happy','wink','sleep','squeeze','spiral','bean','droop','half','puppy'), sparkle=('dot','star','heart'),
                             blush=('none','soft','lines','dash'), prop=('none','heart','hearts','question'),
                             mouth=('o','smile','dot','pout','laugh','cat','wobble','speck','kiss','open','flat','wavy','tiny',
                                    'caret','nyan','fang','tongue','beam','triangle','chu'), outfit=tuple(wardrobe.OUTFITS)).items():
        if c[key] not in choices:
            raise ValueError(f"{key} 可选 {choices}")
    if c["brows"]=="auto":
        # A full fringe covers the brow. Do not leave scraps showing in its slits.
        c["brows"]="none" if c["bangs"] in ("straight","fluffy") or (locks.cut_shape(c["cut"]) or {}).get("ruffle") else "arc"
    c["skin"]=SKINS.get(c["skin"],c["skin"])
    if not c["skin"].startswith("#"):
        raise ValueError(f"skin 可选 {tuple(SKINS)}，或填十六进制颜色")
    garments=wardrobe.wardrobe(c)
    rng=np.random.default_rng(c["seed"])
    layers={}
    shoes=c["shoes"]
    if shoes=="auto":
        parts={g["part"] for g in garments}
        shoes="paws" if "onesie" in parts else "boots" if "coat" in parts else "strap" if any(g["part"] in wardrobe.SKIRTS+wardrobe.DRESSES for g in garments) else "sneaker"
    zones=wardrobe.split(garments)
    stitching=dict(hair_stitch=c["hair_stitch"],thread_color=c["thread_color"])
    for part in PIVOTS:
        if part in ("skirt","top") and not zones.get(part):
            continue
        if part=="prop" and c["prop"]=="none":
            continue
        f=Fabric(rng,part.endswith(('Foot','Arm','body','skirt','top')),**stitching)
        patch,line=f.patch,f.line
        sign=-1 if part.startswith("left") else 1
        def side(coords):
            return [(300+sign*x,y) for x,y in coords]
        if part=="backHair":
            back=f
        elif part=="prop":
            f.rng=np.random.default_rng(c["seed"])
            prop(f,c["prop"])
        elif part.endswith("Foot"):
            wardrobe.foot(f,sign,shoes,c["shoe_color"] or c["jacket"],
                          c["socks"],c["accent"],tint)
            wardrobe.legs(f,sign,garments,tint)
        elif part.endswith("Arm"):
            # The palm is a continuation of the stuffed sleeve. Keep its
            # cut edge buried inside the cuff throughout the shoulder swing.
            def sleeve(points):
                angle=math.radians(47)
                co,si=math.cos(angle),math.sin(angle)
                return side([(66+x*co-y*si,450+x*si+y*co) for x,y in points])
            patch(sleeve([(-16,-17),(22,-19),(50,-19),(63,-15),(70,-5),(70,6),
                          (63,16),(50,20),(22,20),(-16,18)]),c["skin"],10,depth=.6)
            wardrobe.sleeves(f,sleeve,garments,tint)
        elif part=='body':
            covered=any(g["part"] in wardrobe.LEGGED for g in garments)
            patch([(300+x,y) for x,y in wardrobe.trunk(414,528 if covered else 560)],c["skin"],12,depth=.6)
            wardrobe.body(f,zones["body"],tint)
            back.block=True
            wardrobe.tail(back,garments,tint)
            back.block=False
        elif part in ("skirt","top"):
            wardrobe.body(f,zones[part],tint,part)
        else:
            # A change of outfit must not change the texture on the face.
            back.rng=np.random.default_rng(c["seed"])
            f.rng=np.random.default_rng(c["seed"])
            f.strap=c["strap"]
            face(f,back,ties=ties,**{k:c[k] for k in ('hair','skin','eyes','bangs','cut','pin','mouth','accent','pieces','eye_shape','brows','crease','eye','lids','sparkle','tears','blush','hat','hat_color','glasses','glasses_color','tear')})
        layers[part]=f.page
        if part=="head":
            crown=getattr(f,"hook",None)
    # Every tail and braid gets a layer and a joint of its own.
    behind,before={},{}
    for i,tie in enumerate(ties):
        if tie["kind"]=="bun":
            continue
        f=Fabric(np.random.default_rng(c["seed"]+i),**stitching)
        x,y=locks.gather(f,tie,c["hair"],c["accent"],tint)
        locks.fits(f.page,S,TOP)
        f.page.info["joint"]=(x,y+TOP)
        (before if tie["front"] else behind)[f"tie{i}"]=f.page
    if behind or before:
        loose={}
        for name,layer in layers.items():
            if name=="head":
                loose|=before
            loose[name]=layer
            if name=="backHair":
                loose|=behind
        layers=loose
    if c["strap"] not in ("loop","none"):
        # The strap needs room of its own, so the whole picture grows upwards.
        reach=straps.LENGTH+straps.MARGIN
        x,y=crown[0],reach-TOP
        f=Fabric(np.random.default_rng(c["seed"]))
        straps.draw(f,c["strap"],c["strap_color"] or (None if c["strap"]=="chain" else c["accent"]),x,y,tint,curve)
        layers=raised(layers,reach-(crown[1]+TOP))
        layers["strap"]=raised(dict(strap=f.page),sky(layers),0)["strap"]
        layers["strap"].info["hook"]=(x,reach)
    return layers


def raised(layers, room, at=None):
    """The same layers with more empty picture above them."""
    room=round(room*S)
    result={}
    for name,layer in layers.items():
        tall=Image.new("RGBA",(layer.width,layer.height+room))
        tall.paste(layer,(0,room if at is None else at))
        for key in layer.info.keys()&{"hook","joint"}:
            x,y=layer.info[key]
            tall.info[key]=(x,y+room/S)
        result[name]=tall
    return result


def sky(layers):
    """Extra height above the usual picture, made for a long strap."""
    return next(iter(layers.values())).height/S-H


def hang(layers):
    """Where the doll is held: the top of its strap, or the crown."""
    return (layers["strap"].info["hook"][0],straps.MARGIN+4) if "strap" in layers else (300,TOP+14)


def pose(t, action):
    """One pickup and release. The crown carries the entire sewn body."""
    if action=="still":
        return {}
    if action not in ("lift","sway","wave"):
        raise ValueError(action)
    def ease(v):
        v=max(0,min(1,v))
        return v*v*(3-2*v)
    lift=ease(t/.17)*(1-ease((t-.54)/.28))
    def swing(delay):
        u=max(0,t-delay)
        return math.sin(4.5*math.pi*u)*math.exp(-3.1*u)*(1-ease((t-.80)/.2))
    arm=12*swing(.09)
    foot=17*swing(.13)
    return dict(root=-10*swing(.03), up=24*lift,
                leftArm=arm+5*lift, rightArm=arm-5*lift,
                leftFoot=foot, rightFoot=foot, tie=11*swing(.15),
                skirt=15*swing(.17), flare=7*math.sin(math.pi*max(0,min(1,(t-.56)/.3))))


def headroom(layers):
    """How far the doll can rise before its hat or strap leaves the picture."""
    return max(0,min(24,min(layer.getbbox()[1] for layer in layers)/S-4))


def spread(layers, action):
    """How far, on either side, swinging tails would leave the picture."""
    far=0
    x0,y0=hang(layers)
    for name,layer in layers.items():
        if not name.startswith("tie"):
            continue
        a,b,c,d=[v/S for v in layer.getbbox()]
        x,y=layer.info["joint"]
        for i in range(36):
            angles=pose(i/36,action)
            if not angles:
                continue
            for u,v in ((a,d),(c,d),(a,(b+d)/2),(c,(b+d)/2)):
                for px,py,turn in ((x,y,angles["tie"]),(x0,y0,angles["root"]*(.55 if sky(layers) else 1))):
                    t=math.radians(turn)
                    u,v=px+(u-px)*math.cos(t)+(v-py)*math.sin(t),py-(u-px)*math.sin(t)+(v-py)*math.cos(t)
                far=max(far,-u,u-W)
    return far+8 if far>-8 else 0


def suspended(pic, angles, scale, held, long):
    if not angles.get("root") and not angles.get("up"):
        return pic
    x,y=held
    # The longer the strap, the smaller the angle for the same swing.
    root=angles["root"]*(.55 if long else 1)
    return pic.rotate(root, center=(x*scale,y*scale),
                      translate=(0,-angles["up"]*scale),
                      resample=Image.Resampling.BICUBIC,fillcolor=pic.getpixel((0,0)))


def sway(layer, angle, flare, scale, room=0):
    """Shear a skirt from its waistband. Falling air also lifts the hem."""
    if not angle and not flare:
        return layer
    k=math.tan(math.radians(angle))
    y0=(PIVOTS["skirt"][1]+room)*scale
    q=1-flare/100
    return layer.transform(layer.size,Image.Transform.AFFINE,
                           (1,-k/q,k/q*y0,0,1/q,y0-y0/q),Image.Resampling.BICUBIC)


def frame(layers, angles, width=600, background=None):
    room=sky(layers)
    page=Image.new("RGBA",(W*S,round((H+room)*S)),background)
    for name,layer in layers.items():
        if name=="skirt":
            layer=sway(layer,angles.get("skirt",0),angles.get("flare",0),S,room)
        elif angle:=angles.get(mover(name),0):
            x,y=joint(name,room,layer)
            layer=layer.rotate(angle,center=(x*S,y*S),resample=Image.Resampling.BICUBIC)
        page.alpha_composite(layer)
    return suspended(page,angles,S,hang(layers),room>0).resize((width,round(width*(H+room)/W)),Image.Resampling.LANCZOS)


def render(out, action="lift", width=None, pair=None, together="hands", heart=True, bag=None, **design):
    if bag is not None:
        if pair is not None:
            raise ValueError("娃包现在只能装一只，bag 和 pair 不能一起用")
        import bag as bags
        return bags.render(Path(out),bag,width or 900,design)
    if pair is not None:
        import duo
        return duo.render(out,pair,together,action,width,heart,design)
    width=width or 600
    layers=puppet(**design)
    out=Path(out)
    if out.suffix==".png":
        frame(layers,{},width).save(out)
    elif out.suffix==".gif":
        # Reuse one palette for a stable thread colour across the loop.
        room = sky(layers)
        size = (width,round(width*(H+room)/W))
        rise = headroom(layers.values())
        slices = {}
        # Swinging tails get a wider sheet, scaled back to the asked size.
        extra = spread(layers,action)
        mx,my = round(extra*width/W),round(extra*size[1]/W)
        sheet = (size[0]+2*mx,size[1]+2*my)
        held = tuple(v+m*W/width for v,m in zip(hang(layers),(mx,my)))
        for name,layer in layers.items():
            full = layer.resize(size,Image.Resampling.LANCZOS)
            if name=="skirt":
                cloth = full
            x,y = [round(v*width/W) for v in joint(name,room,layer)]
            a,b,c,d = full.getbbox()
            r = math.ceil(math.hypot(max(x-a,c-x),max(y-b,d-y)))
            slices[name] = (full.crop((x-r,y-r,x+r,y+r)), (x-r+mx,y-r+my))
        # Cover the whole colour range, so a small bow or buckle keeps its hue.
        palette = frame(layers,{},width,"#fff9f3").convert("RGB").quantize(256,Image.Quantize.MAXCOVERAGE,kmeans=2)
        frames = []
        for i in range(36):
            angles = pose(i/36,action)
            if angles:
                angles["up"]*=rise/24
            pic = Image.new("RGBA",sheet,"#fff9f3")
            for name,(tile,xy) in slices.items():
                if name=="skirt":
                    pic.alpha_composite(sway(cloth,angles.get("skirt",0),angles.get("flare",0),width/W,room),(mx,my))
                    continue
                angle=angles.get(mover(name),0)
                pic.alpha_composite(tile.rotate(angle,resample=Image.Resampling.BICUBIC),xy)
            pic=suspended(pic,angles,width/W,held,room>0)
            if extra:
                pic=pic.resize(size,Image.Resampling.LANCZOS)
            frames.append(pic.convert("RGB").quantize(palette=palette,dither=Image.Dither.NONE))
        frames[0].save(out,save_all=True,append_images=frames[1:],duration=60,loop=0)
    elif out.suffix==".html":
        pose(0,action)
        room=sky(layers)
        page(out,[dict(name=name,doll=0,dx=0,dy=0,tilt=0,fixed=False,pivot=joint(name,room,layer),image=layer)
                  for name,layer in layers.items()],W,hang(layers))
    else:
        raise ValueError("输出请选择 .png、.gif 或 .html")


def mover(name):
    """Which angle in a pose turns this layer."""
    return "head" if name=="backHair" else "tie" if name.startswith("tie") else name


def joint(name, room, layer=None):
    if layer is not None and "joint" in layer.info:
        return layer.info["joint"]
    x,y=PIVOTS.get(name,(300,TOP))
    return x,y+room


def page(out, cast, wide, held):
    """The interactive page. Every part is one picture on its own joint."""
    parts=[]
    room=cast[0]["image"].height/S-H
    for part in cast:
        buf=io.BytesIO()
        part["image"].save(buf,"PNG")
        parts.append({k:v for k,v in part.items() if k!="image"}|dict(src=base64.b64encode(buf.getvalue()).decode()))
    script=json.dumps([parts,dict(w=wide,h=H+room,hold=held,lean=(LEAN[0],LEAN[1]+room),rope=room)])
    template=Path(__file__).with_name("play.html").read_text()
    out.write_text(template.replace("/*PUPPET*/",script))
