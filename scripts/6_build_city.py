from terrain import *
from footprints import R
from infill import infill
import pickle,shapely,json,time,random
from shapely.strtree import STRtree
from PIL import Image,ImageDraw,ImageFilter
t0=time.time();rng=np.random.default_rng(7)
E=json.load(open('data/osm.json',encoding='utf8'))['elements']
def ln(e): return [xy(p['lon'],p['lat']) for p in e['geometry'] if p]
# ---- buildings
rows,gb,hq,n=pickle.load(open('data/b.pkl','rb'))
g=shapely.make_valid(shapely.from_wkb(gb));area=shapely.area(g);c=shapely.centroid(g);cx,cy=shapely.get_x(c),shapely.get_y(c)
rect={k:shapely.box(r[0],r[2],r[1],r[3]) for k,r in R.items()}
drop=np.zeros(len(g),bool);drop[[111582,113244,113284,113308,113271,111578,111586,111585,113267,113152,111714]]=True;drop|=(np.hypot(cx+142.5,cy-12)<4)&(area<160)
for r in rect.values(): drop|=shapely.area(shapely.intersection(g,r))>.55*np.maximum(area,1)
import zoo;drop|=shapely.area(shapely.intersection(g,zoo.ZOO))>.5*np.maximum(area,1);drop|=shapely.intersects(g,shapely.box(-342,-2056,-312,-2005));import panteon;drop|=shapely.intersects(g,panteon.PAN.buffer(-1.5));import campus;drop|=shapely.area(shapely.intersection(g,campus.CU))>.5*np.maximum(area,1)   # the zoo and the university campus have their own models
drop|=(area<9)|(cx<NX0+30)|(cx>NX1-30)|(cy<NY0+150)|(cy>NY1-60)
# keep generic neighbours out of the modelled fronts
Q=shapely.box
for i,q in((111466,shapely.union_all([Q(-130,-176,-88,-147),Q(-130,-212,-125.2,-147)])),(111862,Q(1512,-220,1522.4,-140))): g[i]=shapely.difference(g[i],q)
# remove near-duplicates (a footprint mostly inside a bigger one)
tr=STRtree(g);a,b=tr.query(g,predicate='intersects');q=(a!=b)&(area[a]<area[b]);a,b=a[q],b[q]
q=~drop[b];a,b=a[q],b[q];ov=shapely.area(shapely.intersection(g[a],g[b]));drop[np.unique(a[ov>.6*area[a]])]=True
osmh=np.array([r[1] or 0 for r in rows],float)
fl=np.array([r[2] or 0 for r in rows],float)
h=np.where(osmh>0,osmh,np.where(hq>=2,hq,np.where(fl>0,fl*3.3,np.where(area<25,2.6,3.4))))
centro=(cx>-1150)&(cx<1150)&(cy>-700)&(cy<800)
h=np.where(centro&(osmh==0)&(area>250),np.minimum(h,11.5),h);h=np.where(centro&(osmh==0),np.clip(h,4.2,20),np.clip(h,2.5,70))
E2={e['id']:e for e in E}
pl=[shapely.Polygon(ln(e)) for e in E if e.get('tags',{}).get('name') in('Plaza de Armas','Jardín de las Rosas') and 'geometry' in e]
near=np.min([shapely.distance(g,p) for p in pl[:1]],axis=0)
kind=np.where(h>14.5,3,np.where(centro,1,np.where(area>900,2,0)))
kind=np.where((near<32)&centro&(area>200),4,kind)
keep=np.where(~drop)[0]
g=shapely.simplify(shapely.buffer(g,0),.35)
# buildings that the footprint maps miss in the historic centre
def open_area(e):
    t=e.get('tags',{});return t.get('leisure') in('park','garden','pitch','playground') or t.get('place')=='square' or t.get('natural')=='water' or t.get('highway')=='pedestrian' and t.get('area')=='yes' or t.get('amenity')=='parking' or t.get('landuse')in('grass','cemetery')
own=[g[i] for i in(111582,113244,113284,113308,113271,111578,111586,111585,113267,113152,111714)]+list(rect.values())+[shapely.box(-352.3,122.6,-289.6,256.3),shapely.box(-80,-60,60,60)]
own+=[shapely.make_valid(shapely.Polygon(ln(e))) for e in E if open_area(e) and 'geometry' in e and len(e['geometry'])>3 and e['geometry'][0]==e['geometry'][-1]]
full=lambda q:shapely.unary_union([shapely.Polygon(k.exterior) for k in shapely.get_parts(q) if k.geom_type=='Polygon'])   # mapped courtyards stay open
own=[full(q) for q in own]
gn=[full(q) for q in g[keep] if not q.is_empty and abs(q.centroid.x)<1400 and abs(q.centroid.y)<1100]
new,nh=infill(E,gn,[shapely.buffer(q,.6) for q in own],(-1150,1150,-700,800))
print('infill',len(new),'buildings,',round(sum(q.area for q in new)),'m2; mapped in the same area',len([1 for q in gn if abs(q.centroid.x)<1150 and -700<q.centroid.y<800]))
m0=len(g);g=np.concatenate([g,np.array(new,object)]);na=shapely.area(np.array(new,object));h=np.concatenate([h,np.clip(np.where(na>250,np.minimum(nh,11.5),nh),4.2,14)])
nk=np.ones(len(new),int);nk[(shapely.distance(np.array(new,object),pl[0])<32)&(na>200)]=4;kind=np.concatenate([kind,nk]);nc=shapely.centroid(np.array(new,object));cx=np.concatenate([cx,shapely.get_x(nc)]);cy=np.concatenate([cy,shapely.get_y(nc)]);keep=np.concatenate([keep,np.arange(m0,len(g))])
C=500;chunk=((cy[keep]-NY0)//C).astype(int)*100+((cx[keep]-NX0)//C).astype(int);keep=keep[np.argsort(chunk,kind='stable')]
K=[];HH=[];Zs=[];NR=[];RL=[];P=[];ch={};polys=[]
for i in keep:
    ps=[p for p in shapely.get_parts(g[i]) if p.geom_type=='Polygon' and p.area>8]
    for p in ps:
        rs=[np.array(p.exterior.coords)[:-1]]+[np.array(q.coords)[:-1] for q in p.interiors if shapely.Polygon(q).area>12]
        rs=[r for r in rs if 3<=len(r)<255]
        if not rs or len(rs[0])<3 : continue
        z=gz(rs[0][:,0],rs[0][:,1]);k=(int((cy[i]-NY0)//C),int((cx[i]-NX0)//C))
        ch.setdefault(k,[len(K),0])[1]+=1
        K.append(kind[i]);HH.append(min(255,int(round((h[i]+z.max()-z.min())*4))));Zs.append(int(round(z.min()*10)));NR.append(len(rs))
        for r in rs: RL.append(len(r));P.append(r)
        polys.append(p)
P=np.round(np.concatenate(P)*4).astype('<i2')
b=np.array(Zs,'<i2').tobytes()+P.tobytes()+np.array(K,'u1').tobytes()+np.array(HH,'u1').tobytes()+np.array(NR,'u1').tobytes()+np.array(RL,'u1').tobytes()
open('data/bin/buildings.bin','wb').write(b)
meta={'n':len(K),'rings':len(RL),'pts':len(P),'chunks':[[k[1],k[0],v[0],v[1]] for k,v in ch.items()],'C':C,'x0':NX0,'y0':NY0}
print('buildings',len(K),'pts',len(P),'MB',len(b)/1e6,time.time()-t0)
pickle.dump(shapely.to_wkb(np.array(polys)),open('data/polys.pkl','wb'))
# ---- roads
W={'trunk':(14,0),'primary':(13,0),'secondary':(11,1),'tertiary':(9,2),'residential':(7,3),'living_street':(6,4),'unclassified':(6.5,3),'service':(4.5,5),'pedestrian':(7,6),'footway':(2.4,7),'path':(1.8,8),'track':(3,8),'steps':(2.4,7),'cycleway':(2.4,7),'trunk_link':(6,1),'primary_link':(6,1),'secondary_link':(6,1),'tertiary_link':(6,2)}
RP=[];RM=[];names=[];ni={}
for e in E:
    t=e.get('tags',{});w=t.get('highway')
    if w not in W or 'geometry' not in e or t.get('tunnel')=='yes' or t.get('area')=='yes': continue
    l=shapely.simplify(shapely.LineString(ln(e)),.3) if len(e['geometry'])>1 else None
    if l is None or l.length<2: continue
    p=np.array(l.coords)
    if p[:,0].min()<NX0+5 or p[:,0].max()>NX1-5 or p[:,1].min()<NY0+5 or p[:,1].max()>NY1-5: continue
    wd,k=W[w];one=t.get('oneway')=='yes'
    if one and k<2 : wd*=.72
    try: wd=max(wd,min(22,int(t['lanes'])*3.2)) if k<4 else wd
    except: pass
    if k==7 and w=='footway' and zoo.ZOO.contains(l.interpolate(.5,normalized=True)): wd=4.6
    if k in(6,7) and campus.CU.contains(l.interpolate(.5,normalized=True)): wd=3.6
    nm=t.get('name','')
    if nm and nm not in ni: ni[nm]=len(names);names.append(nm)
    RM.append([len(p),k,round(wd*10),int(one),ni.get(nm,-1)]);RP.append(p)
for p in panteon.paths():
    nm='Cementerio Municipal'
    if nm not in ni: ni[nm]=len(names);names.append(nm)
    RM.append([len(p),7,34,0,ni[nm]]);RP.append(p)
r16=np.round(np.concatenate(RP)*4).astype('<i2');M=np.array(RM,'<i2')
open('data/bin/roads.bin','wb').write(M.tobytes()+r16.tobytes())
meta['roads']=[len(M),len(r16)];meta['names']=names
print('roads',len(M),len(r16),len(names),time.time()-t0)
# ---- ground textures
def area_el():
    for e in E:
        t=e.get('tags',{})
        if 'geometry' not in e or len(e['geometry'])<4: continue
        k=None
        if t.get('natural')=='water':k='water'
        elif t.get('leisure') in('park','garden') or t.get('natural') in('wood','scrub') or t.get('landuse')in('grass','forest','recreation_ground'):k='wood' if t.get('natural')=='wood' or t.get('landuse')=='forest' else 'park'
        elif t.get('leisure')=='golf_course':k='grass'
        elif t.get('leisure')in('pitch','stadium'):k='pitch'
        elif t.get('landuse')=='cemetery':k='cem'
        elif t.get('place')=='square':k='plaza'
        if k: yield k,ln(e),t
AR=[a for a in area_el() if a[1][0]==a[1][-1]]
COL={'water':(70,98,92),'park':(94,112,58),'wood':(66,86,44),'grass':(108,132,66),'pitch':(98,128,64),'cem':(128,130,98),'plaza':(178,150,134)}
def tex(x0,x1,y0,y1,w,q,fn,fine):
    s=w/(x1-x0);hh=int((y1-y0)*s)
    T=lambda p:[((x-x0)*s,(y1-y)*s) for x,y in p]
    m=Image.new('L',(w//8,hh//8),0);d=ImageDraw.Draw(m)
    for p in polys: d.polygon([(a/8,b/8) for a,b in T(p.exterior.coords)],fill=255)
    u=np.asarray(m.filter(ImageFilter.GaussianBlur(70*s/8 if not fine else 60*s/8)).resize((w,hh),Image.BICUBIC)).astype(float)/255
    u=np.clip(u*4,0,1)[...,None]
    def noise(sig):
        z=gaussian_filter(rng.standard_normal((hh//sig+4,w//sig+4)),1);z/=z.std();return np.asarray(Image.fromarray(z.astype('f4')).resize((w,hh),Image.BICUBIC))[...,None]
    N=noise(90)*.6+noise(24)*.4+noise(6)*.25
    dry=np.array([146,132,86.]);gr=np.array([98,106,58.]);urb=np.array([150,138,124.])
    a=dry+(gr-dry)*np.clip(.5+.35*N,0,1);a=a*(1-u)+(urb+N*5)*u
    im=Image.fromarray(np.clip(a,0,255).astype('u1'));d=ImageDraw.Draw(im)
    for k in('wood','cem','grass','park','pitch','plaza','water'):
        for kk,p,t in AR:
            if kk==k:
                c=COL[k]
                if k=='plaza' and t.get('name') in('Plaza de Armas','Jardín de las Rosas'):c=(170,142,126)
                d.polygon(T(p),fill=c)
    for e in E:
        t=e.get('tags',{})
        if t.get('waterway') in('river','stream','canal') and 'geometry' in e and t.get('tunnel')!='yes':
            wd={'river':9,'canal':5,'stream':3}[t['waterway']];d.line(T(ln(e)),fill=(92,104,66),width=max(1,round(wd*2.2*s)));d.line(T(ln(e)),fill=(72,92,84),width=max(1,round(wd*s)))
    if fine:
        x=shapely.box(x0,y0,x1,y1)
        for (nn,k,wd,o,_),p in zip(RM,RP):
            if k in(6,7,8): d.line(T(p),fill=(186,164,146) if k<8 else (160,140,108),width=max(2,round(wd/10*s)))
        # cathedral atrium and its gardens
        d.rectangle([*T([(-46,46)])[0],*T([(46,-52)])[0]],fill=(184,156,140))
    else:
        for (nn,k,wd,o,_),p in zip(RM,RP):
            if k<6: d.line(T(p),fill=(104,101,98),width=max(1,round(wd/10*s)))
    a=np.asarray(im).astype(float);a=a+rng.normal(0,4,(hh,w,1));Image.fromarray(np.clip(a,0,255).astype('u1')).save(fn,quality=q)
    print(fn,w,hh)
tex(NX0,NX1,NY0,NY1,4096,80,'docs/data/ground.jpg',False)
CT=(-1100,2900,-900,900);tex(*CT,4096,84,'docs/data/centro.jpg',True);meta['centro']=CT;meta['zoologico']=zoo.ground('docs/data/zoo.jpg');meta['zoo']=zoo.shapes();meta['campus']=campus.ground('docs/data/campus.jpg');meta['solid']=campus.shapes()+panteon.shapes();meta['panteon']=panteon.ground('docs/data/panteon.jpg');meta['tumbas']=[*panteon.A0,panteon.TH];panteon.pack()
print('tex',time.time()-t0)
# ---- trees
r=2.;mw,mh=int((NX1-NX0)/r),int((NY1-NY0)/r);bl=Image.new('L',(mw,mh),0);d=ImageDraw.Draw(bl);T=lambda p,:[((x-NX0)/r,(NY1-y)/r) for x,y in p]
for p in polys: d.polygon(T(p.exterior.coords),fill=1,outline=1)
for (nn,k,wd,o,_),p in zip(RM,RP): d.line(T(p),fill=1,width=max(1,round((wd/10+1.5)/r)))
for k,p,t in AR:
    if k in('water','pitch'): d.polygon(T(p),fill=1)
for q in R.values(): d.rectangle([*T([(q[0]-5,q[3]+5)])[0],*T([(q[1]+5,q[2]-5)])[0]],fill=1)
d.line(T([p for e in E if e['id']==182798189 for p in ln(e)]),fill=1,width=9)
for cx_,cy_,rr in((1034,60,24),(1002,103,12),(-144,5,9),(0,70,45),(1021,82,16)):d.ellipse([*T([(cx_-rr,cy_+rr)])[0],*T([(cx_+rr,cy_-rr)])[0]],fill=1)
for q in zoo.enclosures(): d.polygon(T(q[1].exterior.coords),fill=1)
bl=np.asarray(bl);TR=[]
def add(x,y,k,s,force=False):
    if not(NX0+10<x<NX1-10 and NY0+10<y<NY1-10):return
    if -350<x<-312 and -2050<y<-2012:return   # keep the zoo entrance in view
    if not force and bl[int((NY1-y)/r),int((x-NX0)/r)]:return
    TR.append((round(x*4),round(y*4),k,int(np.clip(s*100,30,250))))
for e in E:
    if e.get('tags',{}).get('natural')=='tree':
        x,y=xy(e['lon'],e['lat'])
        if 280<x<361 and -101<y<-34: continue   # clipped laurels of Plaza Valladolid, part of its model
        add(x,y,0,rng.uniform(.8,1.3))
nosm=len(TR)
for x,y,hh_ in zoo.layout()[2]:   # zoo: trees where the canopy map shows them, at their measured height
    if hh_<14 or rng.random()<.5: add(x,y,rng.choice([0,0,0,0,0,0,2,2,1]),hh_/7.8*rng.uniform(.95,1.12),True)
    else: add(x,y,3,hh_/14.6*rng.uniform(.95,1.15),True)
print('zoo trees',len(TR)-nosm);nz=len(TR)
for x,y,hh_ in campus.layout()[2]:
    if hh_<13.5 or rng.random()<.6: add(x,y,rng.choice([0,0,0,0,0,2,2,1]) if hh_>4.5 else 2,hh_/7.8*rng.uniform(.92,1.12),True)
    else: add(x,y,3,hh_/14.6*rng.uniform(.95,1.15),True)
    if rng.random()<.05: add(x+2.6,y+1.4,3,rng.uniform(.5,.8),True)   # cypresses between the crowns
print('campus trees',len(TR)-nz)
for u,v,hh_ in panteon.trees():   # cemetery: ash, eucalyptus and jacaranda; negative heights are the cypresses along the avenue
    x,y=panteon.W(u,v)
    if hh_<0: add(x,y,3,-hh_/14.6,True)
    elif hh_<13 or rng.random()<.45: add(x,y,rng.choice([0,0,0,0,0,2,1]),max(hh_,4)/7.8*rng.uniform(.92,1.12),True)
    else: add(x,y,3,hh_/14.6*rng.uniform(.95,1.15),True)
for k,p,t in AR:
    if k not in('park','wood','cem','plaza'):continue
    P_=shapely.Polygon(p).buffer(0)
    if P_.is_empty or k=='cem' and P_.intersects(panteon.PAN): continue
    nm=t.get('name','');dens={'park':1/170,'wood':1/110,'cem':1/500,'plaza':1/900}[k]
    if 'Cuauht' in nm:dens=1/75
    if nm in('Plaza de Armas','Jardín de las Rosas','Jardín de Villalongín'):dens=1/110
    m=min(9000,int(P_.area*dens));x0,y0,x1,y1=P_.bounds;q=rng.uniform((x0,y0),(x1,y1),(int(m*max(1,(x1-x0)*(y1-y0)/max(P_.area,1)))+1,2))
    q=q[shapely.contains_xy(P_,q[:,0],q[:,1])]
    for x,y in q: add(x,y,rng.choice([0,0,1,2,3] if 'Cuauht' in nm else [0,0,0,1,2]),rng.uniform(.7,1.35))
for (nn,k,wd,o,ix),p in zip(RM,RP):
    if k>3:continue
    l=shapely.LineString(p);nm=names[ix] if ix>=0 else ''
    cen=abs(p[0][0])<900 and abs(p[0][1])<600
    sp={0:16,1:18,2:26,3:75}[k]*(3 if cen else 1)
    s=rng.uniform(3,sp)
    while s<l.length:
        a_=l.interpolate(s);b_=l.interpolate(min(l.length,s+1));dx,dy=b_.x-a_.x,b_.y-a_.y;L=math.hypot(dx,dy) or 1
        side=rng.choice([-1,1]);of=wd/20+2.2
        if rng.random()<.7: add(a_.x-dy/L*of*side,a_.y+dx/L*of*side,rng.choice([0,0,1,1,2,4]),rng.uniform(.6,1.1))
        s+=sp*rng.uniform(.6,1.5)
TR=np.array(TR,'<i2');open('data/bin/trees.bin','wb').write(TR.tobytes());meta['trees']=len(TR)
json.dump(meta,open('docs/data/city.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('trees',len(TR),'osm',nosm,time.time()-t0)
# aqueduct + helper dump for Blender
aq=[p for e in E if e['id']==182798189 for p in ln(e)]
L=shapely.LineString(aq);S_=np.linspace(0,L.length,254);pt=[L.interpolate(s) for s in S_];px=np.array([[p.x,p.y] for p in pt])
json.dump({'aq':np.c_[px,gz(px[:,0],px[:,1])].tolist(),'z':{k:[float(v) for v in(gz([(q[0]+q[1])/2],[(q[2]+q[3])/2])[0],)] for k,q in R.items()},
 'z2':{'tarascas':float(gz([1034],[60.5])[0]),'villalongin':float(gz([1002],[103])[0]),'estadio':float(gz([2540],[-222])[0])}},open('data/bl.json','w'))
print('aq z',np.round(gz(px[:,0],px[:,1])[::25],1))
for (nn,k,wd,o,ix),p in zip(RM,RP):
    if ix>=0 and 'Madero' in names[ix] and np.abs(p).max()<300: print(names[ix],k,wd,np.round(p,0).tolist())
