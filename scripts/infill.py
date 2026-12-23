# The footprint maps miss many buildings in the historic centre. This fills those gaps: inside each street block, whatever is
# not already covered is cut into plots, and a plot is kept only if the satellite height raster shows a building standing there.
from terrain import *
import shapely
from rasterio.warp import transform
from rasterio.features import shapes
from rasterio.transform import from_origin
W={'trunk':14,'primary':13,'secondary':11,'tertiary':9,'residential':7,'living_street':6,'unclassified':6.5,'service':4.5,'pedestrian':7}
def sampler():
    o=np.load('data/obh.npz');H=o['h'];X0=int(o['X0']);Y1=int(o['Y1'])
    def f(x,y):
        u,v=transform('EPSG:4326','EPSG:32614',(np.asarray(x)/KX+Lo).tolist(),(np.asarray(y)/KY+La).tolist())
        return map_coordinates(H,[(Y1-np.array(v))/2-.5,(np.array(u)-X0)/2-.5],order=1)
    return f
def axes(p):   # long side of the tightest rectangle: centre, unit vector, length, width
    q=shapely.get_coordinates(shapely.oriented_envelope(p));a,b=q[1]-q[0],q[2]-q[1];la,lb=np.hypot(*a),np.hypot(*b)
    return (q[0]+q[2])/2,(a/la if la>=lb else b/lb),max(la,lb),min(la,lb)
def cut(p,rng,out):
    c,u,L,S=axes(p)
    if L<27 and p.area<430 or p.area<170: out.append(p);return
    n=np.array([-u[1],u[0]]);m=c+u*L*rng.uniform(-.09,.09);K=400
    for s in(-1,1):
        h=shapely.Polygon([m+n*K,m-n*K,m-n*K+u*K*s,m+n*K+u*K*s])
        for q in shapely.get_parts(shapely.intersection(p,h)):
            if q.geom_type=='Polygon' and q.area>8: cut(q,rng,out)
def infill(E,have,avoid,box):
    rng=np.random.default_rng(11);f=sampler();x0,x1,y0,y1=box;B=shapely.box(*(x0,y0,x1,y1));lines=[];strips=[]
    ln=lambda e:[xy(p['lon'],p['lat']) for p in e['geometry'] if p]
    for e in E:
        t=e.get('tags',{});w=t.get('highway')
        if w not in W or 'geometry' not in e or t.get('tunnel')=='yes' or t.get('area')=='yes' or len(e['geometry'])<2: continue
        l=shapely.LineString(ln(e))
        if not l.intersects(B): continue
        wd=W[w]
        if t.get('oneway')=='yes' and w in('trunk','primary'): wd*=.72
        try: wd=max(wd,min(22,int(t['lanes'])*3.2)) if w!='service' else wd
        except (KeyError,ValueError): pass
        lines.append(l);strips.append(l.buffer(wd/2+(2 if w!='service' else .6),cap_style='flat'))
    blocks=shapely.get_parts(shapely.polygonize([shapely.unary_union(lines)]));street=shapely.unary_union(strips)
    solid=shapely.unary_union([shapely.buffer(shapely.unary_union(have),.25,join_style='mitre'),street,*avoid]);out=[];H=[]
    def seen(p):   # outline of what the satellite sees as built, inside the bounds of p
        a,c,d,e=p.bounds;a,c,d,e=a-3,c-3,d+3,e+3;X,Y=np.meshgrid(np.arange(a+.5,d,1.),np.arange(e-.5,c,-1.));m=(f(X.ravel(),Y.ravel()).reshape(X.shape)>2.2).astype('u1')
        return shapely.buffer(shapely.simplify(shapely.unary_union([shapely.geometry.shape(s) for s,v in shapes(m,mask=m>0,transform=from_origin(a,e,1,1))]),1.3),.6,join_style='mitre')
    for b in blocks:
        if b.area>60000 or not b.intersects(B): continue
        r=shapely.difference(b,solid)
        if r.area<40: continue
        r=shapely.intersection(r,seen(b));r=shapely.buffer(shapely.buffer(r,-2.2,join_style='mitre'),2.2,join_style='mitre');r=shapely.intersection(r,shapely.difference(b,solid));P=[]
        for q in shapely.get_parts(r):
            if q.geom_type=='Polygon' and q.area>40: cut(shapely.simplify(q,.4),rng,P)
        for p in P:
            a,c,d,e=p.bounds;X,Y=np.meshgrid(np.arange(a+.5,d,1.),np.arange(c+.5,e,1.));k=shapely.contains_xy(p,X.ravel(),Y.ravel())
            if k.sum()<40 or axes(p)[3]<5 or p.area<.55*p.convex_hull.area or not shapely.contains_xy(B,p.centroid.x,p.centroid.y): continue
            z=f(X.ravel()[k],Y.ravel()[k])
            if (z>2.4).mean()<.62: continue
            h=float(np.percentile(z,70));C,u,L,S=axes(p)
            if p.area>200 and S>13 and (np.percentile(z,8)<.6*h or rng.random()<.4):   # courtyard
                n=np.array([-u[1],u[0]]);i=np.argmin(z+.02*np.hypot(X.ravel()[k]-C[0],Y.ravel()[k]-C[1]));m=.6*C+.4*np.array([X.ravel()[k][i],Y.ravel()[k][i]]);g=[L*rng.uniform(.13,.19),S*rng.uniform(.13,.19)]
                q=shapely.Polygon([m+u*g[0]*s+n*g[1]*t for s,t in((-1,-1),(1,-1),(1,1),(-1,1))])
                if p.buffer(-3).contains(q): p=shapely.difference(p,q)
            out.append(p);H.append(h)
    return out,np.array(H)
