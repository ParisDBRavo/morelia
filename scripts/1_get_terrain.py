import math,io,urllib.request,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Z=13
def t(lat,lon):
    n=2**Z;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,y0=t(19.80,-101.32);x1,y1=t(19.60,-101.07)
X=range(int(x0),int(x1)+1);Y=range(int(y0),int(y1)+1)
def g(p):
    x,y=p;d=urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png",timeout=40).read()
    a=np.asarray(Image.open(io.BytesIO(d)).convert('RGB')).astype(float);return p,a[...,0]*256+a[...,1]+a[...,2]/256-32768
out=np.zeros((256*len(Y),256*len(X)))
with ThreadPoolExecutor(12) as e:
    for (x,y),a in e.map(g,[(x,y) for x in X for y in Y]):
        out[(y-Y[0])*256:(y-Y[0]+1)*256,(x-X[0])*256:(x-X[0]+1)*256]=a
np.savez('data/terr.npz',h=out,x0=X[0],y0=Y[0],z=Z);print(out.shape,out.min(),out.max())
