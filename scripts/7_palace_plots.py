from terrain import *
import pickle,shapely,json
rows,gb,hq,n=pickle.load(open('data/b.pkl','rb'));g=shapely.make_valid(shapely.from_wkb(gb))
P={'gobierno':(113244,(24.3,77.9)),'virrey':(111578,(-218,64.6)),'museo':(111586,(-215.8,-48.8)),'justicia':(111585,(-177.3,-47.5)),'nicolas':(113267,(-262,82)),'federal':(113152,(480,67)),'artesanias':(111714,(361.9,-83.5)),'clavijero':(None,(-290.6,157))}
O={}
for k,(i,a) in P.items():
    if i: p=max(shapely.get_parts(shapely.simplify(shapely.buffer(g[i],0),.5)),key=lambda q:q.area)
    else: p=shapely.Polygon([(-352.3,123),(-290.9,122.6),(-289.6,255.9),(-335.3,256.3),(-335.8,214.3),(-304.5,213.9),(-304.8,184.3),(-352.3,184.8)],[[(-306.2,138.2),(-306,170.3),(-339.7,170.6),(-339.9,138.4)]])
    p=shapely.geometry.polygon.orient(p,1);z=float(gz(*a)[()] if np.ndim(gz(*a))==0 else gz(*a)[0])
    e=[(np.array(r.coords)[:-1]-a).round(2).tolist() for r in [p.exterior,*[q for q in p.interiors if shapely.Polygon(q).area>40]]]
    zz=[(gz(np.array([x+a[0]]),np.array([y+a[1]]))[0]-z).round(1) for x,y in e[0]]
    O[k]={'a':a,'rings':e,'dz':[float(v) for v in zz]};print(k,'rings',len(e),'pts',e[0],'dz',O[k]['dz'])
# paving of Plaza Valladolid (San Francisco), cut into cells that follow the ground
E=json.load(open('data/osm.json',encoding='utf8'))['elements'];a=(320.,-68.);z=float(gz(np.array([a[0]]),np.array([a[1]]))[0])
p=shapely.intersection(shapely.Polygon([xy(q['lon'],q['lat']) for q in next(e for e in E if e['id']==461947800)['geometry']]),shapely.box(270,-110,361.6,-30));C=[]
for i in range(280,363,3):
    for j in range(-102,-33,3):
        for q in shapely.get_parts(shapely.intersection(p,shapely.box(i,j,i+3,j+3))):
            if q.geom_type=='Polygon' and q.area>.01: c=np.array(shapely.geometry.polygon.orient(q,1).exterior.coords)[:-1];C.append(np.c_[c-a,gz(c[:,0],c[:,1])-z].round(3).tolist())
r=np.array(shapely.geometry.polygon.orient(max(shapely.get_parts(p),key=lambda q:q.area),1).exterior.coords)[:-1]
r=np.concatenate([[r[i]+(r[(i+1)%len(r)]-r[i])*t/k for t in range(k)] for i in range(len(r)) for k in [max(1,int(np.hypot(*(r[(i+1)%len(r)]-r[i]))//3))]])
O['plazasf']={'a':a,'cells':C,'edge':np.c_[r-a,gz(r[:,0],r[:,1])-z].round(3).tolist(),'trees':[[round(x-a[0],1),round(y-a[1],1),round(float(gz(np.array([x]),np.array([y]))[0])-z,2)] for e in E if e.get('tags',{}).get('natural')=='tree' for x,y in [xy(e['lon'],e['lat'])] if 280<x<361 and -101<y<-34]}
O['plazasf']['lamps']=[[x-a[0],y-a[1],round(float(gz(np.array([x]),np.array([y]))[0])-z,2)] for x,y in((296,-46),(296,-88),(318,-46),(318,-89),(340,-47),(340,-89))]
print('plazasf cells',len(C),'trees',len(O['plazasf']['trees']),'slope',max(q[2] for q in O['plazasf']['edge']),min(q[2] for q in O['plazasf']['edge']))
import campus;O.update(campus.model());print('campus',{k:len(v) for k,v in O['campus'].items() if hasattr(v,'__len__')},{k:len(v) for k,v in O['deportivo'].items() if hasattr(v,'__len__')})
import panteon;O.update(panteon.model());print('panteon',list(O['panteon']))
import zoo;O['zoo']=zoo.model();print('zoo',{k:len(v) for k,v in O['zoo'].items() if hasattr(v,'__len__')})
json.dump(O,open('data/pal.json','w'))
print('clav',[round(float(gz(np.array([-288.]),np.array([y]))[0]),1) for y in range(120,260,10)])
for n_,x,y in [('agus',-127,-167),('fran',362,-59),('jose',361,340),('monjas',410,66),('guad',1520,-159),('rosas',-284,278),('comp',-306,109)]: print(n_,round(float(gz(np.array([x]),np.array([y]))[0]),1))
