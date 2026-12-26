"""Small sewn clothes for the 600 x 720 doll. Everything hangs from one trunk."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageChops, ImageFilter

# From the skin outwards. Each set is only a starting point for `clothes`.
OUTFITS = {
    "skirt": ["shirt", "skirt", "cardigan", "bow"],
    "shorts": ["shirt", "shorts", "cardigan", "bow"],
    "vest": ["shirt", "pants", "vest", "collar"],
    "sailor": [dict(part="shirt", collar=False), "skirt", "sailor"],
    "hoodie": ["shorts", "hoodie"],
    "wafuku": ["shorts", "wrap"],
    "overalls": [dict(part="shirt", pattern="stripe"), "pants", "bib"],
    "dress": [dict(part="dress"), "collar", "bow"],
    "tee": ["shorts", "tee"],
    "blouse": ["wide", "blouse"],
    "varsity": ["joggers", dict(part="tee", color="#fffaf2", print="none"), "varsity"],
    "duffle": ["joggers", dict(part="turtleneck", color="#fff3e2"), "duffle"],
    "cape": [dict(part="turtleneck", color="#fff3e2"), "skirt", "cape"],
    "tiered": [dict(part="blouse", color="#fffaf2"), "tiered", "bow"],
    "jumper": [dict(part="turtleneck", color="#fff3e2"), "jumper"],
    "slip": ["slip"],
    "qipao": ["qipao"],
    **{animal: ["onesie"] for animal in ("bear","bunny","cat","frog","deer","duck","mouse")},
    "santa": [dict(part="pants", cuff=False, hem=590), "coat"],
    "strawberry": [dict(part="dress", pattern="seeds", trim="#fff0c2"), "collar", "bow"],
    "maid": [dict(part="dress"), "collar", "apron", "bow"],
}
HEMS = dict(skirt=578, shorts=580, pants=610, vest=530, cardigan=540, hoodie=546, dress=580, coat=566, onesie=604, tee=534, turtleneck=538, blouse=540, varsity=536, duffle=574,
            cape=502, tiered=582, jumper=580, slip=578, qipao=584, wide=609, joggers=606,
            shirt=522, wrap=540, apron=566)
SLEEVES = dict(shirt="long", cardigan="long", hoodie="long", wrap="wide", dress="puff", coat="long", onesie="long",
               tee="short", turtleneck="long", blouse="puff", varsity="long", duffle="long", qipao="short")


def wardrobe(c):
    items = c["clothes"]
    if items is None:
        items = OUTFITS[c["outfit"]]
    if not isinstance(items, list) or not items:
        raise ValueError("clothes 请按从内到外的顺序填写衣片")
    colors = dict(shirt="#fffaf2", skirt=c["skirt"], shorts=c["skirt"], pants=c["skirt"],
                  vest=c["jacket"], cardigan=c["jacket"], bib=c["skirt"], sailor=c["jacket"],
                  hoodie=c["jacket"], wrap=c["jacket"], dress=c["jacket"], tie=c["accent"],
                  collar="#fffaf2", apron="#fffaf2", bow=c["accent"])
    colors|={part:c["jacket"] for part in ("coat","onesie","tee","turtleneck","blouse","varsity","duffle","cape","slip","qipao")}
    colors|={part:c["skirt"] for part in ("tiered","jumper","wide","joggers")}
    animal=c["hat"]
    layers=[]
    for item in items:
        opts = {"part":item} if isinstance(item,str) else dict(item)
        part=opts.pop("part")
        if part not in colors:
            raise ValueError(f"未知衣片 {part}，可选 {sorted(colors)}")
        layer = dict(part=part, color=opts.pop("color",colors[part]),
                     trim=opts.pop("trim", c["accent"] if part in ("wrap","apron","onesie","coat") else "#fff8ed"),
                     pattern=opts.pop("pattern","solid"))
        if layer["pattern"] not in ("solid","check","dots","stripe","seeds"):
            raise ValueError("pattern 可选 solid、check、dots、stripe、seeds")
        if part in SLEEVES:
            layer["sleeve"]=opts.pop("sleeve",SLEEVES[part])
            if layer["sleeve"] not in ("short","long","puff","wide","none"):
                raise ValueError("sleeve 可选 short、long、puff、wide、none")
        if part in HEMS:
            layer["hem"]=opts.pop("hem",HEMS[part])
        if part=="onesie":
            layer["animal"]=animal
        if part=="skirt":
            layer["pleats"]=opts.pop("pleats",True)
        if part=="sailor":
            layer["scarf"]=opts.pop("scarf",c["accent"])
        if part=="shirt":
            layer["collar"]=opts.pop("collar",True)
        if part=="pants":
            layer["cuff"]=opts.pop("cuff",True)
        if part=="tee":
            layer["print"]=opts.pop("print","star")
            if layer["print"] not in PRINTS:
                raise ValueError(f"print 可选 {tuple(PRINTS)}")
        if part in ("cape","qipao","duffle","varsity"):
            layer["accent"]=opts.pop("accent",c["accent"])
        if part=="vest":
            layer["accent"]=opts.pop("accent",c["accent"])
        if part=="cardigan":
            layer["gap"]=opts.pop("gap",30)
        if opts:
            raise ValueError(f"{part} 没有这些选项 {list(opts)}")
        layers.append(layer)
    return layers


LEGGED = ("shorts", "pants", "wide", "joggers", "onesie")
# Whole skirts swing. Dresses swing from the waist down, under their own bodice.
SKIRTS = ("skirt", "tiered")
DRESSES = ("dress", "jumper", "slip", "qipao")
PRINTS = {
    "none": None,
    "heart": [(0,-3),(5,-8),(11,-4),(8,4),(0,11),(-8,4),(-11,-4),(-5,-8)],
    "star": [(math.sin(i*math.pi/5)*r,-math.cos(i*math.pi/5)*r) for i,r in enumerate([12,6]*5)],
    "moon": [(3,-11),(-6,-8),(-10,0),(-6,8),(3,11),(9,7),(1,5),(-2,0),(1,-5),(9,-7)],
}


def girth(y):
    """Half width of the stuffed trunk, soft at the neck and round at the tummy."""
    return float(np.interp(y,[410,425,445,475,510,545,575],[54,67,76,81,87,91,89]))


def trunk(top, hem, ease=0, flare=0, sag=5):
    """Closed outline that follows the trunk between two heights."""
    ys=np.linspace(top,hem-7,9)
    right=[(girth(y)+ease+flare*((y-top)/(hem-top))**1.4,y) for y in ys]
    w=right[-1][0]
    base=[(w-3,hem-2),(w*.8,hem+sag*.5),(w*.4,hem+sag),(0,hem+sag*1.15)]
    return right+base+[(-x,y) for x,y in reversed(base[:-1])]+[(-x,y) for x,y in reversed(right)]


def piece(f, layer, points, color=None, loft=5, lift=4, printed=True, smooth=True, shade=None, fade=None):
    """Print one cut of cloth, then lay it down with a narrow shadow."""
    base=f.page
    f.page=Image.new("RGBA", base.size)
    f.patch(points, color or layer["color"], loft, flat=not smooth, depth=.99)
    bbox=f.page.getbbox()
    panel=f.page.crop(bbox)
    f.page=base
    if printed and layer["pattern"]!="solid":
        ink=Image.new("RGBA",panel.size)
        d=ImageDraw.Draw(ink)
        s=base.width/600
        step=round(s*(17 if layer["pattern"] in ("dots","seeds") else 20))
        thread=layer["trim"] if layer["trim"]!=layer["color"] else "#ffffff"
        if thread=="#fff8ed" and min(int(layer["color"][i:i+2],16) for i in (1,3,5))>225:
            thread="#8fa6c4"
        ox,oy=round(300*s)-bbox[0],-bbox[1]
        for y in range(oy%step-step,panel.height+step,step):
            if layer["pattern"] in ("dots","seeds"):
                tall=2.1 if layer["pattern"]=="dots" else 3.4
                odd=((y-oy)//step)%2*step//2
                for x in range((ox+odd)%step-step,panel.width+step,step):
                    d.ellipse((x-2.1*s,y-tall*s,x+2.1*s,y+tall*s),fill=thread+"d0")
            else:
                d.rectangle((0,y,panel.width,y+4*s),fill=thread+("60" if layer["pattern"]=="check" else "b0"))
                if layer["pattern"]=="check":
                    d.line((0,y+9*s,panel.width,y+9*s),fill=thread+"70",width=round(s))
        if layer["pattern"]=="check":
            over=Image.new("RGBA",panel.size)
            d=ImageDraw.Draw(over)
            for x in range(ox%step-step,panel.width+step,step):
                d.rectangle((x,0,x+4*s,panel.height),fill=thread+"60")
                d.line((x+9*s,0,x+9*s,panel.height),fill=thread+"70",width=round(s))
            ink.alpha_composite(over)
        ink.putalpha(ImageChops.multiply(ink.getchannel("A"),panel.getchannel("A")))
        panel.alpha_composite(ink)
    if shade or fade:
        pix=np.asarray(panel).astype('f')
        yy,xx=np.mgrid[:panel.height,:panel.width]
        x,y=f.unplace(xx+bbox[0],yy+bbox[1])
        if shade:
            # Dark cloth needs a gentler fold, pale cloth a warmer one.
            tone=np.nan_to_num(shade(x,y))*(.55+.45*pix[...,:3].mean()/200)
            pix[...,:3]=np.clip(pix[...,:3]+tone[...,None]*np.array([.9,1.05,1.05]),0,255)
        if fade:
            pix[...,3]*=np.clip((fade[1]-y)/(fade[1]-fade[0]),0,1)
        panel=Image.fromarray(pix.astype('uint8'))
    if lift:
        # The shadow reaches past the cut edge, so draw it on a wider tile.
        pad=lift*3
        wide=Image.new("L",(panel.width+2*pad,panel.height+2*pad))
        wide.paste(panel.getchannel("A"),(pad,pad+lift))
        wide=wide.filter(ImageFilter.GaussianBlur(lift)).point(lambda a:round(a*.3))
        spot=(bbox[0]-pad,bbox[1]-pad)
        cast=Image.new("RGBA",base.size)
        cast.paste(Image.new("RGBA",wide.size,"#4a3040"),spot,wide)
        cast.putalpha(ImageChops.multiply(cast.getchannel("A"),base.getchannel("A")))
        base.alpha_composite(cast)
    base.alpha_composite(panel,bbox[:2])


def mirror(points, s):
    return [(300+s*x,y) for x,y in points]


def button(f, x, y, color, tint, r=3.4):
    f.patch((x,y+.8,r+.6,r+.6),tint(color,-60),1.5)
    f.patch((x,y,r,r),color,1.5)


def sleeves(f, transform, layers, tint):
    """Round tubes. Local x runs down the arm, the cuff always hides the wrist."""
    for layer in layers:
        kind=layer.get("sleeve","none")
        if kind=="none":
            continue
        color,trim,part=layer["color"],layer["trim"],layer["part"]
        if part=="varsity":
            color=trim
        def seam(x, half, thread, width=1.6, bow=4):
            f.line(transform([(x,-half),(x+bow,0),(x,half)]),thread,width)
        if kind=="puff":
            piece(f,layer,transform([(-18,-14),(-6,-33),(14,-38),(30,-29),(34,0),
                                     (30,30),(14,39),(-6,33),(-18,16)]),loft=11)
            for y in (-14,-5,5,14):
                f.line(transform([(21,y*1.15),(31,y)]),tint(color,-26),1.5)
            piece(f,layer,transform([(29,-22),(38,-21),(41,0),(38,22),(29,22),(32,0)]),
                  "#fffaf2" if part=="dress" else None,3,2,False)
            continue
        end=dict(short=26,long=43,wide=40)[kind]
        w0,w1=(25,34) if kind=="wide" else (27,24)
        full=0 if kind=="wide" else 5
        piece(f,layer,transform([(-17,-19),(0,-w0-1),(end*.55,-(w0+w1)/2-full),(end-3,-w1),(end+3,-w1*.5),
                                 (end+4,w1*.5),(end-3,w1+1),(end*.55,(w0+w1)/2+1+full),(0,w0+1),(-17,20)]),color if part=="varsity" else None,loft=11)
        if part=="coat":
            from costume import fleece
            fleece(f,transform([(end-1,-w1-2),(end+3,0),(end-1,w1+2)]),15)
            continue
        if part in ("cardigan","hoodie","turtleneck","varsity"):
            if part=="varsity":
                color=layer["color"]
            # Knitted cuff, a shade deeper, with short ribs.
            piece(f,layer,transform([(end-9,-w1-.5),(end,-w1),(end+4,0),(end,w1+1),(end-9,w1+1.5),(end-5,0)]),
                  tint(color,-14),3,1,False)
            for k in range(-3,4):
                y=k*w1/3.8
                f.line(transform([(end-6+(1-(y/w1)**2)*3,y),(end+(1-(y/w1)**2)*3,y)]),tint(color,16),1.1)
            if part=="cardigan":
                seam(end-14,w1-1,trim)
        elif part=="qipao":
            seam(end-4,w1-1,trim,2.6)
        elif part=="duffle":
            seam(end-10,w1-1,tint(color,-34),2)
            f.patch(transform([(end-10,-4),(end-10,4),(end-4,5),(end-4,-3)]),"#e2b86a",1.2,True)
        elif part=="wrap":
            seam(end-3,w1-1,mix(color,"#fffaf2",.78),5)
        else:
            seam(end-7,w1-1,tint(color,-32),1.4)


def drape(f, layer, top, hem, waist, wide, folds, sharp, color=None, wave=2.2, puff=1.9, lift=4, printed=True):
    """A bell of cloth. Folds are shading in the cloth itself, not drawn lines.

    Returns a function giving points on the skirt: t runs -1 to 1 across, s 0 to 1 down.
    """
    def half(s):
        # The hem tucks in slightly, which rounds the corners.
        return (waist+(wide-waist)*(1-(1-np.clip(s,0,1))**puff))*(1-.045*np.clip((s-.8)/.2,0,1)**2)
    def low(t):
        # The hem dips in front and every fold lifts or drops it a little.
        return hem-11*np.abs(t)**2.4+wave*np.cos(math.pi*folds*t)*(1-.5*np.abs(t))
    def at(t, s):
        return (300+t*float(half(s)),top+3*(1-t*t)+(float(low(t))-top-3*(1-t*t))*s)
    ts,ss=np.linspace(-1,1,73),np.linspace(0,1,15)
    outline=[at(t,0) for t in ts]+[at(1,s) for s in ss[1:-1]]+[at(t,1) for t in ts[::-1]]+[at(-1,s) for s in ss[-2:0:-1]]
    def shade(x, y):
        s=np.clip((y-top)/(hem-top),0,1)
        t=np.clip((x-300)/half(s),-1,1)
        if sharp:
            # Knife pleats turned away from a flat middle box.
            u=np.abs(t)*folds/2+.5
            v=u-np.floor(u)
            tone=15*(v-.55)-34*np.exp(-((v-.985)/.045)**2)-20*np.exp(-(v/.075)**2)+13*np.exp(-((v-.86)/.07)**2)
            deep=.6+.4*s
        else:
            # Gathers are tight at the waist and open into soft tubes.
            wander=.35*np.sin(5.1*t+.6)
            tone=17*np.cos(math.pi*folds*t+wander)-9*np.maximum(0,-np.cos(math.pi*folds*t+wander))**4
            tone=tone+11*np.sin(math.pi*folds*2.2*t+1)*np.exp(-s*6)
            deep=.45+.55*s
        return tone*deep-20*np.abs(t)**5-13*np.exp(-s*11)
    piece(f,layer,outline,color,9,lift,printed,False,shade)
    return at


def across(at, s, inset=.985):
    return [at(t,s) for t in np.linspace(-inset,inset,49)]


def lace(f, layer, hem, wide, top, color="#fffaf3"):
    """Petticoat with round scallops, peeking out below the hem."""
    n=15
    edge=[]
    for i in range(n):
        for k in range(9):
            t=(2*(i+k/8)/n-1)
            edge.append((300-t*wide,hem-10*abs(t)**2.4+5.5*math.sin(math.pi*k/8)))
    def shade(x, y):
        t=(x-300)/wide
        return 9*np.cos(math.pi*n*t)*(-1)**((n-1)//2)
    piece(f,layer,[(300-wide*.9,top),(300+wide*.9,top)]+edge,color,3,3,False,False,shade)
    for i in range(n):
        t=(2*i+1)/n-1
        f.patch((300-t*wide,hem-10*abs(t)**2.4+.6,1.3,1.3),"#d8c8c0",.6)


def pleated(f, layer, tint, top=501):
    """School skirt: a full bell with turned pleats and a ribbon near the hem."""
    hem,color=layer["hem"],layer["color"]
    at=drape(f,layer,top,hem,girth(top)*.98,117,11,True,wave=1.2,puff=1.7)
    f.line(across(at,.86),layer["trim"],2.6,False)
    f.line(across(at,.93),layer["trim"],1.1,False)
    band=[(300+x,y) for x,y in ((-girth(top)-1,top-3),(0,top),(girth(top)+1,top-3),(girth(top)+4,top+7),(0,top+11),(-girth(top)-4,top+7))]
    piece(f,layer,band,tint(color,-6),3,2,False,False)


def gathered(f, layer, tint, top=496):
    """Puffy skirt over a lace petticoat."""
    hem,color=layer["hem"],layer["color"]
    lace(f,layer,hem+4,115,top+30)
    at=drape(f,layer,top,hem,girth(top)*.97,121,9,False,puff=2.3)
    f.line(across(at,.88),layer["trim"],2.2,False)


def legs(f, sign, layers, tint):
    """Trouser legs belong to the foot's joint, so they swing with it."""
    for layer in layers:
        part,color=layer["part"],layer["color"]
        if part not in LEGGED:
            continue
        hem,dark,light=layer["hem"],tint(color,-34),tint(color,26)
        trim=layer["trim"]
        def sew(points, **kw):
            piece(f,layer,mirror(points,sign),**kw)
        if part=="shorts":
            sew([(-2,512),(40,502),(girth(505)-1,506),(girth(530)+7,528),(girth(550)+13,hem-22),
                 (girth(560)+5,hem-7),(52,hem),(13,hem-5),(3,hem-18),(0,548)],loft=12,lift=3)
            sew([(9,hem-9),(50,hem-4),(girth(560)+6,hem-11),(girth(560)+4,hem+1),(50,hem+7),(12,hem+3)],
                color=light,loft=3,lift=2,printed=False)
            for u in (24,40,56,72):
                f.line(mirror([(u,hem-7),(u+(u-45)*.05,hem-17)],sign),dark,1.4)
        elif part=="pants":
            sew([(-2,512),(40,502),(girth(505)-1,506),(girth(545)+3,540),(girth(560)+5,hem-14),
                 (girth(560)+1,hem-2),(52,hem+3),(14,hem),(5,hem-10),(0,556)],loft=9,lift=3)
            if layer["cuff"]:
                sew([(6,hem-11),(50,hem-7),(girth(560)+6,hem-13),(girth(560)+5,hem),(50,hem+6),(9,hem+1)],
                    color=light,loft=3,lift=2,printed=False)
        elif part=="wide":
            # Wide culotte legs with a pressed crease.
            sew([(-2,512),(40,502),(girth(505)-1,506),(girth(540)+6,538),(girth(560)+14,572),(girth(560)+19,hem-6),
                 (girth(560)+13,hem),(52,hem+5),(8,hem+1),(3,hem-8),(0,556)],loft=9,lift=3)
            f.line(mirror([(46,540),(52,574),(56,hem)],sign),dark,2)
            f.line(mirror([(43.5,540),(49.5,574),(53.5,hem)],sign),light,1.1)
            f.line(mirror([(7,hem-6),(52,hem-2),(girth(560)+15,hem-7)],sign),dark,1.3)
        elif part=="joggers":
            # Slouchy legs caught in a ribbed ankle.
            sew([(12,hem-14),(76,hem-15),(75,hem+2),(46,hem+5),(14,hem+2)],color=light,loft=4,lift=0,printed=False)
            for u in range(20,74,7):
                f.line(mirror([(u,hem-10),(u,hem+1)],sign),dark,1.2,False)
            sew([(-2,512),(40,502),(girth(505)-1,506),(girth(540)+7,538),(girth(560)+9,566),(girth(560)+4,hem-18),
                 (74,hem-9),(46,hem-8),(14,hem-10),(3,hem-20),(0,556)],loft=12,lift=2)
            for u in (girth(560)-4,girth(560)-10):
                f.line(mirror([(u-10,520),(u,548),(u+1,hem-26),(u-8,hem-13)],sign),trim,2)
        else:
            sew([(-2,512),(50,508),(girth(525)-4,522),(girth(545)+6,546),(girth(560)+8,hem-24),(girth(560)+2,hem-5),
                 (54,hem+3),(16,hem),(5,hem-12),(1,hem-28)],loft=14,lift=3)
            f.line(mirror([(13,hem-8),(50,hem-4),(girth(560)+2,hem-12)],sign),dark,2)


def tail(f, layers, tint):
    """Animal tails sit behind everything, legs included."""
    for layer in layers:
        if layer["part"]!="onesie":
            continue
        animal,color=layer["animal"],layer["color"]
        if animal=="cat":
            f.line([(372,556),(404,548),(420,524),(414,500),(424,484)],tint(color,-22),17)
            f.line([(372,555),(404,547),(419,524),(413,500),(423,484)],color,13)
        elif animal=="bunny":
            f.patch((394,536,17,16),"#fffaf3",8)
        elif animal=="duck":
            f.patch([(376,520),(396,522),(414,506),(416,524),(404,544),(378,552)],color,8)
        elif animal=="mouse":
            tail=[(376,556),(410,560),(432,540),(424,514),(438,490),(456,486)]
            f.line(tail,"#d9929c",7)
            f.line([(x-.8,y-1.2) for x,y in tail],"#f2b6bc",3.6)


def split(layers):
    """What lies under the skirt, the swinging skirt itself, and what covers it."""
    cut=next((i for i,l in enumerate(layers) if l["part"] in SKIRTS+DRESSES),None)
    if cut is None:
        return {"body":layers}
    over=layers[cut:]
    return {"body":layers[:cut],"skirt":[l for l in over if l["part"] in SKIRTS+DRESSES+("apron",)],
            "top":[l for l in over if l["part"] not in SKIRTS]}


def body(f, layers, tint, zone="body"):
    """zone is body for a whole outfit, or skirt / top once a skirt splits it."""
    for layer in layers:
        part,color,trim=layer["part"],layer["color"],layer["trim"]
        hem=layer.get("hem")
        dark,light=tint(color,-34),tint(color,26)
        def sew(points, **kw):
            piece(f,layer,points,**kw)
        if part=="shirt":
            sew(mirror(trunk(412,hem),1),lift=0)
            f.line([(300,446),(300,hem-2)],tint(color,-26),1.6)
            for y in (464,482,500):
                button(f,304,y,tint(color,-8),tint,2.6)
            if layer["collar"]:
                for s in (-1,1):
                    sew(mirror([(0,447),(14,434),(42,424),(56,434),(54,452),(38,463),(18,462),(4,454)],s),
                        loft=3,lift=2,printed=False)
        elif part=="skirt":
            if layer["pleats"]:
                pleated(f,layer,tint)
            else:
                gathered(f,layer,tint)
        elif part=="dress":
            if zone=="skirt":
                gathered(f,layer,tint)
                continue
            sew(mirror(trunk(412,504,2,0,3),1),lift=3)
            for s in (-1,1):
                f.line(mirror([(17,452),(15,478),(16,502)],s),dark,1.4)
            for y in (466,481,496):
                button(f,300,y,trim,tint,2.8)
        elif part in LEGGED[:-1]:
            # The seat melts into the legs, which hang from the hip joints.
            wide=dict(shorts=7,joggers=6,wide=4).get(part,2)
            seat=[(girth(505)+1,501),(girth(530)+wide,528),(girth(550)+wide+2,552),(girth(560)+wide,582)]
            sew(mirror([(-x,y) for x,y in seat[::-1]]+[(0,505)]+seat,1),loft=9,lift=0,smooth=False,fade=(534,558))
            f.line([(300,508),(300,550)],dark,2)
            for s in (-1,1):
                f.line(mirror([(44,510),(54,526),(74,530)],s),dark,1.6)
            f.line(mirror([(-girth(505),507),(0,511),(girth(505),507)],1),dark,1.5)
            if part=="joggers":
                for s in (-1,1):
                    f.line(mirror([(3,510),(9,522),(7,534)],s),trim,2.2)
        elif part=="tee":
            sew(mirror(trunk(412,hem,5),1),loft=9)
            f.line(mirror([(-46,432),(-26,449),(0,454),(26,449),(46,432)],1),light,6)
            f.line(mirror([(-47,436),(-27,453.5),(0,458.5),(27,453.5),(47,436)],1),dark,1.2)
            f.line(mirror([(-82,hem-9),(0,hem-2),(82,hem-9)],1),dark,1.3)
            motif=PRINTS[layer["print"]]
            if motif:
                f.patch([(300+x*1.25,490+y*1.25) for x,y in motif],trim,1.6,True,flat=layer["print"]=="star")
        elif part=="turtleneck":
            sew(mirror(trunk(412,hem,6),1),loft=11)
            for x in (-54,-27,0,27,54):
                # Cable stitches, twisted pairs running down the front.
                for y in range(468,int(hem)-14,10):
                    f.line([(300+x-4,y),(300+x+4,y+7)],light,1.7,False)
                    f.line([(300+x+4,y),(300+x-4,y+7)],dark,1,False)
            for k in range(-9,10):
                y=hem-4-(k/9.6)**2*6
                f.line([(300+k*9.4,y-5),(300+k*9.4,y+4)],dark if k%2 else light,1.8,False)
            sew(mirror([(-50,434),(-30,446),(0,450),(30,446),(50,434),(53,448),(34,462),(0,467),(-34,462),(-53,448)],1),
                color=tint(color,7),loft=8,lift=3,printed=False)
            for k in range(-5,6):
                y=459-(k/5)**2*10
                f.line([(300+k*8.6,y-6),(300+k*8.8,y+4)],dark,1.1,False)
        elif part=="blouse":
            # Smock: a plain yoke, then cloth gathered into a flared peplum.
            at=drape(f,layer,462,hem,girth(462)+3,106,9,False,wave=2.6,puff=1.5,lift=2)
            f.line(across(at,.9),trim,1.8,False)
            sew(mirror(trunk(412,472,4,0,3),1),loft=7,lift=2)
            for k in range(-7,8):
                f.line([(300+k*10,474-(k/7)**2*4),(300+k*10.4,482-(k/7)**2*4)],dark,1.2,False)
            for s in (-1,1):
                petals=[(0,446),(20,434),(46,426),(64,430),(67,441),(58,448),(54,457),(42,457),(35,465),(24,461),(14,466),(5,459)]
                sew(mirror(petals,s),color=mix(color,"#fffdf8",.75),loft=4,lift=3,printed=False)
            f.patch((300,456,4,4),trim,1.5,True)
        elif part=="varsity":
            for s in (-1,1):
                sew(mirror([(girth(415)+3,412),(girth(440)+5,440),(girth(480)+6,480),(girth(hem-12)+7,hem-12),(40,hem-4),(0,hem-3),
                            (0,474),(12,456),(26,412)],s),loft=9,lift=3)
                f.line(mirror([(50,502),(62,514)],s),trim,3.4,False)
            low=girth(hem)+5
            sew(mirror([(-low-1,hem-14),(0,hem-6),(low+1,hem-14),(low-3,hem),(0,hem+7),(-low+3,hem)],1),loft=4,lift=2,printed=False)
            for off in (-9.5,-4.5):
                f.line(mirror([(-low+2,hem+off-1),(0,hem+off+7),(low-2,hem+off-1)],1),trim,1.7)
            for s in (-1,1):
                sew(mirror([(0,476),(-2,466),(12,448),(34,428),(47,424),(48,436),(30,454),(14,470)],s),loft=5,lift=2,printed=False)
                f.line(mirror([(4,470),(20,454),(44,432)],s),trim,1.7)
            f.line([(300,478),(300,hem-4)],dark,2)
            for y in (488,505,521):
                button(f,300,y,"#fff4dc",tint,3.4)
            f.patch([(343+x*.95,482+y*.95) for x,y in PRINTS["star"]],layer["accent"],1.6,True,flat=True)
        elif part=="duffle":
            sew(mirror(trunk(412,hem,8,13,4),1),loft=14)
            f.line([(316,462),(317,510),(318,hem)],dark,2)
            f.line(mirror([(-100,hem-14),(-50,hem-5),(0,hem-3),(50,hem-5),(100,hem-14)],1),dark,1.4)
            for s in (-1,1):
                sew(mirror([(40,528),(76,524),(80,552),(62,559),(43,555)],s),color=tint(color,5),loft=4,lift=2,printed=False)
                sew(mirror([(37,524),(77,520),(78,531),(58,537),(38,534)],s),color=tint(color,-8),loft=3,lift=2,printed=False)
            for y in (482,506,530):
                # Cord loops and a wooden horn.
                for s in (-1,1):
                    f.line(mirror([(3,y),(14,y-3.5),(26,y),(14,y+3.5),(3,y)],s),"#f6e7cb",2.4)
                f.patch([(287,y-1),(294,y-5),(306,y-5),(313,y-1),(306,y+4),(294,y+4)],"#a87648",3)
            for s in (-1,1):
                sew(mirror([(0,458),(16,440),(46,422),(78,420),(86,440),(64,460),(32,472),(8,474)],s),
                    color=tint(color,6),loft=10,lift=3,printed=False)
                f.line(mirror([(5,462),(22,448),(50,431),(72,428)],s),layer["accent"],3)
        elif part=="cape":
            from costume import pompom
            at=drape(f,layer,420,hem,60,122,7,False,wave=3,puff=1.35)
            f.line(across(at,.91),trim,2.4,False)
            for t in np.linspace(-.94,.94,17):
                x,y=at(t,.8)
                f.patch((x,y,1.9,1.9),trim,1,True)
            f.line([(300,464),(300,hem)],dark,2.4)
            for s in (-1,1):
                sew(mirror([(0,450),(18,436),(48,424),(68,428),(70,444),(50,460),(26,467),(4,464)],s),
                    color=mix(color,"#fffdf8",.8),loft=7,lift=3,printed=False)
                f.line(mirror([(2,463),(10,474),(12,486)],s),layer["accent"],2.4)
                pompom(f,300+s*13,491,7,layer["accent"])
            f.patch((300,463,5,5),layer["accent"],2,True)
        elif part=="tiered":
            # Three ruffles, each hiding the seam of the one below.
            w=girth(500)
            for a,b,x0,x1,n in ((540,hem,w+14,119,13),(518,hem-20,w+10,111,11),(497,hem-44,w+5,102,9)):
                at=drape(f,layer,a,b,x0,x1,n,False,wave=2.8,puff=1.9,lift=3)
                f.line(across(at,.87),trim,1.8,False)
        elif part=="jumper":
            if zone=="skirt":
                at=drape(f,layer,494,hem,girth(494)*.98,113,5,False,wave=1.6,puff=1.5)
                f.line(across(at,.93),dark,1.4,False)
                for s in (-1,1):
                    sew(mirror([(36,520),(70,517),(76,542),(58,551),(40,545)],s),color=tint(color,8),loft=4,lift=2,printed=False)
                    f.line(mirror([(38,526),(72,523)],s),light,1.5)
                continue
            for s in (-1,1):
                sew(mirror([(36,470),(50,470),(66,424),(52,418)],s),loft=3,lift=2,printed=False)
            sew(mirror([(-48,462),(-24,467),(0,464),(24,467),(48,462),(58,486),(girth(500)+1,496),(girth(500)+2,506),(0,511),
                        (-girth(500)-2,506),(-girth(500)-1,496),(-58,486)],1),loft=6,lift=3)
            for s in (-1,1):
                button(f,300+s*42,470,"#f0d08c",tint,5)
            f.line(mirror([(-girth(500),501),(0,506),(girth(500),501)],1),light,1.4)
        elif part=="slip":
            if zone=="skirt":
                at=drape(f,layer,508,hem+3,girth(508),119,11,False,wave=3,puff=2,lift=3)
                f.line(across(at,.9),trim,1.8,False)
                at=drape(f,layer,492,hem-22,girth(492)*.99,110,7,False,wave=4,puff=1.9,lift=3)
                f.line(across(at,.9),trim,1.8,False)
                continue
            for s in (-1,1):
                f.line(mirror([(43,466),(50,444),(54,420)],s),color,4.6)
            w=girth(480)
            sew(mirror([(-w-1,474),(-62,464),(-38,460),(-16,466),(0,474),(16,466),(38,460),(62,464),(w+1,474),(w+4,494),(0,502),(-w-4,494)],1),
                loft=7,lift=2,smooth=False)
            f.line(mirror([(-w,476),(-62,467),(-38,463),(-16,469),(0,477),(16,469),(38,463),(62,467),(w,476)],1),trim,2)
            sew(mirror([(-w-3,489),(0,497),(w+3,489),(w+4,496),(0,504),(-w-4,496)],1),color=trim,loft=2,lift=1,printed=False,smooth=False)
            for s in (-1,1):
                sew(mirror([(0,499),(12,491),(22,492),(22,504),(12,506)],s),color=trim,loft=5,lift=2,printed=False)
            f.patch((300,499,4.5,4.5),tint(trim,-14),2)
        elif part=="qipao":
            if zone=="skirt":
                drape(f,layer,490,hem,girth(490)+2,94,3,False,wave=1,puff=1.2)
                for off,w in ((0,3.6),(-7,1.4)):
                    f.line(mirror([(-90,hem-14+off),(-50,hem-7+off),(0,hem-5+off),(50,hem-7+off),(90,hem-14+off)],1),trim,w)
                # A side slit with its own piping.
                f.line([(362,532),(369,554),(372,hem-9)],dark,3)
                f.line([(359,532),(366,554),(369,hem-9)],trim,2)
            else:
                sew(mirror(trunk(412,540,3),1),loft=9,lift=0,smooth=False,fade=(494,520))
                f.line([(300,456),(308,474),(332,482),(360,484),(384,496)],trim,3.6)
                for x,y in ((318,479),(352,484)):
                    for s in (-1,1):
                        f.patch((x+s*6.5,y+s*1.2,5,2.6),layer["accent"],1.4,True)
                    f.patch((x,y,3.2,3.2),tint(layer["accent"],24),1.5,True)
                sew(mirror([(-44,434),(-24,446),(0,450),(24,446),(44,434),(46,446),(26,458),(0,462),(-26,458),(-46,446)],1),
                    color=tint(color,-6),loft=4,lift=2,printed=False)
                f.line(mirror([(-44,436),(-24,448),(0,452),(24,448),(44,436)],1),trim,2)
            blooms=((262,546,11),(282,562,7)) if zone=="skirt" else ((258,484,7),)
            for x,y,r in blooms:
                for k in range(5):
                    a=2*math.pi*k/5-math.pi/2
                    f.patch((x+r*.74*math.cos(a),y+r*.74*math.sin(a),r*.62,r*.62),"#fff1ee",1,True)
                f.patch((x,y,r*.36,r*.36),"#efbf5c",.8,True)
        elif part=="onesie":
            animal=layer["animal"]
            # No waist seam: the lower edge fades into the swinging legs.
            half=[(girth(y)+5+4*(y>480),y) for y in (412,430,450,475,500,525,548)]+[(girth(560)+8,586)]
            sew([(300+x,y) for x,y in half]+[(300-x,y) for x,y in reversed(half)],loft=15,lift=0,smooth=False,fade=(536,560))
            if animal!="none":
                f.patch((300,506,50,46),trim,10,depth=.6)
                f.line([(300+47*math.cos(a),506+43*math.sin(a)) for a in np.linspace(0,2*math.pi,41)],tint(trim,-26),1.5)
            else:
                f.line([(300,440),(300,556)],dark,1.8)
                for y in (468,492,516,540):
                    button(f,300,y,trim,tint,4)
        elif part=="coat":
            from costume import fleece, pompom
            flare=trunk(412,hem,7,17,4)
            sew(mirror(flare,1),loft=13)
            for s in (-1,1):
                f.line(mirror([(46,520),(56,548)],s),dark,2)
            fleece(f,[(300,450),(301,500),(300,hem-6)],17)
            fleece(f,mirror([(-girth(hem-8)-23,hem-9),(-54,hem),(0,hem+3),(54,hem),(girth(hem-8)+23,hem-9)],1),19)
            sew(mirror([(-girth(505)-14,502),(0,509),(girth(505)+14,502),(girth(515)+15,515),(0,523),(-girth(515)-15,515)],1),
                color="#4b3a3a",loft=3,lift=2,printed=False,smooth=False)
            sew(mirror([(-13,502),(13,502),(13,528),(-13,528)],1),color="#e9bf62",loft=3,lift=2,printed=False,smooth=False)
            f.patch([(294,509),(306,509),(306,521),(294,521)],"#4b3a3a",1,flat=True)
            fleece(f,mirror([(-62,440),(-30,452),(0,456),(30,452),(62,440)],1),21)
            for s in (-1,1):
                sew(mirror([(0,466),(16,455),(30,458),(31,473),(16,478)],s),color=trim,loft=6,lift=2,printed=False)
            f.patch((300,467,6.5,6.5),"#e9bf62",4)
        elif part=="vest":
            # A chunky knitted tank top with a row of diamonds.
            left=trunk(420,hem,6,0,3)
            sew([(300+x,y) for x,y in left]+[(252,418),(268,440),(300,452),(332,440),(348,418)],smooth=False,loft=10)
            for y in range(464,int(hem)-14,9):
                for k in range(-9,10):
                    x=k*9.4+(4.7 if (y//9)%2 else 0)
                    if abs(x)<girth(y)-1:
                        f.line([(300+x-2.2,y-1.6),(300+x,y+1.4),(300+x+2.2,y-1.6)],light,.9,False)
            neck=[(250,420),(267,444),(300,457),(333,444),(350,420)]
            f.line(neck,light,6.5)
            f.line([(x,y+3.6) for x,y in neck],dark,1.2)
            for k in (-2,-1,0,1,2):
                x,y=300+k*31,488-abs(k)*1.5
                f.patch([(x,y-13),(x+11,y),(x,y+13),(x-11,y)],layer["accent"] if k%2==0 else trim,1.6,True,flat=True)
            for k in range(-9,10):
                x=k*9.3
                y=hem-4-(x/90)**2*6
                f.line([(300+x,y-5),(300+x,y+5)],dark if k%2 else light,2,False)
        elif part=="cardigan":
            # A cropped cape-like knit: one big button, fronts curving away.
            g,low=layer["gap"],hem-14
            for s in (-1,1):
                edge=[(girth(415)+4,414),(girth(440)+7,440),(girth(475)+8,476),(girth(low)+8,low-8),(girth(low)+1,low+5),
                      (74,low+7),(52,low-3),(g+4,492),(g-14,474),(2,462),(2,448),(14,434),(26,418)]
                sew(mirror(edge,s),loft=10)
                # Crochet picots follow the curved front.
                rim=[(girth(low)-2,low+2),(74,low+2),(53,low-8),(g+7,488),(g-10,470),(5,458)]
                f.line(mirror(rim,s),trim,1.5)
                for x,y in rim[1:-1]:
                    f.patch((300+s*x,y,3,3),trim,1.2,True)
                f.patch([(300+s*66+a*4.6*math.cos(t),484+a*4.6*math.sin(t)) for t,a in
                         ((k*math.pi/5,1.35 if k%2 else .8) for k in range(10))],trim,1.2,True)
                f.patch((300+s*66,484,2,2),"#edc46c",.8,True)
            button(f,300,458,"#f0dcb8",tint,6.5)
        elif part=="hoodie":
            sew(mirror(trunk(412,hem,7),1),loft=9)
            sew(mirror([(-38,502),(38,502),(52,528),(50,538),(-50,538),(-52,528)],1),
                color=tint(color,6),loft=4,lift=2,printed=False)
            for s in (-1,1):
                f.line(mirror([(36,505),(49,528)],s),dark,1.6,False)
            f.line([(300+x,y) for x,y in ((-84,hem-12),(-40,hem-6),(0,hem-5),(40,hem-6),(84,hem-12))],dark,1.6)
            for k in range(-8,9):
                x=k*10
                y=hem-6-(x/92)**2*7
                f.line([(300+x,y+3),(300+x,y+8)],light,1.1,False)
            # Fallen hood, a soft roll either side of the neck.
            for s in (-1,1):
                sew(mirror([(0,454),(16,437),(48,420),(76,420),(80,438),(58,456),(28,468),(6,470)],s),
                    color=tint(color,8),loft=9,lift=3,printed=False)
                f.line(mirror([(13,464),(14,480),(12,494)],s),trim,2.4)
                f.patch((300+s*12,496,2.6,4),trim,1.5)
        elif part=="wrap":
            # A festival happi: straight open fronts, blossoms and a bow sash.
            sew(mirror(trunk(412,hem,2),1),color="#fff6e8",loft=5,lift=0,printed=False)
            for s in (-1,1):
                sew(mirror([(girth(415)+3,412),(girth(440)+5,440),(girth(480)+6,480),(girth(hem-12)+10,hem-14),
                            (girth(hem-12)+7,hem),(54,hem+5),(20,hem+4),(14,500),(16,456),(30,412)],s),loft=8,lift=3)
                sew(mirror([(26,410),(40,412),(28,454),(26,500),(31,hem+4),(18,hem+5),(12,500),(13,454)],s),
                    color=mix(color,"#fffaf2",.78),loft=3,lift=2,printed=False)
                for u,v,r in ((58,hem-14,7.5),(80,hem-26,5),(52,462,5.5)):
                    for k in range(5):
                        a=2*math.pi*k/5-math.pi/2
                        f.patch((300+s*u+r*.72*math.cos(a),v+r*.72*math.sin(a),r*.58,r*.58),"#fff3f0",.8,True)
                    f.patch((300+s*u,v,r*.36,r*.36),"#efbf5c",.8,True)
            w=girth(505)+7
            sew(mirror([(-w,494),(0,499),(w,494),(w+1,512),(0,517),(-w-1,512)],1),color=trim,loft=5,lift=3,printed=False,smooth=False)
            for s in (-1,1):
                sew(mirror([(1,510),(12,510),(20,540),(10,537),(2,543)],s),color=tint(trim,-12),loft=3,lift=2,printed=False)
                sew(mirror([(0,506),(16,493),(33,491),(37,505),(32,519),(16,518)],s),color=trim,loft=7,lift=2,printed=False)
            f.patch((300,506,7,7.5),tint(trim,12),4)
        elif part=="bib":
            for s in (-1,1):
                sew(mirror([(50,414),(62,417),(46,470),(34,468)],s),loft=3,lift=2,printed=False)
            sew(mirror([(-41,462),(0,465),(41,462),(47,486),(girth(505)+2,502),(girth(515)+2,514),
                        (0,519),(-girth(515)-2,514),(-girth(505)-2,502),(-47,486)],1),loft=5,lift=3)
            for s in (-1,1):
                button(f,300+s*37,470,"#f0d08c",tint,4)
            sew(mirror([(-17,477),(17,477),(16,496),(0,501),(-16,496)],1),color=tint(color,9),loft=3,lift=1,printed=False)
            f.line([(285,480),(286,495),(300,498),(314,495),(315,480)],light,1.4)
        elif part=="tie":
            sew([(300,454),(309,459),(312,492),(300,508),(288,492),(291,459)],loft=3,lift=2)
            sew([(291,443),(309,443),(306,458),(294,458)],loft=3,lift=1,printed=False)
        elif part=="collar":
            for s in (-1,1):
                sew(mirror([(1,446),(20,434),(52,424),(66,434),(60,450),(42,462),(20,464),(5,456)],s),
                    loft=4,lift=3,printed=False)
                f.line(mirror([(7,454),(22,460),(41,458),(56,447)],s),mix(trim,color,.35) if trim!="#fff8ed" else dark,1.3)
        elif part=="sailor":
            for s in (-1,1):
                sew(mirror([(0,482),(18,448),(40,416),(66,418),(75,442),(72,464),(46,470),(20,480)],s),
                    loft=4,lift=3,printed=False)
                for inset in (0,5):
                    f.line(mirror([(9,479-inset),(26,470-inset),(48,463-inset),(67-inset*.6,458-inset),
                                   (69-inset,444),(62-inset,425)],s),trim,1.5)
            scarf=layer["scarf"]
            for s in (-1,1):
                sew(mirror([(1,482),(12,484),(25,512),(12,508),(3,498)],s),color=scarf,loft=3,lift=2,printed=False)
                sew(mirror([(0,481),(18,470),(30,474),(28,488),(14,489)],s),color=scarf,loft=4,lift=2,printed=False)
            f.patch((300,482,6.5,6.5),tint(scarf,-10),3)
        elif part=="apron":
            if zone!="skirt":
              for s in (-1,1):
                # Ruffled straps over the shoulders.
                frill=[(37,418),(52,414),(66,424),(62,438),(66,450),(57,462),(58,476),(47,484),(38,484)]
                sew(mirror(frill,s),loft=4,lift=3,printed=False)
                f.line(mirror([(43,421),(46,452),(43,482)],s),tint(color,-30),1.3)
            if zone!="skirt":
                sew(mirror([(-36,466),(0,470),(36,466),(40,504),(-40,504)],1),loft=3,lift=2)
            if zone!="top":
                low=[(-56,502),(0,506),(56,502),(70,hem-16),(56,hem-2),(0,hem+4),(-56,hem-2),(-68,hem-14)]
                edge=[]
                for i in range(15):
                    a=math.pi*i/14
                    edge+=[(72*math.cos(a),hem-26+36*math.sin(a)),(76*math.cos(a+.1),hem-26+40*math.sin(a+.1))]
                sew(mirror([(-54,504),(54,504)]+edge,1),color=tint(color,-9),loft=3,lift=3,printed=False)
                sew(mirror(low,1),loft=4,lift=1)
                f.patch([(300,538),(306,531),(313,536),(309,545),(300,552),(291,545),(287,536),(294,531)],trim,2,True)
            if zone!="skirt":
                sew(mirror([(-girth(505)-2,500),(0,504),(girth(505)+2,500),(girth(515)+2,510),(0,515),(-girth(515)-2,510)],1),
                    loft=3,lift=2,printed=False)
        else:
            # A soft ribbon bow at the collar.
            for s in (-1,1):
                sew(mirror([(1,460),(11,461),(25,493),(14,489),(6,495)],s),color=tint(color,-12),loft=3,lift=2,printed=False)
                sew(mirror([(0,457),(18,443),(36,440),(41,454),(37,470),(19,470)],s),loft=9,lift=2)
                f.line(mirror([(8,457),(23,454)],s),dark,1.6)
            f.patch((300,457,7.5,8),tint(color,6),4)


def mix(a, b, t):
    return "#"+"".join(f"{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}" for i in (1,3,5))


def foot(f, sign, style, color, sock, accent, tint):
    """One sock silhouette from hip to toe, with an optional sewn-on upper."""
    def side(points):
        return [(300+sign*u,v) for u,v in points]

    def seam(points, thread, width=2):
        f.line(side(points),thread,width)

    f.patch(side([(12,531),(69,528),(81,543),(80,582),(88,607),
                  (79,624),(55,631),(24,628),(13,611),(12,570)]),sock,10)
    if style=="socks":
        for y in (592,599):
            seam([(15,y),(43,y+3),(80,y-1)],accent,3)
        seam([(22,617),(47,622),(80,615)],tint(sock,-30))
        return

    if style=="paws":
        # Padded booties with stitched toes.
        f.patch(side([(10,584),(46,576),(80,582),(95,602),(91,624),(64,635),(30,634),(8,622),(4,602)]),color,14)
        for u in (32,48,64):
            seam([(u,617),(u+(u-48)*.06,629)],tint(color,-46),2.6)
        return
    if style=="boots":
        from costume import fleece
        f.patch(side([(12,580),(76,580),(84,598),(95,610),(91,626),(60,634),(24,633),(8,624),(8,602)]),"#5a4242",11)
        seam([(12,625),(48,630),(88,622)],"#7d6160",2.4)
        fleece(f,side([(7,588),(44,593),(84,586)]),17)
        return

    strap=style=="strap"
    sole=tint(color,-25) if strap else sock
    f.patch(side([(10,609),(45,608),(87,602),(93,617),(80,632),
                  (48,636),(18,632),(9,623)]),sole,5)
    if not strap:
        f.patch(side([(18,590),(43,585),(77,589),(83,606),(70,617),
                      (26,618),(14,606)]),tint(color,14),5)
    f.patch(side([(12,589),(22,589),(35,601),(59,602),(74,588),
                  (81,588),(88,599),(94,609),(85,621),(53,627),
                  (21,624),(8,615)]),color,7)
    if strap:
        seam([(15,596),(44,601),(79,594)],tint(color,8),7)
        f.patch((300+sign*76,597,5,5),'#eab870',2,True)
        seam([(22,617),(46,620),(74,616)],tint(color,30),1.5)
    else:
        for y in (591,598):
            seam([(29,y),(45,y+2),(63,y)],sock,3.5)
        f.patch(side([(15,617),(32,613),(66,611),(89,614),
                      (82,622),(54,627),(26,624)]),tint(sock,-6),5)
        seam([(16,625),(46,631),(80,627)],accent,2)
