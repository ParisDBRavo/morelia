import rasterio,json,sys
from rasterio.warp import transform
from concurrent.futures import ThreadPoolExecutor
items=[i['name'] for i in json.load(open('data/ls.json')).get('items',[]) if i['name'].endswith('.tif')]
def f(n):
    try:
        with rasterio.open('/vsicurl/https://storage.googleapis.com/open-buildings-temporal-data/'+n) as d:
            x,y=transform('EPSG:4326',d.crs,[-101.26,-101.13],[19.655,19.745]);b=d.bounds
            if b.left<x[1] and b.right>x[0] and b.bottom<y[1] and b.top>y[0]: return n,str(d.crs),d.shape,d.res,d.descriptions,d.block_shapes[0],[round(v) for v in b]
    except Exception as e: return n,str(e)[:80]
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR'), ThreadPoolExecutor(24) as e:
    r=[q for q in e.map(f,items) if q]
json.dump([q[0] for q in r],open('data/obtiles.json','w'))
for q in r[:12]: print(q)
print(len(items),len(r))
