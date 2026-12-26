"""Hair cut from short pile felt. Every lock is notch, tip, notch along one edge."""
import numpy as np

# Lower edge of the front panel between the temples, left to right. Points
# alternate between a notch cut into the cloth and the tip of a lock.
EDGES = {
    # Blunt blocks of different width, separated by short slits.
    "straight": [(150,297),(204,302),(208,270),(213,302),(270,304),(274,280),(279,304),
                 (336,303),(341,272),(346,302),(396,300),(400,266),(405,299),(450,296)],
    # Locks sweep away from the parting: a long rounded side, a short hollow one.
    "split": [(152,292),(163,334),(196,286),(207,314),(328,184),(405,312),(414,284),(438,332),(448,290)],
    "side": [(152,292),(163,332),(194,290),(202,318),(236,290),(244,310),(388,200),(420,316),(428,288),(440,328),(448,288)],
    "air": [(152,286),(163,326),(204,238),(216,302),(250,262),(258,304),(304,222),(334,304),(342,260),
            (380,300),(394,240),(438,326),(448,286)],
    "fluffy": [(152,290),(163,330),(202,262),(211,306),(256,276),(264,316),(314,266),(350,312),(356,276),
               (396,306),(402,262),(438,330),(448,290)],
    # Two long curtains opening from the middle.
    "curtain": [(150,292),(163,338),(194,282),(206,308),(300,172),(394,310),(406,282),(437,336),(450,290)],
    # One lock falls between the eyes, with an open arch on each side.
    "m": [(152,292),(163,336),(196,284),(207,312),(258,198),(297,314),(340,194),(394,314),(404,284),(437,334),(448,290)],
    # Very short and uneven, as if cut at home.
    "choppy": [(152,286),(164,318),(177,246),(196,270),(206,238),(238,260),(249,230),(281,268),(293,236),(322,254),
               (335,228),(365,266),(378,236),(402,256),(422,246),(437,314),(448,284)],
    # A deep side parting that hides one eye.
    "veil": [(152,292),(163,334),(210,188),(400,404),(424,366),(440,388),(450,292)],
    # Brushed back. A plain hairline, nothing cut into it.
    "swept": {"smooth": [(152,300),(160,266),(186,236),(232,219),(300,226),(362,214),(414,234),(440,266),(448,300)]}
}

# Half outlines, measured outwards from the middle and mirrored. "side" is a
# smooth outline going down, "ends" are cut like the fringe. The front piece
# belongs to the head, the back piece hangs behind the body.
SHAPES = {
    "bob": {"front": {"side": [(231,210),(241,276),(240,346),(218,402)], "ends": [(218,402),(196,426),(180,404),(164,420),(156,380)]},
            "back": {"side": [(224,210),(238,300),(234,376),(208,430)], "ends": [(208,430),(150,446),(128,434),(60,450),(0,440)]}},
    "wolf": {"front": {"side": [(231,210),(238,262),(232,308)], "ends": [(232,308),(252,350),(214,328),(204,398),(180,344),(166,388)]},
             "back": {"side": [(200,240),(216,330),(208,390)],
                      "ends": [(208,390),(236,452),(182,424),(188,506),(138,446),(118,524),(76,462),(44,516),(0,470)]}},
    "wavy": {"front": {"side": [(231,210),(246,266),(233,326),(247,384),(230,434)], "ends": [(230,434),(212,474),(188,440),(172,462),(158,410)]},
             "back": {"side": [(220,210),(250,284),(234,352),(258,424),(240,484),(250,522)],
                      "ends": [(250,522),(220,562),(176,530),(126,566),(76,534),(0,558)]}},
    "curly": {"front": {"side": [(231,210),(250,276),(250,344),(226,398)], "ends": [(226,398),(198,418),(170,400),(158,360)]},
              "back": {"side": [(226,210),(258,300),(260,376),(222,432)], "ends": [(222,432),(120,446),(0,448)]}, "ruffle": 8},
    "up": {"front": {"side": [(231,210),(234,250),(220,292),(196,318)], "ends": [(196,318),(178,362),(164,312)]},
           "back": {"side": [(190,240),(204,310),(194,356)], "ends": [(194,356),(140,378),(0,384)]}, "ears": True}
}
CUT_NAMES = ("long","short",*SHAPES)

# Hair that is tied up. Positions are for the right half when "mirror" is on.
TIES = {
    "twin": [dict(kind="tail", at=[168,126], to=[248,484], width=80, curl=36, rise=92, knot=.115, mirror=True)],
    "tufts": [dict(kind="tail", at=[122,72], to=[212,-26], width=62, curl=0, rise=0, knot=.26, mirror=True)],
    "high": [dict(kind="tail", at=[78,60], to=[258,350], width=104, curl=6, rise=138, knot=.09)],
    "low": [dict(kind="tail", at=[96,408], to=[110,574], width=58, curl=12, rise=0, knot=.25, front=True)],
    "bun": [dict(kind="bun", at=[0,2], width=80)],
    "buns": [dict(kind="bun", at=[146,26], width=84, mirror=True)],
    "half": [dict(kind="bun", at=[0,6], width=68)],
    "braids": [dict(kind="braid", at=[100,412], to=[108,574], width=46, curl=10, rise=0, front=True, mirror=True)]
}


def pairs(value, name, least=2):
    try:
        points=[(float(x),float(y)) for x,y in value]
    except (TypeError,ValueError):
        raise ValueError(f"{name} 请写成 [[x,y],[x,y],…]") from None
    if len(points)<least or not np.isfinite(points).all():
        raise ValueError(f"{name} 至少要 {least} 个点")
    return points


def cut_edge(style):
    """The lower edge of the fringe as one path, from a name or from points."""
    own=not isinstance(style,str)
    if not own and style not in EDGES:
        raise ValueError(f"bangs 可选 {tuple(EDGES)}，或自己写一串点")
    spec=style if own else EDGES[style]
    even=isinstance(spec,dict)
    if even and set(spec)!={"smooth"}:
        raise ValueError('bangs 用对象时只填 {"smooth":[[x,y],…]}')
    points=pairs(spec["smooth"] if even else spec,"bangs",3)
    if own:
        xs=[x for x,_ in points]
        if any(b<=a for a,b in zip(xs,xs[1:])):
            raise ValueError("bangs 的点要从左到右排，x 一个比一个大")
        if not (140<=xs[0]<=170 and 430<=xs[-1]<=460):
            raise ValueError("bangs 第一个点的 x 要在 140–170，最后一个在 430–460，才能接上两边鬓角")
        if min(y for _,y in points)<160:
            raise ValueError("bangs 最高只能到 y=160，再往上就露出头顶了")
        if max(y for _,y in points)>430:
            raise ValueError("bangs 最低只能到 y=430，再往下就盖住下巴了")
    path=smooth(points) if even else scissor(points)
    if own:
        hidden=[max((y for x,y in path if abs(x-eye)<16),default=0)>352 for eye in (224,376)]
        if all(hidden):
            raise ValueError("bangs 把两只眼睛都盖住了，至少一边在眼睛处（x 224 或 376）收到 y=350 以上")
    return points,path


def cut_shape(cut):
    """Fill in a cut. A custom one may start from any named shape."""
    if isinstance(cut,str):
        if cut not in CUT_NAMES:
            raise ValueError(f"cut 可选 {CUT_NAMES}，或自己写轮廓")
        return SHAPES.get(cut)
    if not isinstance(cut,dict) or set(cut)-{"base","front","back","ears","ruffle"}:
        raise ValueError("cut 用对象时可填 base、front、back、ears、ruffle")
    base=cut.get("base","bob")
    if base not in SHAPES:
        raise ValueError(f"cut 的 base 可选 {tuple(SHAPES)}")
    shape=SHAPES[base]|{k:v for k,v in cut.items() if k in ("ears","ruffle")}
    for piece in ("front","back"):
        own=cut.get(piece,{})
        if not isinstance(own,dict) or set(own)-{"side","ends"}:
            raise ValueError(f"cut 的 {piece} 里填 side 和 ends")
        shape[piece]=shape[piece]|{k:pairs(v,f"cut.{piece}.{k}") for k,v in own.items()}
        side,ends=shape[piece]["side"],shape[piece]["ends"]
        if side[-1]!=ends[0]:
            if "ends" in own and "side" in own:
                raise ValueError(f"cut.{piece} 的 ends 要从 side 的最后一个点开始")
            # Only one half was rewritten: let the other half meet it.
            if "ends" in own:
                shape[piece]["side"]=[*side[:-1],ends[0]]
            else:
                shape[piece]["ends"]=[side[-1],*ends[1:]]
        if max(x for x,_ in side+ends)>280 or min(x for x,_ in side+ends)<0:
            raise ValueError(f"cut.{piece} 的 x 是离中线的距离，要在 0–280")
        if max(y for _,y in side+ends)>620:
            raise ValueError(f"cut.{piece} 最长到 y=620，再长就拖到地上了")
    if tuple(shape["front"]["side"][0])!=(231,210):
        raise ValueError("cut.front 的 side 要从 [231,210] 开始，那里接着头顶")
    if shape["back"]["ends"][-1][0]!=0:
        raise ValueError("cut.back 的 ends 最后一个点 x 要是 0，两边才能在中线接上")
    if not 0<=float(shape.get("ruffle",0))<=14:
        raise ValueError("ruffle 填 0–14")
    return shape


def tied(tie, hat, hoods):
    """Expand a tie into single tails, buns and braids that fit under the hat."""
    if tie in (None,"none"):
        return []
    result=[]
    for item in tie if isinstance(tie,list) else [tie]:
        own={} if isinstance(item,str) else dict(item)
        style=item if isinstance(item,str) else own.pop("style",None)
        if style is not None and style not in TIES:
            raise ValueError(f"tie 可选 {('none',*TIES)}，或自己写位置")
        for base in TIES[style] if style else [{}]:
            spec=dict(width=60,curl=0,rise=0,wave=0,front=False,mirror=False,color=None,band=None,knot=.045)|base|own
            if extra:=set(spec)-{"kind","at","to","width","curl","rise","wave","front","mirror","color","band","knot"}:
                raise ValueError(f"tie 里不认识 {extra}")
            if spec.get("kind") not in ("tail","braid","bun"):
                raise ValueError("tie 的 kind 可选 tail 马尾、braid 辫子、bun 丸子")
            if "at" not in spec or spec["kind"]!="bun" and "to" not in spec:
                raise ValueError("tie 要写 at 扎的位置，马尾和辫子还要写 to 发尾位置")
            if not 16<=spec["width"]<=140:
                raise ValueError("tie 的 width 填 16–140")
            if not 0<=spec["knot"]<=.4:
                raise ValueError("tie 的 knot 填 0–0.4")
            (x,y),=pairs([spec["at"]],"tie.at",1)
            u,v=pairs([spec["to"]],"tie.to",1)[0] if spec["kind"]!="bun" else (x,y)
            if hat in hoods and not spec["front"]:
                continue
            if hat!="none" and not spec["front"] and y<200:
                # Only side tails can come out from under a cap.
                if spec["kind"]=="bun" or not spec["mirror"] or v<300:
                    continue
                x,y=208,240
                spec=spec|dict(curl=min(spec["curl"],28))
            for sign in (1,-1) if spec["mirror"] else (1,):
                result.append(spec|dict(at=(300+sign*x,y),to=(300+sign*u,v),curl=sign*spec["curl"]))
    return result


def bend(a, b, control, n=12):
    return [((1-t)**2*a[0]+2*t*(1-t)*control[0]+t*t*b[0],
             (1-t)**2*a[1]+2*t*(1-t)*control[1]+t*t*b[1])
            for t in (i/n for i in range(n))]


def scissor(points):
    """Cut locks into an edge. Each one follows its own lean.

    The side with further to travel swells outwards and the other hollows, so a
    lock sweeps instead of forming a spike. Notches stay sharp, tips are rounded.
    """
    low=[False]*len(points)
    for i,(x,y) in enumerate(points):
        near=[points[k][1] for k in (i-1,i+1) if 0<=k<len(points)]
        low[i]=0<i<len(points)-1 and all(y>=v for v in near)
    path=[]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        notch,tip=(a,b) if b[1]>=a[1] else (b,a)
        at=points.index(tip)
        other=points[at+1] if at>0 and points[at-1]==notch and at+1<len(points) else points[at-1]
        dx,dy=tip[0]-notch[0],tip[1]-notch[1]
        reach=abs(dx)/(abs(dx)+abs(tip[0]-other[0])+.01)
        if reach>=.5:
            swell=min(1,abs(dx)/110)
            ctrl=(notch[0]+dx*(.12+.2*swell),notch[1]+dy*(.86-.2*swell))
        else:
            ctrl=(notch[0]+dx*.72,notch[1]+dy*.42)
        seg=bend(a,b,ctrl,24)+[b]
        # Leave out the last bit beside a tip, then bridge it with a small curve.
        path.append(seg[:-3] if low[i+1] else seg)
        if low[i]:
            seg=path[-1]=path[-1][2:]
            path[-1]=bend(path[-2][-1],seg[0],a,6)+seg
    return [p for seg in path for p in seg]


def smooth(points):
    from nunu import curve
    return curve(points,False)


def ruffle(path, size):
    """Bump a closed outline outwards in small round curls."""
    p=np.array(path)
    p=np.vstack([p,p[:1]])
    run=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    curls=round(run[-1]/(size*3.6))
    at=np.linspace(0,run[-1],curls*10,endpoint=False)
    q=np.stack([np.interp(at,run,p[:,i]) for i in (0,1)],1)
    way=np.roll(q,-4,0)-np.roll(q,4,0)
    way/=np.hypot(*way.T)[:,None]+1e-6
    around=np.sum(p[:-1,0]*p[1:,1]-p[1:,0]*p[:-1,1])
    out=np.stack([way[:,1],-way[:,0]],1)*(1 if around>0 else -1)
    lump=np.abs(np.sin(np.arange(len(q))*np.pi/10))**.7
    return [tuple(v) for v in q+out*(lump*size-size*.35)[:,None]]


def back_hair(back, hair, cut, tint):
    """One panel behind the body, with a few cuts along its hem."""
    if shape:=cut_shape(cut):
        half=smooth(shape["back"]["side"])+scissor(shape["back"]["ends"])
        path=[(300-x,y) for x,y in half]+[(300+x,y) for x,y in half[::-1]]
        back.felt(ruffle(path,shape["ruffle"]) if shape.get("ruffle") else path,tint(hair,-16),20,0)
        return
    def side(s):
        if cut=="long":
            low=10 if s>0 else 0
            half=[(218,210),(229,300),(224,390),(218,446)]
            ends=[(218,446),(220,498+low),(178,478),(164,528+low),(118,490),(98,524-low),(48,494),(0,512)]
        else:
            half=[(190,240),(204,320),(198,366)]
            ends=[(198,366),(211,402),(180,386),(170,424),(132,398),(118,416),(96,380)]
        return [(300+s*x,y) for x,y in smooth(half)+scissor(ends)]
    back.felt(side(-1)+side(1)[::-1],tint(hair,-16),20,0)


def hairline(f, hair, cut, style, tint, visible=True):
    """Crown, temples and fringe share a single outline and a single cloth."""
    # A stuffed ball: widest just above the ears, then tucked in again.
    crown=[(0,18),(64,23),(126,45),(180,88),(215,146),(231,210)]
    edge,trimmed=cut_edge(style)
    shape=cut_shape(cut)
    def side(s, inner):
        drift=5 if s>0 else 0
        reach=abs(inner[0]-300)
        if shape:
            fall=smooth(shape["front"]["side"])+scissor([*shape["front"]["ends"],(reach,inner[1])])
        elif style=="straight":
            # Blunt panels trimmed level with the cheek, or left to fall.
            low=398 if cut=="short" else 452
            fall=smooth([(231,210),(237,268),(229,334),(204,low-12)])
            fall+=[(200,low),(178,low+5),(157,low+3),(153,low-10)]+smooth([(153,low-10),(151,352),(reach,inner[1])])
        elif cut=="short":
            # A clean side, one soft flick over the ear and a temple lock.
            fall=smooth([(231,210),(237,256),(230,302-drift)])
            fall+=scissor([(230,302-drift),(236,340-drift),(206,316),(180,372+drift),(reach,inner[1])])
        else:
            fall=smooth([(231,210),(238,276),(231,346),(213,400)])
            fall+=scissor([(213,400),(202,460+drift),(174,404),(162,428-drift),(reach,inner[1])])
        return [(300+s*x,y) for x,y in smooth(crown)+fall]
    path=side(-1,edge[0])+trimmed+side(1,edge[-1])[::-1]
    if shape and shape.get("ruffle"):
        path=ruffle(path,shape["ruffle"])
    seams=embroidery(style,cut,f.hair_stitch) if visible else []
    f.felt(path,hair,38,8,dome=236,seams=seams)


def satin(rgb, path, scale, mode, dye):
    """Shade stitches in cloth space, before clipping and layering the felt."""
    from scipy.spatial import cKDTree
    run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    if run[-1]<scale:
        return
    step=np.linspace(0,run[-1],int(run[-1]*2)+1)
    line=np.column_stack([np.interp(step,run,v) for v in path.T])
    # Only sample the narrow strip the needle touches.
    radius=6*scale
    lo=np.maximum(0,np.floor(line.min(0)-radius).astype(int))
    hi=np.minimum(rgb.shape[1::-1],np.ceil(line.max(0)+radius).astype(int))
    y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
    dist,i=cKDTree(line).query(np.c_[x.ravel(),y.ravel()],distance_upper_bound=radius)
    hit=np.isfinite(dist)
    if not hit.any():
        return
    x,y,i,d=x.ravel()[hit],y.ravel()[hit],i[hit],dist[hit]/scale
    t=step[i]/run[-1]
    fade=np.sin(np.pi*t)**.52
    width=(1.92 if mode=="soft" else 2.65)*fade
    dx,dy=np.gradient(line,axis=0)[i].T
    side=((y-line[i,1])*dx-(x-line[i,0])*dy)/np.maximum(np.hypot(dx,dy),1e-6)/scale
    # Angled satin stitches follow the turn of the lock. Nap shows through.
    phase=2*np.pi*(step[i]/scale+.43*side)/2.65
    stitch=np.cos(phase)
    cloth=rgb[y,x].astype(float)
    groove=np.exp(-(d/(width+1.35))**2)*fade
    base=cloth-groove[:,None]*(21 if mode=="soft" else 29)
    shine=8+13*np.exp(-((side+.42*fade)/1.05)**2)+stitch*18
    thread=cloth if dye is None else np.asarray(dye)+.32*(cloth-cloth.mean(0))
    alpha=np.clip(width-d+.48+.14*stitch,0,1)*np.minimum(1,fade*3)
    if mode=="soft":
        alpha*=.8
    rgb[y,x]=np.clip(base+(thread+shine[:,None]-base)*alpha[:,None],0,255)


def embroidery(style,cut,mode):
    """Follow the cut from the overlapping panel towards the tips."""
    if mode=="none":
        return []
    if (cut_shape(cut) or {}).get("ruffle"):
        return [[(x+s*r*np.cos(t)*(1-t/10),y+r*np.sin(t)*(1-t/10))
                 for t in np.linspace(-2.5,1.95,12)]
                for x,y,r,s in ((238,147,37,1),(337,113,31,-1),(392,180,25,1))]
    if not isinstance(style,str):
        x,y=min(cut_edge(style)[0],key=lambda p:p[1])
        sign=1 if x<300 else -1
        return [[(x+sign*84,y-87),(x+sign*55,y-42),(x+sign*9,y-15)]]
    seams={
        "straight":[] if mode=="soft" else [[(181,137),(164,199),(160,259)],[(421,145),(438,203),(441,256)]],
        "side":[[(348,89),(322,149),(269,208),(222,236),(239,205),(245,179)],
                [(329,145),(316,185),(285,218)]],
        "split":[[(320,99),(301,158),(251,216),(216,234),(230,202)],[(342,150),(364,202),(393,228)]],
        "air":[[(231,130),(214,176),(220,223),(238,202)],[(338,154),(350,204),(375,233)]],
        "fluffy":[[(273,90),(241,133),(240,177),(264,206),(260,176),(300,201),(349,206),(317,172)],
                  [(309,111),(328,146),(364,171)]],
        "curtain":[[(297,97),(277,158),(226,208),(190,222),(208,188)],[(309,126),(338,176),(386,207)]],
        "m":[[(265,108),(274,174),(302,232),(307,193),(327,208),(316,165)],[(241,155),(218,185),(190,202)]],
        "choppy":[[(217,112),(229,167),(259,192),(249,156)],[(352,135),(378,178),(400,184)]],
        "veil":[[(231,117),(265,175),(332,232),(388,255),(369,220)],[(311,138),(341,177),(376,196)]],
        "swept":[[(301,204),(264,171),(240,126),(235,90)],[(317,184),(350,146),(363,98)]]
    }
    return seams[style]


def fringe(f, hair, style, tint, pieces):
    """Loose strips whose roots melt into the crown and whose edges stay cut."""
    pattern=pieces or []
    for i, spec in enumerate(pattern):
        x,y,u,v,w,curl,*dye=spec
        if v<=y or w<=0 or len(dye)>1:
            raise ValueError("发尾须低于发根，宽度为正，可选一个色值")
        blunt=style=="straight"
        def at(t, side):
            return (x+(u-x)*t+4*curl*t*(1-t)+side*w, y+(v-y)*t)
        def half(t):
            if blunt:
                return .3+.2*min(1,t/.5)
            return .5*min(1,.35+t*1.6)*(1 if t<.55 else max(0,1-((t-.55)/.45)**1.7))
        ts=[j/40 for j in range(41)]
        path=[at(t,-half(t)) for t in ts]+[at(t,half(t)) for t in reversed(ts)]
        f.felt(path,dye[0] if dye else tint(hair,[3,-2,5,1][i%4]),9,4,
               fade=(y+(v-y)*.12,y+(v-y)*.55))


def spine(spec):
    """Centre line of a tail: it leaves the band, bulges early, then falls."""
    (x,y),(u,v)=spec["at"],spec["to"]
    t=np.linspace(0,1,81)
    early=6.75*t*(1-t)**2
    line=np.stack([x+(u-x)*t+spec["curl"]*early,y+(v-y)*t-spec["rise"]*early],1)
    way=np.gradient(line,axis=0)
    way/=np.hypot(*way.T)[:,None]
    side=np.stack([-way[:,1],way[:,0]],1)
    line=line+side*(spec["wave"]*np.sin(t*4.4*np.pi)*np.minimum(1,t*3))[:,None]
    way=np.gradient(line,axis=0)
    way/=np.hypot(*way.T)[:,None]
    side=np.stack([-way[:,1],way[:,0]],1)
    run=np.r_[0,np.cumsum(np.hypot(*np.diff(line,axis=0).T))]
    def at(across, along):
        s=min(max(along,0),1)*run[-1]
        p,n=[np.array([np.interp(s,run,q[:,i]) for i in (0,1)]) for q in (line,side)]
        return tuple(p+n*across)
    return at,run[-1]


def gather(f, spec, hair, accent, tint):
    """Draw one tied piece on its own fabric and return the point it swings on."""
    dye=spec["color"] or tint(hair,-6)
    band=accent if spec["band"] is None else spec["band"]
    w=spec["width"]
    x,y=spec["at"]
    if spec["kind"]=="bun":
        r=w/2
        seams=[]
        for turns,k in ((1.7,.7),(1.2,.38)):
            swirl=[(x+r*k*(1-t*.25)*np.cos(2.6+t*turns*np.pi),y+r*k*(1-t*.25)*np.sin(2.6+t*turns*np.pi)) for t in np.linspace(0,1,16)]
            seams.append(swirl)
        f.felt([(x+(r+1.2*np.cos(5*a))*np.cos(a),y+(r*.94+np.cos(4*a))*np.sin(a)) for a in np.linspace(0,2*np.pi,73)[:-1]],dye,r*.8,4,seams=seams)
        return spec["at"]
    at,length=spine(spec)
    if spec["kind"]=="braid":
        tail=min(.3,w*1.15/length)
        n=max(3,round(length*(1-tail)/(w*.46)))
        tuft=[(-w*.2,(1-tail)*length),(-w*.42,length*(1-tail*.3)),(-w*.12,length*(1-tail*.42)),(w*.04,length),
              (w*.16,length*(1-tail*.42)),(w*.4,length*(1-tail*.26)),(w*.2,(1-tail)*length)]
        f.felt([at(u,v/length) for u,v in scissor(tuft)],dye,6,2)
        for i in range(n-1,-1,-1):
            s=1 if i%2 else -1
            t=(i+.5)/n*(1-tail)
            a,b=np.array(at(s*w*.17,t)),np.array(at(-s*w*.3,min(1,t+w*.44/length)))
            c=(a+b)/2
            long=(b-a)/np.hypot(*(b-a))
            wide=np.array([-long[1],long[0]])
            f.felt([tuple(c+long*w*.47*np.cos(q)+wide*w*.27*np.sin(q)) for q in np.linspace(0,2*np.pi,49)[:-1]],
                   tint(dye,4*s),7,3)
        ends=(1-tail,w*.24)
    else:
        knot=spec["knot"]
        def half(t):
            return w/2*(.36+.64*min(1,max(0,t-knot)/.3)**.7)*(1-.16*max(0,(t-.5)/.3))
        long=[k/40*.78 for k in range(41)]
        a,b=half(.78),length
        ends=[(-a,.78*b),(-a*.86,.95*b),(-a*.34,.84*b),(a*.06,b),(a*.3,.85*b),(a*.82,.92*b),(a,.78*b)]
        if not spec["front"] and spec["rise"]>0:
            # Close the crook between an arching tail and the head.
            c=np.array(at(0,knot+.07))
            to=np.array([300,230])-c
            c=c+to/np.hypot(*to)*w*.3
            f.felt([tuple(c+w*.25*np.array([np.cos(q),np.sin(q)])) for q in np.linspace(0,2*np.pi,33)[:-1]],dye,8,0)
        seams=[[at(half(t)*k,t) for t in np.linspace(.14,stop,9)]
               for k,stop in ((-.42,.66),(.28,.49))]
        f.felt([at(-half(t),t) for t in long]+[at(u,v/b) for u,v in scissor(ends)]+[at(half(t),t) for t in long[::-1]],dye,14,3,seams=seams)
        ends=(knot,w*.25)
    if band:
        # A stiff ring: it keeps its shape where the hair bends.
        t,r=ends
        c=np.array(at(0,t))
        across=np.array(at(1,t))-c
        down=np.array([across[1],-across[0]])
        f.patch([tuple(c+across*r*1.12*np.sign(np.cos(q))*abs(np.cos(q))**.5+down*7*np.sign(np.sin(q))*abs(np.sin(q))**.6) for q in np.linspace(0,2*np.pi,25)[:-1]],band,4,.3)
    return spec["at"]


def fits(page, scale, top):
    """A tail must not be cut off by the picture."""
    box=page.getchannel("A").point(lambda v: 255 if v>90 else 0).getbbox()
    if box and (box[0]<=2 or box[1]<=2 or box[2]>=page.width-2 or box[3]>=page.height-2):
        x0,y0,x1,y1=[round(v/scale) for v in box]
        raise ValueError(f"扎发超出画面了：现在占 x {x0}–{x1}、y {y0-top}–{y1-top}，要在 x 4–596、y {4-top}–{page.height//scale-top-4} 里")
