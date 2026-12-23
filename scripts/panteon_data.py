# Source data for the municipal cemetery: detailed OpenStreetMap extract (data/panteon_osm.json) and measured tree canopy (data/panteon_canopy.npz).
import json,urllib.request,urllib.parse,numpy as np,rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
BB=(19.6908,-101.2130,19.6962,-101.2055)
q=f'[out:json][timeout:50];(way({BB[0]},{BB[1]},{BB[2]},{BB[3]});node({BB[0]},{BB[1]},{BB[2]},{BB[3]})[~"."~"."];);out geom;'
r=urllib.request.Request('https://overpass-api.de/api/interpreter',urllib.parse.urlencode({'data':q}).encode(),{'User-Agent':'city-map-build/1.0'})
E=json.load(urllib.request.urlopen(r,timeout=60))['elements']
json.dump({'ways':[{'id':e['id'],'tags':e['tags'],'g':[[p['lon'],p['lat']] for p in e['geometry'] if p]} for e in E if e['type']=='way' and e.get('tags')],'nodes':[{'tags':e['tags'],'p':[e['lon'],e['lat']]} for e in E if e['type']=='node']},open('data/panteon_osm.json','w',encoding='utf8'),ensure_ascii=False)
# canopy height, about 1 m per pixel: Meta and World Resources Institute, High Resolution Canopy Height Maps, CC BY 4.0
with rasterio.open('/vsicurl/https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/023310022.tif') as d:
    w=from_bounds(*transform_bounds('EPSG:4326',d.crs,BB[1],BB[0],BB[3],BB[2]),d.transform).round_offsets().round_lengths()
    np.savez_compressed('data/panteon_canopy.npz',a=np.clip(d.read(1,window=w),0,60).astype('u1'),t=np.array(d.window_transform(w))[:6])
print('cemetery',len(E),'elements')
