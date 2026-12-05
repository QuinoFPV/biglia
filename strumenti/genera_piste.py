import json, math, random, collections, sys
W,H=100,150; IN=5; BR=2.6; HR=3.4; FALL=HR-1.0
def segd(px,py,ax,ay,bx,by):
    dx,dy=bx-ax,by-ay; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-ax-t*dx,py-ay-t*dy)
class Lv:
    def __init__(s,name,m=2.3,clear=0): s.name=name; s.m=m; s.clear=clear; s.caps=[]; s.blobs=[]; s.blocks=[]; s.holes=[]; s.wp=[]; s.S=None; s.F=None
    def solid_d(s,x,y):  # distance from point to nearest solid surface
        d=min(x-IN,W-IN-x,y-IN,H-IN-y)
        for c in s.caps:
            for (a,b) in zip(c["pts"],c["pts"][1:]): d=min(d,segd(x,y,*a,*b)-c["r"])
        for b in s.blobs: d=min(d,math.hypot(x-b["x"],y-b["y"])-b["r"])
        for k in s.blocks:
            cx=min(max(x,k["x"]),k["x"]+k["w"]); cy=min(max(y,k["y"]),k["y"]+k["h"]); d=min(d,math.hypot(x-cx,y-cy) if not (k["x"]<x<k["x"]+k["w"] and k["y"]<y<k["y"]+k["h"]) else -1)
        return d
    def hole_d(s,x,y):
        return min([math.hypot(x-h[0],y-h[1]) for h in s.holes]+[99])
    def free(s,x,y,m=None): return s.solid_d(x,y)>=BR+.5 and s.hole_d(x,y)>=FALL+(s.m if m is None else m)
    def solvable(s):
        st=1.0; pts=[s.S]+s.wp+[s.F]
        cache={}
        def fr(i,j):
            k=(i,j)
            if k not in cache: cache[k]=0<i*st<W and 0<j*st<H and s.free(i*st,j*st)
            return cache[k]
        for a,b in zip(pts,pts[1:]):
            sa=(round(a[0]/st),round(a[1]/st)); q=collections.deque([sa]); seen={sa}; ok=False
            while q:
                i,j=q.popleft()
                if (i*st-b[0])**2+(j*st-b[1])**2<6: ok=True;break
                for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
                    n=(i+di,j+dj)
                    if n not in seen and fr(*n): seen.add(n); q.append(n)
            if not ok: return False,(a,b)
        return True,None
def wavy(x0,x1,y,amp,R,n=4):
    pts=[]
    for i in range(n+1):
        t=i/n; x=x0+(x1-x0)*t; yy=y+(0 if i==0 else (R.random()*2-1)*amp)
        pts.append([round(x,1),round(yy,1)])
    return pts
def place_holes(L,R,count,edge_bias=.6,margin=.8,tries=4000):
    """random holes; many hug walls/islands so the edges are not a safe lane"""
    placed=0; t=0
    while placed<count and t<tries:
        t+=1
        x=IN+4+R.random()*(W-2*IN-8); y=IN+4+R.random()*(H-2*IN-8)
        sd=L.solid_d(x,y)
        if sd<HR+.6: continue
        want_edge=R.random()<edge_bias
        if want_edge and sd>HR+2.2: continue          # hugging a wall: gap too small for the ball
        if not want_edge and sd<HR+BR*2+1.5+L.clear: continue # middle hole: room on its wall side
        if L.hole_d(x,y)<HR*2+2.2: continue
        if any(math.hypot(x-p[0],y-p[1])<11 for p in [L.S,L.F]+L.wp): continue
        L.holes.append([round(x,1),round(y,1)])
        ok,_=L.solvable()
        if not ok: L.holes.pop(); continue
        placed+=1
    return placed
levels=[]
def tongue_h(L,side,y,tip,amp,R,r=4.2):
    if side=="L": pts=wavy(-2,tip,y,amp,R)
    else: pts=wavy(W+2,tip,y,amp,R)
    L.caps.append({"pts":pts,"r":r})
# 1. Scuola guida: wide lanes, few holes, all in the middle, lots of room around each
R=random.Random(5); L=Lv("Scuola guida",m=5.5,clear=4)
for side,y in [("L",50),("R",100)]: tongue_h(L,side,y,70 if side=="L" else 30,1.5,R,r=4)
L.S=[14,18]; L.F=[86,134]
L.wp=[[84,22],[86,75],[14,75],[14,125],[50,128]]
levels.append((L,R,7,0))
# 2. Primi passi: three bends, a dozen holes, only a few near the walls
R=random.Random(9); L=Lv("Primi passi",m=4,clear=2)
for side,y in [("L",38),("R",75),("L",112)]: tongue_h(L,side,y,72 if side=="L" else 28,2,R,r=4)
L.S=[14,16]; L.F=[86,134]
L.wp=[[84,20],[86,56],[14,56],[14,93],[86,93],[86,128],[50,130]]
L.blocks=[{"x":46,"y":53,"w":3,"h":6,"c":"o"}]
levels.append((L,R,13,.08))
# 3. Circuito
R=random.Random(11); L=Lv("Circuito")
for k,(side,y) in enumerate([("L",31),("R",61),("L",91),("R",121)]): tongue_h(L,side,y,72 if side=="L" else 28,2.5,R)
L.S=[13,16]; L.F=[86,136]
L.wp=[[85,18],[86,46],[14,46],[14,76],[86,76],[86,106],[14,106],[14,136],[60,136]]
L.blocks=[{"x":44,"y":36,"w":3,"h":6,"c":"o"},{"x":52,"y":84,"w":3,"h":6,"c":"k"}]
levels.append((L,R,22,.6))
# 4. Tornanti
R=random.Random(23); L=Lv("Tornanti")
for side,y in [("L",31),("R",61),("L",91),("R",121)]: tongue_h(L,side,y,74 if side=="L" else 26,6,R,r=4.6)
L.blobs=[{"x":50,"y":17,"r":4},{"x":34,"y":106,"r":4.5}]
L.S=[13,16]; L.F=[86,136]
L.wp=[[85,16],[86,46],[14,46],[14,76],[86,76],[86,106],[14,106],[14,136],[60,136]]
L.blocks=[{"x":64,"y":44,"w":6,"h":3,"c":"o"},{"x":24,"y":70,"w":3,"h":6,"c":"k"},{"x":70,"y":128,"w":3,"h":6,"c":"o"}]
levels.append((L,R,30,.65))
# 5. Il budello (vertical tongues)
R=random.Random(37); L=Lv("Il budello")
def tongue_v(x,frm,tip,amp,r=4.2):
    y0=-2 if frm=="T" else H+2; pts=[]
    for i in range(6):
        t=i/5; y=y0+(tip-y0)*t; xx=x+(0 if i==0 else (R.random()*2-1)*amp); pts.append([round(xx,1),round(y,1)])
    L.caps.append({"pts":pts,"r":r})
tongue_v(28,"T",122,2.5); tongue_v(50,"B",28,2.5); tongue_v(72,"T",122,2.5)
L.S=[16,14]; L.F=[84,14]
L.wp=[[16,136],[39,136],[39,14],[61,14],[61,136],[84,136],[84,80]]
levels.append((L,R,30,.7))
# 6. Gran premio: corridors split by islands
R=random.Random(53); L=Lv("Gran premio")
for side,y in [("L",31),("R",61),("L",91),("R",121)]: tongue_h(L,side,y,73 if side=="L" else 27,3,R,r=4.2)
L.caps+= [{"pts":[[34,46],[50,44],[64,47]],"r":2.6},{"pts":[[36,106],[52,104],[66,107]],"r":2.6}]
L.blobs=[{"x":60,"y":17,"r":3.5},{"x":44,"y":132,"r":3}]
L.S=[13,16]; L.F=[86,136]
L.wp=[[85,18],[86,46],[14,46],[14,76],[86,76],[86,106],[14,106],[14,136],[64,137]]
L.blocks=[{"x":22,"y":40,"w":3,"h":6,"c":"k"},{"x":76,"y":100,"w":3,"h":6,"c":"o"}]
levels.append((L,R,38,.7))
out=[]
for L,R,n,eb in levels:
    ok,bad=L.solvable(); assert ok,(L.name,"senza buchi bloccato",bad)
    got=place_holes(L,R,n,eb)
    # number holes along the route
    route=[L.S]+L.wp+[L.F]; acc=[0]
    for a,b in zip(route,route[1:]): acc.append(acc[-1]+math.dist(a,b))
    def param(h):
        best=(1e9,0)
        for i,(a,b) in enumerate(zip(route,route[1:])):
            dx,dy=b[0]-a[0],b[1]-a[1]; Lq=dx*dx+dy*dy; t=max(0,min(1,((h[0]-a[0])*dx+(h[1]-a[1])*dy)/Lq))
            d=math.hypot(h[0]-a[0]-t*dx,h[1]-a[1]-t*dy)
            if d<best[0]: best=(d,acc[i]+t*math.sqrt(Lq))
        return best[1]
    L.holes.sort(key=param)
    edge=sum(1 for h in L.holes if L.solid_d(*h)<HR+2.2)
    print(f"{L.name}: buchi {got}/{n}, a ridosso dei bordi {edge}")
    # restart points in the middle of long straights: clear, and really reachable from the previous stop
    mids=[]; st=1.0
    for i,(a,b) in enumerate(zip(route,route[1:])):
        if math.dist(a,b)<=34: continue
        sa=(round(a[0]/st),round(a[1]/st)); q=collections.deque([sa]); seen={sa}
        while q:
            u=q.popleft()
            for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
                n=(u[0]+di,u[1]+dj)
                if n not in seen and 0<n[0]*st<W and 0<n[1]*st<H and L.free(n[0]*st,n[1]*st): seen.add(n); q.append(n)
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        cands=sorted(seen,key=lambda n:(n[0]*st-mx)**2+(n[1]*st-my)**2)
        for n in cands[:4000]:
            x,y=n[0]*st,n[1]*st
            if math.hypot(x-mx,y-my)>14: break
            if L.solid_d(x,y)>BR+1.2 and L.hole_d(x,y)>HR+BR+2:
                mids.append({"i":i,"x":round(x,1),"y":round(y,1),"dx":b[0]-a[0],"dy":b[1]-a[1]}); break
    out.append({"mids":mids,"name":L.name,"caps":L.caps,"blobs":L.blobs,"blocks":L.blocks,"holes":L.holes,"S":L.S,"F":L.F,"wp":L.wp})
json.dump(out,open(sys.argv[1],"w"))
