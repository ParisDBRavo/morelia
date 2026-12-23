import math,numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
La,Lo=19.7023,-101.1923
KX=111320*math.cos(math.radians(La));KY=110700.
def xy(lon,lat): return (lon-Lo)*KX,(lat-La)*KY
_t=np.load('data/terr.npz');_h=gaussian_filter(_t['h'],2.6);_n=2**int(_t['z'])
def raw(x,y):
    lon=np.asarray(x)/KX+Lo;lat=np.asarray(y)/KY+La
    px=((lon+180)/360*_n-_t['x0'])*256-.5
    py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*_n-_t['y0'])*256-.5
    return map_coordinates(_h,[np.atleast_1d(py),np.atleast_1d(px)],order=1,mode='nearest')
Z0=float(raw(0,0)[0])
NX0,NX1,NY0,NY1,S=-7200,6600,-5400,4800,30
gx=np.arange(NX0,NX1+1,S);gy=np.arange(NY0,NY1+1,S)
GX,GY=np.meshgrid(gx,gy);G=raw(GX.ravel(),GY.ravel()).reshape(GX.shape)-Z0
G=np.round(G*10)/10
def gz(x,y):
    # same triangulation as the browser mesh (diagonal from (0,0) to (1,1))
    u=np.clip((np.asarray(x,float)-NX0)/S,0,len(gx)-1.001);v=np.clip((np.asarray(y,float)-NY0)/S,0,len(gy)-1.001)
    i=u.astype(int);j=v.astype(int);f=u-i;g=v-j
    a=G[j,i];b=G[j,i+1];c=G[j+1,i];d=G[j+1,i+1]
    return np.where(f>g,a+f*(b-a)+g*(d-b),a+g*(c-a)+f*(d-c))
