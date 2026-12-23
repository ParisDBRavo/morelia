import rasterio,json,numpy as np,time
from rasterio.windows import Window
from rasterio.warp import transform
from concurrent.futures import ThreadPoolExecutor
import threading
t0=time.time();T=json.load(open('data/obtiles.json'))
x,y=transform('EPSG:4326','EPSG:32614',[-101.26,-101.13,-101.26,-101.13],[19.655,19.745,19.745,19.655])
X0,X1,Y0,Y1=int(min(x))-10,int(max(x))+10,int(min(y))-10,int(max(y))+10
W,H=(X1-X0)//2,(Y1-Y0)//2
out=np.zeros((H,W),np.float32);loc=threading.local()
def ds(n):
    d=loc.__dict__.setdefault('d',{})
    if n not in d:d[n]=rasterio.open('/vsicurl/https://storage.googleapis.com/open-buildings-temporal-data/'+n)
    return d[n]
jobs=[]
for n in T:
    b=ds(n).bounds
    for r in range(0,25000,2048):
        for c in range(0,25000,2048):
            w=min(2048,25000-c);h=min(2048,25000-r)
            l=b.left+c*.5;t=b.top-r*.5
            if l<X1 and l+w*.5>X0 and t>Y0 and t-h*.5<Y1: jobs.append((n,c,r,w,h,l,t))
def go(j):
    n,c,r,w,h,l,t=j
    for k in range(4):
        try:a=ds(n).read(2,window=Window(c,r,w,h));break
        except Exception as e: err=e
    else: return str(err)
    a=np.nan_to_num(a.astype(np.float32));a[a<0]=0
    a=a[:h//4*4,:w//4*4].reshape(h//4,4,w//4,4).mean((1,3))
    ix=int(round((l-X0)/2));iy=int(round((Y1-t)/2))
    x0=max(0,ix);y0=max(0,iy);x1=min(W,ix+a.shape[1]);y1=min(H,iy+a.shape[0])
    if x1>x0 and y1>y0: out[y0:y1,x0:x1]=a[y0-iy:y1-iy,x0-ix:x1-ix]
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIPLEX='YES',GDAL_CACHEMAX=512),ThreadPoolExecutor(24) as e:
    er=[q for q in e.map(go,jobs) if q]
np.savez_compressed('data/obh.npz',h=out,X0=X0,Y1=Y1)
print(len(jobs),'err',er[:2],out.shape,np.percentile(out[out>1.5],[5,50,90,99,99.9]),time.time()-t0)
