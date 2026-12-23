from terrain import *
import duckdb,shapely,json,time
from shapely import wkb
t=time.time()
# terrain
G16=np.round(G*10).astype('<i2')
FX=np.arange(-13200,12901,150);FY=np.arange(-11100,10801,150)
A,B=np.meshgrid(FX,FY);F=np.round((raw(A.ravel(),B.ravel()).reshape(A.shape)-Z0)*10).astype('<i2')
open('data/bin/terrain.bin','wb').write(G16.tobytes()+F.tobytes())
print('z0',Z0,'city',G.min(),G.max(),'far',F.min()/10,F.max()/10,G.shape,F.shape)
o=np.load('data/obh.npz');H=o['h'];X0=int(o['X0']);Y1=int(o['Y1'])
rows=duckdb.connect().execute("select name,height,num_floors,class,ds,g from 'data/bld.parquet'").fetchall()
geo=shapely.from_wkb([bytes(r[5]) for r in rows])
ll=shapely.get_coordinates(geo)
from rasterio.warp import transform
ux,uy=transform('EPSG:4326','EPSG:32614',ll[:,0].tolist(),ll[:,1].tolist())
u=shapely.set_coordinates(geo.copy(),np.c_[(np.array(ux)-X0)/2,(Y1-np.array(uy))/2])
g=shapely.set_coordinates(geo.copy(),np.c_[(ll[:,0]-Lo)*KX,(ll[:,1]-La)*KY])
from rasterio.features import rasterize
ids=rasterize(((s,i+1) for i,s in enumerate(u)),out_shape=H.shape,dtype='int32')
m=ids.ravel()>0;I=ids.ravel()[m]-1;V=H.ravel()[m]
n=np.bincount(I,minlength=len(rows))
# robust height: 75th percentile of the pixels inside each footprint
od=np.lexsort((V,I));Vs=V[od];st=np.r_[0,np.cumsum(n)[:-1]]
hq=np.where(n>0,Vs[np.minimum(st+(n*.75).astype(int),len(Vs)-1)],0)
import pickle
pickle.dump((rows and [(r[0],r[1],r[2],r[3],r[4]) for r in rows],shapely.to_wkb(g),hq,n),open('data/b.pkl','wb'))
print('sat heights',np.percentile(hq[n>0],[5,25,50,75,95,99,99.9]),'zero',(hq<1.5).mean(),time.time()-t)
c=[(r[1],h) for r,h in zip(rows,hq) if r[1]]
c=np.array(c,float);print('vs OSM heights: n',len(c),'median err',np.median(c[:,1]-c[:,0]),'mae',abs(c[:,1]-c[:,0]).mean())
for nm,x,y in [('SanAgustin',-106,-167),('SanJose',386,340),('Monjas',408,77),('Guad',1558,-159),('Compania',-310,110),('StaRosa',-288,287),('Gob',60,95),('Cat',0,0),('Cruz',302,40),('SanFco',387,-59),('Guad2',1545,-190),('Planet',945,-1932)]:
    p=shapely.Point(x,y)
    k=[i for i in np.argsort(shapely.distance(g,p))[:3]]
    for i in k: print(nm,i,rows[i][0],rows[i][4][:6],round(shapely.distance(g[i],p)),round(hq[i],1),[tuple(int(v) for v in q) for q in shapely.get_coordinates(shapely.oriented_envelope(g[i]))[:4]])
