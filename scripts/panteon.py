# Layout of the municipal cemetery (Cementerio Municipal, north of Ciudad Universitaria), dressed for the Day of the Dead.
# The outline comes from OpenStreetMap and the trees from the canopy map. The avenues, round plaza, gates and offices were traced by eye from aerial views.
# Single graves are not mapped anywhere: they are generated in rows between the avenues. The chapel is hidden under trees, so its position is approximate.
from terrain import *
import json,shapely,sys
from shapely import affinity
from campus import Canopy
_D=json.load(open('data/panteon_osm.json',encoding='utf8'));PAN=next(shapely.Polygon([xy(*p) for p in e['g']]) for e in _D['ways'] if e['id']==105151883)
A0=(-1744.,-891.3);TH=math.radians(-7.3);CO,SI=math.cos(TH),math.sin(TH)   # centre of the round plaza and turn of the 1884 grid
def W(u,v): return A0[0]+u*CO-v*SI,A0[1]+u*SI+v*CO
def Lo_(x,y): dx,dy=x-A0[0],y-A0[1];return dx*CO+dy*SI,-dx*SI+dy*CO
def world(q): return affinity.affine_transform(q,[CO,-SI,SI,CO,A0[0],A0[1]])
IN=shapely.geometry.polygon.orient(shapely.Polygon([Lo_(*p) for p in PAN.exterior.coords]).buffer(-1.2,join_style=2),1);bx=shapely.box;LS=shapely.LineString
AZ=float(gz(*A0));H=lambda u,v:round(float(gz(*W(u,v)))-AZ,2)
# avenues: (line, width)
AVE=[(LS([(0,103),(0,-252)]),5.2),(LS([(-196,0),(107,0)]),4.6),(LS([(-108,106),(-108,-240)]),4.),(LS([(107,101),(107,-246)]),3.6),(LS([(160,14),(160,-240)]),3.),(LS([(-160,101),(221,101)]),3.4),(LS([(107,14),(220,14)]),3.),(LS([(-107,-104),(107,-104)]),3.),
 (LS([(-216,-76),(-108,-76)]),2.8),(LS([(107,-47),(220,-47)]),2.8),(LS([(-228,-119),(-108,-119)]),2.8),(LS([(-108,-138),(0,-138)]),2.8),(LS([(-250,-201),(-108,-201)]),2.8),(LS([(0,-203),(107,-203)]),2.8),(LS([(107,-150),(221,-150)]),2.6),(LS([(-265,-240),(221,-240)]),3.)]
LANE=[(LS([(x,99),(x,-102)]),1.9) for x in(-54,54)]+[(LS([(-106,y),(106,y)]),1.9) for y in(-52,51)]+[(LS([(x,-106),(x,-238)]),1.7) for x in(-54,54)]
AVE=[(l.intersection(IN),w) for l,w in AVE];PAVE=shapely.union_all([l.buffer(w/2,cap_style=2) for l,w in AVE]);LANES=shapely.union_all([l.buffer(w/2,cap_style=2) for l,w in LANE])
ROT=shapely.Point(0,0).buffer(13);CAP=(0.,-84.);CAPL=bx(-4.4,-93,4.4,-74.5);PLZ=bx(-12,-99,12,-68);OFR=(0.,-66.5);CAT=(0.,-190.)
SG=(2.,-253.6);HED=[(s*4.6,v) for s in(-1,1) for v in(96.2,86)];OFI=bx(-15,102.6,15,109.4);SUR=[bx(-14,-250,-5,-241.8),bx(9,-251,37,-242)];NPL=bx(-9,82,9,103)
_w=LS([IN.exterior.coords[i] for i in range(len(IN.exterior.coords))])
def _wall():   # corner points: SW, SE, NE, NW in local axes
    c=[p for p in IN.simplify(1).exterior.coords][:-1];g=lambda a,b:min(c,key=lambda p:math.dist(p,(a,b)));return [g(-273,-252),g(224,-256),g(224,109),g(-163,108)]
SW,SE,NE,NW=_wall();par=lambda p,q,o,t0,t1:[(p[0]+(q[0]-p[0])*t-(q[1]-p[1])/math.dist(p,q)*o,p[1]+(q[1]-p[1])*t+(q[0]-p[0])/math.dist(p,q)*o) for t in(t0,t1)]
NICH=[par(SW,SE,3.2,.03,.30),par(NW,SW,3.2,.42,.68),par(NW,SW,3.2,.71,.97)]   # walls of burial niches along the south and west sides
NIP=[LS(q).buffer(1.3,cap_style=2) for q in NICH];JAR=shapely.Point(-180,-172).buffer(17)   # garden on the west side
FIX=shapely.union_all([ROT,PLZ,OFI.buffer(2),NPL,JAR,bx(-9,-262,13,-238)]+[q.buffer(2) for q in SUR]+[q.buffer(3.4) for q in NIP]+[shapely.box(CAT[0]-4,CAT[1]-4,CAT[0]+4,CAT[1]+4)])
_T=_G=None
def trees():
    """(u, v, height) of the trees: tops of the canopy map, plus the row of cypresses beside the main avenue"""
    global _T
    if _T is None:
        x,y,h=Canopy('data/panteon_canopy.npz').tops();rng=np.random.default_rng(4);bad=shapely.union_all([PAVE.buffer(.5),FIX.buffer(1.5)]);R=[];G={}
        P=[(*Lo_(a,b),c) for a,b,c in zip(x,y,h)]
        for v in np.arange(74,-236,-12.): P+=[(s*4.6,v+rng.normal(0,.6),-rng.uniform(6,10)) for s in(-1,1)]
        q=rng.uniform((-270,-255),(224,108),(1500,2));P+=[(a,b,rng.uniform(4.5,8)) for a,b in q]
        for u,v,c in P:
            if not IN.buffer(-2.5).contains(shapely.Point(u,v)) or bad.contains(shapely.Point(u,v)): continue
            d=4.2+abs(c)*.13;k=(int(u//10),int(v//10))
            if any(math.dist((u,v),o)<d for i in(-1,0,1) for j in(-1,0,1) for o in G.get((k[0]+i,k[1]+j),[])): continue
            G.setdefault(k,[]).append((u,v));R.append((u,v,float(c)))
        _T=R
    return _T
def graves():
    """rows of (u, v, turn, kind, colour, decoration, scale). Kinds: 0 headstone 1 cross 2 raised tomb 3 tall stone 4 small chapel 5 mausoleum 6 earth mound 7 obelisk 8 angel; 9 candle; 10 standing and 11 kneeling person"""
    global _G
    if _G is not None: return _G
    rng=np.random.default_rng(7);T=trees();R=[];used={}
    def free(u,v,r):
        k=(int(u//4),int(v//4))
        return not any(math.hypot(u-a,v-b)<r+c for i in(-1,0,1) for j in(-1,0,1) for a,b,c in used.get((k[0]+i,k[1]+j),[]))
    def put(u,v,r): used.setdefault((int(u//4),int(v//4)),[]).append((u,v,r))
    for u,v,h in T: put(u,v,.3)
    no=shapely.union_all([PAVE.buffer(.35),LANES,FIX]);area=IN.buffer(-1.2).difference(no);shapely.prepare(area)
    def deco(u,v): near=math.exp(-abs(u)/70);p=.24+.36*near;return 0 if rng.random()>p else int(rng.choice([1,1,1,1,2,3]))
    # mausoleums and small chapels line the avenues and look at them
    for l,w in AVE:
        k=.62 if l.length>280 and abs(l.coords[0][0])<1 else .42 if w>4 else .16;L=l.length
        for s in np.arange(4,L-2,4.3):
            p=l.interpolate(s);q=l.interpolate(min(L,s+.5));dx,dy=(q.x-p.x)*2,(q.y-p.y)*2
            for sd in(-1,1):
                if rng.random()>k: continue
                big=rng.random()<.45;o=w/2+(2.5 if big else 1.9);u,v=p.x-dy*sd*o,p.y+dx*sd*o;t=5 if big else int(rng.choice([4,4,4,7,8,3]))
                if not area.contains(shapely.box(u-1.2,v-1.2,u+1.2,v+1.2)) or not free(u,v,1.7 if big else 1.2): continue
                put(u,v,1.75 if big else 1.25);R.append((u,v,math.atan2(dy*sd,dx*sd),t,int(rng.integers(0,8)),deco(u,v),rng.uniform(.9,1.15)))
    # rows between the avenues; neighbouring blocks turn their graves the other way
    for i,b in enumerate(sorted(shapely.get_parts(area),key=lambda q:(round(q.centroid.x/20),q.centroid.y))):
        x0,y0,x1,y1=b.bounds;m=b.buffer(-.55);shapely.prepare(m);turn=(round(b.centroid.x/54)+round(b.centroid.y/52))%2;dens=.64 if b.centroid.x<150 else .44
        A,C=((x0,x1),(y0,y1)) if turn else ((y0,y1),(x0,x1))
        for r in np.arange(C[0]+1.4,C[1],3.05):
            for s in np.arange(A[0]+.9,A[1],1.62):
                if rng.random()>dens: continue
                a,c=s+rng.normal(0,.09),r+rng.normal(0,.14);u,v=(a,c) if turn else (c,a)
                if not m.contains(shapely.Point(u,v)) or not free(u,v,.62): continue
                t=int(rng.choice(9,p=[.27,.25,.17,.07,.045,0,.165,.015,.015]))
                R.append((u,v,(0 if turn else math.pi/2)+(math.pi if (i%3==0) else 0)+rng.normal(0,.03),t,int(rng.integers(0,8)),deco(u,v),rng.uniform(.88,1.1)))
    # candles along the avenues, around the plaza and before the offering
    C=[]
    for sd in(-1,1): C+=[(sd*2.35,v) for v in np.arange(80,-236,-1.5) if abs(v)>13.5 and not -100<v<-64 and abs(v-CAT[1])>4.5]+[(u,sd*2.0) for u in np.arange(-106,106,2.) if abs(u)>13.5]
    C+=[(12.1*math.cos(t),12.1*math.sin(t)) for t in np.arange(0,6.28,.1) if min(abs(math.cos(t)),abs(math.sin(t)))>.2]+[(4.0*math.cos(t),4.0*math.sin(t)) for t in np.arange(0,6.28,.2)]+[(CAT[0]+3.*math.cos(t),CAT[1]+3.*math.sin(t)) for t in np.arange(0,6.28,.2)]
    R+=[(u+rng.normal(0,.08),v+rng.normal(0,.08),0,9,0,0,rng.uniform(.7,1.3)) for u,v in C]
    # families beside the decorated graves, and visitors on the avenues
    S=[g for g in R if g[5] and g[3]<9]
    for i in rng.permutation(len(S))[:330]:
        u,v,a,*_=S[i]
        for k in range(int(rng.integers(1,4))): 
            t=a+rng.choice([-1,1])*rng.uniform(.95,1.5);d=rng.uniform(1.0,1.35);pu,pv=u-math.sin(t)*d,v+math.cos(t)*d;R.append((pu,pv,math.atan2(v-pv,u-pu),int(rng.choice([10,10,11])),int(rng.integers(0,8)),0,rng.uniform(.9,1.05)))
    for k in range(110):
        l,w=AVE[int(rng.choice([0,0,0,1,1,2,3]))];p=l.interpolate(rng.uniform(4,l.length-4));u,v=p.x+rng.uniform(-1.6,1.6),p.y+rng.uniform(-1.6,1.6)
        if not CAPL.buffer(1).contains(shapely.Point(u,v)) and math.dist((u,v),CAT)>3.6 and math.hypot(u,v)>5: R.append((u,v,rng.uniform(-3.1,3.1),10,int(rng.integers(0,8)),0,rng.uniform(.92,1.05)))
    _G=R;return R
def pack(fn='data/bin/tumbas.bin'):
    A=np.array([(u*100,v*100,((a+math.pi)%(2*math.pi)-math.pi)*1e4,t,c+16*d,s*1000) for u,v,a,t,c,d,s in graves()]);np.round(A).astype('<i2').tofile(fn);k=np.bincount(A[:,3].astype(int),minlength=12)
    print('cemetery graves',int(k[:9].sum()),k.tolist(),'decorated',int((A[:,4]>15).sum()),'trees',len(trees()));return len(A)
def ground(fn,x0=-2085.,x1=-1475.,y0=-1200.,y1=-735.,w=2048):
    """ground picture with every grave painted, so the cemetery still reads from far away; outside it repeats the city-wide one"""
    from PIL import Image,ImageDraw,ImageFilter
    k=w/(x1-x0);h=round((y1-y0)*k);rng=np.random.default_rng(2);big=Image.open('docs/data/ground.jpg');f=big.width/(NX1-NX0);base=big.crop([round(v) for v in((x0-NX0)*f,(NY1-y1)*f,(x1-NX0)*f,(NY1-y0)*f)]).resize((w,h),Image.BICUBIC)
    def noise(s): z=gaussian_filter(rng.standard_normal((h//s+6,w//s+6)),1);return np.asarray(Image.fromarray((z/z.std()).astype('f4')).resize((w,h),Image.BICUBIC))[...,None]
    N=noise(60)*.5+noise(16)*.4+noise(3)*.35;C=lambda *v:np.array(v,float);a=C(92,102,60)+(C(136,124,88)-C(92,102,60))*np.clip(.42+.4*N,0,1);im=Image.fromarray(np.clip(a,0,255).astype('u1'));d=ImageDraw.Draw(im)
    P=lambda q:[((x-x0)*k,(y1-y)*k) for x,y in [W(*p) for p in q]]
    def fill(q,c):
        for p in shapely.get_parts(q):
            if p.geom_type=='Polygon' and not p.is_empty: d.polygon(P(p.exterior.coords),fill=c)
    [fill(l.buffer(w_/2).intersection(IN),(150,138,116)) for l,w_ in LANE]
    for l,w_ in AVE: fill(l.buffer(w_/2+.3,cap_style=2),(140,130,118));fill(l.buffer(w_/2-.2,cap_style=2),(168,158,146))
    fill(PLZ,(172,150,138));fill(bx(-9,-262,13,-238),(166,152,140));fill(NPL,(158,96,82));fill(JAR,(88,112,56));[fill(q.buffer(2.2),(150,142,130)) for q in NIP]
    for i,r in enumerate((13,11.6,8.6,5.6)): fill(shapely.Point(0,0).buffer(r),((150,134,126),(182,158,148),(158,140,134),(184,162,152))[i])
    for i in range(16): t=i*math.pi/8;fill(LS([(5.4*math.cos(t),5.4*math.sin(t)),(12.8*math.cos(t),12.8*math.sin(t))]).buffer(.16),(132,112,106))
    PAL=[(214,212,206),(170,166,160),(206,196,176),(190,188,184),(120,140,160),(188,150,146),(150,96,80),(222,220,216)]
    for u,v,an,t,c,dc,s in graves():
        if t>8: continue
        hw,hl=(1.45,1.75) if t==5 else (.85,1.2) if t in(4,7,8) else (.5,1.08);ca,sa=math.cos(an),math.sin(an);q=[(u+a_*ca-b_*sa,v+a_*sa+b_*ca) for a_,b_ in((-hw,-hl),(hw,-hl),(hw,hl),(-hw,hl))];d.polygon(P(q),fill=(118,94,70) if t==6 else PAL[c])
        if dc: q=[(u+a_*ca-b_*sa,v+a_*sa+b_*ca) for a_,b_ in((-hw,-hl),(hw,-hl),(hw,hl*.5),(-hw,hl*.5))];d.polygon(P(q),fill=(222,118,18) if (u*7+v)%3>1 else (232,148,30))
    for s in(-1,1): fill(LS([(s*2.35,80),(s*2.35,13)]).buffer(.45),(224,122,20));fill(LS([(s*2.35,-13),(s*2.35,-66)]).buffer(.45),(224,122,20));fill(LS([(s*2.35,-101),(s*2.35,-236)]).buffer(.45),(224,122,20));fill(LS([(13,s*2.),(106,s*2.)]).buffer(.35),(224,122,20));fill(LS([(-13,s*2.),(-106,s*2.)]).buffer(.35),(224,122,20))
    fill(LS([(0,-14),(0,-62)]).buffer(.7),(230,132,24));fill(shapely.Point(0,0).buffer(4.3).difference(shapely.Point(0,0).buffer(3.4)),(226,124,20))
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(.6))).astype(float)+N*7;m=Image.new('L',(w,h),0);ImageDraw.Draw(m).polygon([((x-x0)*k,(y1-y)*k) for x,y in PAN.exterior.coords],fill=255);m=np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))).astype(float)[...,None]/255
    Image.fromarray(np.clip(np.asarray(base)*(1-m)+a*m,0,255).astype('u1')).save(fn,quality=80);return x0,x1,y0,y1
def paths(): return [np.array(world(l).coords) for l,w in AVE]
def _walls():
    """boundary wall with its two gates"""
    R=[]
    for p,q,g in((SW,SE,(SG[0]-3.4,SG[0]+3.4)),(SE,NE,None),(NE,NW,(-15,15)),(NW,SW,None)):
        L=LS([p,q]);parts=shapely.get_parts(L.difference(bx(g[0],-300,g[1],200))) if g else [L]
        for l in parts: c=np.array(shapely.segmentize(l,6).coords);R.append([[round(u,2),round(v,2),H(u,v)] for u,v in c])
    return R
def shapes():
    """outlines that stop a walker; the graves themselves are tested one by one in the browser"""
    out=[LS([p[:2] for p in r]).buffer(.35,cap_style=2,join_style=2) for r in _walls()]+[q for q in NIP+SUR]+[shapely.Point(0,0).buffer(3.3),CAPL,bx(-15,102.6,-1.9,109.8),bx(1.9,102.6,15,109.8),shapely.Point(CAT).buffer(1.7),bx(OFR[0]-2.6,OFR[1]-1.6,OFR[0]+2.6,OFR[1]+1.6)]+[bx(u-2.9,v-2.9,u+2.9,v+2.9) for u,v in HED]
    return [[[round(x,1),round(y,1)] for x,y in list(world(q).exterior.coords)[:-1]] for q in out]
def model():
    P=lambda u,v:[u,v,H(u,v)]
    return {'panteon':{'a':A0,'wall':_walls(),'gate':P(0,109.4),'sur':P(*SG),'ofi':[P(*p) for p in list(OFI.exterior.coords)[:-1]],'red':[[*q.bounds,min(H(q.bounds[i],q.bounds[j]) for i in(0,2) for j in(1,3)),max(H(q.bounds[i],q.bounds[j]) for i in(0,2) for j in(1,3))] for q in SUR],'nich':[[[*p,H(*p)] for p in [tuple(np.array(a)+(np.array(b)-np.array(a))*i/n) for n in [max(1,round(math.dist(a,b)/12))] for i in range(n+1)]] for a,b in NICH],
     'fuente':P(0,0),'cap':P(*CAP),'ofr':P(*OFR),'cat':P(*CAT),'hed':[P(*q) for q in HED],'jar':P(-180,-172),
     'arcos':[P(0,v) for v in(74,46,17,-17,-40,-120,-150,-172,-208,-232)],'papel':[P(0,v) for v in np.arange(66,-240,-9.).tolist() if abs(v)>15 and not -102<v<-62 and abs(v-CAT[1])>5],'lamps':[P(s*3.4,v) for v in np.arange(70,-236,-28.).tolist() for s in(-1,1) if not -102<v<-62 and abs(v)>13]+[P(u,3.) for u in np.arange(-180,106,30.).tolist() if abs(u)>14],
     'bench':[[*P(11.*math.cos(t),11.*math.sin(t)),t] for t in(.6,.97,2.17,2.54,3.74,4.11,5.31,5.68)],'puesto':[P(SG[0]+s*(9+i*4.2),-258.4) for s in(-1,1) for i in range(3)]}}
if __name__=='__main__':
    print('z',[H(*p) for p in(SW,SE,NE,NW,(0,0))],'corners',[tuple(round(c) for c in p) for p in(SW,SE,NE,NW)]);pack();print(ground(sys.argv[1] if len(sys.argv)>1 else 'data/panteon_test.jpg'),len(shapes()),len(json.dumps(model())))
