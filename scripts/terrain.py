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
# the zoo lake is level: the elevation data tilts it by four metres
LAKE_Z=-10.8;_L=[(-190,-2076),(-157,-2072),(-60,-2064),(-34,-2068),(-32,-2090),(-90,-2112),(-126,-2131),(-190,-2143),(-212,-2150),(-240,-2196),(-262,-2203),(-284,-2198),(-284,-2170),(-272,-2110),(-246,-2090)]
import shapely as _s
_d=_s.distance(_s.points(GX.ravel(),GY.ravel()),_s.Polygon(_L)).reshape(G.shape);_w=np.clip((_d-34)/60,0,1);_w=_w*_w*(3-2*_w);G=G*_w+LAKE_Z*(1-_w)
# UMSNH campus: the stadium and the pond are level too, but the elevation data drops ten metres across the track
STAD=(-2098.,-1503.,math.radians(-12.2));STAD_Z=-9.0;POND_Z=-14.8   # centre and turn of the running track
_c,_q=math.cos(STAD[2]),math.sin(STAD[2]);_S=[(STAD[0]+u*_c-v*_q,STAD[1]+u*_q+v*_c) for u,v in((-60,-84),(60,-84),(60,84),(-60,84))]
for _P,_z,_a,_b in((_S,STAD_Z,34,55),([(-1962,-1517),(-1885,-1512),(-1885,-1488),(-1962,-1493)],POND_Z,34,45)):
    _d=_s.distance(_s.points(GX.ravel(),GY.ravel()),_s.Polygon(_P)).reshape(G.shape);_w=np.clip((_d-_a)/_b,0,1);_w=_w*_w*(3-2*_w);G=G*_w+_z*(1-_w)
G=np.round(G*10)/10
def gz(x,y):
    # same triangulation as the browser mesh (diagonal from (0,0) to (1,1))
    u=np.clip((np.asarray(x,float)-NX0)/S,0,len(gx)-1.001);v=np.clip((np.asarray(y,float)-NY0)/S,0,len(gy)-1.001)
    i=u.astype(int);j=v.astype(int);f=u-i;g=v-j
    a=G[j,i];b=G[j,i+1];c=G[j+1,i];d=G[j+1,i+1]
    return np.where(f>g,a+f*(b-a)+g*(d-b),a+g*(c-a)+f*(d-c))
