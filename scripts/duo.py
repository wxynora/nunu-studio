"""Two dolls in one picture. Each keeps its own design, joints and swing."""
import math
from pathlib import Path

import numpy as np
from PIL import Image

import nunu
import straps
from nunu import S, W, H, TOP, LEAN

WIDE = 1000
# gap between the dolls, lean (positive brings the feet together), and where the
# inner hands go: x from the middle line towards the partner, y on the page.
TOGETHER = {
    "hands": dict(gap=424, lean=14, reach=(0,556)),
    "cuddle": dict(gap=398, lean=-7, reach=None),
    "bump": dict(gap=470, lean=-15, reach=None),
}
# Only used when a doll has no expression of its own.
MOODS = {"cuddle": ("laugh","neutral"), "bump": ("sleep","sleep"), "hands": ("neutral","neutral")}
# Centre of the palm, measured from the shoulder joint.
PALM = np.array([60*math.cos(math.radians(47))*nunu.WIDE,60*math.sin(math.radians(47))*nunu.SHORT])


def turn(angle, about):
    """Counter-clockwise on screen, like PIL's rotate."""
    a=math.radians(angle)
    c,s=math.cos(a),math.sin(a)
    x,y=about
    return np.array([[c,s,x-c*x-s*y],[-s,c,y+s*x-c*y],[0,0,1]])


def move(x, y=0):
    return np.array([[1,0,x],[0,1,y],[0,0,1.]])


def warp(image, matrix, size, scale):
    m=np.linalg.inv(np.diag([scale,scale,1])@matrix@np.diag([1/scale,1/scale,1]))
    return image.transform(size,Image.Transform.AFFINE,tuple(m[:2].ravel()),Image.Resampling.BICUBIC)


def reaching(layer, name, target, room):
    """Turn and lengthen one arm so that its palm lands on the target."""
    joint=np.array(nunu.joint(name,room))
    palm=PALM*[1 if name=="rightArm" else -1,1]
    goal=np.array(target)-joint
    k=np.hypot(*goal)/np.hypot(*palm)
    if k>1.75:
        raise ValueError("手臂够不到，请换一种互动")
    u=palm/np.hypot(*palm)
    stretch=np.eye(3)
    stretch[:2,:2]+=(k-1)*np.outer(u,u)
    angle=math.degrees(math.atan2(palm[1],palm[0])-math.atan2(goal[1],goal[0]))
    return warp(layer,turn(angle,joint)@move(*joint)@stretch@move(*-joint),layer.size,S)


def cast(pair, together, heart, shared):
    if not isinstance(pair,list) or len(pair)!=2:
        raise ValueError("pair 请填两只娃娃的设计")
    if together not in TOGETHER:
        raise ValueError(f"together 可选 {tuple(TOGETHER)}")
    plan=TOGETHER[together]
    dolls,ready=[],[]
    for i,own in enumerate(pair):
        own=shared|own
        design=nunu.PRESETS[own.pop("preset","berry")]|own
        if "expression" not in own and "lids" not in own:
            design["expression"]=MOODS[together][i]
        ready.append(nunu.puppet(**design))
    room=max(map(nunu.sky,ready))
    lean=(LEAN[0],LEAN[1]+room)
    for i,layers in enumerate(ready):
        side=-1 if i==0 else 1
        if room>nunu.sky(layers):
            layers=nunu.raised(layers,room-nunu.sky(layers))
        dx=WIDE/2+side*plan["gap"]/2-300
        tilt=-side*plan["lean"]
        inner="rightArm" if i==0 else "leftArm"
        if plan["reach"]:
            u,v=plan["reach"]
            goal=np.linalg.inv(move(dx)@turn(tilt,lean))@[WIDE/2-side*u,v+room,1]
            layers[inner]=reaching(layers[inner],inner,goal[:2],room)
        dolls.append([dict(name=name,doll=i,dx=dx,dy=0,tilt=tilt,pivot=nunu.joint(name,room,image),image=image,
                           fixed=bool(plan["reach"]) and name==inner) for name,image in layers.items()])
        if "strap" in layers:
            # The doll leans, but its strap still hangs straight down.
            x,y=layers["strap"].info["hook"]
            u,v,_=move(dx)@turn(tilt,lean)@[x,y,1]
            dolls[i][-1].update(dx=u-x,dy=v-y,tilt=0)
    # Hair at the back, then one whole body before the other, heads on top.
    # Whatever a doll lists before its feet hangs behind the body.
    hidden=[{p["name"] for p in d[:next(i for i,p in enumerate(d) if p["name"]=="leftFoot")]} for d in dolls]
    layer=lambda i, n: 0 if n in hidden[i] else 2 if n in ("head","prop","strap") else 1
    order=[p for depth in (0,1,2) for i in (1,0) for p in dolls[i] if layer(i,p["name"])==depth]
    if heart and together in ("bump","cuddle"):
        f=nunu.Fabric(np.random.default_rng(1))
        y=-20 if together=="cuddle" else 2
        shape=[(0,12),(-15,-1),(-16,-12),(-8,-17),(0,-10),(8,-17),(16,-12),(15,-1)]
        f.patch([(300+u*1.25,y+v*1.25) for u,v in shape],"#e8707c",5,True)
        f.patch((292,y-10,3,2.2),"#ffd9dc",1,True)
        order.append(dict(name="heart",doll=0,dx=WIDE/2-300,dy=0,tilt=0,pivot=(300,TOP+room),
                          image=nunu.raised(dict(heart=f.page),room)["heart"],fixed=True))
    return order


def held(room):
    return WIDE/2,straps.MARGIN+4 if room else TOP+14


def compose(parts, angles, width, scale, room, background=None, zoom=1):
    size=(width,round(width*(H+room)/WIDE))
    lean=(LEAN[0],LEAN[1]+room)
    page=Image.new("RGBA",size,background)
    middle=(WIDE/2,(H+room)/2)
    whole=move(*middle)@np.diag([zoom,zoom,1])@move(-middle[0],-middle[1])@move(0,-angles.get("up",0))@turn(angles.get("root",0)*(.35 if room else .55),held(room))
    for part in parts:
        name,joint=part["name"],part["pivot"]
        a=angles.get(nunu.mover(name),0)*(1 if part["doll"]==0 else .82)
        local=np.eye(3)
        if name=="skirt":
            k,q=math.tan(math.radians(a)),1-angles.get("flare",0)/100
            local=move(*joint)@np.array([[1,k,0],[0,q,0],[0,0,1]])@move(-joint[0],-joint[1])
        elif a and not part["fixed"]:
            local=turn(a,joint)
        page.alpha_composite(warp(part["image"],whole@move(part["dx"],part["dy"])@turn(part["tilt"],lean)@local,size,scale))
    return page


def render(out, pair, together, action, width, heart, shared):
    width=width or 1000
    parts=cast(pair,together,heart,shared)
    out=Path(out)
    room=parts[0]["image"].height/S-H
    if out.suffix==".png":
        compose(parts,{},WIDE*S,S,room).resize((width,round(width*(H+room)/WIDE)),Image.Resampling.LANCZOS).save(out)
    elif out.suffix==".gif":
        scale=width/WIDE
        small=[p|dict(image=p["image"].resize((round(W*scale),round((H+room)*scale)),Image.Resampling.LANCZOS)) for p in parts]
        rise=nunu.headroom([p["image"] for p in parts])
        paper="#fff9f3"
        palette=compose(small,{},width,scale,room,paper).convert("RGB").quantize(256,Image.Quantize.MAXCOVERAGE,kmeans=2)
        # Tails at the outer edges need room to swing.
        zoom=.9 if action!="still" and any(p["name"].startswith("tie") for p in parts) else 1
        frames=[]
        for i in range(36):
            angles=nunu.pose(i/36,action)
            if angles:
                angles["up"]*=rise/24
            frames.append(compose(small,angles,width,scale,room,paper,zoom).convert("RGB").quantize(palette=palette,dither=Image.Dither.NONE))
        frames[0].save(out,save_all=True,append_images=frames[1:],duration=60,loop=0)
    elif out.suffix==".html":
        nunu.pose(0,action)
        nunu.page(out,parts,WIDE,held(room))
    else:
        raise ValueError("输出请选择 .png、.gif 或 .html")
