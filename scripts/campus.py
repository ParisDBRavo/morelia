# Layout of the UMSNH main campus (Ciudad Universitaria). Paths, pitches and most buildings come from OpenStreetMap and the city's footprints.
# The running track, pond, pool hall, court roofs, entrance and roof colours are missing there and were placed by eye from aerial views and photographs.
from terrain import *
import json,shapely,pickle,re
from shapely import affinity
from scipy.ndimage import maximum_filter
_D=json.load(open('data/campus_osm.json',encoding='utf8'));O={e['id']:e for e in _D['ways']}
def wp(g): return [xy(*p) for p in g]
def pg(i): return shapely.Polygon(wp(O[i]['g'])).buffer(0)
CU=max(shapely.get_parts(shapely.polygonize([shapely.LineString(wp(g)) for g in _D['outline'] if len(g)>1])),key=lambda p:p.area)
WEST=shapely.intersection(CU,shapely.box(-2300,-1800,-1560,-1100))   # sports grounds, CIAC and Rectoría; the rest is the academic campus
A1=(-1200.,-1520.);A2=(-1850.,-1420.)
def rot(x,y,a,P): c,s=math.cos(a),math.sin(a);return [(x+u*c-v*s,y+u*s+v*c) for u,v in P]
def rect(x,y,a,w,h): return shapely.Polygon(rot(x,y,a,[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]))
PATHS=[(shapely.LineString(wp(e['g'])),e['tags']['highway']) for e in O.values() if e['tags'].get('highway') in('footway','service','steps','pedestrian','path') and len(e['g'])>1]
PATHS=[(l,k) for l,k in PATHS if l.intersection(CU).length>.6*l.length]
FOOT=shapely.unary_union([l for l,k in PATHS if k!='service']);ROAD=shapely.unary_union([l for l,k in PATHS if k=='service'])
PARK=[pg(i) for i,e in O.items() if e['tags'].get('amenity')=='parking' and pg(i).representative_point().within(CU)]
PARK+=[shapely.Polygon(q) for q in([(-1198,-1721),(-1020,-1724),(-1023,-1774),(-1189,-1758)],[(-1349,-1243),(-1170,-1264),(-1130,-1290),(-1346,-1277)],[(-1051,-1301),(-992,-1306),(-928,-1324),(-880,-1394),(-909,-1435),(-946,-1429),(-980,-1375),(-1048,-1348)],[(-2150,-1342),(-2013,-1393),(-1898,-1421),(-1903,-1436),(-2019,-1423),(-2150,-1402)])]   # car parks missing from the map
CIRC=(-1155.8,-1544.5,14.5);HID=(-1142.,-1405.);CIAC=(-1663.,-1251.,41.);REC=(-1838.,-1230.5,math.radians(9.5),52.,47.);GYM=pg(295952179)
POOL=(-1802.3,-1343.6,math.radians(-8.5),70.,71.);GATE=(-1070.,-1299.,math.radians(-9));CAGE=(-1716.,-1473.,math.radians(-8),57.,34.)
LOBES=((-1951.,-1505.,20.),(-1896.,-1500.,20.));POND=shapely.union_all([shapely.Point(x,y).buffer(r) for x,y,r in LOBES]+[shapely.Polygon([(-1951,-1518),(-1896,-1513),(-1896,-1487),(-1951,-1492)])]).buffer(-6).buffer(6).buffer(6).buffer(-6)
_st=lambda q:affinity.translate(affinity.rotate(q,STAD[2],origin=(0,0),use_radians=True),STAD[0],STAD[1])
def lane(r): return _st(shapely.LineString([(0,-42.2),(0,42.2)]).buffer(r,quad_segs=24))   # one edge of the running track
STANDS=[rect(*rot(STAD[0],STAD[1],STAD[2],[(s*64.5,1.5)])[0],STAD[2],25,138) for s in(-1,1)]
SOCCER=[pg(i) for i in(183307346,1281770706,1281770707,429903769)];COURT={i:pg(i) for i in(183315332,1281770710,1281770711,1281770712,1281770713,1281770714,1281770715,1281770716,1281770717)}
DOMES=[1281770712,1281770713,1281770714,1281770716];BLUE=[1281770711,1281770717]
AUD=pg(1281770722)
BIG={'ciac':shapely.Point(CIAC[:2]).buffer(55),'rec':rect(*REC).buffer(6),'gym':GYM.buffer(1),'pool':rect(*POOL),'aud':AUD}
WHITE=[(-1038,-1609),(-1088,-1389),(-1050,-1389),(-1373,-1302),(-1301,-1311),(-1405,-1400),(-1373,-1399),(-1170,-1687),(-884,-1531),(-915,-1527),(-811,-1555),(-1454,-1414)]
def buildings():
    """footprints of the ordinary campus buildings: (polygon, height, style, roof, letter)"""
    rows,gb,hq,n=pickle.load(open('data/b.pkl','rb'));g=shapely.make_valid(shapely.from_wkb(gb));a=shapely.area(g)
    k=np.where(shapely.area(shapely.intersection(g,CU))>.5*np.maximum(a,1))[0];own=shapely.union_all(list(BIG.values())+[q.buffer(5) for q in STANDS]+[lane(48)]+[c.buffer(2) for c in COURT.values()]+[rect(*CAGE).buffer(2)]);L=[];ROOFS=shapely.union_all([pg(j) for j in(1281773581,1281773597)]).buffer(.5)
    names=[(pg(i).representative_point(),e['tags']['name']) for i,e in O.items() if 'building' in e['tags'] and 'name' in e['tags']]
    for i in k[np.argsort(-a[k])]:
        for p in shapely.get_parts(shapely.simplify(shapely.buffer(g[i],0),.35)):
            if p.geom_type!='Polygon' or p.area<14 or p.intersection(own).area>.25*p.area or p.intersection(ROOFS).area>.5*p.area: continue
            q=p.minimum_rotated_rectangle.exterior.coords;w=min(math.dist(q[0],q[1]),math.dist(q[1],q[2]))
            if w<4 and p.area<700 or p.area<600 and p.area/p.length<1.6 or p.length>90 and p.area/p.length<2.7 or any(p.intersection(o[0]).area>.25*p.area for o in L): continue   # covered walkways are built separately
            hs=[h for h in p.interiors if shapely.Polygon(h).area>30];p=shapely.Polygon(p.exterior,hs);nm=next((v for c,v in names if p.contains(c)),'');m=re.match(r'^([A-Z](?:-\w+)?)$|^Edificio ([A-Z])\b',nm);lb=(m.group(1) or m.group(2)) if m else ''
            cx,cy=p.centroid.x,p.centroid.y;arc=(bool(hs) or lb in('Q','P','S','A','N','G','F','J','A-1','A-2','A-3','A-4')) and cx>-1330
            h=float(np.clip(hq[i],3.2,16));h=float(np.clip(h,7.6,9.2)) if arc else 9. if lb=='H' else max(h,6.8) if p.area>350 else h
            L.append((p,round(h,1),'arc' if arc else 'nave' if lb=='H' or 'Gastron' in nm else 'win','blanco' if any(p.buffer(3).contains(shapely.Point(w)) for w in WHITE) else 'teja',lb))
    return L
class Canopy:
    """measured tree heights; same method as the zoo's"""
    R=6378137.
    def __init__(s,fn): c=np.load(fn);s.a=c['a'].astype(float);s.t=c['t']
    def at(s,x,y):
        i=(np.radians(np.asarray(x)/KX+Lo)*s.R-s.t[2])/s.t[0];j=(np.log(np.tan(np.pi/4+np.radians(np.asarray(y)/KY+La)/2))*s.R-s.t[5])/s.t[4]
        return map_coordinates(s.a,[np.ravel(j)-.5,np.ravel(i)-.5],order=1,mode='constant').reshape(np.shape(i))
    def tops(s):
        g=gaussian_filter(s.a,1.0);j,i=np.nonzero((maximum_filter(g,7)==g)&(g>2.));x=(i+.5)*s.t[0]+s.t[2];y=(j+.5)*s.t[4]+s.t[5]
        return (np.degrees(x/s.R)-Lo)*KX,(np.degrees(2*np.arctan(np.exp(y/s.R))-np.pi/2)-La)*KY,s.a[j,i]
CAN=Canopy('data/campus_canopy.npz')
def walks(B):
    """covered walkways: the straight north-south and east-west paths of the old campus; (x0,y0,x1,y1,red roof)"""
    bs=shapely.union_all([b[0].buffer(.8) for b in B]+[AUD.buffer(2)]);R=[];seen=[]
    S=[((-1078.6,-1723),(-1078.6,-1506),0),((-1104,-1461.5),(-975,-1458.5),0),((-1068.8,-1306),(-1068.8,-1357),1),((-1068.8,-1357),(-1048.4,-1357),1),((-1048.4,-1357),(-1048.4,-1458),1)]
    for l in shapely.get_parts(shapely.line_merge(FOOT)):
        c=np.array(l.simplify(1.).coords)
        for p,q in zip(c[:-1],c[1:]):
            d=q-p;m=(p+q)/2
            if min(abs(d))<.05*max(abs(d)) and max(abs(d))>18 and -1300<m[0]<-930 and -1640<m[1]<-1345: S.append((tuple(p),tuple(q),0))
    for p,q,r in S:
        l=shapely.LineString([p,q]).difference(bs)
        for o in seen: l=l.difference(o)
        for k in shapely.get_parts(l):
            if k.geom_type=='LineString' and k.length>8: R.append((*k.coords[0],*k.coords[-1],r))
        seen.append(shapely.LineString([p,q]).buffer(3.5))
    return R
def trees(rng,busy):
    x,y,h=CAN.tops();P=list(zip(x,y,h));x0,y0,x1,y1=CU.bounds;q=rng.uniform((x0,y0),(x1,y1),(9000,2));k=CAN.at(q[:,0],q[:,1]);P+=[(a,b,c*.85) for (a,b),c in zip(q,k) if c>5]
    # the canopy map misses most of the smaller trees between the faculties that aerial views show: rows along the paths and loose trees on the lawns
    for l,kd in PATHS:
        if kd!='service' and l.centroid.x>-1560:
            for s in np.arange(4,l.length,8.5):
                p=l.interpolate(s);u=l.interpolate(min(l.length,s+1));dx,dy=u.x-p.x,u.y-p.y;n=math.hypot(dx,dy) or 1
                for sd in(-1,1):
                    if rng.random()<.62: P.append((p.x-dy/n*sd*5.4+rng.normal(0,.5),p.y+dx/n*sd*5.4+rng.normal(0,.5),rng.uniform(5.5,10.5)))
    q=rng.uniform((-1560,y0),(x1,y1),(3400,2));P+=[(a,b,rng.uniform(5,12.5)) for a,b in q]
    for l in(shapely.LineString([(-1556,-1222),(-1542,-1480)]),shapely.LineString([(-1536,-1222),(-1524,-1470)])): P+=[(*l.interpolate(s).coords[0],rng.uniform(8,13)) for s in np.arange(0,l.length,9)]   # avenue to the auditorium
    out=[];G={};shapely.prepare(busy);IN=CU.buffer(-2);shapely.prepare(IN)
    for a,b,h in P:
        if not IN.contains_properly(shapely.Point(a,b)) or busy.contains(shapely.Point(a,b)): continue
        d=3.1+h*.15;c=(int(a//8),int(b//8))
        if any((a-u)**2+(b-v)**2<d*d for m in(-1,0,1) for n in(-1,0,1) for u,v in G.get((c[0]+m,c[1]+n),[])): continue
        G.setdefault(c,[]).append((a,b));out.append((a,b,float(h)))
    return out
_L=None
def layout():
    global _L
    if _L is None:
        B=buildings();W=walks(B);rays=shapely.Point(CIAC[:2]).buffer(128).intersection(shapely.Polygon([CIAC[:2],(CIAC[0]+220,CIAC[1]-75),(CIAC[0]+220,CIAC[1]+160),(CIAC[0]-30,CIAC[1]+160)]))
        busy=shapely.union_all([b[0].buffer(2.4) for b in B]+[shapely.LineString([w[:2],w[2:4]]).buffer(3.2) for w in W]+[FOOT.buffer(2.4),ROAD.buffer(4.2),lane(50),POND.buffer(7),rect(*CAGE).buffer(2),shapely.Point(CIRC[:2]).buffer(17),shapely.Point(HID).buffer(6),shapely.Point(GATE[:2]).buffer(20),rays,rect(*POOL).buffer(4),shapely.box(-1112,-1318,-1040,-1270)]+[q.buffer(4) for q in STANDS]+[q.buffer(3) for q in SOCCER+PARK+list(COURT.values())+list(BIG.values())]).buffer(0)
        _L=(B,W,trees(np.random.default_rng(11),busy))
    return _L
def cars():
    rng=np.random.default_rng(6);bs=shapely.union_all([b[0].buffer(1) for b in layout()[0]]+[FOOT.buffer(1.5)]);R=[]
    for q in PARK:
        m=q.minimum_rotated_rectangle.exterior.coords;i=max((0,1),key=lambda i:math.dist(m[i],m[i+1]));a=math.atan2(m[i+1][1]-m[i][1],m[i+1][0]-m[i][0]);c=q.centroid;L=math.dist(m[i],m[i+1]);H=math.dist(m[1-i],m[2-i]);inn=q.buffer(-2.2)
        for v in np.arange(-H/2+3,H/2-2,8.2):
            for u in np.arange(-L/2+2,L/2-1,2.75):
                p=shapely.Point(*rot(c.x,c.y,a,[(u,v)])[0])
                if inn.contains(p) and rng.random()<.62 and ROAD.distance(p)>3.6 and not bs.contains(p): R.append((p.x,p.y,a+math.pi/2+(math.pi if rng.random()<.5 else 0)))
    return R
def ground(fn,x0=-2285.,x1=-755.,y0=-1800.,y1=-1110.,w=3072):
    """detailed ground picture; outside the campus it repeats the city-wide one so the edges match"""
    from PIL import Image,ImageDraw,ImageFilter
    B,W,t=layout();k=w/(x1-x0);hh=round((y1-y0)*k);rng=np.random.default_rng(2);T=lambda q:[((x-x0)*k,(y1-y)*k) for x,y in np.asarray(q)[:,:2]]
    big=Image.open('docs/data/ground.jpg');f=big.width/(NX1-NX0);base=big.crop([round(v) for v in((x0-NX0)*f,(NY1-y1)*f,(x1-NX0)*f,(NY1-y0)*f)]).resize((w,hh),Image.BICUBIC)
    def noise(sig): z=gaussian_filter(rng.standard_normal((hh//sig+6,w//sig+6)),1);z/=z.std();return np.asarray(Image.fromarray(z.astype('f4')).resize((w,hh),Image.BICUBIC))[...,None]
    N=noise(50)*.5+noise(14)*.4+noise(3)*.3;X,Y=np.meshgrid(x0+(np.arange(w)+.5)/k,y1-(np.arange(hh)+.5)/k);c=np.clip(CAN.at(X,Y)/9,0,1)[...,None]
    def mask(q,blur=.8):   # only the part of the picture around the shape: (rows, columns, coverage)
        b=q.bounds;u0,v0,u1,v1=[int(v) for v in((b[0]-x0)*k-8,(y1-b[3])*k-8,(b[2]-x0)*k+9,(y1-b[1])*k+9)];u0,v0,u1,v1=max(u0,0),max(v0,0),min(u1,w),min(v1,hh);m=Image.new('L',(max(u1-u0,1),max(v1-v0,1)),0);d=ImageDraw.Draw(m);t=lambda r:[(x-u0,y-v0) for x,y in T(r.coords)]
        for p in shapely.get_parts(q):
            if p.geom_type=='Polygon' and not p.is_empty: d.polygon(t(p.exterior),fill=255);[d.polygon(t(r),fill=0) for r in p.interiors]
        return np.s_[v0:v0+m.height,u0:u0+m.width],np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(float)[...,None]/255
    C=lambda *v:np.array(v,float);a=C(96,112,58)+(C(134,126,80)-C(96,112,58))*np.clip(.32+.4*N,0,1);a=a*(1-c)+(C(70,78,42)+N*7)*c
    def on(q,col,n=5,blur=.8,k_=1.):
        if q.is_empty: return
        r,m=mask(q,blur);m=m*k_;a[r]=a[r]*(1-m)+(C(*col)+N[r]*n)*m
    core=shapely.union_all([p.buffer(5) for p in [b[0] for b in B]]).buffer(3).buffer(-3);on(core.intersection(CU),(124,122,84),8,4,.5)
    on(shapely.LineString([(-2150,-1355),(-1990,-1405),(-1890,-1440),(-1700,-1520),(-1560,-1560)]).buffer(6).intersection(CU),(140,124,98),9,3)
    for q in SOCCER: on(q,(92,118,54),6,2)
    on(shapely.union_all(PARK),(86,85,84),4);on(ROAD.buffer(3.),(96,94,92),4)
    on(FOOT.buffer(1.9),(176,170,160));on(shapely.union_all([shapely.LineString([v[:2],v[2:4]]).buffer(2.3) for v in W]),(182,176,166))
    on(shapely.union_all([rect(GATE[0],GATE[1]+3,GATE[2],50,30),rect(*REC).buffer(9)]).intersection(CU),(172,164,152));on(affinity.translate(rect(*REC),4,40).intersection(CU),(150,128,112))
    on(rect(REC[0]+66,REC[1]+12,REC[2],50,74).intersection(CU),(92,91,90))
    cx,cy,r=CIRC;ps=shapely.Point(cx,cy);on(ps.buffer(r+7),(176,170,160))   # round plaza with its rings
    for i,rr in enumerate((r+3.6,r-.4,r-3.4,r-6.4,r-9.4)): on(ps.buffer(rr),((104,120,66),(190,184,174),(150,146,140),(192,186,176),(152,148,142))[i])
    cx,cy,r=CIAC;ps=shapely.Point(cx,cy);sec=lambda a,b,R=170:shapely.Polygon([(cx,cy)]+[(cx+R*math.cos(math.radians(v)),cy+R*math.sin(math.radians(v))) for v in np.linspace(a,b,12)])
    on(ps.buffer(47),(150,142,128));fan=sec(-22,96).intersection(ps.buffer(138)).intersection(CU.buffer(-3));on(fan,(176,172,164))   # fan-shaped plaza of the CIAC
    for i in range(9):
        a0=-20+13*i
        for r0,r1 in((58,80),(86,108),(113,134)):
            if (i*7+int(r0))%4: on(sec(a0+1.6,a0+11.2).intersection(ps.buffer(r1)).difference(ps.buffer(r0)).intersection(CU.buffer(-3)),(106,120,66),7)
    on(lane(48.5),(120,116,96));on(lane(46.5),(158,74,56),5)   # stadium: red track, lanes, football pitch
    ln=shapely.union_all([lane(rr).exterior.buffer(.13) for rr in np.arange(36.5,46.8,1.22)]);on(ln,(214,190,178),0,.4,.75)
    on(lane(36.2),(104,128,62),6);fp=_st(shapely.box(-32,-50,32,50));stripes=shapely.union_all([_st(shapely.box(-32,-50+10*i,32,-45+10*i)) for i in range(10)]);on(stripes,(94,122,54),5,1.5)
    def lines(q,a): 
        c=q.centroid;m=q.minimum_rotated_rectangle.exterior.coords;e=sorted((math.dist(m[0],m[1]),math.dist(m[1],m[2])));L=e[1]/2-2;V=e[0]/2-2;i=max((0,1),key=lambda i:math.dist(m[i],m[i+1]));an=math.atan2(m[i+1][1]-m[i][1],m[i+1][0]-m[i][0])
        u=shapely.union_all([shapely.box(-L,-V,L,V).exterior,shapely.LineString([(0,-V),(0,V)]),shapely.LineString([(-.01,0),(.01,0)]),shapely.Point(0,0).buffer(V*.28).exterior]+[shapely.box(s*L-(L*.16 if s>0 else 0),-V*.6,s*L+(L*.16 if s<0 else 0),V*.6).exterior for s in(-1,1)])
        return affinity.translate(affinity.rotate(u,an,origin=(0,0),use_radians=True),c.x,c.y).buffer(a)
    on(lines(fp,.3),(226,228,216),0,.4,.9);[on(lines(q,.28),(208,212,190),0,.5,.55) for q in SOCCER]
    for i,q in COURT.items(): on(q.buffer(1.5),(150,146,138));on(q,(66,96,150) if i in BLUE else (158,150,140));on(lines(q,.2),(226,226,220),0,.4,.8)
    q=rect(*CAGE);on(q,(58,104,62));on(lines(q,.22),(222,226,214),0,.4,.8)
    on(POND.buffer(6),(176,160,138));on(POND,(58,84,58),2)
    if 429762248 in O: on(pg(429762248),(66,92,74),2)
    r,m=mask(CU,1);b=np.asarray(base).astype(float);b[r]=b[r]*(1-m)+a[r]*m;im=Image.fromarray(np.clip(b+rng.normal(0,3,(hh,w,1)),0,255).astype('u1'));im.save(fn,quality=82);print('campus ground',im.size);return x0,x1,y0,y1
def shapes():
    """outlines that stop a walker"""
    r=lambda q:[[round(x,1),round(y,1)] for x,y in list(q.exterior.coords)[:-1]]
    return [r(b[0]) for b in layout()[0]]+[r(q.simplify(.8)) for q in STANDS+[GYM,AUD,POND.buffer(.5),rect(*POOL),rect(*REC),shapely.Point(CIAC[:2]).buffer(CIAC[2]),shapely.Point(HID).buffer(1.6)]]
def fences():
    """campus boundary, open where streets and paths cross it"""
    ways=shapely.union_all([shapely.LineString(wp(e['g'])).buffer({'footway':3}.get(e['tags']['highway'],5.5)) for e in O.values() if 'highway' in e['tags'] and len(e['g'])>1]+[shapely.Point(GATE[0]+2,-1292).buffer(19)]);R=[]
    for l in shapely.get_parts(CU.exterior.difference(ways)):
        c=np.array(shapely.segmentize(l,3.2).coords);R.append([(float(x),float(y),float(gz(x,y))) for x,y in c])
    return [r for r in R if len(r)>2]
def model():
    B,W,t=layout();OUT={}
    for nm,A,zone in(('campus',A1,CU.difference(WEST)),('deportivo',A2,WEST)):
        AZ=float(gz(*A));H=lambda x,y:round(float(gz(x,y))-AZ,2);lo=lambda q:[[round(x-A[0],2),round(y-A[1],2)] for x,y in q];D={'a':A,'b':[]}
        for p,h,s,rf,lb in B:
            if not zone.contains(p.representative_point()): continue
            p=shapely.geometry.polygon.orient(p,1);e=np.array(p.exterior.coords)[:-1];z=gz(e[:,0],e[:,1]);tri=shapely.get_parts(shapely.constrained_delaunay_triangles(p))
            D['b'].append({'r':[lo(list(q.coords)[:-1]) for q in [p.exterior,*p.interiors]],'z0':round(float(z.min())-AZ,2),'z1':round(float(z.max())-AZ,2),'h':h,'s':s,'roof':rf,'n':lb,'tri':[lo(list(shapely.geometry.polygon.orient(q,1).exterior.coords)[:-1]) for q in tri]})
        D['walk']=[[[round(x-A[0],2),round(y-A[1],2),H(x,y)] for x,y in [(a+(c-a)*i/n,b+(d-b)*i/n) for n in [max(1,round(math.hypot(c-a,d-b)/5))] for i in range(n+1)]]+[r] for a,b,c,d,r in W] if nm=='campus' else []
        D['fence']=[[[round(x-A[0],2),round(y-A[1],2),round(z-AZ,2)] for x,y,z in r] for r in fences() for r in [[p for p in r if (p[0]<=-1560)==(nm=='deportivo')]] if len(r)>1]
        D['cars']=[[round(x-A[0],1),round(y-A[1],1),H(x,y),round(a,2)] for x,y,a in cars() if zone.contains(shapely.Point(x,y))]
        D['lamps']=[[round(x-A[0],1),round(y-A[1],1),H(x,y)] for l,k in PATHS for s in np.arange(12,l.length-6,34) for p,u in [(l.interpolate(s),l.interpolate(s+1))] for x,y in [(p.x-(u.y-p.y)*(4.4 if k=='service' else 3),p.y+(u.x-p.x)*(4.4 if k=='service' else 3))] if zone.contains(shapely.Point(x,y)) and not any(b[0].buffer(1).contains(shapely.Point(x,y)) for b in B)]
        P=lambda x,y,*r:[round(x-A[0],2),round(y-A[1],2),H(x,y),*r]
        if nm=='campus': D.update(gate=P(*GATE),hid=P(*HID),circ=P(*CIRC),tank=P(-1250.6,-1348.),letters=P(-1103,-1306),aud=lo(list(shapely.geometry.polygon.orient(AUD.simplify(.5),1).exterior.coords)[:-1]),audz=H(*AUD.centroid.coords[0]))
        else:
            f=[[round(x-A[0],2),round(y-A[1],2)] for x,y in list(shapely.geometry.polygon.orient(POND.simplify(.4),1).exterior.coords)[:-1]]
            D.update(ciac=P(*CIAC),rec=P(*REC),pool=P(*POOL),cage=P(*CAGE),stad=[STAD[0]-A[0],STAD[1]-A[1],round(STAD_Z-AZ,2),STAD[2]],pond=f,pz=round(POND_Z-AZ,2),lobes=[[x-A[0],y-A[1]] for x,y,r in LOBES],gym=lo(list(shapely.geometry.polygon.orient(GYM.simplify(.4),1).exterior.coords)[:-1]),gymz=round(max(float(gz(*p)) for p in GYM.exterior.coords)-AZ,2),
             domes=[P(COURT[i].centroid.x,COURT[i].centroid.y,round(math.atan2(-(np.array(COURT[i].exterior.coords)[1]-np.array(COURT[i].exterior.coords)[0])[0],(np.array(COURT[i].exterior.coords)[1]-np.array(COURT[i].exterior.coords)[0])[1]),3)) for i in DOMES],
             goals=[[round(x-A[0],2),round(y-A[1],2),H(x,y),round(an,3)] for q in SOCCER+[_st(shapely.box(-32,-50,32,50))] for m in [q.minimum_rotated_rectangle.exterior.coords] for i in [max((0,1),key=lambda i:math.dist(m[i],m[i+1]))] for an in [math.atan2(m[i+1][1]-m[i][1],m[i+1][0]-m[i][0])] for s in(-1,1) for L in [math.dist(m[i],m[i+1])/2-2] for x,y in [(q.centroid.x+s*L*math.cos(an),q.centroid.y+s*L*math.sin(an))]])
        OUT[nm]=D
    return OUT
