# Layout of the Morelia zoo. Paths, lake and named buildings come from OpenStreetMap, trees from the measured canopy.
# Which animals live where follows the zoo's own visitor map; the outline of each enclosure is approximate, read from aerial views.
from terrain import *
import json,shapely,pickle
from scipy.ndimage import maximum_filter
O=json.load(open('data/zoo_osm.json',encoding='utf8'));O={e['id']:e for e in O}
def wp(e): return [xy(*p) for p in e['g']]
def pg(i): return shapely.Polygon(wp(O[i])).buffer(0)
ZOO=pg(178784043);LAKE=pg(178784045);AQ,HERP,MAR,AUD,TENT=[pg(i) for i in(1312851027,1312851028,1312851029,1312851009,1312850986)]
A=(-160.,-1830.);AZ=float(gz(*A));LZ=float(LAKE_Z)
PATHS=[(shapely.LineString(wp(e)),e['tags']['highway']) for e in O.values() if e['tags'].get('highway') in('footway','service','steps') and shapely.LineString(wp(e)).intersects(ZOO.buffer(-2))]
PU=shapely.unary_union([p for p,k in PATHS]);PARK=shapely.Polygon([(-329,-1895),(-302,-1895),(-278,-1960),(-300,-1992),(-329,-1992)])
FOUNT=(-230.7,-1719.2,9.5)
# name, centre, radii, ground, animals
ENC=[('jirafas',-153,-1640,62,62,'dry',{'jirafa':6,'avestruz':4,'antilope':5}),('cocodrilos',-253,-1632,38,46,'grass',{'cocodrilo':5}),('camello',-290,-1692,17,15,'sand',{'camello':3}),('elefante',-287,-1748,22,24,'sand',{'elefante':1}),
('bisonte',-309,-1637,12,26,'dry',{'bisonte':3}),('chita',-309,-1528,11,32,'grass',{'leon':2}),('dromedario',-255,-1487,34,22,'sand',{'camello':3,'watusi':3}),('nus',-150,-1500,24,32,'sand',{'nu':5,'bisonte':2,'ciervo':2}),
('monos',-258,-1556,30,24,'grass',{}),('cebras',-92,-1798,28,18,'sand',{'cebra':6}),('orangutan',-108,-1716,18,12,'grass',{'oso':1}),('rinoceronte',-189,-1786,19,26,'sand',{'rinoceronte':2}),('oso',-197,-1853,15,18,'sand',{'oso':2}),
('venados',-140,-1893,30,18,'dry',{'ciervo':7}),('gamos',-98,-1868,20,16,'grass',{'ciervo':5}),('antilopes',-218,-1913,20,17,'sand',{'antilope':5,'avestruz':2}),('granja',-150,-1953,26,17,'sand',{'cabra':7}),('borrego',-262,-2004,18,13,'dry',{'cabra':4}),
('flamencos',-150,-2050,15,8,'grass',{'flamenco':14}),('osos',-57,-1671,16,16,'sand',{'oso':2}),('ciervos',-9,-1945,10,42,'dry',{'ciervo':4,'antilope':3}),('hipopotamos',-54,-2137,13,13,'sand',{'hipopotamo':3}),('tigres',-20,-2146,13,17,'grass',{'tigre':3}),('leones',-46,-2186,26,9,'grass',{'leon':3})]
POND={'cocodrilos':(-256,-1640,13,20),'elefante':(-293,-1757,7,5),'hipopotamos':(-54,-2137,6,6),'flamencos':(-150,-2050,10,5),'granja':(-172,-1962,4,8),'orangutan':(-101,-1712,6,5)}
def sheds():
    rows,gb,hq,n=pickle.load(open('data/b.pkl','rb'));g=shapely.make_valid(shapely.from_wkb(gb));k=np.where(shapely.area(shapely.intersection(g,ZOO))>.5*shapely.area(g))[0];own=shapely.unary_union([AQ,HERP,MAR,AUD,TENT]+[shapely.Point(FOUNT[:2]).buffer(FOUNT[2]+2),LAKE,GATE.buffer(3)]);L=[]
    for i in k:
        q=shapely.simplify(g[i],.6)
        for p in shapely.get_parts(q):
            if p.geom_type=='Polygon' and p.area>12 and p.intersection(own).area<.15*p.area and p.intersection(PU.buffer(1.5)).area<.3*p.area and not any(p.intersection(o).area>.3*p.area for o,_ in L): L.append((shapely.Polygon(p.exterior).simplify(.8),float(np.clip(hq[i],2.6,5))))
    return L
GATE=shapely.box(-331,-2041,-314,-2022)
def blob(cx,cy,rx,ry,s):
    r=np.random.default_rng(s);t=np.linspace(0,2*np.pi,41)[:-1];k=1+.07*np.sin(2*t+r.uniform(0,6))+.05*np.sin(3*t+r.uniform(0,6));e=.75
    c,s_=np.cos(t),np.sin(t);return shapely.Polygon(np.c_[cx+rx*k*np.sign(c)*abs(c)**e,cy+ry*k*np.sign(s_)*abs(s_)**e]).buffer(0)
_ring=LAKE.buffer(6).buffer(6).buffer(-6).difference(shapely.unary_union([AQ.buffer(4.2),MAR.buffer(3.4)])).buffer(-9).buffer(9);_ring=max(shapely.get_parts(_ring),key=lambda p:p.area)
RAIL=shapely.LineString([_ring.exterior.interpolate(s) for s in np.arange(0,_ring.exterior.length,4)]+[_ring.exterior.interpolate(0)])
def enclosures():
    # paths, lake and railway stay outside; named neighbours keep two metres between them
    no=[PU.buffer(3.2),LAKE.buffer(10),RAIL.buffer(3),PARK.buffer(3),shapely.Point(FOUNT[:2]).buffer(19),GATE.buffer(8)]+[q.buffer(3) for q in(AQ,HERP,MAR,AUD,TENT)];R=[]
    for i,(n,cx,cy,rx,ry,g,an) in enumerate(ENC):
        q=blob(cx,cy,rx,ry,i).intersection(ZOO.buffer(-4)).difference(shapely.unary_union(no)).buffer(-1.5).buffer(1.5)
        q=[p for p in shapely.get_parts(q) if p.geom_type=='Polygon' and p.area>60]
        if not q: print('no room for',n);continue
        q=max(q,key=lambda p:p.area);q=shapely.Polygon(q.exterior).simplify(.5);no.append(q.buffer(3));R.append((n,q,g,an))
    return R
_c=np.load('data/zoo_canopy.npz');CH=_c['a'].astype(float);_T=_c['t'];_R=6378137.
def cpx(x,y):
    lo=np.asarray(x)/KX+Lo;la=np.asarray(y)/KY+La;return (np.radians(lo)*_R-_T[2])/_T[0],(np.log(np.tan(np.pi/4+np.radians(la)/2))*_R-_T[5])/_T[4]
def canopy(x,y): i,j=cpx(x,y);return map_coordinates(CH,[np.ravel(j)-.5,np.ravel(i)-.5],order=1,mode='constant').reshape(np.shape(i))
def trees(rng,busy):
    """tree tops: local maxima of the canopy, plus fill-in where the crowns close over"""
    s=gaussian_filter(CH,1.0);pk=(maximum_filter(s,7)==s)&(s>2.6);j,i=np.nonzero(pk);mx=(i+.5)*_T[0]+_T[2];my=(j+.5)*_T[4]+_T[5]
    x=(np.degrees(mx/_R)-Lo)*KX;y=(np.degrees(2*np.arctan(np.exp(my/_R))-np.pi/2)-La)*KY;P=[(a,b,h) for a,b,h in zip(x,y,CH[j,i])]
    x0,y0,x1,y1=ZOO.bounds;q=rng.uniform((x0,y0),(x1,y1),(5200,2));h=canopy(q[:,0],q[:,1]);P+=[(a,b,k*.85) for (a,b),k in zip(q,h) if k>6]
    out=[];G={}
    for a,b,h in P:
        if not ZOO.contains(shapely.Point(a,b)) or busy.contains(shapely.Point(a,b)): continue
        d=3.2+h*.12;c=(int(a//8),int(b//8))
        if any((a-u)**2+(b-v)**2<d*d for m in(-1,0,1) for n in(-1,0,1) for u,v in G.get((c[0]+m,c[1]+n),[])): continue
        G.setdefault(c,[]).append((a,b));out.append((a,b,h))
    return out
def animals(enc,sh,tr):
    rng=np.random.default_rng(5);R=[];T=np.array([(a,b) for a,b,h in tr]);bs=shapely.unary_union([s.buffer(2) for s,_ in sh]+[ell(*p).buffer(1) for p in POND.values()]);sz={'jirafa':3,'elefante':3.5,'flamenco':.6,'cabra':1}
    for n,q,g,an in enc:
        got=[]
        for k,m in an.items():
            r=sz.get(k,1.8);wet=k in('flamenco','cocodrilo','hipopotamo');inn=q.buffer(-r-.6)
            for _ in range(m):
                for t in range(400):
                    x0,y0,x1,y1=(ell(*POND[n]).buffer(2).bounds if wet else inn.bounds if not inn.is_empty else q.bounds);x,y=rng.uniform(x0,x1),rng.uniform(y0,y1);p=shapely.Point(x,y)
                    if not (q if inn.is_empty else inn).contains(p) or (not wet and bs.contains(p)) or np.hypot(T[:,0]-x,T[:,1]-y).min()<r*.9 or any(np.hypot(x-u,y-v)<r+w for u,v,w in got): continue
                    got.append((x,y,r));R.append([k,round(x,2),round(y,2),round(float(gz(x,y)),2),round(rng.uniform(0,6.28),2),round(rng.uniform(.88,1.08) if m<4 or rng.random()>.25 else .62,2)]);break
    return R
def ell(cx,cy,rx,ry): t=np.linspace(0,2*np.pi,25)[:-1];return shapely.Polygon(np.c_[cx+rx*np.cos(t)*(1+.1*np.sin(3*t)),cy+ry*np.sin(t)])
def layout():
    e=enclosures();s=sheds();busy=shapely.unary_union([PU.buffer(2.2),LAKE.buffer(2),RAIL.buffer(2.6),PARK.buffer(-2),GATE.buffer(4),shapely.Point(FOUNT[:2]).buffer(17)]+[q.buffer(2) for q in(AQ,HERP,MAR,AUD,TENT)]+[q.buffer(1.5) for q,_ in s]+[ell(*p) for p in POND.values()]+[shapely.box(-196,-1575,-166,-1545)])
    t=trees(np.random.default_rng(3),busy);return e,s,t,animals(e,s,t)
def ground(fn,x0=-410.,x1=70.,y0=-2310.,y1=-1350.,w=1024):
    """detailed ground picture; outside the zoo it repeats the city-wide one so the edges match"""
    from PIL import Image,ImageDraw,ImageFilter
    e,s,t,an=layout();k=w/(x1-x0);hh=round((y1-y0)*k);rng=np.random.default_rng(2);T=lambda q:[((x-x0)*k,(y1-y)*k) for x,y in np.asarray(q)[:,:2]]
    big=Image.open('docs/data/ground.jpg');f=big.width/(NX1-NX0);base=big.crop([round(v) for v in((x0-NX0)*f,(NY1-y1)*f,(x1-NX0)*f,(NY1-y0)*f)]).resize((w,hh),Image.BICUBIC)
    def noise(sig): z=gaussian_filter(rng.standard_normal((hh//sig+6,w//sig+6)),1);z/=z.std();return np.asarray(Image.fromarray(z.astype('f4')).resize((w,hh),Image.BICUBIC))[...,None]
    N=noise(40)*.5+noise(12)*.4+noise(3)*.3;X,Y=np.meshgrid(x0+(np.arange(w)+.5)/k,y1-(np.arange(hh)+.5)/k);c=np.clip(canopy(X,Y)/9,0,1)[...,None]
    def mask(q,blur=1.2):
        m=Image.new('L',(w,hh),0);d=ImageDraw.Draw(m)
        for p in shapely.get_parts(q):
            if p.geom_type=='Polygon':
                d.polygon(T(p.exterior.coords),fill=255);[d.polygon(T(r.coords),fill=0) for r in p.interiors]
        return np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(float)[...,None]/255
    C=lambda *v:np.array(v,float);a=C(112,116,68)+(C(140,126,88)-C(112,116,68))*np.clip(.45+.4*N,0,1);a=a*(1-c)+(C(70,74,42)+N*7)*c
    col={'sand':C(168,141,106),'dry':C(140,130,80),'grass':C(98,114,58)}
    for n,q,g,_ in e: m=mask(q,2.2);a=a*(1-m)+(col[g]+N*9)*m
    m=mask(shapely.box(-196,-1575,-166,-1545).intersection(ZOO));a=a*(1-m)+(C(176,150,112)+N*5)*m
    m=mask(shapely.unary_union([PU.buffer(3.0),shapely.Point(FOUNT[:2]).buffer(18),GATE.buffer(9)]).intersection(ZOO.buffer(3)));a=a*(1-m)+(C(150,142,130)+N*5)*m
    m=mask(RAIL.buffer(1.7));a=a*(1-m)+(C(112,102,92)+N*12)*m
    m=mask(PARK);a=a*(1-m)+(C(92,90,88)+N*4)*m
    m=mask(LAKE);a=a*(1-m)+C(58,74,52)*m
    m=mask(ZOO,1);b=np.asarray(base).astype(float);a=b*(1-m)+a*m;im=Image.fromarray(np.clip(a+rng.normal(0,3,(hh,w,1)),0,255).astype('u1'));im.save(fn,quality=82);print('zoo ground',im.size);return x0,x1,y0,y1
def shapes():
    e,s,t,an=layout();r=lambda q:[[round(x,1),round(y,1)] for x,y in list(q.exterior.coords)[:-1]]
    return {'solid':[r(q) for _,q,_,_ in e]+[r(q.simplify(.8)) for q in(LAKE.buffer(1),AQ,HERP,MAR,AUD)]+[r(q) for q,_ in s],'rail':[[round(x,1),round(y,1)] for x,y in RAIL.coords[:-1]],'z':round(LZ+.71,2)}
def model():
    e,s,t,an=layout();lo=lambda q:[[round(x-A[0],2),round(y-A[1],2),round(float(gz(x,y))-AZ,2)] for x,y in list(q.coords)[:-1]];dense=lambda q,d=3.:shapely.segmentize(q.exterior,d)
    wall=[];ex=shapely.segmentize(ZOO.exterior,9.);pt=np.array(ex.coords);gates=[(-322,-2032,16),(-327,-2005,8),(-331,-2097,7),(12,-1859,9),(-318,-1960,16)]
    for p,q in zip(pt[:-1],pt[1:]):
        m=(p+q)/2
        if not any(np.hypot(m[0]-x,m[1]-y)<r for x,y,r in gates): wall.append([[round(v[0]-A[0],2),round(v[1]-A[1],2),round(float(gz(*v))-AZ,2)] for v in(p,q)])
    lamps=[]
    for l,k in PATHS:
        for d in np.arange(18,l.length-8,42):
            p=l.interpolate(d);u=l.interpolate(d+1);n=(-(u.y-p.y)*3,(u.x-p.x)*3);x,y=p.x+n[0],p.y+n[1]
            if ZOO.contains(shapely.Point(x,y)): lamps.append([round(x-A[0],2),round(y-A[1],2),round(float(gz(x,y))-AZ,2)])
    H=lambda x,y:round(float(gz(x,y))-AZ,2)
    return {'a':A,'lake':[[round(x-A[0],2),round(y-A[1],2)] for x,y in LAKE.simplify(.3).exterior.coords[:-1]],'lz':round(LZ-AZ,2),'rail':[[round(x-A[0],2),round(y-A[1],2),H(x,y)] for x,y in RAIL.coords[:-1]],'enc':[[n,lo(dense(q)),g] for n,q,g,_ in e],
     'pond':{n:[[round(x-A[0],2),round(y-A[1],2)] for x,y in ell(*p).exterior.coords[:-1]]+[float(H(p[0],p[1]))] for n,p in POND.items()},'shed':[[lo(shapely.geometry.polygon.orient(q,1).exterior),round(h,1)] for q,h in s],
     'named':{k:lo(shapely.geometry.polygon.orient(q.simplify(.3),1).exterior) for k,q in(('aq',AQ),('herp',HERP),('mar',MAR),('aud',AUD),('tent',TENT))},'wall':wall,'lamps':lamps,'park':[[x-A[0],y-A[1],H(x,y)] for x,y in[(px,py) for py in range(-1984,-1903,4) for px in(-323,-309) if PARK.buffer(-2).contains(shapely.Point(px,py))]],
     'fount':[FOUNT[0]-A[0],FOUNT[1]-A[1],H(*FOUNT[:2]),FOUNT[2]],'gate':[-322.-A[0],-2032.-A[1],H(-322,-2032)],'play':[-181-A[0],-1560-A[1],H(-181,-1560)],'an':[[k,round(x-A[0],2),round(y-A[1],2),round(z-AZ,2),a,s] for k,x,y,z,a,s in an]}
