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
json.dump(O,open('data/pal.json','w'))
print('clav',[round(float(gz(np.array([-288.]),np.array([y]))[0]),1) for y in range(120,260,10)])
for n_,x,y in [('agus',-127,-167),('fran',362,-59),('jose',361,340),('monjas',410,66),('guad',1520,-159),('rosas',-284,278),('comp',-306,109)]: print(n_,round(float(gz(np.array([x]),np.array([y]))[0]),1))
